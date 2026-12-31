from __future__ import annotations

import asyncio
import hashlib
import hmac
import html
import logging
from typing import Any, Callable, Coroutine, Dict, List, Optional

import httpx

logger = logging.getLogger("tmcars_radar.telegram")


def _fmt_num(n: Optional[int]) -> str:
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", " ")


def _esc(text: Any) -> str:
    return html.escape(str(text or ""))


def _deal_badge_text(
    eff_price: Optional[int],
    price_per_m2: Optional[float],
    median_stats: Optional[Dict[str, Any]],
) -> str:
    if not median_stats:
        return ""
    if price_per_m2 and median_stats.get("median_price_per_m2"):
        med = median_stats["median_price_per_m2"]
        pct = round(((price_per_m2 - med) / med) * 100.0, 1)
        if -65.0 <= pct <= -5.0:
            return f"💚 <b>{abs(pct):.1f}% below radar median (/m²)</b>"
        if 10.0 <= pct <= 150.0:
            return f"🔴 +{pct:.1f}% vs radar median (/m²)"
    elif eff_price and median_stats.get("median_price"):
        med = median_stats["median_price"]
        pct = round(((eff_price - med) / med) * 100.0, 1)
        if -65.0 <= pct <= -5.0:
            return f"💚 <b>{abs(pct):.1f}% below radar median</b>"
        if 10.0 <= pct <= 150.0:
            return f"🔴 +{pct:.1f}% vs radar median"
    return ""


