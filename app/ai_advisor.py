from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import logging
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.config import (
    ENV_GEMINI_API_KEY,
    REAL_ESTATE_RENT_SUBCAT_ID,
    REAL_ESTATE_SALE_SUBCAT_ID,
    get_catalog,
)
from app.db import Database
from app.extractor import (
    compute_negotiation_power,
    decode_listing_intel,
    extract_district,
    extract_floor_pair,
    extract_land_sotok,
    extract_listing_tags,
    extract_renovation_tier,
    extract_rooms,
    normalize_price_usd_tmt,
    parse_days_on_market,
)
from app.photo_hash import download_image_bytes
from app.tmcars_client import fetch_tmcars_feed
from app.url_builder import build_tmcars_url

_NON_BUYABLE_AD_RE = re.compile(
    r"(?:\barenda\b|аренд|kire[ýy]|сдам|сда[её]тся|посуточн|magazin|магазин|ofis|офис|sklad|склад|garaj|гараж|"
    r"ö[ňn][üu]nden\s*\d|первоначальн|в\s*рассрочк|\bдоля\b|обмен\s*только|di[ňn]e\s*obmen|"
    r"\bmellek\s*[ýy]er\b|\bbo[şs]\s*mellek\b|пустой\s*участок|земельн[а-я]*\s*участок)",
    re.IGNORECASE,
)
_ANEW_TEXT_RE = re.compile(r"(?:\b[äa]new\b|аннау|анев)", re.IGNORECASE)
_ANEW_SUBCITY_ID = "57168"

logger = logging.getLogger("tmcars_radar.ai")

INTERACTIONS_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"

DEFAULT_FAST_MODEL = "gemini-3.5-flash-lite"
DEFAULT_VISION_MODEL = "gemini-3.5-flash-lite"

LANG_NAMES = {
    "en": "English",
    "ru": "Russian",
    "tm": "Turkmen (Türkmençe, proper Latin script with ä, ç, ň, ö, ş, ü, ý, ž)",
}


class AiQuotaError(RuntimeError):
    """Raised when the user's configured free-tier daily cap is reached."""


