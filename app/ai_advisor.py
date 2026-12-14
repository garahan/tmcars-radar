from __future__ import annotations

import base64
import hashlib
import json
import logging
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.config import (
    ENV_GEMINI_API_KEY,
    REAL_ESTATE_RENT_SUBCAT_ID,
    REAL_ESTATE_SALE_SUBCAT_ID,
    get_catalog,
)
from app.db import Database
from app.photo_hash import download_image_bytes
from app.url_builder import build_tmcars_url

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
    return json.loads(s)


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

        async with httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=8.0)) as client:
            resp = await client.post(INTERACTIONS_ENDPOINT, headers=headers, json=body)
            if resp.status_code == 429 and fallback_model and fallback_model != model:
                logger.info("Gemini model %s rate-limited (429); falling back to %s", model, fallback_model)
                body["model"] = fallback_model
                model = fallback_model
                resp = await client.post(INTERACTIONS_ENDPOINT, headers=headers, json=body)

            if resp.status_code == 401 or resp.status_code == 403:
                raise AiConfigError("Gemini API key was rejected (401/403). Verify your key at aistudio.google.com/apikey.")
            if resp.status_code == 429:
                raise AiQuotaError("Gemini free-tier rate limit reached right now. Wait a minute and try again.")
            if resp.status_code >= 400:
                detail = resp.text[:260]
                raise RuntimeError(f"Gemini API HTTP {resp.status_code}: {detail}")

            data = resp.json()
            text, tokens = _extract_interaction_text(data)
            if not text:
                raise RuntimeError("Gemini returned an empty response.")
            return text, tokens, model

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
