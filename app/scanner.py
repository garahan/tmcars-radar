from __future__ import annotations

import asyncio
import logging
import random
import statistics
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None  # type: ignore

from app.config import REAL_ESTATE_SALE_SUBCAT_ID
from app.db import Database
from app.extractor import (
    compute_negotiation_power,
    decode_listing_intel,
    extract_district,
    extract_floor_pair,
    extract_land_sotok,
    extract_listing_tags,
    extract_rooms,
    normalize_price_usd_tmt,
    parse_days_on_market,
)
from app.photo_hash import fetch_and_hash_thumbnails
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
    def __init__(self, db: Database, notifier: TelegramNotifier, ai_advisor: Any = None) -> None:
        self.db = db
        self.notifier = notifier
        self.ai_advisor = ai_advisor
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
        deadline_mono: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        radars = self.db.list_radars()
        now = datetime.now(timezone.utc)
        results: List[Dict[str, Any]] = []
        for radar in radars:
            if not radar["enabled"]:
                continue
            if deadline_mono is not None and (deadline_mono - time.perf_counter()) < 14.0:
                logger.info("Cron time-budget guard reached; deferring remaining radars to next tick cleanly.")
                break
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
                try:
                    results.append(await self.scan_radar(radar["id"]))
                except Exception as exc:
                    logger.exception("Isolated radar scan failure for radar %s: %s", radar["id"], exc)
                    results.append(
                        {
                            "radar_id": radar["id"],
                            "radar_name": radar.get("name") or f"Radar {radar['id']}",
                            "status": "error",
                            "error": str(exc),
                        }
                    )
                # Polite spacing between radars so tmcars.info nginx never triggers burst Connection Refused
                if deadline_mono is None or (deadline_mono - time.perf_counter()) > 16.0:
                    await asyncio.sleep(random.uniform(2.2, 3.5))
        return results

    async def run_cron_tick(self, *, force: bool = False) -> Dict[str, Any]:
        """Serverless-friendly single tick with strict time-budget guard, fault isolation & daily housekeeping (max 1 Blob push!)."""
        t0 = time.perf_counter()
        # Stay well inside Vercel's 60s hard function limit so DB batch commit always completes cleanly
        deadline_mono = t0 + 44.0
        with self.db.batch_writes():
            scan_results = await self._tick_due_radars(
                force=force, jitter_grace_seconds=600, deadline_mono=deadline_mono
            )
            digest_sent = 0
            try:
                digest_sent = await self.flush_morning_digest_if_ready()
            except Exception as exc:
                logger.warning("Morning digest flush skipped: %s", exc)

            # Rolling daily 58-district census (only if time budget allows within 60s Vercel limit)
            census_batch = None
            if (time.perf_counter() - t0) < 18.0:
                try:
                    missing = self.db.get_districts_missing_today()
                    if missing:
                        census_batch = await self.run_rolling_census_batch(batch_size=6)
                except Exception as exc:
                    logger.warning("Rolling census batch skipped: %s", exc)

            # Opportunistically backfill perceptual photo hashes for any older unhashed listings
            photo_backfill = None
            if (time.perf_counter() - t0) < 24.0:
                try:
                    if self.db.count_listings_missing_image_hash() > 0:
                        photo_backfill = await self.backfill_photo_hashes(limit=25)
                except Exception as exc:
                    logger.debug("Cron photo backfill skipped: %s", exc)

            weekly_macro_sent = False
            if (time.perf_counter() - t0) < 34.0:
                try:
                    weekly_macro_sent = await self.send_weekly_macro_if_due(force=False)
                except Exception as exc:
                    logger.debug("Weekly macro check skipped: %s", exc)

            # Automatic daily DB housekeeping (prunes old scan logs, sent queue & expired cache so DB never bloats!)
            housekeeping = None
            if (time.perf_counter() - t0) < 40.0:
                try:
                    housekeeping = self.db.run_housekeeping_if_due()
                except Exception as exc:
                    logger.debug("Daily housekeeping skipped: %s", exc)

        return {
            "scanned_count": len(scan_results),
            "digest_sent": digest_sent,
            "weekly_macro_sent": weekly_macro_sent,
            "census_batch": census_batch,
            "photo_backfill": photo_backfill,
            "housekeeping": housekeeping,
            "elapsed_ms": int((time.perf_counter() - t0) * 1000),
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

    async def run_rolling_census_batch(self, *, batch_size: int = 10) -> Dict[str, Any]:
        """
        Refresh up to `batch_size` Ashgabat districts not yet snapshotted today (UTC)
        using IQR-trimmed, ipoteka-cleaned sale medians, storing into `district_snapshots`.
        """
        missing = self.db.get_districts_missing_today()
        if not missing:
            return {
                "updated": 0,
                "remaining": 0,
                "errors": 0,
                "census_status": self.db.get_census_status(),
            }
        batch = missing[: max(1, min(int(batch_size), 20))]
        settings = self.db.get_settings()
        try:
            usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
        except ValueError:
            usd_rate = 19.5

        rows_to_save: List[Dict[str, Any]] = []
        errors = 0
        for target in batch:
            sid = target["sub_city_id"]
            url = (
                "https://tmcars.info/others/all/nedvijimost/prodaja-kvartir-i-domov"
                f"?city=AG&subCityIds={sid}"
            )
            try:
                feed = await fetch_tmcars_feed(
                    url,
                    subcategory_id=REAL_ESTATE_SALE_SUBCAT_ID,
                    timeout_seconds=12.0,
                    max_retries=1,
                )
                items = feed.get("items") or []
                total_on_tmcars = int(feed.get("total_count") or len(items))
                clean_usd: List[int] = []
                clean_ppm2: List[float] = []
                owner_cnt = 0
                dom_vals: List[int] = []
                for it in items:
                    title_s = it.get("title") or ""
                    desc_s = it.get("description") or ""
                    tags = extract_listing_tags(title_s, desc_s)
                    if tags.get("is_owner_text"):
                        owner_cnt += 1
                    dom = parse_days_on_market(it.get("elapsed_time") or "")
                    if dom is not None:
                        dom_vals.append(dom)
                    np_info = normalize_price_usd_tmt(
                        it.get("effective_price"),
                        subcategory_id=REAL_ESTATE_SALE_SUBCAT_ID,
                        usd_to_tmt_rate=usd_rate,
                        area_m2=it.get("area_m2"),
                        text_hint=f"{title_s} {desc_s}",
                    )
                    usd = np_info.get("usd")
                    if not usd or usd < 8_000 or usd > 1_500_000:
                        continue
                    if tags.get("is_ipoteka") and usd < 38_000:
                        continue
                    clean_usd.append(int(usd))
                    ppm2 = np_info.get("usd_per_m2")
                    if ppm2 and 280.0 <= float(ppm2) <= 4200.0:
                        clean_ppm2.append(float(ppm2))

                # IQR trimming for outlier resistance
                if len(clean_usd) >= 6:
                    s_u = sorted(clean_usd)
                    q1 = s_u[len(s_u) // 4]
                    q3 = s_u[(len(s_u) * 3) // 4]
                    iqr = max(5_000, q3 - q1)
                    lo, hi = q1 - 2.2 * iqr, q3 + 2.2 * iqr
                    trimmed = [x for x in s_u if lo <= x <= hi]
                    if len(trimmed) >= 3:
                        clean_usd = trimmed

                med_usd = int(round(statistics.median(clean_usd))) if clean_usd else None
                s_u = sorted(clean_usd)
                p25 = s_u[len(s_u) // 4] if len(s_u) >= 4 else (s_u[0] if s_u else None)
                p75 = s_u[(len(s_u) * 3) // 4] if len(s_u) >= 4 else (s_u[-1] if s_u else None)
                med_ppm2 = round(statistics.median(clean_ppm2), 1) if clean_ppm2 else None
                b40 = (
                    round((sum(1 for x in clean_usd if 40_000 <= x <= 55_000) / len(clean_usd)) * 100.0, 1)
                    if clean_usd
                    else 0.0
                )
                rows_to_save.append(
                    {
                        "district": target["district"],
                        "zone": target["zone"],
                        "sub_city_id": sid,
                        "total_on_tmcars": total_on_tmcars,
                        "sample_size": len(items),
                        "median_usd": med_usd,
                        "p25_usd": p25,
                        "p75_usd": p75,
                        "median_ppm2_usd": med_ppm2,
                        "budget_40_55_pct": b40,
                        "owner_pct": round((owner_cnt / len(items)) * 100.0, 1) if items else 0.0,
                        "avg_days_on_market": round(statistics.mean(dom_vals), 1) if dom_vals else None,
                    }
                )
            except Exception as exc:
                errors += 1
                logger.debug("Census fetch failed for %s: %s", target["district"], exc)
            await asyncio.sleep(0.45)

        updated = 0
        if rows_to_save:
            with self.db.batch_writes():
                updated = self.db.upsert_district_snapshots(rows_to_save)

        status = self.db.get_census_status()
        remaining = max(0, status["districts_total"] - status["districts_updated_today"])
        return {
            "updated": updated,
            "remaining": remaining,
            "errors": errors,
            "census_status": status,
        }

    def format_weekly_macro_message(self) -> str:
        m = self.db.get_weekly_macro_summary()
        med_s = f"${m['city_median_usd']:,}" if m.get("city_median_usd") else "—"
        ppm2_s = f"${m['city_median_ppm2']:,.0f}/m²" if m.get("city_median_ppm2") else "—"
        cs = m.get("census_status") or {}
        lines = [
            "📈 <b>Ashgabat Real Estate Macro Briefing</b>",
            f"• Tracked districts: <b>{m['districts_tracked']}</b> ({cs.get('history_days', 1)}d history)",
            f"• City median: <b>{med_s}</b> · <b>{ppm2_s}</b>",
        ]
        m30 = m.get("mkr30")
        if m30 and m30.get("median_usd"):
            chg = m30.get("price_change_pct")
            chg_s = f" ({chg:+.1f}%)" if chg is not None else ""
            lines.append(
                f"• 30 mkr: <b>${m30['median_usd']:,}</b>{chg_s} · "
                f"{m30.get('budget_40_55_pct', 0):.0f}% in $40k–$55k"
            )
        cooling = m.get("cooling_districts") or []
        if cooling:
            lines.append("\n📉 <b>Cooling Districts (Buyer Leverage):</b>")
            for d in cooling[:4]:
                lines.append(f"• {d['district']}: <b>${d['median_usd']:,}</b> ({d['price_change_pct']:+.1f}%)")
        bargains = m.get("top_avm_bargains") or []
        if bargains:
            lines.append("\n💎 <b>Top Fair-Value Bargains:</b>")
            for b in bargains[:3]:
                u = (b.get("normalized_price") or {}).get("usd")
                fv = b.get("fair_value") or {}
                lines.append(
                    f"• <a href=\"{b['full_url']}\">{str(b.get('title') or '')[:46]}</a> — "
                    f"<b>${u:,}</b> vs fair ${fv.get('fair_usd', 0):,} ({fv.get('diff_pct', 0):+.1f}%)"
                )
        lines.append(
            f"\n🤝 Sitting 21+ days: <b>{m.get('sitting_21d_count', 0)}</b> · "
            f"Duplicate clusters: <b>{m.get('duplicate_clusters_count', 0)}</b>"
        )
        return "\n".join(lines)

    async def send_weekly_macro_if_due(self, *, force: bool = False) -> bool:
        settings = self.db.get_settings()
        if not self.notifier.is_configured():
            return False
        if not force:
            if settings.get("weekly_macro_enabled", "true") != "true":
                return False
            if is_in_quiet_hours(settings):
                return False
            now_utc = datetime.now(timezone.utc)
            # Sunday (weekday == 6) morning
            if now_utc.weekday() != 6:
                return False
            today_str = now_utc.date().isoformat()
            if settings.get("weekly_macro_last_sent") == today_str:
                return False
        msg = self.format_weekly_macro_message()
        if self.ai_advisor is not None:
            try:
                note = await self.ai_advisor.generate_weekly_market_note(self.db.get_weekly_macro_summary(), lang="ru")
                if note:
                    msg += f"\n\n✨ <b>AI Analyst Note:</b>\n{note}"
            except Exception:
                pass
        sent = await self.notifier.send_text(msg)
        if sent:
            self.db.update_settings({"weekly_macro_last_sent": datetime.now(timezone.utc).date().isoformat()})
        return sent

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

    async def backfill_photo_hashes(self, *, limit: int = 40) -> Dict[str, Any]:
        """Fingerprint up to `limit` tracked listings missing perceptual dHash (for Same-Photo Different-Price detection)."""
        missing = self.db.get_listings_missing_image_hash(limit=max(1, min(int(limit), 80)))
        if not missing:
            return {"hashed": 0, "remaining": 0}
        hashes = await fetch_and_hash_thumbnails(missing, max_concurrent=10, timeout_seconds=4.5)
        updated = 0
        if hashes:
            updated = self.db.update_listing_image_hashes(hashes)
        remaining = self.db.count_listings_missing_image_hash()
        return {"hashed": updated, "attempted": len(missing), "remaining": remaining}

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

                # Perceptually hash thumbnails for any newly discovered listings (zero extra Blob writes!)
                new_photo_hashes: Dict[int, str] = {}
                try:
                    already_hashed = self.db.get_hashed_listing_ids([int(it["id"]) for it in filtered_items])
                    to_hash = [
                        it for it in filtered_items
                        if int(it["id"]) not in already_hashed and it.get("image_url")
                    ][:25]
                    if to_hash:
                        new_photo_hashes = await fetch_and_hash_thumbnails(to_hash, max_concurrent=8, timeout_seconds=4.0)
                except Exception as ph_exc:
                    logger.debug("Photo hashing skipped for radar #%d: %s", radar_id, ph_exc)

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
                    if new_photo_hashes:
                        self.db.update_listing_image_hashes(new_photo_hashes)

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

                # Smart Quality Gate + Cross-Radar & Same-Photo Dedup + Ideal Match Sniper:
                # Never duplicate-buzz across overlapping radars or agency re-posted photos,
                # skip low-quality noise/VIP/risks, and in `sniper` mode ONLY instant-buzz
                # Ideal Matches (3r · $45k-$55k · Center/30mkr/Mir) while digesting near matches!
                alert_mode = (settings.get("alert_mode") or "smart").strip().lower()
                try:
                    min_score = int(settings.get("alert_min_score") or 70)
                except ValueError:
                    min_score = 70
                try:
                    max_per_scan = max(1, min(10, int(settings.get("alert_max_per_scan") or 2)))
                except ValueError:
                    max_per_scan = 2
                skip_vip = (settings.get("alert_skip_vip") or "true").lower() == "true"
                skip_risks = (settings.get("alert_skip_risks") or "true").lower() == "true"
                prio_dist = (settings.get("alert_priority_district") or "30 mkr").strip().lower()
                bundle_multi = (settings.get("alert_bundle_multi") or "true").lower() == "true"

                def _classify_alert_tier(it: Dict[str, Any]) -> str:
                    """Return 'instant' | 'digest' | 'skip'."""
                    title_s = it.get("title") or ""
                    desc_s = it.get("description") or ""
                    dist = extract_district(title_s, desc_s, it.get("city_name") or "")
                    tags = extract_listing_tags(title_s, desc_s)
                    fl_num, fl_tot = extract_floor_pair(title_s, desc_s)
                    it["district"] = dist
                    it["rooms"] = extract_rooms(title_s, desc_s)
                    it["floor"] = fl_num
                    it["total_floors"] = fl_tot
                    it["land_sotok"] = extract_land_sotok(title_s, desc_s)
                    it["property_type"] = tags["property_type"]
                    it["tags"] = tags
                    it["days_on_market"] = parse_days_on_market(it.get("elapsed_time") or "")
                    it["normalized_price"] = normalize_price_usd_tmt(
                        it.get("effective_price"),
                        subcategory_id=radar.get("subcategory_id"),
                        usd_to_tmt_rate=usd_rate,
                        area_m2=it.get("area_m2"),
                        text_hint=f"{title_s} {desc_s}",
                    )
                    it["listing_intel"] = decode_listing_intel(
                        title_s,
                        desc_s,
                        floor=fl_num,
                        total_floors=fl_tot,
                        rooms=it["rooms"],
                        area_m2=it.get("area_m2"),
                        property_type=tags["property_type"],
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
                    fv = self.db.compute_fair_value(it)
                    it["fair_value"] = fv
                    usd_v = (it.get("normalized_price") or {}).get("usd")
                    it["negotiation"] = compute_negotiation_power(
                        usd=usd_v,
                        days_on_market=it.get("days_on_market"),
                        is_urgent=bool(tags.get("is_urgent")),
                        is_owner_text=bool(tags.get("is_owner_text")),
                        fair_diff_pct=fv.get("diff_pct") if fv else deal_pct,
                    )
                    ideal = self.db.evaluate_ideal_match(it, settings)
                    it["ideal_match"] = ideal

                    # 1. Cross-radar dedup & Same-Photo dedup (blocks agency photo re-post spam!)
                    if self.db.was_listing_ever_notified(it["id"]):
                        return "skip"
                    img_h = new_photo_hashes.get(int(it["id"]))
                    if img_h and self.db.was_photo_ever_notified(img_h, current_usd=usd_v):
                        return "skip"

                    # 2. Noise filters (VIP & risky ipoteka/pod-snos)
                    if skip_vip and it.get("is_vip"):
                        return "skip"
                    if skip_risks and (tags.get("is_ipoteka") or tags.get("is_demolition")):
                        return "skip"

                    # 3. Alert quality mode gate
                    if alert_mode == "all":
                        return "instant"
                    if alert_mode == "sniper":
                        # Zero-spam Ideal Match Sniper:
                        # - Perfect match (3r · $45k-$55k · Center/30mkr/Mir) OR extreme target-area bargain -> INSTANT BUZZ!
                        # - Near match -> quiet digest (zero phone buzz!)
                        # - Everything else -> dashboard only!
                        if ideal["tier"] == "perfect":
                            return "instant"
                        if (
                            ideal["area_match"]
                            and ideal["rooms_match"]
                            and ideal["budget_match"]
                            and not ideal.get("blockers")
                            and (
                                opp["score"] >= 82
                                or (fv and fv.get("diff_pct") is not None and float(fv["diff_pct"]) <= -15.0)
                            )
                        ):
                            return "instant"
                        if ideal["tier"] == "near":
                            return "digest"
                        return "skip"
                    if alert_mode == "deals":
                        return "instant" if ((opp["score"] >= 76) or (deal_pct is not None and deal_pct <= -10.0)) else "skip"
                    # Default "smart": high score, strong discount, or clean match in priority district (30 mkr)
                    is_prio = bool(prio_dist and dist and dist.lower() == prio_dist)
                    worthy = (
                        ideal["tier"] == "perfect"
                        or opp["score"] >= min_score
                        or (deal_pct is not None and deal_pct <= -8.0)
                        or (is_prio and opp["score"] >= 52)
                    )
                    return "instant" if worthy else "skip"

                worthy_new: List[Dict[str, Any]] = []
                digest_only_new: List[Dict[str, Any]] = []
                for it in new_match_items:
                    tier_res = _classify_alert_tier(it)
                    if tier_res == "instant":
                        worthy_new.append(it)
                    elif tier_res == "digest":
                        digest_only_new.append(it)

                # Prioritize highest-fit / highest-score deals first when capping instant buzzes
                worthy_new.sort(
                    key=lambda x: (
                        0 if (x.get("ideal_match") or {}).get("tier") == "perfect" else 1,
                        -int((x.get("ideal_match") or {}).get("fit_score") or 0),
                        -int(x.get("opportunity_score") or 0),
                    )
                )

                worthy_drops = []
                for it, dinfo in price_drop_events:
                    tags = extract_listing_tags(it.get("title") or "", it.get("description") or "")
                    if skip_risks and (tags.get("is_ipoteka") or tags.get("is_demolition")):
                        continue
                    worthy_drops.append((it, dinfo))

                alerts_sent = 0
                with self.db.batch_writes():
                    # Near-matches in sniper mode go silently into the Digest queue (never buzz immediately)
                    for item in digest_only_new[:8]:
                        self.db.enqueue_notification(
                            "NEW_LISTING",
                            radar_id,
                            item["id"],
                            {"radar_name": radar["name"], "item": item},
                        )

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
                            for item in worthy_new[:max_per_scan]:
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
                "• <code>/macro</code> — weekly Ashgabat trend & fair-value briefing\n"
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
                return "📊 No tracked listings yet. Create a radar in your dashboard first!"
            med_usd = f"${s['median_usd']:,}" if s["median_usd"] else "—"
            med_ppm2 = f"${s['median_usd_per_m2']:,.0f}/m²" if s["median_usd_per_m2"] else "—"
            lines = [
                "📊 <b>TmCars Market Pulse</b>",
                f"• Tracked ads: <b>{s['total_listings']}</b> ({s['priced_listings']} priced)",
                f"• Median price: <b>{med_usd}</b> • Median/m²: <b>{med_ppm2}</b>",
                f"• Hot deals: <b>{s['hot_deals_count']}</b> • Same-photo price gaps: <b>{s.get('same_photo_conflicts_count', 0)}</b>",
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
            if len(parts) >= 2 and parts[1].lower() in ("sniper", "smart", "deals", "all"):
                mode = parts[1].lower()
                self.db.update_settings({"alert_mode": mode})
                labels = {
                    "sniper": "🎯 Ideal Match Sniper (Zero Spam — 3r $45k–$55k Center/30mkr/Mir)",
                    "smart": "⚡ Smart Deals + Priority Area (30 mkr)",
                    "deals": "🔥 A+ Bargains Only",
                    "all": "📢 All New Matches (Bundled)",
                }
                return f"✅ Telegram alert mode set to: <b>{labels[mode]}</b>"
            s = self.db.get_settings()
            return (
                "🎛️ <b>Telegram Alert Quality Filter</b>\n"
                f"• Mode: <b>{s.get('alert_mode', 'sniper')}</b>\n"
                f"• 🎯 Ideal Match: <b>{s.get('ideal_rooms', '3')}r</b> · "
                f"<b>${int(float(s.get('ideal_min_usd', 45000))):,}–${int(float(s.get('ideal_max_usd', 55000))):,}</b> · "
                f"<b>{s.get('ideal_areas', '30 mkr,center,mir')}</b>\n"
                f"• Min Score: <b>⚡ {s.get('alert_min_score', '70')}+</b> · Max/scan: <b>{s.get('alert_max_per_scan', '2')}</b>\n"
                f"• Bundle 2+ into 1 msg: <b>{s.get('alert_bundle_multi', 'true')}</b>\n"
                f"• Skip VIP: <b>{s.get('alert_skip_vip', 'true')}</b> · Skip Risks: <b>{s.get('alert_skip_risks', 'true')}</b>\n\n"
                "Switch anytime:\n"
                "<code>/alerts sniper</code> • <code>/alerts smart</code> • <code>/alerts deals</code>"
            )

        if cmd == "/ideal":
            s = self.db.get_settings()
            matches = self.db.list_matches(include_baseline=True, status_filter="all", limit=200)
            perfect = [m for m in matches if (m.get("ideal_match") or {}).get("tier") == "perfect"]
            near = [m for m in matches if (m.get("ideal_match") or {}).get("tier") == "near"]
            lines = [
                f"🎯 <b>Your Ideal Match Target:</b> {s.get('ideal_rooms', '3')}r · "
                f"${int(float(s.get('ideal_min_usd', 45000))):,}–${int(float(s.get('ideal_max_usd', 55000))):,} · "
                f"{s.get('ideal_areas', '30 mkr,center,mir')}",
                f"• Perfect matches right now: <b>{len(perfect)}</b> · Near matches: <b>{len(near)}</b>",
            ]
            for it in (perfect or near)[:5]:
                u = (it.get("normalized_price") or {}).get("usd")
                p_s = f"${u:,}" if u else "Call"
                tag = "🎯" if (it.get("ideal_match") or {}).get("tier") == "perfect" else "👀"
                lines.append(
                    f"{tag} <b>{p_s}</b> · 📍{it.get('district') or '—'} · "
                    f"<a href=\"{it['full_url']}\">{str(it.get('title') or '')[:48]}</a>"
                )
            return "\n".join(lines)

        if cmd == "/macro":
            msg = self.format_weekly_macro_message()
            if self.ai_advisor is not None:
                try:
                    note = await self.ai_advisor.generate_weekly_market_note(self.db.get_weekly_macro_summary(), lang="ru")
                    if note:
                        msg += f"\n\n✨ <b>AI Analyst Note:</b>\n{note}"
                except Exception:
                    pass
            return msg

        if cmd == "/digest":
            count = await self.flush_morning_digest_if_ready(force=True)
            return f"Sent digest ({count} events)." if count else "No queued notifications."

        return None