class AiConfigError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing or AI is disabled."""


def _sha_short(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def _extract_interaction_text(resp_json: Dict[str, Any]) -> Tuple[str, int]:
    """Extract final text and total_tokens from a Gemini Interactions API response."""
    tokens = int(((resp_json.get("usage") or {}).get("total_tokens")) or 0)
    if isinstance(resp_json.get("output_text"), str) and resp_json["output_text"].strip():
        return resp_json["output_text"].strip(), tokens

    chunks: List[str] = []
    for step in resp_json.get("steps") or []:
        if not isinstance(step, dict):
            continue
        if step.get("type") == "model_output":
            for part in step.get("content") or []:
                if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str):
                    chunks.append(part["text"])
    if chunks:
        return "".join(chunks).strip(), tokens

    # Fallback for alternative outputs array if present
    for out in resp_json.get("outputs") or []:
        if isinstance(out, dict) and out.get("type") == "text" and isinstance(out.get("text"), str):
            chunks.append(out["text"])
    return "".join(chunks).strip(), tokens


def _parse_json_safe(text: str) -> Dict[str, Any]:
    s = (text or "").strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        # Resilient extraction if model ever wraps JSON in stray prose
        start = s.find("{")
        end = s.rfind("}")
        if start != -1 and end > start:
            return json.loads(s[start : end + 1])
        raise


class GeminiAdvisor:
    """
    Free-tier-first Gemini AI Advisor using the modern Interactions API:
    - Permanent DB cache (`ai_cache`) so re-opening analyzed listings costs 0 tokens
    - Hard daily call cap (`ai_daily_limit`, default 25/day) so free tier is never exhausted
    - Zero background scan usage (100% on-demand + optional 1/week macro note)
    """

    def __init__(self, db: Database) -> None:
        self.db = db

    def _get_config(self, key_override: Optional[str] = None) -> Dict[str, Any]:
        s = self.db.get_settings()
        api_key = (key_override or s.get("gemini_api_key") or ENV_GEMINI_API_KEY or "").strip()
        enabled = (s.get("ai_enabled", "true") == "true")
        try:
            daily_limit = max(1, min(200, int(s.get("ai_daily_limit") or 25)))
        except ValueError:
            daily_limit = 25
        fast_model = (s.get("ai_model_fast") or DEFAULT_FAST_MODEL).strip() or DEFAULT_FAST_MODEL
        vision_model = (s.get("ai_model_vision") or DEFAULT_VISION_MODEL).strip() or DEFAULT_VISION_MODEL
        # Never allow deprecated legacy models or heavy slow models on serverless free tier
        if any(fast_model.startswith(p) for p in ("gemini-2.5", "gemini-2.0", "gemini-1.5")):
            fast_model = DEFAULT_FAST_MODEL
        if any(vision_model.startswith(p) for p in ("gemini-2.5", "gemini-2.0", "gemini-1.5", "gemini-4-hydrogen")):
            vision_model = DEFAULT_VISION_MODEL
        return {
            "api_key": api_key,
            "enabled": enabled,
            "daily_limit": daily_limit,
            "fast_model": fast_model,
            "vision_model": vision_model,
        }

    def get_status(self) -> Dict[str, Any]:
        cfg = self._get_config()
        usage = self.db.get_ai_usage_today()
        remaining = max(0, cfg["daily_limit"] - usage["calls_today"])
        return {
            "configured": bool(cfg["api_key"]),
            "enabled": cfg["enabled"],
            "ready": bool(cfg["api_key"]) and cfg["enabled"],
            "daily_used": usage["calls_today"],
            "daily_limit": cfg["daily_limit"],
            "daily_remaining": remaining,
            "tokens_today": usage["tokens_today"],
            "cache_entries": usage["cache_entries"],
            "models": {
                "fast": cfg["fast_model"],
                "vision": cfg["vision_model"],
            },
        }

    def _require_quota(self, cfg: Dict[str, Any]) -> None:
        if not cfg["api_key"]:
            raise AiConfigError(
                "Add a free Gemini API key (from aistudio.google.com/apikey) in Settings or GEMINI_API_KEY env var."
            )
        if not cfg["enabled"]:
            raise AiConfigError("Gemini AI Advisor is currently disabled in Settings.")
        usage = self.db.get_ai_usage_today()
        if usage["calls_today"] >= cfg["daily_limit"]:
            raise AiQuotaError(
                f"Daily free-tier limit reached ({usage['calls_today']}/{cfg['daily_limit']} calls today). "
                "Cached analyses remain available at 0 cost."
            )

    async def _call_interactions(
        self,
        *,
        api_key: str,
        model: str,
        system_instruction: str,
        input_payload: Any,
        json_schema: Optional[Dict[str, Any]] = None,
        max_output_tokens: int = 900,
        fallback_model: Optional[str] = None,
    ) -> Tuple[str, int, str]:
        body: Dict[str, Any] = {
            "model": model,
            "system_instruction": system_instruction,
            "input": input_payload,
            "store": False,
            "generation_config": {
                "max_output_tokens": max_output_tokens,
            },
        }
        if json_schema is not None:
            body["response_format"] = {
                "type": "text",
                "mime_type": "application/json",
                "schema": json_schema,
            }
        headers = {
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
            "Api-Revision": API_REVISION,
        }

        # Build resilient model chain: primary -> explicit fallback -> stable Flash backup
        model_chain: List[str] = [model]
        for cand in (fallback_model, "gemini-3.8-flash", DEFAULT_FAST_MODEL):
            if cand and cand not in model_chain:
                model_chain.append(cand)

        async with httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=8.0)) as client:
            last_resp: Optional[httpx.Response] = None
            last_net_exc: Optional[Exception] = None
            used_model = model
            for m_idx, cur_model in enumerate(model_chain):
                body["model"] = cur_model
                used_model = cur_model
                for net_attempt in range(2):
                    try:
                        resp = await client.post(INTERACTIONS_ENDPOINT, headers=headers, json=body)
                        last_resp = resp
                        last_net_exc = None
                    except (httpx.TimeoutException, httpx.TransportError) as exc:
                        last_net_exc = exc
                        if net_attempt == 0:
                            await asyncio.sleep(0.9)
                            continue
                        break

                    if resp.status_code in (401, 403):
                        raise AiConfigError(
                            "Gemini API key was rejected (401/403). Verify your key at aistudio.google.com/apikey."
                        )
                    if resp.status_code >= 500 and net_attempt == 0:
                        await asyncio.sleep(0.9)
                        continue
                    # On 429 / 404 / persistent 503, try next model in chain if available
                    if resp.status_code in (429, 404, 503) and m_idx < len(model_chain) - 1:
                        logger.info(
                            "Gemini model %s returned HTTP %d; failing over to %s",
                            cur_model,
                            resp.status_code,
                            model_chain[m_idx + 1],
                        )
                        break
                    if resp.status_code == 429:
                        raise AiQuotaError("Gemini free-tier rate limit reached right now. Wait a minute and try again.")
                    if resp.status_code >= 400:
                        detail = resp.text[:260]
                        raise RuntimeError(f"Gemini API HTTP {resp.status_code}: {detail}")

                    data = resp.json()
                    text, tokens = _extract_interaction_text(data)
                    if not text:
                        raise RuntimeError("Gemini returned an empty response.")
                    return text, tokens, used_model

            if last_resp is not None:
                if last_resp.status_code == 429:
                    raise AiQuotaError("Gemini free-tier rate limit reached right now. Wait a minute and try again.")
                raise RuntimeError(f"Gemini API HTTP {last_resp.status_code}: {last_resp.text[:260]}")
            raise RuntimeError(f"Gemini network timeout/error: {last_net_exc}")

    async def test_connection(self, api_key_override: Optional[str] = None) -> Dict[str, Any]:
        cfg = self._get_config(key_override=api_key_override)
        if not cfg["api_key"]:
            raise AiConfigError("Enter your free Gemini API key first.")
        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["fast_model"],
            system_instruction="Reply with a single short greeting.",
            input_payload="Reply with exactly: OK",
            max_output_tokens=24,
        )
        return {"ok": True, "model": used_model, "reply": text[:40], "tokens_used": tokens}

    # ---------- 1. 🧠 1-Tap AI Deal Audit & Hidden Red-Flag Scanner ----------
    async def audit_listing(self, match: Dict[str, Any], *, lang: str = "en", force: bool = False) -> Dict[str, Any]:
        lang_code = lang if lang in LANG_NAMES else "en"
        sig_payload = {
            "id": match.get("id"),
            "title": match.get("title"),
            "desc": match.get("description"),
            "price": (match.get("normalized_price") or {}).get("usd") or match.get("effective_price"),
            "fv": match.get("fair_value"),
            "dom": match.get("days_on_market"),
            "lang": lang_code,
        }
        cache_key = f"audit:{match.get('id')}:{lang_code}:{_sha_short(sig_payload)}"
        if not force:
            cached = self.db.get_ai_cache(cache_key)
            if cached:
                return {**cached, "status": self.get_status()}

        cfg = self._get_config()
        self._require_quota(cfg)

        schema = {
            "type": "object",
            "properties": {
                "verdict": {"type": "string", "enum": ["strong_buy", "negotiate", "caution", "skip"]},
                "headline": {"type": "string"},
                "pros": {"type": "array", "items": {"type": "string"}},
                "red_flags": {"type": "array", "items": {"type": "string"}},
                "included_items": {"type": "array", "items": {"type": "string"}},
                "phone_questions": {"type": "array", "items": {"type": "string"}},
                "negotiation_tip": {"type": "string"},
            },
            "required": ["verdict", "headline", "pros", "red_flags", "phone_questions", "negotiation_tip"],
        }

        context_obj = {
            "title": match.get("title"),
            "description": match.get("description"),
            "district": match.get("district"),
            "zone": match.get("zone"),
            "price_usd": (match.get("normalized_price") or {}).get("usd"),
            "area_m2": match.get("area_m2"),
            "land_sotok": match.get("land_sotok"),
            "rooms": match.get("rooms"),
            "floor": match.get("floor"),
            "property_type": match.get("property_type"),
            "renovation_detected": match.get("renovation_tier"),
            "days_on_market": match.get("days_on_market"),
            "is_vip": match.get("is_vip"),
            "tags": match.get("tags"),
            "fair_value_avm": match.get("fair_value"),
            "economics_roi": match.get("economics"),
            "negotiation_power": match.get("negotiation"),
            "duplicate_copies_count": (match.get("duplicate_cluster") or {}).get("cluster_size", 1),
            "duplicate_min_usd": (match.get("duplicate_cluster") or {}).get("cluster_min_usd"),
        }

        sys_prompt = (
            "You are a sharp, no-nonsense Ashgabat (Turkmenistan) real estate buyer's analyst who reads messy "
            "mixed Turkmen/Russian/translit TmCars listings. Catch subtle red flags regex misses: people still "
            "registered on propiska, unfinished documents, hidden ipoteka debt ('+ bergi'), corner units, top-floor "
            "roof leaks, agency/makler masquerading as owner, fake 'euro remont', or demolition zones. "
            f"Respond STRICTLY in {LANG_NAMES[lang_code]}. Keep every bullet ultra-concise (max 14 words). "
            "Provide exactly 3 sharp phone questions the buyer should ask before visiting."
        )

        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["fast_model"],
            system_instruction=sys_prompt,
            input_payload=f"Analyze this Ashgabat TmCars listing:\n{json.dumps(context_obj, ensure_ascii=False)}",
            json_schema=schema,
            max_output_tokens=750,
        )
        parsed = _parse_json_safe(text)
        with self.db.batch_writes():
            self.db.set_ai_cache(cache_key, "audit", used_model, parsed, tokens)
            self.db.increment_ai_usage(tokens)
        return {
            "task_type": "audit",
            "model": used_model,
            "data": parsed,
            "tokens_used": tokens,
            "cached": False,
            "status": self.get_status(),
        }

    # ---------- 2. 📸 AI Photo Truth-Check (Multimodal Vision) ----------
    async def inspect_listing_photo(
        self,
        match: Dict[str, Any],
        *,
        lang: str = "en",
        force: bool = False,
        image_b64_override: Optional[str] = None,
        mime_type_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        lang_code = lang if lang in LANG_NAMES else "en"
        img_url = str(match.get("image_url") or "").strip()
        if not img_url and not image_b64_override:
            raise ValueError("This listing has no photo available to inspect.")

        sig_payload = {"id": match.get("id"), "img": img_url, "title": match.get("title"), "lang": lang_code}
        cache_key = f"photo_v2:{match.get('id')}:{lang_code}:{_sha_short(sig_payload)}"
        if not force:
            cached = self.db.get_ai_cache(cache_key)
            if cached:
                return {**cached, "status": self.get_status()}

        cfg = self._get_config()
        self._require_quota(cfg)

        if image_b64_override and len(image_b64_override) <= 2_500_000:
            img_b64 = image_b64_override.strip()
            ct = (mime_type_override or "image/jpeg").split(";")[0].strip().lower()
        else:
            # Fetch listing photo bytes cleanly (auto-failover to EU Vercel Edge relay when CDN blocks US Lambda)
            raw_bytes, ct = await download_image_bytes(img_url, timeout_seconds=10.0)
            if not raw_bytes:
                raise RuntimeError("Could not download listing photo from TmCars CDN.")
            img_b64 = base64.b64encode(raw_bytes).decode("ascii")
        if ct not in ("image/jpeg", "image/png", "image/webp"):
            ct = "image/jpeg"

        schema = {
            "type": "object",
            "properties": {
                "renovation_grade": {
                    "type": "string",
                    "enum": ["shell", "soviet_old", "basic_clean", "modern_euro", "luxury", "exterior_only"],
                },
                "suggested_roi_tier": {"type": "string", "enum": ["karobka", "cosmetic", "euro"]},
                "matches_seller_claim": {"type": "boolean"},
                "photo_authenticity": {
                    "type": "string",
                    "enum": ["real_photo", "wide_angle_exaggerated", "render_or_stock", "exterior_or_collage"],
                },
                "estimated_repair_usd": {"type": "integer"},
                "building_and_light_clues": {"type": "string"},
                "included_items_seen": {"type": "array", "items": {"type": "string"}},
                "green_flags": {"type": "array", "items": {"type": "string"}},
                "red_flags": {"type": "array", "items": {"type": "string"}},
                "visual_clues": {"type": "array", "items": {"type": "string"}},
                "questions_to_ask": {"type": "array", "items": {"type": "string"}},
                "summary": {"type": "string"},
            },
            "required": [
                "renovation_grade",
                "suggested_roi_tier",
                "matches_seller_claim",
                "photo_authenticity",
                "estimated_repair_usd",
                "building_and_light_clues",
                "green_flags",
                "red_flags",
                "visual_clues",
                "questions_to_ask",
                "summary",
            ],
        }

        area_hint = match.get("area_m2") or (match.get("economics") or {}).get("area_used_m2") or 65
        intel = match.get("listing_intel") or {}
        sys_prompt = (
            "You are a trusted, eagle-eyed Ashgabat real estate forensic inspector helping an everyday buyer "
            "understand EVERY detail hidden inside a TmCars listing photo in super clear, simple language.\n"
            "Examine carefully:\n"
            "1. True renovation reality vs seller claims (many Ashgabat sellers write 'euro remont' for dated Soviet linoleum/wallpaper).\n"
            "2. Building & era clues: windows (PVC double-glazed vs old wooden frames), ceilings (height, gypsum, cracks/water stains), "
            "floors (laminate/tile vs old parquet/linoleum), radiators/pipes, natural light (bright middle floor vs dark 1st floor).\n"
            "3. Photo tricks: wide-angle lens stretching tiny rooms, agency watermark/re-screenshot, 3D render/stock photo, or showing only exterior to hide bad interior.\n"
            "4. Visible value: AC split units, modern kitchen cabinets, appliances, built-in wardrobes.\n"
            "5. Realistic Ashgabat repair estimate in USD for the given m², and pick suggested_roi_tier: 'karobka' (full remodel), 'cosmetic' (refresh), or 'euro' (move-in ready).\n"
            "6. Write `summary` as 2 super-simple, jargon-free sentences explaining 'What this photo really means for you', "
            "and 3 sharp `questions_to_ask` on the phone.\n"
            f"Respond STRICTLY in {LANG_NAMES[lang_code]}."
        )

        input_parts = [
            {
                "type": "text",
                "text": (
                    f"Listing title: {match.get('title')}\n"
                    f"Description: {match.get('description')}\n"
                    f"District: {match.get('district')} · Rooms: {match.get('rooms')} · Floor: {intel.get('floor')}/{intel.get('total_floors')}\n"
                    f"Price USD: {(match.get('normalized_price') or {}).get('usd')} · Est. Area: {area_hint} m²\n"
                    "Inspect EVERY detail of this photo and return the forensic JSON report."
                ),
            },
            {"type": "image", "data": img_b64, "mime_type": ct},
        ]

        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["vision_model"],
            fallback_model=cfg["fast_model"],
            system_instruction=sys_prompt,
            input_payload=input_parts,
            json_schema=schema,
            max_output_tokens=780,
        )
        parsed = _parse_json_safe(text)
        with self.db.batch_writes():
            self.db.set_ai_cache(cache_key, "photo", used_model, parsed, tokens)
            self.db.increment_ai_usage(tokens)
        return {
            "task_type": "photo",
            "model": used_model,
            "data": parsed,
            "tokens_used": tokens,
            "cached": False,
            "status": self.get_status(),
        }

    # ---------- 3. 💬 1-Tap Negotiation Script Generator (TM / RU / EN) ----------
    async def generate_negotiation_script(
        self, match: Dict[str, Any], *, lang: str = "en", force: bool = False
    ) -> Dict[str, Any]:
        lang_code = lang if lang in LANG_NAMES else "en"
        sig_payload = {
            "id": match.get("id"),
            "price": (match.get("normalized_price") or {}).get("usd"),
            "neg": match.get("negotiation"),
            "fv": match.get("fair_value"),
            "lang": lang_code,
        }
        cache_key = f"negotiate:{match.get('id')}:{lang_code}:{_sha_short(sig_payload)}"
        if not force:
            cached = self.db.get_ai_cache(cache_key)
            if cached:
                return {**cached, "status": self.get_status()}

        cfg = self._get_config()
        self._require_quota(cfg)

        schema = {
            "type": "object",
            "properties": {
                "opening_message": {"type": "string"},
                "if_seller_resists": {"type": "string"},
                "target_offer_usd": {"type": "integer"},
                "walk_away_usd": {"type": "integer"},
                "leverage_points": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["opening_message", "if_seller_resists", "target_offer_usd", "walk_away_usd", "leverage_points"],
        }

        ctx = {
            "title": match.get("title"),
            "district": match.get("district"),
            "asking_usd": (match.get("normalized_price") or {}).get("usd"),
            "fair_value": match.get("fair_value"),
            "days_on_market": match.get("days_on_market"),
            "negotiation": match.get("negotiation"),
            "economics": match.get("economics"),
            "duplicate_min_usd": (match.get("duplicate_cluster") or {}).get("cluster_min_usd"),
            "is_owner": (match.get("tags") or {}).get("is_owner_text"),
            "is_urgent": (match.get("tags") or {}).get("is_urgent"),
        }
        sys_prompt = (
            "You are a respectful, persuasive Ashgabat property negotiator. Write a natural, polite, culturally "
            "appropriate phone/WhatsApp opening script (ready to copy-paste and send to the seller) that frames "
            "the buyer as serious, cash-ready, and respectful while anchoring on fair market price and any repair/DOM facts. "
            f"Write STRICTLY in {LANG_NAMES[lang_code]}. Keep scripts natural and conversational (2-4 sentences each)."
        )

        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["fast_model"],
            system_instruction=sys_prompt,
            input_payload=f"Create a negotiation script for this property:\n{json.dumps(ctx, ensure_ascii=False)}",
            json_schema=schema,
            max_output_tokens=650,
        )
        parsed = _parse_json_safe(text)
        with self.db.batch_writes():
            self.db.set_ai_cache(cache_key, "negotiate", used_model, parsed, tokens)
            self.db.increment_ai_usage(tokens)
        return {
            "task_type": "negotiate",
            "model": used_model,
            "data": parsed,
            "tokens_used": tokens,
            "cached": False,
            "status": self.get_status(),
        }

    # ---------- 4. 🔎 Natural-Language AI Radar Filter Builder ----------
    async def parse_natural_radar(self, prompt: str, *, lang: str = "en") -> Dict[str, Any]:
        clean_prompt = (prompt or "").strip()
        if len(clean_prompt) < 3:
            raise ValueError("Describe what you are looking for (e.g. '30 mkr 2 rooms owner $45k-$52k').")

        lang_code = lang if lang in LANG_NAMES else "en"
        cache_key = f"radar_parse:{lang_code}:{_sha_short(clean_prompt.lower())}"
        cached = self.db.get_ai_cache(cache_key)
        if cached:
            return {**cached, "status": self.get_status()}

        cfg = self._get_config()
        self._require_quota(cfg)

        catalog = get_catalog()
        # Build compact lookup of Ashgabat sub-cities & sale filter options so Gemini picks ONLY valid IDs
        ag_subcities = []
        valid_subcity_ids: set[str] = set()
        for reg in catalog.get("regions") or []:
            for sc in (reg.get("cities") or reg.get("subCities") or []):
                sid = str(sc.get("id"))
                valid_subcity_ids.add(sid)
                if reg.get("code") == "AG":
                    ag_subcities.append({"id": sid, "tm": sc.get("name"), "ru": sc.get("name_ru")})

        sale_opts_summary: Dict[str, List[Dict[str, str]]] = {}
        valid_opt_codes: Dict[str, set[str]] = {}
        for sub in (catalog.get("realEstate") or {}).get("subCategories") or []:
            if int(sub.get("id")) == REAL_ESTATE_SALE_SUBCAT_ID:
                for opt in sub.get("options") or []:
                    code = str(opt.get("code"))
                    vals = [
                        {"c": str(v.get("code")), "tm": v.get("name"), "ru": v.get("nameRu")}
                        for v in (opt.get("optVals") or opt.get("values") or [])
                    ]
                    sale_opts_summary[code] = vals
                    valid_opt_codes[code] = {v["c"] for v in vals}

        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "deal_type": {"type": "string", "enum": ["sale", "rent"]},
                "city": {"type": "string"},
                "subCityIds": {"type": "array", "items": {"type": "string"}},
                "emlakgornush": {"type": "array", "items": {"type": "string"}},
                "otagsany": {"type": "array", "items": {"type": "string"}},
                "gat": {"type": "array", "items": {"type": "string"}},
                "remont": {"type": "array", "items": {"type": "string"}},
                "priceStart": {"type": "integer"},
                "priceEnd": {"type": "integer"},
                "businessAd": {"type": "string", "enum": ["", "false", "true"]},
                "includePhoto": {"type": "boolean"},
                "includeUnpriced": {"type": "boolean"},
                "explanation": {"type": "string"},
            },
            "required": ["name", "deal_type", "city", "subCityIds", "explanation"],
        }

        sys_prompt = (
            "Convert a user's real estate search request (in Turkmen, Russian, or English) into exact TmCars filter codes. "
            "Use ONLY exact IDs from the provided Ashgabat subCityIds and option codes. "
            "Default city to 'AG' (Ashgabat) unless another Turkmenistan region (AH/BN/DZ/LB/MR/ARK) is mentioned. "
            "If user says 'owner/хозяин/eýesinden' set businessAd='false'. "
            "If user says 'not karobka/без коробки/karobka däl', pick renovated values in remont (omit karobka). "
            "Omit priceStart/priceEnd (or set 0) if user didn't mention price. "
            f"Write `name` and `explanation` in {LANG_NAMES[lang_code]}."
        )

        user_payload = {
            "user_request": clean_prompt,
            "ashgabat_subcities": ag_subcities,
            "filter_options": {
                k: sale_opts_summary[k]
                for k in ("emlakgornush", "otagsany", "gat", "remont")
                if k in sale_opts_summary
            },
        }

        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["fast_model"],
            system_instruction=sys_prompt,
            input_payload=json.dumps(user_payload, ensure_ascii=False),
            json_schema=schema,
            max_output_tokens=650,
        )
        raw = _parse_json_safe(text)

        # Strict catalog validation so zero invalid codes ever enter the UI or URL builder!
        subcat_id = REAL_ESTATE_RENT_SUBCAT_ID if raw.get("deal_type") == "rent" else REAL_ESTATE_SALE_SUBCAT_ID
        city = str(raw.get("city") or "AG").upper()
        if city not in ("AG", "AH", "BN", "DZ", "LB", "MR", "ARK", "all"):
            city = "AG"
        clean_subcities = [str(x) for x in (raw.get("subCityIds") or []) if str(x) in valid_subcity_ids]
        clean_opts: Dict[str, List[str]] = {}
        for ok in ("emlakgornush", "otagsany", "gat", "remont"):
            vals = [str(v) for v in (raw.get(ok) or []) if str(v) in valid_opt_codes.get(ok, set())]
            if vals:
                clean_opts[ok] = vals

        p_start = int(raw.get("priceStart") or 0) or None
        p_end = int(raw.get("priceEnd") or 0) or None
        filters: Dict[str, Any] = {
            "city": city,
            "subCityIds": clean_subcities,
            "opts": clean_opts,
            "priceStart": p_start,
            "priceEnd": p_end,
            "businessAd": raw.get("businessAd") or "",
            "includePhoto": bool(raw.get("includePhoto")),
            "includeUnpriced": bool(raw.get("includeUnpriced")),
        }
        result = {
            "name": str(raw.get("name") or clean_prompt[:48]).strip(),
            "subcategory_id": subcat_id,
            "filters": filters,
            "target_url": build_tmcars_url(subcat_id, filters),
            "explanation": str(raw.get("explanation") or "").strip(),
        }
        with self.db.batch_writes():
            self.db.set_ai_cache(cache_key, "radar_parse", used_model, result, tokens)
            self.db.increment_ai_usage(tokens)
        return {
            "task_type": "radar_parse",
            "model": used_model,
            "data": result,
            "tokens_used": tokens,
            "cached": False,
            "status": self.get_status(),
        }

    # ---------- 5. ⚖️ AI Finalist Showdown (Compare Top 2-5 Saved Properties) ----------
    async def compare_saved_finalists(
        self, saved_matches: List[Dict[str, Any]], *, lang: str = "en", force: bool = False
    ) -> Dict[str, Any]:
        if len(saved_matches) < 2:
            raise ValueError("Save at least 2 properties first so AI can compare your finalists.")

        lang_code = lang if lang in LANG_NAMES else "en"
        top = saved_matches[:5]
        compact = [
            {
                "match_id": m.get("match_id"),
                "title": m.get("title"),
                "district": m.get("district"),
                "price_usd": (m.get("normalized_price") or {}).get("usd"),
                "area_m2": m.get("area_m2"),
                "rooms": m.get("rooms"),
                "floor": m.get("floor"),
                "fair_value": m.get("fair_value"),
                "economics": m.get("economics"),
                "negotiation": m.get("negotiation"),
                "days_on_market": m.get("days_on_market"),
                "opportunity_score": m.get("opportunity_score"),
                "pipeline_status": m.get("pipeline_status"),
                "inspection_checklist": m.get("inspection_checklist"),
                "inspection_score": m.get("inspection_score"),
                "user_note": m.get("user_note"),
                "tags": m.get("tags"),
            }
            for m in top
        ]
        cache_key = f"compare:{lang_code}:{_sha_short(compact)}"
        if not force:
            cached = self.db.get_ai_cache(cache_key)
            if cached:
                return {**cached, "status": self.get_status()}

        cfg = self._get_config()
        self._require_quota(cfg)

        schema = {
            "type": "object",
            "properties": {
                "headline": {"type": "string"},
                "best_to_live_id": {"type": "integer"},
                "best_for_roi_id": {"type": "integer"},
                "winner_reason": {"type": "string"},
                "rankings": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "match_id": {"type": "integer"},
                            "label": {"type": "string"},
                            "verdict": {"type": "string"},
                            "key_edge": {"type": "string"},
                            "main_risk": {"type": "string"},
                        },
                        "required": ["match_id", "label", "verdict", "key_edge", "main_risk"],
                    },
                },
                "next_step": {"type": "string"},
            },
            "required": ["headline", "best_to_live_id", "best_for_roi_id", "winner_reason", "rankings", "next_step"],
        }

        sys_prompt = (
            "You are a senior Ashgabat real estate investment & buying advisor comparing a buyer's shortlisted finalists. "
            "Weigh Fair Value discount, All-In Turnkey renovation cost, Rental Yield %, liquidity/DOM, risks (ipoteka/snos/karobka), "
            "plus the buyer's own notes and 6-point viewing checklist. Pick the exact match_id that is best to live in "
            "and the match_id with best resale/rental ROI, rank all candidates concisely, and give one clear next action. "
            f"Respond STRICTLY in {LANG_NAMES[lang_code]}."
        )

        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["vision_model"],
            fallback_model=cfg["fast_model"],
            system_instruction=sys_prompt,
            input_payload=f"Compare these shortlisted Ashgabat properties:\n{json.dumps(compact, ensure_ascii=False)}",
            json_schema=schema,
            max_output_tokens=900,
        )
        parsed = _parse_json_safe(text)
        with self.db.batch_writes():
            self.db.set_ai_cache(cache_key, "compare", used_model, parsed, tokens)
            self.db.increment_ai_usage(tokens)
        return {
            "task_type": "compare",
            "model": used_model,
            "data": parsed,
            "tokens_used": tokens,
            "cached": False,
            "status": self.get_status(),
        }

    # ---------- 6. 📰 Weekly Market Analyst Note (4 calls/month!) ----------
    async def generate_weekly_market_note(self, macro: Dict[str, Any], *, lang: str = "ru") -> Optional[str]:
        """Generate a crisp 3-4 line AI market commentary for Telegram `/macro` (returns None silently if unconfigured)."""
        cfg = self._get_config()
        if not cfg["api_key"] or not cfg["enabled"]:
            return None
        lang_code = lang if lang in LANG_NAMES else "ru"
        today = (macro.get("census_status") or {}).get("today") or "latest"
        cache_key = f"macro_note:{today}:{lang_code}:{_sha_short(macro.get('city_median_usd'))}"
        cached = self.db.get_ai_cache(cache_key)
        if cached and isinstance((cached.get("data") or {}).get("note"), str):
            return cached["data"]["note"]
        try:
            self._require_quota(cfg)
            compact = {
                "city_median_usd": macro.get("city_median_usd"),
                "city_median_ppm2": macro.get("city_median_ppm2"),
                "mkr30": macro.get("mkr30"),
                "cooling": [
                    {"d": x["district"], "usd": x["median_usd"], "chg": x.get("price_change_pct")}
                    for x in (macro.get("cooling_districts") or [])[:4]
                ],
                "heating": [
                    {"d": x["district"], "usd": x["median_usd"], "chg": x.get("price_change_pct")}
                    for x in (macro.get("heating_districts") or [])[:3]
                ],
                "sitting_21d": macro.get("sitting_21d_count"),
                "duplicates": macro.get("duplicate_clusters_count"),
            }
            text, tokens, used_model = await self._call_interactions(
                api_key=cfg["api_key"],
                model=cfg["fast_model"],
                system_instruction=(
                    "You are an Ashgabat real estate market analyst. Write a sharp 3-sentence buyer strategy takeaway "
                    f"from these weekly market numbers in {LANG_NAMES[lang_code]}. Plain text only, no markdown headers."
                ),
                input_payload=json.dumps(compact, ensure_ascii=False),
                max_output_tokens=220,
            )
            note = text.strip()
            with self.db.batch_writes():
                self.db.set_ai_cache(cache_key, "macro_note", used_model, {"note": note}, tokens)
                self.db.increment_ai_usage(tokens)
            return note
        except Exception as exc:
            logger.debug("Weekly AI analyst note skipped: %s", exc)
            return None


    # ---------- 7. 🧭 AI Daily Buyer Co-Pilot Briefing (Mistake Prevention + Must-Call Plan) ----------
    async def generate_daily_briefing(
        self,
        matches: List[Dict[str, Any]],
        saved_matches: List[Dict[str, Any]],
        macro: Dict[str, Any],
        *,
        lang: str = "en",
        force: bool = False,
    ) -> Dict[str, Any]:
        """
        High-leverage single-call daily briefing (cached per 6-hour window + match digest):
        identifies today's #1 must-call bargains, specific traps/makler markups to avoid,
        market timing signal, and smart next moves across your active radars.
        """
        lang_code = lang if lang in LANG_NAMES else "en"
        from datetime import datetime, timezone

        now_utc = datetime.now(timezone.utc)
        bucket = f"{now_utc.date().isoformat()}-b{now_utc.hour // 6}"

        # Select compact, highest-signal subset (saves >85% tokens!)
        by_opp = sorted(matches, key=lambda x: int(x.get("opportunity_score") or 0), reverse=True)
        top_opps = [
            {
                "match_id": m.get("match_id"),
                "title": str(m.get("title") or "")[:68],
                "district": m.get("district"),
                "price_usd": (m.get("normalized_price") or {}).get("usd"),
                "area_m2": m.get("area_m2"),
                "rooms": m.get("rooms"),
                "score": m.get("opportunity_score"),
                "fair_diff_pct": (m.get("fair_value") or {}).get("diff_pct"),
                "fair_usd": (m.get("fair_value") or {}).get("fair_usd"),
                "dom": m.get("days_on_market"),
                "neg_level": (m.get("negotiation") or {}).get("level"),
                "is_owner": bool((m.get("tags") or {}).get("is_owner_text")),
                "is_urgent": bool((m.get("tags") or {}).get("is_urgent")),
                "dup_size": (m.get("duplicate_cluster") or {}).get("cluster_size", 1),
                "dup_min_usd": (m.get("duplicate_cluster") or {}).get("cluster_min_usd"),
            }
            for m in by_opp[:8]
        ]

        traps_candidates = [
            {
                "match_id": m.get("match_id"),
                "title": str(m.get("title") or "")[:64],
                "district": m.get("district"),
                "price_usd": (m.get("normalized_price") or {}).get("usd"),
                "fair_diff_pct": (m.get("fair_value") or {}).get("diff_pct"),
                "ipoteka": bool((m.get("tags") or {}).get("is_ipoteka")),
                "snos": bool((m.get("tags") or {}).get("is_demolition")),
                "karobka": bool((m.get("tags") or {}).get("is_karobka")),
                "is_vip": bool(m.get("is_vip")),
                "same_photo_diff_price": bool((m.get("duplicate_cluster") or {}).get("same_photo_diff_price")),
                "dup_min_usd": (m.get("duplicate_cluster") or {}).get("cluster_min_usd"),
                "dup_spread": (m.get("duplicate_cluster") or {}).get("savings_vs_highest_usd", 0),
            }
            for m in matches
            if (m.get("tags") or {}).get("is_ipoteka")
            or (m.get("tags") or {}).get("is_demolition")
            or ((m.get("fair_value") or {}).get("diff_pct") or 0) >= 12.0
            or (m.get("duplicate_cluster") or {}).get("same_photo_diff_price")
            or ((m.get("duplicate_cluster") or {}).get("savings_vs_highest_usd") or 0) >= 2000
        ][:5]

        sig = {"bucket": bucket, "top": [x["match_id"] for x in top_opps], "saved": len(saved_matches), "lang": lang_code}
        cache_key = f"briefing:{bucket}:{lang_code}:{_sha_short(sig)}"
        if not force:
            cached = self.db.get_ai_cache(cache_key)
            if cached:
                return {**cached, "status": self.get_status()}

        cfg = self._get_config()
        self._require_quota(cfg)

        schema = {
            "type": "object",
            "properties": {
                "market_signal": {"type": "string", "enum": ["buyers_market", "balanced", "competitive"]},
                "headline": {"type": "string"},
                "must_call_today": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "match_id": {"type": "integer"},
                            "title": {"type": "string"},
                            "district": {"type": "string"},
                            "price_usd": {"type": "integer"},
                            "reason": {"type": "string"},
                        },
                        "required": ["match_id", "title", "reason"],
                    },
                },
                "traps_to_avoid": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "match_id": {"type": "integer"},
                            "title": {"type": "string"},
                            "trap_reason": {"type": "string"},
                        },
                        "required": ["match_id", "title", "trap_reason"],
                    },
                },
                "smart_strategy": {"type": "string"},
            },
            "required": ["market_signal", "headline", "must_call_today", "traps_to_avoid", "smart_strategy"],
        }

        payload = {
            "city_median_usd": macro.get("city_median_usd"),
            "city_median_ppm2": macro.get("city_median_ppm2"),
            "mkr30": macro.get("mkr30"),
            "total_active_matches": len(matches),
            "saved_shortlist_count": len(saved_matches),
            "sitting_21d_count": macro.get("sitting_21d_count"),
            "top_opportunities": top_opps,
            "potential_traps": traps_candidates,
        }
        sys_prompt = (
            "You are a sharp personal Ashgabat real estate buyer co-pilot helping a buyer hunting smartly "
            "without making costly mistakes or missing underpriced deals. Pick 1-3 exact `match_id` items "
            "from `top_opportunities` to call FIRST today, flag 1-3 exact `match_id` traps from `potential_traps` "
            "(ipoteka traps, demolition risk, overpriced listings, or agency markups where a cheaper copy exists), "
            "and write a crisp 2-sentence action strategy. Use ONLY match_ids present in the input JSON. "
            f"Respond STRICTLY in {LANG_NAMES[lang_code]}."
        )

        text, tokens, used_model = await self._call_interactions(
            api_key=cfg["api_key"],
            model=cfg["fast_model"],
            system_instruction=sys_prompt,
            input_payload=json.dumps(payload, ensure_ascii=False),
            json_schema=schema,
            max_output_tokens=750,
        )
        parsed = _parse_json_safe(text)
        with self.db.batch_writes():
            self.db.set_ai_cache(cache_key, "briefing", used_model, parsed, tokens)
            self.db.increment_ai_usage(tokens)
        return {
            "task_type": "briefing",
            "model": used_model,
            "data": parsed,
            "tokens_used": tokens,
            "cached": False,
            "status": self.get_status(),
        }

    # ---------- 8. 🏆 Independent Wide-Market AI Top 3 Picks (All Ashgabat, Outskirts & Änew) ----------
    @staticmethod
    def _top_picks_room_opt_codes(min_rooms: int) -> List[str]:
        if min_rooms <= 1:
            return ["ks1", "ks2", "ks3", "ks4", "ks5pl"]
        if min_rooms == 2:
            return ["ks2", "ks3", "ks4", "ks5pl"]
        if min_rooms == 3:
            return ["ks3", "ks4", "ks5pl"]
        return ["ks4", "ks5pl"]

    @staticmethod
    def _compute_tier_bounds(max_usd: int) -> Tuple[int, int, int]:
        """Compute clean $1,000-rounded tier boundaries for the 3 Ashgabat+Änew price categories."""
        m = max(25_000, min(150_000, int(max_usd)))
        if m == 57_000:
            return 38_000, 48_000, 57_000
        t1 = max(18_000, int(round((m * 0.667) / 1000.0) * 1000))
        t2 = max(t1 + 4_000, int(round((m * 0.842) / 1000.0) * 1000))
        if t2 >= m - 2_000:
            t2 = max(t1 + 2_000, m - 4_000)
        return t1, t2, m

    def _enrich_and_score_wide_candidate(
        self,
        raw: Dict[str, Any],
        *,
        usd_rate: float,
        min_rooms: int,
        max_usd: int,
        from_rooms_query: bool = False,
        from_anew_query: bool = False,
    ) -> Optional[Dict[str, Any]]:
        title = str(raw.get("title") or "").strip()
        desc = str(raw.get("description") or "").strip()
        text = f"{title} {desc}"
        city_name = str(raw.get("city_name") or "").strip()

        eff_price = raw.get("effective_price")
        if eff_price is None:
            eff_price = raw.get("price") or raw.get("parsed_price")
        area_m2 = raw.get("area_m2")
        np_info = normalize_price_usd_tmt(
            eff_price,
            subcategory_id=REAL_ESTATE_SALE_SUBCAT_ID,
            usd_to_tmt_rate=usd_rate,
            area_m2=area_m2,
            text_hint=text,
        )
        usd = np_info.get("usd")
        if not usd or usd > max_usd:
            return None

        tags = extract_listing_tags(title, desc)
        prop_type = str(tags.get("property_type") or "flat")

        # Strict buyability & safety filter (must be genuinely buyable within budget!)
        if tags.get("is_demolition") or tags.get("is_ipoteka"):
            return None
        if prop_type == "land":
            return None
        if _NON_BUYABLE_AD_RE.search(text):
            return None

        is_anew = bool(
            from_anew_query
            or _ANEW_TEXT_RE.search(f"{title} {desc} {city_name}")
        )
        min_floor_usd = 12_000 if is_anew else 15_000
        if usd < min_floor_usd:
            return None
        # Guard against hidden ipoteka down-payments or missing-zero typos on luxury Elitkas
        if prop_type == "elitka" and usd < 32_000:
            return None

        rooms = extract_rooms(title, desc)
        floor, total_floors = extract_floor_pair(title, desc)
        land_sotok = extract_land_sotok(title, desc)
        reno = extract_renovation_tier(title, desc)
        intel = decode_listing_intel(
            title,
            desc,
            floor=floor,
            total_floors=total_floors,
            rooms=rooms,
            area_m2=area_m2,
            property_type=prop_type,
        )

        # Room eligibility: true 3-4+ rooms (or spacious houses/plan jaý when rooms omitted)
        conv_from = intel.get("converted_from_rooms")
        conv_to = intel.get("converted_to_rooms")
        rooms_inferred = False
        if rooms is None:
            if from_rooms_query:
                rooms = max(min_rooms, 3)
                rooms_inferred = True
            elif prop_type in ("house", "dacha") and (
                (area_m2 and float(area_m2) >= 75.0)
                or (land_sotok and float(land_sotok) >= 2.0)
                or ("plan" in text.lower())
            ):
                rooms = max(min_rooms, 3)
                rooms_inferred = True
            else:
                return None
        else:
            if rooms < min_rooms:
                if conv_to and conv_to >= min_rooms:
                    rooms = conv_to
                else:
                    return None

        district = "Änew" if is_anew else (extract_district(title, desc, city_name) or city_name or "Ashgabat")
        if _ANEW_TEXT_RE.search(district):
            district = "Änew"
            is_anew = True

        dom = parse_days_on_market(str(raw.get("elapsed_time") or ""))

        item_for_avm = {
            "normalized_price": np_info,
            "tags": tags,
            "district": district,
            "rooms": rooms,
            "area_m2": area_m2,
            "property_type": prop_type,
            "renovation_tier": reno,
        }
        fv = self.db.compute_fair_value(item_for_avm)
        neg = compute_negotiation_power(
            usd=usd,
            days_on_market=dom,
            is_urgent=bool(tags.get("is_urgent")),
            is_owner_text=bool(tags.get("is_owner_text")),
            fair_diff_pct=(fv or {}).get("diff_pct"),
        )

        # Composite buyer-value pre-score (0..99)
        score = 52.0
        fv_diff = (fv or {}).get("diff_pct")
        if fv_diff is not None:
            if fv_diff <= -18:
                score += 18
            elif fv_diff <= -10:
                score += 13
            elif fv_diff <= -4:
                score += 7
            elif fv_diff >= 15:
                score -= 12
            elif fv_diff >= 8:
                score -= 6

        if rooms >= 4:
            score += 7
        elif rooms == 3:
            score += 4
        if conv_from and conv_to and conv_from < min_rooms:
            score -= 10  # Prefer true 3-4+ rooms over converted 2->3

        if reno == "euro":
            score += 9
        elif reno == "cosmetic":
            score += 4
        elif reno == "karobka":
            score -= 8

        if tags.get("is_owner_text"):
            score += 8
        if tags.get("is_urgent"):
            score += 5
        if tags.get("is_docs_ready") or intel.get("clean_propiska"):
            score += 6
        if intel.get("furnishing") == "full_included":
            score += 5
        if intel.get("room_layout") == "separate":
            score += 4
        elif intel.get("room_layout") == "walkthrough":
            score -= 4
        if intel.get("floor_signal") == "middle_best":
            score += 4
        elif intel.get("floor_signal") == "top_floor_risk":
            score -= 5
        if intel.get("negotiability") == "negotiable":
            score += 3
        if intel.get("is_corner"):
            score -= 3

        # Space & plot generosity for the money
        ppm2 = np_info.get("usd_per_m2")
        if ppm2 is not None:
            if ppm2 <= 520:
                score += 9
            elif ppm2 <= 650:
                score += 5
            elif ppm2 >= 950:
                score -= 5
        if prop_type in ("house", "dacha") and land_sotok:
            if land_sotok >= 6.0:
                score += 8
            elif land_sotok >= 3.0:
                score += 5

        if raw.get("image_url"):
            score += 3
        else:
            score -= 5
        if raw.get("is_vip"):
            score -= 4

        score_int = int(max(10, min(99, round(score))))
        default_offer = (neg or {}).get("target_offer_low_usd") or int(round((usd * 0.94) / 500.0) * 500)

        return {
            "listing_id": int(raw["id"]),
            "title": title,
            "description": desc,
            "full_url": str(raw.get("full_url") or f"https://tmcars.info/others/{raw['id']}"),
            "image_url": raw.get("image_url"),
            "price_usd": int(usd),
            "price_tmt": int(np_info.get("tmt") or round(usd * usd_rate)),
            "usd_per_m2": ppm2,
            "district": district,
            "is_anew": is_anew,
            "property_type": prop_type,
            "rooms": int(rooms),
            "rooms_inferred": rooms_inferred,
            "area_m2": area_m2,
            "land_sotok": land_sotok,
            "floor": floor,
            "total_floors": total_floors,
            "renovation_tier": reno,
            "elapsed_time": str(raw.get("elapsed_time") or ""),
            "days_on_market": dom,
            "is_vip": bool(raw.get("is_vip")),
            "tags": tags,
            "listing_intel": intel,
            "fair_value": fv,
            "negotiation": neg,
            "default_offer_usd": int(default_offer),
            "score": score_int,
        }

    @staticmethod
    def _dedupe_near_copies(candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Deduplicate agency re-posts of the exact same flat/house so Top 3 stays diverse."""
        ordered = sorted(
            candidates,
            key=lambda x: (
                -int(x.get("score") or 0),
                0 if (x.get("tags") or {}).get("is_owner_text") else 1,
                int(x.get("price_usd") or 0),
            ),
        )
        kept: List[Dict[str, Any]] = []
        seen_keys: set[tuple] = set()
        for c in ordered:
            sig = (
                str(c.get("district") or "").lower(),
                str(c.get("property_type") or ""),
                int(c.get("rooms") or 0),
                int(round(int(c.get("price_usd") or 0) / 1500.0)),
                int(round(float(c.get("area_m2") or 0) / 4.0)) if c.get("area_m2") else 0,
                int(round(float(c.get("land_sotok") or 0))) if c.get("land_sotok") else 0,
            )
            # Only dedupe on coarse key when area or sotok or exact title prefix also aligns
            title_head = re.sub(r"[^a-zа-яё0-9]+", "", str(c.get("title") or "").lower())[:22]
            exact_sig = (str(c.get("district") or "").lower(), title_head, int(round(int(c.get("price_usd") or 0) / 2000.0)))
            if exact_sig in seen_keys:
                continue
            if (c.get("area_m2") or c.get("land_sotok")) and sig in seen_keys:
                continue
            seen_keys.add(exact_sig)
            if c.get("area_m2") or c.get("land_sotok"):
                seen_keys.add(sig)
            kept.append(c)
        return kept

    @staticmethod
    def _fallback_pick_copy(c: Dict[str, Any], lang: str) -> Dict[str, Any]:
        """Generate crisp plain-language highlights in EN/RU/TM when running in zero-cost Smart Math mode."""
        tags = c.get("tags") or {}
        intel = c.get("listing_intel") or {}
        fv = c.get("fair_value") or {}
        pts: List[str] = []
        warns: List[str] = []

        if lang == "ru":
            badge = "🏡 Дом" if c["property_type"] in ("house", "dacha") else ("✨ Элитка" if c["property_type"] == "elitka" else "🏢 Квартира")
            if tags.get("is_owner_text"):
                badge = "👤 От хозяина"
                pts.append("прямая продажа от хозяина")
            elif c.get("renovation_tier") == "euro":
                badge = "✨ Евроремонт"
            elif c.get("land_sotok"):
                badge = f"🌿 {c['land_sotok']} сот."
            if fv.get("diff_pct") is not None and fv["diff_pct"] <= -5:
                pts.append(f"на {abs(round(fv['diff_pct']))}% ниже медианы района")
            if c.get("area_m2"):
                pts.append(f"{c['area_m2']} м²")
            if c.get("land_sotok"):
                pts.append(f"участок {c['land_sotok']} сот.")
            if intel.get("clean_propiska") or tags.get("is_docs_ready"):
                pts.append("документы/прописка готовы")
            if intel.get("furnishing") == "full_included":
                pts.append("мебель/техника остаются")
            if intel.get("converted_from_rooms"):
                warns.append(f"переделка {intel['converted_from_rooms']}→{intel['converted_to_rooms']} комн — проверьте узаконивание")
            if c.get("renovation_tier") == "karobka":
                warns.append("коробка/без ремонта — заложите бюджет на ремонт")
            if intel.get("floor_signal") == "top_floor_risk":
                warns.append("последний этаж — проверьте крышу и напор воды")
            if not warns:
                warns.append("уточните прописку, документы и торг по телефону")
            why = f"{c['rooms']}-комн. ({c['district']}): " + (", ".join(pts) if pts else f"сильное соотношение цены и площади в бюджете до ${c['price_usd']:,}")
            watch = warns[0]
        elif lang == "tm":
            badge = "🏡 Plan jaý" if c["property_type"] in ("house", "dacha") else "🏢 Kwartira"
            if tags.get("is_owner_text"):
                badge = "👤 Eýesinden"
                pts.append("göni eýesinden satylýar")
            elif c.get("land_sotok"):
                badge = f"🌿 {c['land_sotok']} sotok"
            if fv.get("diff_pct") is not None and fv["diff_pct"] <= -5:
                pts.append(f"etrap bahasyndan {abs(round(fv['diff_pct']))}% arzan")
            if c.get("area_m2"):
                pts.append(f"{c['area_m2']} m²")
            if c.get("land_sotok"):
                pts.append(f"{c['land_sotok']} sotok mellek")
            if intel.get("clean_propiska") or tags.get("is_docs_ready"):
                pts.append("resminamalar/propiska taýýar")
            if intel.get("converted_from_rooms"):
                warns.append(f"{intel['converted_from_rooms']}→{intel['converted_to_rooms']} edilen — kanunylygyny soraň")
            if c.get("renovation_tier") == "karobka":
                warns.append("karobka/remontsyz — remont çykdajysyny hasaplaň")
            if not warns:
                warns.append("propiska, dokumentler we oňuşyk barada jaň edip soraň")
            why = f"{c['rooms']} otag ({c['district']}): " + (", ".join(pts) if pts else "öz baha toparynda güýçli wariant")
            watch = warns[0]
        else:
            badge = "🏡 House" if c["property_type"] in ("house", "dacha") else ("✨ Elitka" if c["property_type"] == "elitka" else "🏢 Flat")
            if tags.get("is_owner_text"):
                badge = "👤 Direct Owner"
                pts.append("direct owner sale")
            elif c.get("renovation_tier") == "euro":
                badge = "✨ Move-in Ready"
            elif c.get("land_sotok"):
                badge = f"🌿 {c['land_sotok']} sotok"
            if fv.get("diff_pct") is not None and fv["diff_pct"] <= -5:
                pts.append(f"{abs(round(fv['diff_pct']))}% below area median")
            if c.get("area_m2"):
                pts.append(f"{c['area_m2']} m²")
            if c.get("land_sotok"):
                pts.append(f"{c['land_sotok']} sotok plot")
            if intel.get("clean_propiska") or tags.get("is_docs_ready"):
                pts.append("docs/propiska ready")
            if intel.get("converted_from_rooms"):
                warns.append(f"converted {intel['converted_from_rooms']}→{intel['converted_to_rooms']} rooms — verify floorplan")
            if c.get("renovation_tier") == "karobka":
                warns.append("shell/needs repair — factor renovation cost")
            if intel.get("floor_signal") == "top_floor_risk":
                warns.append("top floor — check roof & water pressure")
            if not warns:
                warns.append("confirm clean propiska, documents & negotiation room on call")
            why = f"{c['rooms']}r ({c['district']}): " + (", ".join(pts) if pts else "strong price-to-space value in this tier")
            watch = warns[0]

        return {
            "badge": badge,
            "why_top": why,
            "watch_out": watch,
            "fair_offer_usd": c["default_offer_usd"],
        }

    async def generate_market_top_picks(
        self,
        *,
        max_usd: int = 57_000,
        min_rooms: int = 3,
        lang: str = "ru",
        force: bool = False,
        live_items_override: Optional[Dict[str, List[Dict[str, Any]]]] = None,
    ) -> Dict[str, Any]:
        """
        Completely independent of user radars & feed filters:
        Sweeps live TmCars listings across ALL Ashgabat districts, outskirts & Änew city
        for buyable 3-4+ room flats & houses up to `max_usd` (default $57,000), groups them
        into 3 price categories + dedicated Änew spotlight, and uses 1 cached Gemini call (6h)
        to pick the Top 3 best buys in every category with plain-language reasoning.
        """
        lang_code = lang if lang in LANG_NAMES else "ru"
        t1_max, t2_max, t3_max = self._compute_tier_bounds(max_usd)
        min_r = max(1, min(5, int(min_rooms)))

        now_utc = datetime.now(timezone.utc)
        bucket_6h = f"{now_utc.date().isoformat()}-b{now_utc.hour // 6}"
        cache_key = f"top_picks_v1:{bucket_6h}:{t3_max}:{min_r}:{lang_code}"

        if not force and live_items_override is None:
            cached = self.db.get_ai_cache(cache_key)
            if cached:
                return {**cached, "status": self.get_status()}

        settings = self.db.get_settings()
        try:
            usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
        except ValueError:
            usd_rate = 19.5

        room_opts = self._top_picks_room_opt_codes(min_r)
        query_specs = [
            ("ag_t1", {"city": "AG", "opts": {"otagsany": room_opts}, "priceStart": 12000, "priceEnd": t1_max}, True, False),
            ("ag_t2", {"city": "AG", "opts": {"otagsany": room_opts}, "priceStart": t1_max + 1, "priceEnd": t2_max}, True, False),
            ("ag_t3", {"city": "AG", "opts": {"otagsany": room_opts}, "priceStart": t2_max + 1, "priceEnd": t3_max}, True, False),
            ("ag_houses", {"city": "AG", "opts": {"emlakgornush": ["planjay", "dacha"]}, "priceStart": 15000, "priceEnd": t3_max}, False, False),
            ("anew_rooms", {"city": "AH", "subCityIds": [_ANEW_SUBCITY_ID], "opts": {"otagsany": room_opts}, "priceStart": 10000, "priceEnd": t3_max}, True, True),
            ("anew_houses", {"city": "AH", "subCityIds": [_ANEW_SUBCITY_ID], "opts": {"emlakgornush": ["planjay", "dacha"]}, "priceStart": 10000, "priceEnd": t3_max}, False, True),
        ]

        fetched_groups: Dict[str, List[Dict[str, Any]]] = {}
        fetch_errors: List[str] = []

        if live_items_override is not None:
            fetched_groups = live_items_override
        else:
            # Polite concurrency (2 max) + short stagger so tmcars.info nginx never drops bursts,
            # with max_retries=2 so direct Lambda + Edge relay + www.tmcars.info all get tried.
            sem = asyncio.Semaphore(2)

            async def _run_one(idx: int, key: str, flt: Dict[str, Any]) -> Tuple[str, List[Dict[str, Any]], Optional[str]]:
                url = build_tmcars_url(REAL_ESTATE_SALE_SUBCAT_ID, flt)
                if idx > 0:
                    await asyncio.sleep(0.25 * idx)
                async with sem:
                    try:
                        res = await fetch_tmcars_feed(
                            url,
                            subcategory_id=REAL_ESTATE_SALE_SUBCAT_ID,
                            timeout_seconds=13.0,
                            max_retries=3,
                        )
                        return key, list(res.get("items") or []), None
                    except Exception as exc:
                        logger.warning("Wide-market top-picks query %s failed: %s", key, exc)
                        return key, [], str(exc)

            results = await asyncio.gather(*[_run_one(i, k, f) for i, (k, f, _, _) in enumerate(query_specs)])
            for k, items, err in results:
                fetched_groups[k] = items
                if err:
                    fetch_errors.append(f"{k}: {err}")

        # Merge raw listings by listing_id preserving source flags
        by_id: Dict[int, Tuple[Dict[str, Any], bool, bool]] = {}
        total_raw_scanned = 0
        for key, _flt, is_rooms_q, is_anew_q in query_specs:
            for item in fetched_groups.get(key) or []:
                total_raw_scanned += 1
                lid = item.get("id")
                if lid is None:
                    continue
                lid_int = int(lid)
                if lid_int in by_id:
                    prev_item, prev_rq, prev_aq = by_id[lid_int]
                    by_id[lid_int] = (prev_item, prev_rq or is_rooms_q, prev_aq or is_anew_q)
                else:
                    by_id[lid_int] = (item, is_rooms_q, is_anew_q)

        # Also fold in any qualifying Ashgabat/Änew DB listings (never required, excludes other velayats)
        _OTHER_VELAYATS = ("mary", "мары", "türkmenabat", "туркменабат", "lebap", "лебап", "daşoguz", "дашогуз", "balkan", "балкан", "awaza", "аваза", "tejen", "теджен", "sarahs", "серахс")
        if live_items_override is None:
            try:
                for m in self.db.list_matches(include_baseline=True, status_filter="all", limit=250):
                    lid = m.get("id")
                    loc_str = f"{m.get('city_name') or ''} {m.get('district') or ''}".lower()
                    if any(ov in loc_str for ov in _OTHER_VELAYATS):
                        continue
                    if lid is not None and int(lid) not in by_id:
                        by_id[int(lid)] = (
                            {
                                "id": int(lid),
                                "title": m.get("title") or "",
                                "description": m.get("description") or "",
                                "full_url": m.get("full_url") or "",
                                "image_url": m.get("image_url"),
                                "effective_price": m.get("effective_price"),
                                "area_m2": m.get("area_m2"),
                                "elapsed_time": m.get("elapsed_time") or "",
                                "city_name": m.get("city_name") or "",
                                "is_vip": m.get("is_vip"),
                            },
                            False,
                            False,
                        )
            except Exception:
                pass

        enriched_all: List[Dict[str, Any]] = []
        for raw, from_rq, from_aq in by_id.values():
            cand = self._enrich_and_score_wide_candidate(
                raw,
                usd_rate=usd_rate,
                min_rooms=min_r,
                max_usd=t3_max,
                from_rooms_query=from_rq,
                from_anew_query=from_aq,
            )
            if cand:
                enriched_all.append(cand)

        clean_pool = self._dedupe_near_copies(enriched_all)

        # Partition into 4 distinct categories (12 unique picks total — no repetition between Ashgabat tiers & Änew!)
        # 3 Ashgabat + Outskirts price tiers + 1 dedicated Änew City Spotlight
        ag_pool = [c for c in clean_pool if not c["is_anew"]]
        anew_pool = [c for c in clean_pool if c["is_anew"]]

        def _diversify_candidates(items: List[Dict[str, Any]], max_per_district: int = 3) -> List[Dict[str, Any]]:
            ordered = sorted(items, key=lambda x: (-int(x["score"]), int(x["price_usd"])))
            counts: Dict[str, int] = {}
            out: List[Dict[str, Any]] = []
            overflow: List[Dict[str, Any]] = []
            for c in ordered:
                dk = str(c.get("district") or "").lower()
                if counts.get(dk, 0) < max_per_district:
                    counts[dk] = counts.get(dk, 0) + 1
                    out.append(c)
                else:
                    overflow.append(c)
            return out + overflow

        buckets_pool: Dict[str, List[Dict[str, Any]]] = {
            "tier_budget": _diversify_candidates([c for c in ag_pool if c["price_usd"] <= t1_max], max_per_district=2),
            "tier_mid": _diversify_candidates([c for c in ag_pool if t1_max < c["price_usd"] <= t2_max], max_per_district=2),
            "tier_prime": _diversify_candidates([c for c in ag_pool if t2_max < c["price_usd"] <= t3_max], max_per_district=2),
            "tier_anew": sorted(anew_pool, key=lambda x: (-int(x["score"]), int(x["price_usd"]))),
        }

        cand_by_id = {c["listing_id"]: c for c in clean_pool}

        def _compact_for_ai(c: Dict[str, Any]) -> Dict[str, Any]:
            intel = c.get("listing_intel") or {}
            tags = c.get("tags") or {}
            return {
                "listing_id": c["listing_id"],
                "title": c["title"][:72],
                "desc": c["description"][:190],
                "district": c["district"],
                "is_anew": c["is_anew"],
                "type": c["property_type"],
                "price_usd": c["price_usd"],
                "rooms": c["rooms"],
                "area_m2": c["area_m2"],
                "sotok": c["land_sotok"],
                "floor": f"{c['floor']}/{c['total_floors']}" if c.get("floor") else None,
                "reno": c["renovation_tier"],
                "fair_diff_pct": (c.get("fair_value") or {}).get("diff_pct"),
                "owner": bool(tags.get("is_owner_text")),
                "urgent": bool(tags.get("is_urgent")),
                "docs_clean": bool(tags.get("is_docs_ready") or intel.get("clean_propiska")),
                "furnished": intel.get("furnishing") == "full_included",
                "converted": (
                    f"{intel['converted_from_rooms']}->{intel['converted_to_rooms']}"
                    if intel.get("converted_from_rooms")
                    else None
                ),
                "score": c["score"],
            }

        ai_input_buckets = {
            bk: [_compact_for_ai(c) for c in items[:8]]
            for bk, items in buckets_pool.items()
        }

        ai_powered = False
        ai_note: Optional[str] = None
        used_model = "smart-ranker"
        tokens_used = 0
        ai_parsed: Optional[Dict[str, Any]] = None

        cfg = self._get_config()
        if any(ai_input_buckets.values()) and cfg["api_key"] and cfg["enabled"]:
            try:
                self._require_quota(cfg)
                pick_item_schema = {
                    "type": "object",
                    "properties": {
                        "listing_id": {"type": "integer"},
                        "badge": {"type": "string"},
                        "why_top": {"type": "string"},
                        "watch_out": {"type": "string"},
                        "fair_offer_usd": {"type": "integer"},
                    },
                    "required": ["listing_id", "badge", "why_top", "watch_out", "fair_offer_usd"],
                }
                bucket_schema = {
                    "type": "object",
                    "properties": {
                        "category_tip": {"type": "string"},
                        "picks": {"type": "array", "items": pick_item_schema},
                    },
                    "required": ["category_tip", "picks"],
                }
                schema = {
                    "type": "object",
                    "properties": {
                        "overall_verdict": {"type": "string"},
                        "tier_budget": bucket_schema,
                        "tier_mid": bucket_schema,
                        "tier_prime": bucket_schema,
                        "tier_anew": bucket_schema,
                    },
                    "required": ["overall_verdict", "tier_budget", "tier_mid", "tier_prime", "tier_anew"],
                }

                sys_prompt = (
                    "You are an expert Ashgabat & Änew (Turkmenistan) real estate buyer advisor. "
                    f"The buyer wants the absolute TOP 3 best-value buyable properties up to ${t3_max:,} "
                    f"with {min_r}+ rooms (apartments, elitkas, plan houses/cottages — any type!) across ALL Ashgabat "
                    "districts, outskirts (Büzmeýin, Çoganly, Gökje, Hitrowka, Köşi, Bagyr, Gurtly, etc.) AND Änew city.\n"
                    "For EACH of the 4 buckets (`tier_budget`, `tier_mid`, `tier_prime`, `tier_anew`), pick up to 3 "
                    "exact `listing_id` values ONLY from that bucket's candidate list, ranked #1 best to #3:\n"
                    "- Prefer genuine 3-4+ rooms (penalize converted 2->3 unless clearly great value), real livable space (m² / sotok), "
                    "direct owners, clean docs/propiska, good renovation, and fair-value discounts.\n"
                    "- Never pick obvious unfinished scams or junk over clean livable homes unless it's an extraordinary house/plot deal.\n"
                    "- For each pick, write a punchy short `badge` (2-4 words), super clear plain-language `why_top` (1-2 short sentences), "
                    "an honest `watch_out` (1 short check to verify on the phone), and realistic `fair_offer_usd`.\n"
                    "- Write `overall_verdict` as 2 clear sentences comparing what this budget buys right now across Ashgabat center, outskirts & Änew.\n"
                    f"Respond STRICTLY in {LANG_NAMES[lang_code]}."
                )

                payload = {
                    "max_budget_usd": t3_max,
                    "min_rooms": min_r,
                    "tier_bounds": {"budget_max": t1_max, "mid_max": t2_max, "prime_max": t3_max},
                    "candidates_by_category": ai_input_buckets,
                }
                text, tokens_used, used_model = await self._call_interactions(
                    api_key=cfg["api_key"],
                    model=cfg["fast_model"],
                    system_instruction=sys_prompt,
                    input_payload=json.dumps(payload, ensure_ascii=False),
                    json_schema=schema,
                    max_output_tokens=1600,
                )
                ai_parsed = _parse_json_safe(text)
                ai_powered = True
            except (AiQuotaError, AiConfigError) as exc:
                ai_note = str(exc)
            except Exception as exc:
                logger.warning("Gemini top-picks ranking fallback to Smart Math: %s", exc)
                ai_note = f"Smart Math fallback ({exc})"
        elif not cfg["api_key"]:
            ai_note = "Add your free Gemini API key in Settings for AI editorial picks (currently using Smart Math ranking)."

        # Build final hydrated 4 categories (strictly verified against real candidate pool!)
        cat_meta = {
            "tier_budget": {"min_usd": 0, "max_usd": t1_max, "scope": "all"},
            "tier_mid": {"min_usd": t1_max + 1, "max_usd": t2_max, "scope": "all"},
            "tier_prime": {"min_usd": t2_max + 1, "max_usd": t3_max, "scope": "all"},
            "tier_anew": {"min_usd": 0, "max_usd": t3_max, "scope": "anew"},
        }

        final_categories: List[Dict[str, Any]] = []
        for key in ("tier_budget", "tier_mid", "tier_prime", "tier_anew"):
            pool = buckets_pool[key]
            pool_ids = {c["listing_id"] for c in pool}
            ai_bucket = (ai_parsed or {}).get(key) if isinstance(ai_parsed, dict) else None
            chosen_picks: List[Dict[str, Any]] = []
            used_ids: set[int] = set()

            if isinstance(ai_bucket, dict) and isinstance(ai_bucket.get("picks"), list):
                for p in ai_bucket["picks"]:
                    if not isinstance(p, dict):
                        continue
                    try:
                        lid = int(p.get("listing_id") or 0)
                    except (ValueError, TypeError):
                        continue
                    if lid in pool_ids and lid not in used_ids:
                        c = cand_by_id[lid]
                        offer = p.get("fair_offer_usd")
                        try:
                            offer_int = int(offer)
                            if offer_int < int(c["price_usd"] * 0.72) or offer_int > c["price_usd"]:
                                offer_int = c["default_offer_usd"]
                        except (ValueError, TypeError):
                            offer_int = c["default_offer_usd"]
                        chosen_picks.append(
                            {
                                **c,
                                "rank": len(chosen_picks) + 1,
                                "badge": str(p.get("badge") or "").strip()[:48],
                                "why_top": str(p.get("why_top") or "").strip(),
                                "watch_out": str(p.get("watch_out") or "").strip(),
                                "fair_offer_usd": offer_int,
                            }
                        )
                        used_ids.add(lid)
                    if len(chosen_picks) >= 3:
                        break

            # Backfill up to 3 from deterministic pool so every non-empty category has Top 3
            for c in pool:
                if len(chosen_picks) >= 3:
                    break
                if c["listing_id"] in used_ids:
                    continue
                fb = self._fallback_pick_copy(c, lang_code)
                chosen_picks.append({**c, "rank": len(chosen_picks) + 1, **fb})
                used_ids.add(c["listing_id"])

            tip = ""
            if isinstance(ai_bucket, dict) and isinstance(ai_bucket.get("category_tip"), str):
                tip = ai_bucket["category_tip"].strip()

            final_categories.append(
                {
                    "key": key,
                    "min_usd": cat_meta[key]["min_usd"],
                    "max_usd": cat_meta[key]["max_usd"],
                    "scope": cat_meta[key]["scope"],
                    "total_candidates": len(pool),
                    "category_tip": tip,
                    "picks": chosen_picks,
                }
            )

        overall_verdict = ""
        if isinstance(ai_parsed, dict) and isinstance(ai_parsed.get("overall_verdict"), str):
            overall_verdict = ai_parsed["overall_verdict"].strip()
        if not overall_verdict:
            if lang_code == "ru":
                overall_verdict = (
                    f"Просканировано {len(clean_pool)} подходящих 3–4+ комн. квартир и домов до ${t3_max:,} по всему Ашхабаду, окраинам и городу Аннау "
                    f"(вне зависимости от ваших радаров). В бюджете до ${t1_max:,} лидируют дома в окраинах и Аннау, а в ${t2_max:,}–${t3_max:,} появляются сильные 3–4 комн. квартиры и дома."
                )
            elif lang_code == "tm":
                overall_verdict = (
                    f"Bütin Aşgabat, daş-töwerekler we Änew şäheri boýunça ${t3_max:,}-a çenli {len(clean_pool)} sany 3–4+ otagly kwartira we plan jaý seljerildi "
                    "(radarlaryňyza bagly däl). Her baha toparynda iň gowy 3 wariant saýlandy."
                )
            else:
                overall_verdict = (
                    f"Scanned {len(clean_pool)} qualifying {min_r}+ room flats & houses up to ${t3_max:,} across all Ashgabat districts, outskirts & Änew "
                    f"(independent of your radars). Under ${t1_max:,} favors outskirts/Änew houses, while ${t2_max:,}–${t3_max:,} unlocks turnkey 3–4r flats & spacious homes."
                )

        result_data = {
            "max_usd": t3_max,
            "min_rooms": min_r,
            "tier_bounds": {"budget_max": t1_max, "mid_max": t2_max, "prime_max": t3_max},
            "ai_powered": ai_powered,
            "ai_note": ai_note,
            "overall_verdict": overall_verdict,
            "total_scanned_raw": total_raw_scanned,
            "total_qualifying": len(clean_pool),
            "fetch_errors": fetch_errors[:3],
            "generated_at": now_utc.replace(microsecond=0).isoformat(),
            "categories": final_categories,
        }

        # Cache result for 6h (only when we actually found listings and live_items_override wasn't a test mock or always when non-empty)
        if clean_pool and live_items_override is None:
            try:
                with self.db.batch_writes():
                    self.db.set_ai_cache(cache_key, "top_picks", used_model, result_data, tokens_used)
                    if ai_powered and tokens_used > 0:
                        self.db.increment_ai_usage(tokens_used)
            except Exception as exc:
                logger.debug("Top-picks cache write skipped: %s", exc)
        elif ai_powered and tokens_used > 0:
            try:
                self.db.increment_ai_usage(tokens_used)
            except Exception:
                pass

        return {
            "task_type": "top_picks",
            "model": used_model,
            "data": result_data,
            "tokens_used": tokens_used,
            "cached": False,
            "status": self.get_status(),
        }
