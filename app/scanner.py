from __future__ import annotations

import asyncio
import logging
import random
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None  # type: ignore

from app.config import PUBLIC_APP_URL
from app.db import Database
from app.extractor import (
    extract_district,
    extract_land_sotok,
    extract_listing_tags,
    extract_rooms,
    normalize_price_usd_tmt,
    parse_days_on_market,
)
from app.telegram_notifier import TelegramNotifier
from app.tmcars_client import fetch_tmcars_feed
from app.url_builder import build_shorthand_price_url, passes_local_filters

logger = logging.getLogger("tmcars_radar.scanner")


def _parse_hhmm(hhmm: str) -> int:
    try:
        parts = hhmm.strip().split(":")
        return int(parts[0]) * 60 + int(parts[1])
    except Exception:
        return 0


def is_in_quiet_hours(settings: Dict[str, str], now_utc: Optional[datetime] = None) -> bool:
    """Return True if Quiet Hours (DND) is enabled and local time is within [dnd_start, dnd_end)."""
    if (settings.get("dnd_enabled") or "false").lower() != "true":
        return False

    dt = now_utc or datetime.now(timezone.utc)
    tz_name = (settings.get("timezone") or "Asia/Ashgabat").strip()
    if ZoneInfo is not None:
        try:
            dt = dt.astimezone(ZoneInfo(tz_name))
        except Exception:
            pass

    now_mins = dt.hour * 60 + dt.minute
    start_mins = _parse_hhmm(settings.get("dnd_start") or "23:00")
    end_mins = _parse_hhmm(settings.get("dnd_end") or "08:00")

    if start_mins == end_mins:
        return False
    if start_mins < end_mins:
        return start_mins <= now_mins < end_mins
    # Wraps past midnight (e.g. 23:00 -> 08:00)
    return now_mins >= start_mins or now_mins < end_mins