class TelegramNotifier:
    def __init__(self, get_settings_fn: Callable[[], Dict[str, str]]) -> None:
        self._get_settings = get_settings_fn
        self._last_update_id: int = 0

    def _credentials(self) -> tuple[str, str, bool]:
        s = self._get_settings()
        token = (s.get("telegram_bot_token") or "").strip()
        chat_id = (s.get("telegram_chat_id") or "").strip()
        enabled = (s.get("telegram_enabled") or "false").lower() == "true"
        return token, chat_id, bool(enabled and token and chat_id)

    def is_configured(self) -> bool:
        _, _, ok = self._credentials()
        return ok

    def webhook_secret(self, token_override: Optional[str] = None) -> str:
        """Deterministic Telegram webhook secret token derived from bot token."""
        token = (token_override or self._credentials()[0] or "").strip()
        if not token:
            return ""
        return hmac.new(token.encode("utf-8"), b"tmcars-radar-webhook", hashlib.sha256).hexdigest()[:40]

    async def register_webhook(
        self,
        webhook_url: str,
        *,
        token_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        token = (token_override or self._credentials()[0] or "").strip()
        if not token:
            raise RuntimeError("Telegram Bot Token is not configured.")
        secret = self.webhook_secret(token)
        return await self._api_post(
            token,
            "setWebhook",
            {
                "url": webhook_url,
                "secret_token": secret,
                "allowed_updates": ["message"],
            },
        )

    async def process_webhook_update(
        self,
        update: Dict[str, Any],
        handler: Callable[[str], Coroutine[Any, Any, Optional[str]]],
    ) -> bool:
        _, allowed_chat_id, ok = self._credentials()
        if not ok:
            return False
        msg = update.get("message") or {}
        chat_id = str((msg.get("chat") or {}).get("id") or "")
        text = str(msg.get("text") or "").strip()
        if not text or chat_id != allowed_chat_id:
            return False
        if text.startswith("/"):
            reply = await handler(text)
            if reply:
                await self.send_text(reply)
                return True
        return False

    async def _api_post(
        self,
        token: str,
        method: str,
        payload: Dict[str, Any],
        timeout: float = 20.0,
    ) -> Dict[str, Any]:
        url = f"https://api.telegram.org/bot{token}/{method}"
        last_err: Optional[str] = None
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=8.0)) as client:
            for attempt in range(3):
                try:
                    resp = await client.post(url, json=payload)
                    try:
                        data = resp.json()
                    except Exception:
                        data = {"ok": False, "description": f"HTTP {resp.status_code}: {resp.text[:160]}"}
                    if data.get("ok"):
                        return data
                    # Respect Telegram 429 rate-limit retry_after (capped at 4s for serverless responsiveness)
                    if resp.status_code == 429 and attempt < 2:
                        retry_after = float(((data.get("parameters") or {}).get("retry_after")) or 1.5)
                        await asyncio.sleep(min(4.0, max(0.5, retry_after)))
                        continue
                    if resp.status_code >= 500 and attempt < 2:
                        await asyncio.sleep(0.8 * (attempt + 1))
                        continue
                    raise RuntimeError(f"Telegram API {method} failed: {data.get('description', resp.text[:160])}")
                except (httpx.TimeoutException, httpx.TransportError) as exc:
                    last_err = str(exc)
                    if attempt < 2:
                        await asyncio.sleep(0.8 * (attempt + 1))
                        continue
                    raise RuntimeError(f"Telegram API {method} network error: {exc}") from exc
        raise RuntimeError(f"Telegram API {method} failed: {last_err or 'unknown error'}")

    async def send_text(
        self,
        text: str,
        *,
        button_url: Optional[str] = None,
        button_text: str = "🔗 Open on TmCars",
        force_token: Optional[str] = None,
        force_chat_id: Optional[str] = None,
    ) -> bool:
        if force_token and force_chat_id:
            token, chat_id, ok = force_token, force_chat_id, True
        else:
            token, chat_id, ok = self._credentials()
        if not ok:
            return False

        payload: Dict[str, Any] = {
            "chat_id": chat_id,
            "text": text[:4096],
            "parse_mode": "HTML",
            "disable_web_page_preview": False,
        }
        if button_url:
            payload["reply_markup"] = {
                "inline_keyboard": [[{"text": button_text, "url": button_url}]]
            }
        await self._api_post(token, "sendMessage", payload)
        return True

    async def send_photo_or_text(
        self,
        caption: str,
        image_url: Optional[str],
        *,
        button_url: Optional[str] = None,
        button_text: str = "🔗 Open on TmCars",
    ) -> bool:
        token, chat_id, ok = self._credentials()
        if not ok:
            return False

        reply_markup = (
            {"inline_keyboard": [[{"text": button_text, "url": button_url}]]}
            if button_url
            else None
        )
        if image_url:
            try:
                payload: Dict[str, Any] = {
                    "chat_id": chat_id,
                    "photo": image_url,
                    "caption": caption[:1024],
                    "parse_mode": "HTML",
                }
                if reply_markup:
                    payload["reply_markup"] = reply_markup
                await self._api_post(token, "sendPhoto", payload)
                return True
            except Exception as exc:
                logger.warning("sendPhoto failed (%s), falling back to sendMessage", exc)

        return await self.send_text(caption, button_url=button_url, button_text=button_text)

    async def send_new_listing_alert(
        self,
        radar_name: str,
        item: Dict[str, Any],
        median_stats: Optional[Dict[str, Any]] = None,
    ) -> bool:
        vip_tag = " 👑 VIP" if item.get("is_vip") else ""
        if item.get("price") is not None:
            price_line = f"💰 <b>{_fmt_num(item['price'])}</b>"
        elif item.get("parsed_price") is not None:
            price_line = f"💰 <b>~{_fmt_num(item['parsed_price'])}</b> <i>(extracted from text)</i>"
        else:
            price_line = "💰 <i>Price not listed</i>"

        if item.get("area_m2"):
            price_line += f" • 📐 {item['area_m2']} m²"
        if item.get("price_per_m2"):
            price_line += f" ({_fmt_num(int(round(item['price_per_m2'])))}/m²)"

        deal_badge = _deal_badge_text(
            item.get("effective_price"), item.get("price_per_m2"), median_stats
        )
        score = item.get("opportunity_score")
        grade = item.get("opportunity_grade") or ""
        score_str = f" • ⚡ <b>{score} ({grade})</b>" if score else ""

        tags = item.get("tags") or {}
        intel = item.get("listing_intel") or {}
        ideal = item.get("ideal_match") or {}
        fv = item.get("fair_value") or {}
        neg = item.get("negotiation") or {}

        sig_parts = []
        if item.get("rooms"):
            sig_parts.append(f"🚪 {item['rooms']}r")
        if intel.get("floor"):
            fl_s = f"{intel['floor']}/{intel['total_floors']}" if intel.get("total_floors") else f"{intel['floor']}"
            fl_icon = "⚠️" if intel.get("floor_signal") == "top_floor_risk" else "🏢"
            sig_parts.append(f"{fl_icon} Fl {fl_s}")
        if tags.get("is_owner_text"):
            sig_parts.append("👤 Owner")
        if intel.get("clean_propiska"):
            sig_parts.append("✅ Clean Propiska")
        elif tags.get("is_docs_ready"):
            sig_parts.append("📄 Docs Ready")
        if intel.get("furnishing") == "full_included":
            sig_parts.append("🛋️ Furnished")
        if intel.get("room_layout") == "separate":
            sig_parts.append("✨ Separate rooms")
        elif intel.get("room_layout") == "walkthrough":
            sig_parts.append("⚠️ Walkthrough")
        if intel.get("converted_from_rooms") and intel.get("converted_to_rooms"):
            sig_parts.append(f"⚠️ Converted {intel['converted_from_rooms']}→{intel['converted_to_rooms']}")
        if tags.get("is_urgent"):
            sig_parts.append("🔥 Urgent")
        if item.get("land_sotok"):
            sig_parts.append(f"🌿 {item['land_sotok']} sot")

        loc = item.get("district") or item.get("city_name") or "Turkmenistan"
        header_tag = (
            "🎯 <b>PERFECT MATCH</b>"
            if ideal.get("tier") == "perfect"
            else "🏠 <b>NEW DEAL</b>"
        )
        lines = [
            f"{header_tag} • <i>{_esc(radar_name)}</i>{score_str}{vip_tag}",
            "",
            f"<b>{_esc(item.get('title'))}</b>",
            price_line,
            f"📍 {_esc(loc)}  •  🕒 {_esc(item.get('elapsed_time') or 'just now')}",
        ]
        if sig_parts:
            lines.append(" · ".join(sig_parts[:6]))
        if fv and fv.get("fair_usd"):
            diff = fv.get("diff_pct", 0)
            sign = "+" if diff > 0 else ""
            lines.append(f"💎 Fair Value: <b>${_fmt_num(fv['fair_usd'])}</b> ({sign}{diff:.1f}%)")
        elif deal_badge:
            lines.append(deal_badge)
        if neg and neg.get("target_offer_low_usd") and neg.get("target_offer_high_usd"):
            lines.append(
                f"🤝 Suggested offer: <b>${_fmt_num(neg['target_offer_low_usd'])}–${_fmt_num(neg['target_offer_high_usd'])}</b>"
            )
        desc = (item.get("description") or "").strip()
        if desc:
            snippet = desc[:200] + ("…" if len(desc) > 200 else "")
            lines.append("")
            lines.append(f"<i>{_esc(snippet)}</i>")

        return await self.send_photo_or_text(
            "\n".join(lines),
            item.get("image_url"),
            button_url=item.get("full_url"),
        )

    async def send_bundled_new_listings_alert(
        self,
        radar_name: str,
        items: List[Dict[str, Any]],
    ) -> bool:
        """Send 1 clean, scannable Telegram summary sorted cheapest-first instead of N separate buzzes."""
        if not items:
            return False
        ordered = sorted(
            items,
            key=lambda x: (
                x.get("effective_price") is None,
                x.get("effective_price") or 10**12,
                -(x.get("opportunity_score") or 0),
            ),
        )
        lines = [
            f"📦 <b>{len(ordered)} Quality Deals</b> • <i>{_esc(radar_name)}</i>",
            "",
        ]
        for idx, it in enumerate(ordered[:10], start=1):
            p = _fmt_num(it.get("effective_price")) if it.get("effective_price") else "Call"
            dist = it.get("district") or it.get("city_name") or "—"
            sc = it.get("opportunity_score")
            sc_tag = f" ⚡{sc}" if sc else ""
            tg = it.get("tags") or {}
            flags = "".join(
                [
                    "👤" if tg.get("is_owner_text") else "",
                    "🔥" if tg.get("is_urgent") else "",
                ]
            )
            dims = []
            if it.get("rooms"):
                dims.append(f"{it['rooms']}r")
            if it.get("area_m2"):
                dims.append(f"{it['area_m2']}m²")
            elif it.get("land_sotok"):
                dims.append(f"{it['land_sotok']}sot")
            dim_s = f" ({' · '.join(dims)})" if dims else ""
            lines.append(
                f"{idx}. <b>{p}</b> · 📍{_esc(dist)}{dim_s}{sc_tag}{(' ' + flags) if flags else ''}\n"
                f"   <a href=\"{_esc(it.get('full_url'))}\">{_esc(str(it.get('title') or '')[:58])}</a>"
            )
        if len(ordered) > 10:
            lines.append(f"\n<i>+{len(ordered) - 10} more in your Web Dashboard</i>")

        return await self.send_text(
            "\n".join(lines),
            button_url=ordered[0].get("full_url") if ordered else None,
            button_text="🔗 Open Top Listing",
        )

    async def send_price_drop_alert(
        self,
        radar_name: str,
        item: Dict[str, Any],
        drop_info: Dict[str, Any],
    ) -> bool:
        old_p = _fmt_num(drop_info.get("old_price"))
        new_p = _fmt_num(drop_info.get("new_price"))
        pct = abs(float(drop_info.get("delta_pct") or 0))
        lines = [
            f"📉 <b>PRICE DROP (-{pct:.1f}%)</b> • <i>{_esc(radar_name)}</i>",
            "",
            f"<b>{_esc(item.get('title'))}</b>",
            f"💰 <s>{old_p}</s> → <b>{new_p}</b>",
            f"📍 {_esc(item.get('city_name') or 'Turkmenistan')}",
        ]
        if item.get("area_m2") and item.get("price_per_m2"):
            lines.append(
                f"📐 {item['area_m2']} m² • {_fmt_num(int(round(item['price_per_m2'])))}/m²"
            )
        return await self.send_photo_or_text(
            "\n".join(lines),
            item.get("image_url"),
            button_url=item.get("full_url"),
        )

    async def send_morning_digest(self, queued_events: List[Dict[str, Any]]) -> bool:
        if not queued_events:
            return False
        new_events = [e for e in queued_events if e["event_type"] == "NEW_LISTING"]
        drop_events = [e for e in queued_events if e["event_type"] == "PRICE_DROP"]

        lines = [
            "☀️ <b>TmCars Radar — Morning Digest</b>",
            f"Overnight updates: <b>{len(new_events)}</b> new listing(s), <b>{len(drop_events)}</b> price drop(s)",
            "",
        ]
        if drop_events:
            lines.append("📉 <b>Price Drops:</b>")
            for ev in drop_events[:12]:
                p = ev["payload"]
                item = p["item"]
                drop = p["drop"]
                url = _esc(item.get("full_url"))
                lines.append(
                    f"• <a href=\"{url}\">{_esc(item.get('title')[:60])}</a> — "
                    f"<s>{_fmt_num(drop['old_price'])}</s> → <b>{_fmt_num(drop['new_price'])}</b> "
                    f"({drop['delta_pct']:.1f}%)"
                )
            lines.append("")

        if new_events:
            lines.append("🏠 <b>New Listings:</b>")
            for ev in new_events[:18]:
                p = ev["payload"]
                item = p["item"]
                url = _esc(item.get("full_url"))
                price_str = (
                    _fmt_num(item.get("effective_price"))
                    if item.get("effective_price")
                    else "unpriced"
                )
                area_str = f" • {item['area_m2']}m²" if item.get("area_m2") else ""
                lines.append(
                    f"• <a href=\"{url}\">{_esc(item.get('title')[:60])}</a> — "
                    f"<b>{price_str}</b>{area_str} ({_esc(p.get('radar_name'))})"
                )
            if len(new_events) > 18:
                lines.append(f"<i>…and {len(new_events) - 18} more in your Web Dashboard.</i>")

        return await self.send_text("\n".join(lines))

    async def send_health_alert(self, radar_name: str, failures: int, last_error: str) -> bool:
        text = (
            f"⚠️ <b>TmCars Radar Health Warning</b>\n\n"
            f"Radar <b>{_esc(radar_name)}</b> has failed <b>{failures}</b> consecutive scans.\n"
            f"Last error: <code>{_esc(last_error[:300])}</code>\n\n"
            f"Check your Web Dashboard → Health tab."
        )
        return await self.send_text(text)

    async def send_health_recovered(self, radar_name: str) -> bool:
        text = f"✅ <b>TmCars Radar Recovered</b>\nRadar <b>{_esc(radar_name)}</b> is scanning normally again."
        return await self.send_text(text)

    async def send_test_alert(
        self,
        *,
        token: Optional[str] = None,
        chat_id: Optional[str] = None,
    ) -> bool:
        text = (
            "📡 <b>TmCars Real Estate Radar — Connected!</b>\n\n"
            "Telegram alerts are working. You can also send:\n"
            "• <code>/status</code> — scanner health\n"
            "• <code>/radars</code> — list radars\n"
            "• <code>/scan</code> — scan all active radars now\n"
            "• <code>/pause &lt;id&gt;</code> / <code>/resume &lt;id&gt;</code>"
        )
        return await self.send_text(text, force_token=token, force_chat_id=chat_id)

    async def poll_commands_once(
        self,
        handler: Callable[[str], Coroutine[Any, Any, Optional[str]]],
    ) -> None:
        """Gently poll incoming Telegram commands from the authorized chat_id only."""
        token, allowed_chat_id, ok = self._credentials()
        if not ok:
            return
        try:
            data = await self._api_post(
                token,
                "getUpdates",
                {
                    "offset": self._last_update_id + 1,
                    "timeout": 0,
                    "allowed_updates": ["message"],
                },
                timeout=12.0,
            )
            for upd in data.get("result") or []:
                uid = int(upd.get("update_id", 0))
                if uid > self._last_update_id:
                    self._last_update_id = uid
                msg = upd.get("message") or {}
                chat_id = str((msg.get("chat") or {}).get("id") or "")
                text = str(msg.get("text") or "").strip()
                if not text or chat_id != allowed_chat_id:
                    continue
                if text.startswith("/"):
                    reply = await handler(text)
                    if reply:
                        await self.send_text(reply)
        except Exception as exc:
            logger.debug("Telegram command poll skipped/error: %s", exc)