class RadarScanner:
    def __init__(self, db: Database, notifier: TelegramNotifier) -> None:
        self.db = db
        self.notifier = notifier
        self._scan_lock: Optional[asyncio.Lock] = None
        self._stop_event: Optional[asyncio.Event] = None
        self._scheduler_task: Optional[asyncio.Task] = None
        self._bot_task: Optional[asyncio.Task] = None
        self._running = False

    def _get_scan_lock(self) -> asyncio.Lock:
        if self._scan_lock is None:
            self._scan_lock = asyncio.Lock()
        return self._scan_lock

    @property
    def is_running(self) -> bool:
        return self._running

    def start(self) -> None:
        if self._running:
            return
        self._scan_lock = asyncio.Lock()
        self._stop_event = asyncio.Event()
        self._running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop(), name="radar-scheduler")
        self._bot_task = asyncio.create_task(self._bot_command_loop(), name="telegram-commands")
        logger.info("RadarScanner background loops started.")

    async def stop(self) -> None:
        self._running = False
        if self._stop_event is not None:
            self._stop_event.set()
        for task in (self._scheduler_task, self._bot_task):
            if task and not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        logger.info("RadarScanner stopped.")

    async def _scheduler_loop(self) -> None:
        assert self._stop_event is not None
        while not self._stop_event.is_set():
            try:
                await self._tick_due_radars()
                await self.flush_morning_digest_if_ready()
            except Exception as exc:
                logger.exception("Error in scheduler tick: %s", exc)
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=15.0)
            except asyncio.TimeoutError:
                pass

    async def _bot_command_loop(self) -> None:
        assert self._stop_event is not None
        while not self._stop_event.is_set():
            try:
                await self.notifier.poll_commands_once(self.handle_telegram_command)
            except Exception as exc:
                logger.debug("Bot poll loop error: %s", exc)
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=8.0)
            except asyncio.TimeoutError:
                pass

    async def _tick_due_radars(
        self,
        *,
        force: bool = False,
        jitter_grace_seconds: int = 0,
    ) -> List[Dict[str, Any]]:
        radars = self.db.list_radars()
        now = datetime.now(timezone.utc)
        results: List[Dict[str, Any]] = []
        for radar in radars:
            if not radar["enabled"]:
                continue
            last_str = radar.get("last_scanned_at")
            due = force
            if not due:
                if not last_str:
                    due = True
                else:
                    try:
                        last_dt = datetime.fromisoformat(last_str)
                        if last_dt.tzinfo is None:
                            last_dt = last_dt.replace(tzinfo=timezone.utc)
                        elapsed = (now - last_dt).total_seconds()
                        interval = int(radar.get("interval_seconds") or 1800)
                        effective_wait = max(60, interval - jitter_grace_seconds) if interval >= 900 else interval
                        due = elapsed >= effective_wait
                    except Exception:
                        due = True

            if due:
                results.append(await self.scan_radar(radar["id"]))
                # Polite spacing between radars so tmcars.info nginx never triggers burst Connection Refused
                await asyncio.sleep(random.uniform(2.2, 3.5))
        return results

    async def run_cron_tick(self, *, force: bool = False) -> Dict[str, Any]:
        """Serverless-friendly single tick: scans due radars (with 10m Hobby jitter grace) and flushes Morning Digest."""
        scan_results = await self._tick_due_radars(force=force, jitter_grace_seconds=600)
        digest_sent = await self.flush_morning_digest_if_ready()
        return {
            "scanned_count": len(scan_results),
            "digest_sent": digest_sent,
            "results": [
                {
                    "radar_id": r["radar_id"],
                    "radar_name": r["radar_name"],
                    "status": r["status"],
                    "new_matches": r.get("new_matches", 0),
                    "price_drops": r.get("price_drops", 0),
                    "baseline_seeded": r.get("baseline_seeded", False),
                    "duration_ms": r.get("duration_ms", 0),
                    "error": r.get("error"),
                }
                for r in scan_results
            ],
        }

    async def flush_morning_digest_if_ready(self, *, force: bool = False) -> int:
        settings = self.db.get_settings()
        if not force and is_in_quiet_hours(settings):
            return 0
        queued = self.db.get_unsent_notifications()
        if not queued:
            return 0
        if not self.notifier.is_configured():
            return 0
        try:
            sent = await self.notifier.send_morning_digest(queued)
            if sent:
                self.db.mark_notifications_sent([q["id"] for q in queued])
                logger.info("Sent Morning Digest with %d queued events.", len(queued))
                return len(queued)
        except Exception as exc:
            logger.warning("Failed sending Morning Digest: %s", exc)
        return 0

    async def scan_all_enabled(self) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for radar in self.db.list_radars():
            if radar["enabled"]:
                results.append(await self.scan_radar(radar["id"]))
                await asyncio.sleep(2.2)
        return results

    async def scan_radar(self, radar_id: int) -> Dict[str, Any]:
        """Run a single polite scan for one radar under a single-flight lock."""
        async with self._get_scan_lock():
            radar = self.db.get_radar(radar_id)
            if not radar:
                raise ValueError(f"Radar {radar_id} not found")

            started = time.perf_counter()
            settings = self.db.get_settings()
            quiet_now = is_in_quiet_hours(settings)
            was_alerted_unhealthy = bool(radar.get("health_alert_sent"))

            try:
                filters = radar.get("filters") or {}
                feed = await fetch_tmcars_feed(
                    radar["target_url"],
                    subcategory_id=radar.get("subcategory_id"),
                )
                raw_items = list(feed["items"])
                total_count = int(feed.get("total_count") or 0)

                # Dual-Pass Shorthand Rescue: also catch hidden TmCars listings where sellers
                # typed `42` or `54` instead of `42000` or `54000`!
                shorthand_url = build_shorthand_price_url(radar.get("subcategory_id"), filters)
                if shorthand_url and shorthand_url != radar["target_url"]:
                    try:
                        await asyncio.sleep(0.7)
                        sh_feed = await fetch_tmcars_feed(
                            shorthand_url,
                            subcategory_id=radar.get("subcategory_id"),
                            max_retries=1,
                        )
                        seen_ids = {it["id"] for it in raw_items}
                        for sh_item in sh_feed.get("items") or []:
                            if sh_item["id"] not in seen_ids:
                                seen_ids.add(sh_item["id"])
                                raw_items.append(sh_item)
                        total_count += int(sh_feed.get("total_count") or 0)
                    except Exception as sh_exc:
                        logger.debug("Optional shorthand fetch skipped for radar #%d: %s", radar_id, sh_exc)

                filtered_items = [it for it in raw_items if passes_local_filters(it, filters)]

                is_first_baseline = not bool(radar.get("baseline_done"))
                new_match_items: List[Dict[str, Any]] = []
                price_drop_events: List[tuple[Dict[str, Any], Dict[str, Any]]] = []

                duration_ms = int((time.perf_counter() - started) * 1000)

                with self.db.batch_writes():
                    for item in filtered_items:
                        _, drop_info = self.db.upsert_listing_and_check_price_drop(item)
                        inserted = self.db.record_match(
                            radar_id,
                            item["id"],
                            is_baseline=is_first_baseline,
                        )
                        if not is_first_baseline:
                            if inserted:
                                new_match_items.append(item)
                            elif drop_info is not None:
                                price_drop_events.append((item, drop_info))

                    updated_radar = self.db.mark_radar_scan_result(
                        radar_id,
                        duration_ms=duration_ms,
                        status="ok",
                        total_count=total_count,
                        items_fetched=len(filtered_items),
                        new_matches=len(new_match_items),
                        price_drops=len(price_drop_events),
                        baseline_completed=is_first_baseline,
                    )
                    if was_alerted_unhealthy:
                        self.db.set_health_alert_sent(radar_id, False)

                # If radar had previously triggered a health warning, send recovery notice
                if was_alerted_unhealthy:
                    try:
                        await self.notifier.send_health_recovered(radar["name"])
                    except Exception:
                        pass

                median_stats = self.db.get_radar_median(radar_id)
                try:
                    usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
                except ValueError:
                    usd_rate = 19.5

                # Smart Quality Gate + Cross-Radar Dedup:
                # Never duplicate-buzz across overlapping radars (30 mkr / Nearby / Ashgabat),
                # skip low-quality noise/VIP/risks per user settings, and bundle 2+ items into 1 message!
                alert_mode = (settings.get("alert_mode") or "smart").strip().lower()
                try:
                    min_score = int(settings.get("alert_min_score") or 70)
                except ValueError:
                    min_score = 70
                skip_vip = (settings.get("alert_skip_vip") or "true").lower() == "true"
                skip_risks = (settings.get("alert_skip_risks") or "true").lower() == "true"
                prio_dist = (settings.get("alert_priority_district") or "30 mkr").strip().lower()
                bundle_multi = (settings.get("alert_bundle_multi") or "true").lower() == "true"

                def _enrich_and_check_worthy(it: Dict[str, Any]) -> bool:
                    title_s = it.get("title") or ""
                    desc_s = it.get("description") or ""
                    dist = extract_district(title_s, desc_s, it.get("city_name") or "")
                    tags = extract_listing_tags(title_s, desc_s)
                    it["district"] = dist
                    it["rooms"] = extract_rooms(title_s, desc_s)
                    it["land_sotok"] = extract_land_sotok(title_s, desc_s)
                    it["tags"] = tags
                    it["days_on_market"] = parse_days_on_market(it.get("elapsed_time") or "")
                    it["normalized_price"] = normalize_price_usd_tmt(
                        it.get("effective_price"),
                        subcategory_id=radar.get("subcategory_id"),
                        usd_to_tmt_rate=usd_rate,
                        area_m2=it.get("area_m2"),
                        text_hint=f"{title_s} {desc_s}",
                    )
                    deal_pct = None
                    if it.get("price_per_m2") and median_stats.get("median_price_per_m2"):
                        pct = round(((it["price_per_m2"] - median_stats["median_price_per_m2"]) / median_stats["median_price_per_m2"]) * 100.0, 1)
                        if -65.0 <= pct <= 150.0:
                            deal_pct = pct
                    elif it.get("effective_price") and median_stats.get("median_price"):
                        pct = round(((it["effective_price"] - median_stats["median_price"]) / median_stats["median_price"]) * 100.0, 1)
                        if -65.0 <= pct <= 150.0:
                            deal_pct = pct
                    it["deal_vs_median_pct"] = deal_pct
                    opp = self.db.compute_opportunity_score(it)
                    it["opportunity_score"] = opp["score"]
                    it["opportunity_grade"] = opp["grade"]

                    # 1. Cross-radar dedup: never alert the same listing twice across overlapping radars
                    if self.db.was_listing_ever_notified(it["id"]):
                        return False
                    # 2. Noise filters (VIP & risky ipoteka/pod-snos)
                    if skip_vip and it.get("is_vip"):
                        return False
                    if skip_risks and (tags.get("is_ipoteka") or tags.get("is_demolition")):
                        return False
                    # 3. Alert quality mode gate
                    if alert_mode == "all":
                        return True
                    if alert_mode == "deals":
                        return (opp["score"] >= 76) or (deal_pct is not None and deal_pct <= -10.0)
                    # Default "smart": high score, strong discount, or clean match in priority district (30 mkr)
                    is_prio = bool(prio_dist and dist and dist.lower() == prio_dist)
                    return (
                        opp["score"] >= min_score
                        or (deal_pct is not None and deal_pct <= -8.0)
                        or (is_prio and opp["score"] >= 52)
                    )

                worthy_new = [it for it in new_match_items if _enrich_and_check_worthy(it)]
                worthy_drops = []
                for it, dinfo in price_drop_events:
                    tags = extract_listing_tags(it.get("title") or "", it.get("description") or "")
                    if skip_risks and (tags.get("is_ipoteka") or tags.get("is_demolition")):
                        continue
                    worthy_drops.append((it, dinfo))

                alerts_sent = 0
                with self.db.batch_writes():
                    if quiet_now:
                        for item in worthy_new:
                            self.db.enqueue_notification(
                                "NEW_LISTING",
                                radar_id,
                                item["id"],
                                {"radar_name": radar["name"], "item": item},
                            )
                        for item, drop_info in worthy_drops:
                            self.db.enqueue_notification(
                                "PRICE_DROP",
                                radar_id,
                                item["id"],
                                {"radar_name": radar["name"], "item": item, "drop": drop_info},
                            )
                    else:
                        # Bundle 2+ worthy new listings into ONE clean Telegram card (zero buzz spam!)
                        if bundle_multi and len(worthy_new) >= 2:
                            try:
                                sent = await self.notifier.send_bundled_new_listings_alert(
                                    radar["name"], worthy_new
                                )
                                if sent:
                                    alerts_sent += 1
                                    for it in worthy_new:
                                        self.db.mark_match_notified(radar_id, it["id"])
                            except Exception as exc:
                                logger.warning("Telegram bundled alert failed: %s", exc)
                        else:
                            for item in worthy_new[:5]:
                                try:
                                    sent = await self.notifier.send_new_listing_alert(
                                        radar["name"], item, median_stats=median_stats
                                    )
                                    if sent:
                                        alerts_sent += 1
                                        self.db.mark_match_notified(radar_id, item["id"])
                                except Exception as exc:
                                    logger.warning("Telegram new listing alert failed: %s", exc)

                        for item, drop_info in worthy_drops[:5]:
                            try:
                                sent = await self.notifier.send_price_drop_alert(
                                    radar["name"], item, drop_info
                                )
                                if sent:
                                    alerts_sent += 1
                            except Exception as exc:
                                logger.warning("Telegram price drop alert failed: %s", exc)

                return {
                    "radar_id": radar_id,
                    "radar_name": radar["name"],
                    "status": "ok",
                    "baseline_seeded": is_first_baseline,
                    "total_count": total_count,
                    "items_fetched": len(filtered_items),
                    "new_matches": len(new_match_items),
                    "worthy_alerts": len(worthy_new) + len(worthy_drops),
                    "alerts_sent": alerts_sent,
                    "price_drops": len(price_drop_events),
                    "queued_for_digest": quiet_now and (len(worthy_new) + len(worthy_drops) > 0),
                    "duration_ms": duration_ms,
                    "radar": updated_radar,
                }

            except Exception as exc:
                duration_ms = int((time.perf_counter() - started) * 1000)
                err_msg = str(exc)
                logger.warning("Scan failed for radar %s (%s): %s", radar_id, radar["name"], err_msg)
                updated_radar = self.db.mark_radar_scan_result(
                    radar_id,
                    duration_ms=duration_ms,
                    status="error",
                    error_message=err_msg,
                )
                threshold = int(settings.get("health_alert_threshold") or 5)
                if (
                    updated_radar["consecutive_failures"] >= threshold
                    and not updated_radar["health_alert_sent"]
                ):
                    try:
                        sent = await self.notifier.send_health_alert(
                            radar["name"],
                            updated_radar["consecutive_failures"],
                            err_msg,
                        )
                        if sent:
                            self.db.set_health_alert_sent(radar_id, True)
                    except Exception:
                        pass

                return {
                    "radar_id": radar_id,
                    "radar_name": radar["name"],
                    "status": "error",
                    "error": err_msg,
                    "duration_ms": duration_ms,
                    "radar": updated_radar,
                }

    async def handle_telegram_command(self, text: str) -> Optional[str]:
        parts = text.strip().split()
        cmd = parts[0].lower().split("@")[0]

        if cmd in ("/start", "/help"):
            return (
                "📡 <b>TmCars Real Estate Radar Commands</b>\n"
                "• <code>/status</code> — scanner health & quiet hours\n"
                "• <code>/radars</code> — list your radars\n"
                "• <code>/pulse</code> — market median & district $/m² pulse\n"
                "• <code>/deals</code> — top 5 underpriced deals right now\n"
                "• <code>/alerts [smart|deals|all]</code> — control Telegram alert quality\n"
                "• <code>/scan</code> — trigger scan of all active radars\n"
                "• <code>/pause &lt;id&gt;</code> — pause a radar\n"
                "• <code>/resume &lt;id&gt;</code> — resume a radar\n"
                "• <code>/digest</code> — flush queued DND notifications now"
            )

        if cmd == "/pulse":
            pulse = self.db.get_market_pulse()
            s = pulse["summary"]
            if s["total_listings"] == 0:
                dash = PUBLIC_APP_URL or "your web dashboard"
                return f"📊 No tracked listings yet. Create a radar in {dash} first!"
            med_usd = f"${s['median_usd']:,}" if s["median_usd"] else "—"
            med_ppm2 = f"${s['median_usd_per_m2']:,.0f}/m²" if s["median_usd_per_m2"] else "—"
            lines = [
                "📊 <b>TmCars Market Pulse</b>",
                f"• Tracked ads: <b>{s['total_listings']}</b> ({s['priced_listings']} priced)",
                f"• Median price: <b>{med_usd}</b> • Median/m²: <b>{med_ppm2}</b>",
                f"• Hot deals: <b>{s['hot_deals_count']}</b> • Price drops: <b>{s['price_drops_count']}</b>",
            ]
            top_d = [d for d in pulse["districts"] if d["median_usd_per_m2"]][:5]
            if top_d:
                lines.append("\n🏙️ <b>Top Value Districts ($/m²):</b>")
                for d in top_d:
                    lines.append(f"• {d['district']}: <b>${d['median_usd_per_m2']:,.0f}/m²</b> ({d['count']} ads)")
            return "\n".join(lines)

        if cmd == "/deals":
            pulse = self.db.get_market_pulse()
            deals = pulse["top_deals"][:5]
            if not deals:
                return "No below-median deals detected yet (need at least 5 priced listings per radar)."
            lines = ["🏆 <b>Top 5 Below-Median Deals</b>"]
            for it in deals:
                np = it.get("normalized_price") or {}
                p_str = f"${np['usd']:,}" if np.get("usd") else str(it.get("effective_price") or "—")
                pct = abs(float(it["deal_vs_median_pct"]))
                lines.append(
                    f"• <a href=\"{it['full_url']}\">{it['title'][:52]}</a> — "
                    f"<b>{p_str}</b> (💚 -{pct:.1f}%)"
                )
            return "\n".join(lines)

        if cmd == "/status":
            radars = self.db.list_radars()
            active = sum(1 for r in radars if r["enabled"])
            settings = self.db.get_settings()
            quiet = is_in_quiet_hours(settings)
            queued = len(self.db.get_unsent_notifications())
            return (
                f"📡 <b>Radar Status</b>\n"
                f"• Active radars: <b>{active} / {len(radars)}</b>\n"
                f"• Quiet Hours (DND): <b>{'ON (sleeping)' if quiet else 'OFF (live alerts)'}</b> "
                f"({settings.get('dnd_start')}–{settings.get('dnd_end')} {settings.get('timezone')})\n"
                f"• Queued for digest: <b>{queued}</b>"
            )

        if cmd == "/radars":
            radars = self.db.list_radars()
            if not radars:
                return "No radars created yet. Open your Web Dashboard to create one!"
            lines = ["📋 <b>Your Radars</b>"]
            for r in radars:
                st = "🟢" if r["enabled"] else "⏸"
                tc = r.get("last_total_count")
                tc_str = f"{tc} on TmCars" if tc is not None else "not scanned yet"
                lines.append(f"{st} <b>#{r['id']}</b> {r['name']} — {tc_str} ({r['new_total']} new)")
            return "\n".join(lines)

        if cmd == "/scan":
            results = await self.scan_all_enabled()
            if not results:
                return "No enabled radars to scan."
            lines = ["🔄 <b>Manual Scan Complete</b>"]
            for res in results:
                if res["status"] == "ok":
                    note = "baseline armed" if res["baseline_seeded"] else f"{res['new_matches']} new, {res['price_drops']} drops"
                    lines.append(f"• {res['radar_name']}: {note} ({res['duration_ms']}ms)")
                else:
                    lines.append(f"• {res['radar_name']}: ❌ {res.get('error', 'error')[:80]}")
            return "\n".join(lines)

        if cmd in ("/pause", "/resume") and len(parts) >= 2 and parts[1].isdigit():
            rid = int(parts[1])
            enable = cmd == "/resume"
            updated = self.db.update_radar(rid, enabled=enable)
            if not updated:
                return f"Radar #{rid} not found."
            return f"{'▶️ Resumed' if enable else '⏸ Paused'} radar <b>#{rid} {updated['name']}</b>."

        if cmd == "/alerts":
            if len(parts) >= 2 and parts[1].lower() in ("smart", "deals", "all"):
                mode = parts[1].lower()
                self.db.update_settings({"alert_mode": mode})
                labels = {
                    "smart": "🎯 Smart Deals + Priority Area (30 mkr)",
                    "deals": "🔥 A+ Bargains & Price Drops Only",
                    "all": "📢 All New Matches (Bundled)",
                }
                return f"✅ Telegram alert mode set to: <b>{labels[mode]}</b>"
            s = self.db.get_settings()
            return (
                "🎛️ <b>Telegram Alert Quality Filter</b>\n"
                f"• Mode: <b>{s.get('alert_mode', 'smart')}</b>\n"
                f"• Min Score: <b>⚡ {s.get('alert_min_score', '70')}+</b>\n"
                f"• Priority Area: <b>📍 {s.get('alert_priority_district', '30 mkr')}</b>\n"
                f"• Bundle 2+ into 1 msg: <b>{s.get('alert_bundle_multi', 'true')}</b>\n"
                f"• Skip VIP: <b>{s.get('alert_skip_vip', 'true')}</b> · Skip Risks: <b>{s.get('alert_skip_risks', 'true')}</b>\n\n"
                "Switch anytime:\n"
                "<code>/alerts smart</code> • <code>/alerts deals</code> • <code>/alerts all</code>"
            )

        if cmd == "/digest":
            count = await self.flush_morning_digest_if_ready(force=True)
            return f"Sent digest ({count} events)." if count else "No queued notifications."

        return None
