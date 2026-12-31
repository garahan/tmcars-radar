from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from app.config import REAL_ESTATE_RENT_SUBCAT_ID, REAL_ESTATE_SALE_SUBCAT_ID, get_catalog
from app.db import Database
from app.extractor import (
    compute_price_per_m2,
    extract_area_m2,
    extract_district,
    extract_land_sotok,
    extract_listing_tags,
    extract_price_from_text,
    extract_rooms,
    normalize_price_usd_tmt,
    normalize_sale_shorthand_price,
    parse_days_on_market,
)
from app.scanner import RadarScanner, is_in_quiet_hours
from app.telegram_notifier import TelegramNotifier
from app.url_builder import build_shorthand_price_url, build_tmcars_url, passes_local_filters


def test_catalog_enriches_rent_options():
    cat = get_catalog()
    subcats = {s["id"]: s for s in cat["realEstate"]["subCategories"]}
    assert len(subcats) == 7
    assert len(subcats[REAL_ESTATE_SALE_SUBCAT_ID]["options"]) == 8
    assert len(subcats[REAL_ESTATE_RENT_SUBCAT_ID]["options"]) == 7
    rent_codes = {o["code"] for o in subcats[REAL_ESTATE_RENT_SUBCAT_ID]["options"]}
    assert "swap" not in rent_codes
    assert {"emlakgornush", "otagsany", "gat", "meydany", "bgat", "rem", "lift"} == rent_codes


def test_url_builder_exact_tmcars_grammar():
    url = build_tmcars_url(
        REAL_ESTATE_SALE_SUBCAT_ID,
        {
            "city": "AG",
            "subCityIds": ["2497626296", "2497626297"],
            "opts": {"emlakgornush": ["kwartira", "elitka"], "otagsany": ["ks2", "ks3"]},
            "priceStart": 40000,
            "priceEnd": 95000,
            "businessAd": "false",
            "publishedDateRange": "4",
            "includePhoto": True,
            "includeUnpriced": False,
            "sort": "price",
            "order": "asc",
        },
    )
    assert url.startswith("https://tmcars.info/others/all/nedvijimost/prodaja-kvartir-i-domov?")
    assert "city=AG" in url
    assert "subCityIds=2497626296,2497626297" in url
    assert "opts.emlakgornush=kwartira,elitka" in url
    assert "opts.otagsany=ks2,ks3" in url
    assert "priceStart=40000" in url
    assert "priceEnd=95000" in url
    assert "businessAd=false" in url
    assert "publishedDateRange=4" in url
    assert "includePhoto=true" in url
    assert "sort=price&order=asc" in url


def test_blank_price_rescue_omits_remote_price_and_filters_locally():
    filters = {
        "city": "AG",
        "priceStart": 50000,
        "priceEnd": 90000,
        "includeUnpriced": True,
        "ignoreVip": True,
    }
    url = build_tmcars_url(REAL_ESTATE_SALE_SUBCAT_ID, filters)
    assert "priceStart" not in url
    assert "priceEnd" not in url

    # Unpriced listing passes!
    assert passes_local_filters({"effective_price": None, "is_vip": False}, filters) is True
    # In-range listing passes!
    assert passes_local_filters({"effective_price": 75000, "is_vip": False}, filters) is True
    # Out-of-range priced listing rejected!
    assert passes_local_filters({"effective_price": 120000, "is_vip": False}, filters) is False
    # VIP rejected when ignoreVip=True!
    assert passes_local_filters({"effective_price": 75000, "is_vip": True}, filters) is False


def test_extractors():
    assert extract_area_m2("Mir1 12/6et 3kom 93.2m²", "") == 93.2
    assert extract_area_m2("МИР 4", "2 ком 2 эт общ Пл 63 м") == 63.0
    assert extract_area_m2("Elitka 110 kv", "") == 110.0

    assert extract_price_from_text("Mir 2", "Baha 72 müň gowy oňuşyk bar") == 72000
    assert extract_price_from_text("Arenda", "6 000 manat ayyna") == 6000
    assert extract_price_from_text("Elitka", "Цена $85,000 торг") == 85000
    assert compute_price_per_m2(79500, 93.2) == 853.0


def test_quiet_hours_midnight_wrap():
    settings = {
        "dnd_enabled": "true",
        "dnd_start": "23:00",
        "dnd_end": "08:00",
        "timezone": "UTC",
    }
    assert is_in_quiet_hours(settings, datetime(2026, 12, 13, 23, 30, tzinfo=timezone.utc)) is True
    assert is_in_quiet_hours(settings, datetime(2026, 12, 14, 3, 15, tzinfo=timezone.utc)) is True
    assert is_in_quiet_hours(settings, datetime(2026, 12, 14, 8, 5, tzinfo=timezone.utc)) is False
    assert is_in_quiet_hours(settings, datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)) is False


def _mk_item(lid: int, price: int, title: str = "Apt", area: float = 80.0, vip: bool = False):
    return {
        "id": lid,
        "title": title,
        "href": f"/others/{lid}/apt",
        "full_url": f"https://tmcars.info/others/{lid}/apt",
        "image_url": None,
        "price": price,
        "parsed_price": None,
        "effective_price": price,
        "area_m2": area,
        "price_per_m2": compute_price_per_m2(price, area),
        "is_vip": vip,
        "description": "Nice flat",
        "elapsed_time": "şu wagt",
        "city_name": "Ашхабад",
    }


@pytest.mark.anyio
async def test_scanner_baseline_new_match_price_drop_and_median(tmp_path: Path):
    db = Database(tmp_path / "test.db")
    db.update_settings({"dnd_enabled": "false"})
    notifier = TelegramNotifier(db.get_settings)
    notifier.send_new_listing_alert = AsyncMock(return_value=True)  # type: ignore[method-assign]
    notifier.send_price_drop_alert = AsyncMock(return_value=True)  # type: ignore[method-assign]

    scanner = RadarScanner(db, notifier)
    radar = db.create_radar("Ashgabat Sale", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    # Scan 1 (Baseline): 5 listings -> silent baseline, 0 alerts
    feed1 = {
        "total_count": 5,
        "items": [
            _mk_item(101, 80000, "Apt 101", 80.0, vip=True),
            _mk_item(102, 82000, "Apt 102", 80.0),
            _mk_item(103, 84000, "Apt 103", 80.0),
            _mk_item(104, 86000, "Apt 104", 80.0),
            _mk_item(105, 88000, "Apt 105", 80.0),
        ],
        "filter_chips": [],
    }
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=feed1)):
        res1 = await scanner.scan_radar(radar["id"])

    assert res1["baseline_seeded"] is True
    assert res1["new_matches"] == 0
    assert notifier.send_new_listing_alert.await_count == 0

    # Scan 2: VIP 101 re-pinned (ignored!), 102 dropped price 82000 -> 74000, 106 is BRAND NEW at 68000
    feed2 = {
        "total_count": 6,
        "items": [
            _mk_item(101, 80000, "Apt 101", 80.0, vip=True),
            _mk_item(102, 74000, "Apt 102", 80.0),
            _mk_item(106, 68000, "Apt 106 Bargain", 80.0),
        ],
        "filter_chips": [],
    }
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=feed2)):
        res2 = await scanner.scan_radar(radar["id"])

    assert res2["baseline_seeded"] is False
    assert res2["new_matches"] == 1
    assert res2["price_drops"] == 1
    assert notifier.send_new_listing_alert.await_count == 1
    assert notifier.send_price_drop_alert.await_count == 1

    # Verify median deal calculation on match 106
    matches = db.list_matches(radar_id=radar["id"], include_baseline=False)
    assert len(matches) == 1
    assert matches[0]["id"] == 106
    assert matches[0]["deal_vs_median_pct"] is not None
    assert matches[0]["deal_vs_median_pct"] < -10.0

    # Verify price drop recorded in price_history for listing 102
    drops = db.list_matches(radar_id=radar["id"], include_baseline=True, price_drops_only=True)
    assert len(drops) == 1
    assert drops[0]["id"] == 102
    assert drops[0]["latest_price_drop"]["previous_price"] == 82000
    assert drops[0]["latest_price_drop"]["price"] == 74000


@pytest.mark.anyio
async def test_health_alert_and_recovery(tmp_path: Path):
    db = Database(tmp_path / "health.db")
    db.update_settings({"health_alert_threshold": "2", "dnd_enabled": "false"})
    notifier = TelegramNotifier(db.get_settings)
    notifier.send_health_alert = AsyncMock(return_value=True)  # type: ignore[method-assign]
    notifier.send_health_recovered = AsyncMock(return_value=True)  # type: ignore[method-assign]
    scanner = RadarScanner(db, notifier)
    radar = db.create_radar("Health Test", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(side_effect=RuntimeError("timeout"))):
        await scanner.scan_radar(radar["id"])
        assert notifier.send_health_alert.await_count == 0
        await scanner.scan_radar(radar["id"])
        assert notifier.send_health_alert.await_count == 1
        # 3rd failure should NOT spam again
        await scanner.scan_radar(radar["id"])
        assert notifier.send_health_alert.await_count == 1

    with patch(
        "app.scanner.fetch_tmcars_feed",
        new=AsyncMock(return_value={"total_count": 0, "items": [], "filter_chips": []}),
    ):
        await scanner.scan_radar(radar["id"])
    assert notifier.send_health_recovered.await_count == 1


def test_vercel_entrypoint_manifest_and_cron_tick():
    from fastapi.testclient import TestClient
    from api.index import app as vercel_app

    with TestClient(vercel_app) as client:
        assert client.get("/manifest.json").status_code == 200
        assert client.get("/static/icon.svg").status_code == 200
        auth = client.get("/api/auth/status")
        assert auth.status_code == 200 and auth.json()["authenticated"] is True
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["db_backend"] in ("sqlite", "postgres")
        cron_res = client.post("/api/cron/scan")
        assert cron_res.status_code == 200
        assert "scanned_count" in cron_res.json()
        pulse_res = client.get("/api/market-pulse")
        assert pulse_res.status_code == 200
        assert "summary" in pulse_res.json()
        assert "districts" in pulse_res.json()


def test_market_pulse_district_days_and_currency_normalizer(tmp_path: Path):
    assert extract_district("🇹🇲МИР 4 ул Московская", "", "Ашхабад") == "Mir 4 (Parahat 4)"
    assert extract_district("4 мкр 2 комн 1 этаж болгарка", "", "Ашхабад") == "4 mkr"
    assert extract_district("Nebit Gaz Elitka 3 etaj", "", "Ашхабад") == "Nebitgaz"
    assert extract_district("Безмеин Томатный 3 ком", "", "Ашхабад") == "Büzmeýin"

    now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    assert parse_days_on_market("şu wagt", now_utc=now) == 0
    assert parse_days_on_market("düýn", now_utc=now) == 1
    assert parse_days_on_market("01.12.2026", now_utc=now) == 12

    sale_usd = normalize_price_usd_tmt(74000, REAL_ESTATE_SALE_SUBCAT_ID, 19.5, 80.0)
    assert sale_usd["detected_currency"] == "USD" and sale_usd["usd"] == 74000 and sale_usd["usd_per_m2"] == 925.0
    sale_tmt = normalize_price_usd_tmt(1_560_000, REAL_ESTATE_SALE_SUBCAT_ID, 19.5, 80.0)
    assert sale_tmt["detected_currency"] == "TMT" and sale_tmt["usd"] == 80000
    rent_tmt = normalize_price_usd_tmt(6000, REAL_ESTATE_RENT_SUBCAT_ID, 20.0, 60.0)
    assert rent_tmt["detected_currency"] == "TMT" and rent_tmt["usd"] == 300

    db = Database(tmp_path / "pulse.db")
    radar = db.create_radar("Ashgabat Pulse", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})
    for idx, (title, price, area) in enumerate(
        [
            ("Mir 1 3kom 90m2", 70000, 90.0),
            ("Mir 1 2kom 70m2", 65000, 70.0),
            ("15-nji tapgyr elitka 120m2", 140000, 120.0),
            ("4 mkr 2kom 60m2", 52000, 60.0),
            ("Mir 4 3kom 85m2", 78000, 85.0),
            ("4 mkr super deal 65m2", 42000, 65.0),
        ],
        start=500,
    ):
        item = _mk_item(idx, price, title, area)
        item["elapsed_time"] = "01.12.2026"
        db.upsert_listing_and_check_price_drop(item)
        db.record_match(radar["id"], idx, is_baseline=True)

    pulse = db.get_market_pulse(radar_id=radar["id"])
    assert pulse["summary"]["total_listings"] == 6
    assert pulse["summary"]["median_usd"] is not None
    assert len(pulse["districts"]) >= 3
    assert len(pulse["top_deals"]) >= 1
    assert len(pulse["longest_on_market"]) == 6


def test_url_builder_omits_subcities_when_all_selected():
    cat = get_catalog()
    ag = next(r for r in cat["regions"] if r["code"] == "AG")
    all_ag_ids = [str(c["id"]) for c in ag["cities"]]

    url_all = build_tmcars_url(
        REAL_ESTATE_SALE_SUBCAT_ID,
        {"city": "AG", "subCityIds": all_ag_ids, "priceStart": 40000, "priceEnd": 55000},
    )
    assert "city=AG" in url_all
    assert "subCityIds=" not in url_all

    url_partial = build_tmcars_url(
        REAL_ESTATE_SALE_SUBCAT_ID,
        {"city": "AG", "subCityIds": all_ag_ids[:5], "priceStart": 40000, "priceEnd": 55000},
    )
    assert "subCityIds=" in url_partial


def test_ashgabat_zones_cover_all_catalog_districts():
    import re

    cat = get_catalog()
    ag = next(r for r in cat["regions"] if r["code"] == "AG")
    expected_ids = {str(c["id"]) for c in ag["cities"]}

    js_text = Path(__file__).resolve().parent.parent / "app" / "static" / "app.js"
    src = js_text.read_text(encoding="utf-8")
    m = re.search(r"const ASHGABAT_ZONES = \[(.*?)\];", src, re.DOTALL)
    assert m is not None, "ASHGABAT_ZONES constant missing from app.js"
    found_ids = re.findall(r'"(\d{8,12})"', m.group(1))
    assert len(found_ids) == len(set(found_ids)), "Duplicate subCityId in ASHGABAT_ZONES"
    assert set(found_ids) == expected_ids, (
        f"Missing: {expected_ids - set(found_ids)}, Extra: {set(found_ids) - expected_ids}"
    )


def test_tmcars_house_research_extractors_and_shorthand_rescue():
    # 1. Shorthand price normalization (Sale 10..999 -> *1000; Rent untouched)
    assert normalize_sale_shorthand_price(42, REAL_ESTATE_SALE_SUBCAT_ID) == (42000, True)
    assert normalize_sale_shorthand_price(54, REAL_ESTATE_SALE_SUBCAT_ID) == (54000, True)
    assert normalize_sale_shorthand_price(48000, REAL_ESTATE_SALE_SUBCAT_ID) == (48000, False)
    assert normalize_sale_shorthand_price(500, REAL_ESTATE_RENT_SUBCAT_ID) == (500, False)

    # 2. Companion shorthand URL builder
    sh_url = build_shorthand_price_url(
        REAL_ESTATE_SALE_SUBCAT_ID,
        {"city": "AG", "priceStart": 40000, "priceEnd": 55000, "includeUnpriced": False},
    )
    assert sh_url is not None and "priceStart=40" in sh_url and "priceEnd=55" in sh_url
    assert build_shorthand_price_url(
        REAL_ESTATE_RENT_SUBCAT_ID,
        {"city": "AG", "priceStart": 4000, "priceEnd": 8000, "includeUnpriced": False},
    ) is None

    # 3. Real-world house area, sotok, rooms, price text & signal tags
    assert extract_area_m2("BAGYR PLAN 10_SOTOK 5_KOMNAT 251-KW", "") == 251.0
    assert extract_area_m2("ÇOGANLY PLAN 12 SOTOK 150 MR²", "") == 150.0
    assert extract_area_m2("Änew kottej 350 m/2", "") == 350.0
    assert extract_area_m2("Coganly 320 kwm²", "") == 320.0

    assert extract_land_sotok("Çoganly plan 2.5 sotok", "") == 2.5
    assert extract_land_sotok("ХИТРОВКА 4 СОТКИ ДВОР", "") == 4.0
    assert extract_land_sotok("BAGYR 10_SOTOK", "") == 10.0

    assert extract_rooms("30mkr 3/2 1kom", "") == 1
    assert extract_rooms("ÇOGANLY 4--KOMNAT", "") == 4
    assert extract_rooms("Gökje 3+1 комнаты", "") == 3

    assert extract_price_from_text("Coganly", "baha 40ooo onusuk bar", REAL_ESTATE_SALE_SUBCAT_ID) == 40000
    assert extract_price_from_text("Plan jay", "bahasy 45 gyssagly", REAL_ESTATE_SALE_SUBCAT_ID) == 45000
    assert extract_price_from_text("Plan jay", "baha 4.5 mlrd", REAL_ESTATE_SALE_SUBCAT_ID) == 900000
    assert extract_price_from_text("Ekin yer", "baha 800 mln", REAL_ESTATE_SALE_SUBCAT_ID) == 160000

    house_tags = extract_listing_tags(
        "SATLYK ÇOGANLY PLAN JAY GYSSAGLY",
        "4 SOTOK karopka ipotekada duran eýesinden dokument tayyn",
    )
    assert house_tags["property_type"] == "house"
    assert house_tags["is_owner_text"] is True
    assert house_tags["is_urgent"] is True
    assert house_tags["is_ipoteka"] is True
    assert house_tags["is_karobka"] is True
    assert house_tags["is_docs_ready"] is True

    snos_tags = extract_listing_tags("Под снос! Döwülmeli jaý!", "30 мкр 1 комн")
    assert snos_tags["is_demolition"] is True

    # 4. Newly added house districts
    assert extract_district("Yalkym eksbaza 6 sotok", "", "Ашхабад") == "Ýalkym"
    assert extract_district("Köne Gämi дом 6 соток", "", "Ашхабад") == "Köne Gämi"
    assert extract_district("30 мкл 1эт", "", "Ашхабад") == "30 mkr"


def test_opportunity_score_and_extended_market_pulse_boards(tmp_path: Path):
    db = Database(tmp_path / "decision_intel.db")
    radar = db.create_radar("Decision Test", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    sample_rows = [
        (701, "30 mkr 2 kom Eýesinden Gyssagly 62m2 dokument tayyn", 44000, 62.0, "01.12.2026"),
        (702, "30 mkr 1 kom 42m2", 48000, 42.0, "düýn"),
        (703, "Mir 4 2 kom 65m2", 52000, 65.0, "şu wagt"),
        (704, "Çoganly plan jay 4 sotok 3 kom 110m2 karobka", 45000, 110.0, "05.12.2026"),
        (705, "30 mkr Под снос 1 kom 36m2", 46000, 36.0, "şu wagt"),
        (706, "11 mkr 2 kom 58m2 ipoteka bergi", 49000, 58.0, "şu wagt"),
    ]
    for lid, title, price, area, elapsed in sample_rows:
        item = _mk_item(lid, price, title, area)
        item["elapsed_time"] = elapsed
        db.upsert_listing_and_check_price_drop(item)
        db.record_match(radar["id"], lid, is_baseline=True)

    pulse = db.get_market_pulse(radar_id=radar["id"])
    assert len(pulse["opportunity_board"]) == 6
    # Listing 701 (30 mkr owner + urgent + docs + discount + 12d on market) MUST rank #1!
    assert pulse["opportunity_board"][0]["id"] == 701
    assert pulse["opportunity_board"][0]["opportunity_score"] >= 76
    assert pulse["opportunity_board"][0]["opportunity_grade"] == "A+"

    # Risky listings (705 demolition, 706 ipoteka) must score significantly lower than 701
    by_id = {x["id"]: x for x in pulse["opportunity_board"]}
    assert by_id[705]["opportunity_score"] < by_id[701]["opportunity_score"] - 25
    assert by_id[706]["opportunity_score"] < by_id[701]["opportunity_score"] - 20

    # Verify all new analytics boards are populated
    assert len(pulse["price_histogram"]) == 6
    assert sum(h["count"] for h in pulse["price_histogram"]) == 6
    assert len(pulse["scatter_points"]) == 6
    assert len(pulse["room_breakdown"]) >= 3
    assert len(pulse["type_breakdown"]) >= 2
    assert pulse["signals"]["owner"]["count"] == 1
    assert pulse["signals"]["demolition"]["count"] == 1
    assert pulse["signals"]["ipoteka"]["count"] == 1
    assert pulse["mkr30_vs_city"]["mkr30_count"] == 3
    assert pulse["mkr30_vs_city"]["city_count"] == 3
    assert len(pulse["daily_activity"]) >= 1

    # Verify personal memory notes (user_note) save & clear cleanly
    matches = db.list_matches(radar_id=radar["id"], include_baseline=True)
    mid = matches[0]["match_id"]
    assert db.update_match_status(mid, user_note="Near Bagatyr, 2nd floor, ask $42k") is True
    updated = [m for m in db.list_matches(radar_id=radar["id"], include_baseline=True) if m["match_id"] == mid][0]
    assert updated["user_note"] == "Near Bagatyr, 2nd floor, ask $42k"
    assert db.update_match_status(mid, user_note="") is True
    cleared = [m for m in db.list_matches(radar_id=radar["id"], include_baseline=True) if m["match_id"] == mid][0]
    assert cleared["user_note"] is None


@pytest.mark.anyio
async def test_telegram_smart_quality_filter_dedup_and_bundling(tmp_path: Path):
    db = Database(tmp_path / "tg_quality.db")
    db.update_settings({
        "dnd_enabled": "false",
        "alert_mode": "smart",
        "alert_min_score": "70",
        "alert_skip_vip": "true",
        "alert_skip_risks": "true",
        "alert_priority_district": "30 mkr",
        "alert_bundle_multi": "true",
    })
    notifier = TelegramNotifier(db.get_settings)
    notifier.send_new_listing_alert = AsyncMock(return_value=True)  # type: ignore[method-assign]
    notifier.send_bundled_new_listings_alert = AsyncMock(return_value=True)  # type: ignore[method-assign]

    scanner = RadarScanner(db, notifier)
    r1 = db.create_radar("30 mkr", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})
    r2 = db.create_radar("Ashgabat", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    # Seed silent baseline on both radars (5 listings at 50k)
    base_feed = {"total_count": 5, "items": [_mk_item(800 + i, 50000, f"Base {i}", 60.0) for i in range(5)], "filter_chips": []}
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=base_feed)):
        await scanner.scan_radar(r1["id"])
        await scanner.scan_radar(r2["id"])

    # Scan 2 on r1: 5 brand new items ->
    #   901: 30 mkr clean ($48k) -> WORTHY (priority district)
    #   902: Owner + Urgent bargain ($42k) -> WORTHY (high score)
    #   903: VIP agency overpriced ($55k) -> SKIPPED (VIP)
    #   904: Pod snos demolition ($44k) -> SKIPPED (risk)
    #   905: Average Mir 4 overpriced ($55k) -> SKIPPED (low score)
    feed_new = {
        "total_count": 10,
        "items": [
            _mk_item(901, 48000, "30 mkr 2 kom arassa", 58.0),
            _mk_item(902, 42000, "Eýesinden Gyssagly 11 mkr 2 kom dokument tayyn", 62.0),
            _mk_item(903, 55000, "Mir 2 VIP", 55.0, vip=True),
            _mk_item(904, 44000, "30 mkr Под снос 1 kom", 38.0),
            _mk_item(905, 55000, "Mir 4 flat", 50.0),
        ],
        "filter_chips": [],
    }
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=feed_new)):
        res_r1 = await scanner.scan_radar(r1["id"])

    # Only 2 worthy deals (901 & 902), bundled into ONE single Telegram message!
    assert res_r1["new_matches"] == 5
    assert res_r1["worthy_alerts"] == 2
    assert res_r1["alerts_sent"] == 1
    assert notifier.send_bundled_new_listings_alert.await_count == 1
    assert notifier.send_new_listing_alert.await_count == 0

    # Overlapping radar r2 sees the exact same 901 & 902 -> Cross-radar dedup sends ZERO duplicate alerts!
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=feed_new)):
        res_r2 = await scanner.scan_radar(r2["id"])
    assert res_r2["worthy_alerts"] == 0
    assert res_r2["alerts_sent"] == 0
    assert notifier.send_bundled_new_listings_alert.await_count == 1

    # Verify /alerts command works cleanly
    reply = await scanner.handle_telegram_command("/alerts deals")
    assert reply is not None and "A+" in reply
    assert db.get_settings()["alert_mode"] == "deals"



def test_district_price_history_momentum_and_market_series(tmp_path: Path):
    db = Database(db_path=tmp_path / "hist.db")
    # Seeded automatically from market_snapshot.json
    status = db.get_census_status()
    assert status["districts_total"] >= 50
    assert status["history_days"] >= 1

    # Insert a newer daily snapshot showing 30 mkr cooling by ~5%
    inserted = db.upsert_district_snapshots(
        [
            {
                "district": "30 mkr",
                "zone": "Center",
                "sub_city_id": "2497626275",
                "total_on_tmcars": 430,
                "sample_size": 40,
                "median_usd": 55000,
                "p25_usd": 45000,
                "p75_usd": 65000,
                "median_ppm2_usd": 950.0,
                "budget_40_55_pct": 42.5,
                "owner_pct": 20.0,
                "avg_days_on_market": 2.4,
            }
        ],
        snapshot_date="2026-12-20",
    )
    assert inserted == 1

    hist = db.get_district_history("30 mkr", days=90)
    assert len(hist["points"]) >= 2
    assert hist["summary"]["trend"] == "cooling"
    assert hist["summary"]["price_change_pct"] is not None and hist["summary"]["price_change_pct"] < 0
    assert hist["summary"]["liquidity"] == "high"
    assert hist["summary"]["rent_yield"]["gross_yield_pct"] > 0

    mhist = db.get_market_history(days=90)
    assert len(mhist["city"]) >= 2
    assert "Center" in mhist["zones"]


def test_pro_avm_duplicates_negotiation_roi_and_pipeline(tmp_path: Path):
    db = Database(db_path=tmp_path / "pro.db")
    radar = db.create_radar("30 mkr Pro", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    # Two copies of the SAME 2-room 60m2 3rd-floor apartment in 30 mkr (owner $46k vs agency $51k)
    items = [
        {
            "id": 8101,
            "title": "30 mkr 2 kom 3/4 etaj 60m2 Eýesinden Gyssagly karobka",
            "href": "/others/8101",
            "price": 46000,
            "parsed_price": None,
            "effective_price": 46000,
            "area_m2": 60.0,
            "price_per_m2": round(46000 / 60.0, 1),
            "city_name": "Ашхабад",
            "description": "dokument tayyn",
            "image_url": None,
            "is_vip": False,
            "elapsed_time": "01.11.2026",
        },
        {
            "id": 8102,
            "title": "30 mkr 2 kom 3/4 etaj 61m2 euro remont",
            "href": "/others/8102",
            "price": 51000,
            "parsed_price": None,
            "effective_price": 51000,
            "area_m2": 61.0,
            "price_per_m2": round(51000 / 61.0, 1),
            "city_name": "Ашхабад",
            "description": "yewro remont",
            "image_url": None,
            "is_vip": True,
            "elapsed_time": "şu wagt",
        },
    ]
    # Simulate a prior price cut ($49k -> $46k) so seller fatigue hits high negotiation power
    orig_8101 = dict(items[0], price=49000, effective_price=49000, price_per_m2=round(49000 / 60.0, 1))
    db.upsert_listing_and_check_price_drop(orig_8101)
    for it in items:
        db.upsert_listing_and_check_price_drop(it)
        db.record_match(radar["id"], it["id"], is_baseline=False)

    matches = db.list_matches(radar_id=radar["id"], include_baseline=True)
    by_id = {m["id"]: m for m in matches}

    owner_copy = by_id[8101]
    agency_copy = by_id[8102]

    # 1. Fair Value AVM works
    assert owner_copy["fair_value"] is not None
    assert owner_copy["fair_value"]["fair_usd"] > 46000
    assert owner_copy["fair_value"]["diff_pct"] < 0

    # 2. Duplicate cluster detected across owner & agency copies
    assert owner_copy["duplicate_cluster"] is not None
    assert owner_copy["duplicate_cluster"]["cluster_size"] == 2
    assert owner_copy["duplicate_cluster"]["cluster_min_usd"] == 46000
    assert owner_copy["duplicate_cluster"]["is_cheapest_in_cluster"] is True
    assert agency_copy["duplicate_cluster"]["is_cheapest_in_cluster"] is False

    # 3. Turnkey All-In Cost penalizes karobka vs euro remont & computes rent yield
    assert owner_copy["economics"]["repair_est_usd"] > agency_copy["economics"]["repair_est_usd"]
    assert owner_copy["economics"]["gross_yield_pct"] > 0

    # 4. Negotiation Power high for sitting + urgent owner listing
    assert owner_copy["negotiation"]["level"] == "high"
    assert owner_copy["negotiation"]["target_offer_low_usd"] < 46000

    # 5. Deal Pipeline & 6-point Inspection Checklist persist cleanly
    ok = db.update_match_status(
        owner_copy["match_id"],
        status="saved",
        pipeline_status="visited",
        inspection_checklist={"docs": True, "structure": True, "utilities": False},
        inspection_score=8,
    )
    assert ok is True
    reloaded = {m["id"]: m for m in db.list_matches(radar_id=radar["id"], status_filter="saved")}[8101]
    assert reloaded["pipeline_status"] == "visited"
    assert reloaded["inspection_checklist"]["docs"] is True
    assert reloaded["inspection_score"] == 8


def test_bootstrap_endpoint_service_worker_and_cache_headers():
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)

    sw = client.get("/sw.js")
    assert sw.status_code == 200
    assert "tmcars-radar-shell" in sw.text

    css = client.get("/static/styles.css?v=20261214p")
    assert css.status_code == 200
    assert "immutable" in css.headers.get("cache-control", "")

    cat = client.get("/api/catalog")
    assert cat.status_code == 200
    assert "max-age=86400" in cat.headers.get("cache-control", "")

    boot = client.get("/api/bootstrap?scope=market")
    assert boot.status_code == 200
    data = boot.json()
    for key in ("radars", "matches", "saved_matches", "pulse", "market_history", "health", "settings"):
        assert key in data

    lite = client.get("/api/bootstrap?lite=1")
    assert lite.status_code == 200
    ldata = lite.json()
    assert "radars" in ldata and "matches" in ldata and "pulse" not in ldata


@pytest.mark.anyio
async def test_gemini_ai_advisor_caching_validation_and_quota_guard(tmp_path: Path):
    import json
    from app.ai_advisor import AiConfigError, AiQuotaError, GeminiAdvisor

    db = Database(db_path=tmp_path / "ai.db")
    advisor = GeminiAdvisor(db)

    # Without key -> clean AiConfigError, never crashes
    st0 = advisor.get_status()
    assert st0["configured"] is False
    assert st0["models"]["fast"] == "gemini-3.5-flash-lite"
    assert st0["models"]["vision"] == "gemini-3.5-flash-lite"

    # Configure fake key + strict daily cap = 2 and even test legacy model auto-upgrade
    db.update_settings({
        "gemini_api_key": "AIzaSy-test-key",
        "ai_daily_limit": "2",
        "ai_model_fast": "gemini-2.5-flash",
    })
    assert advisor.get_status()["models"]["fast"] == "gemini-3.5-flash-lite"

    radar = db.create_radar("30 mkr AI", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})
    db.upsert_listing_and_check_price_drop({
        "id": 9901,
        "title": "30 mkr 2 kom 60m2 Eýesinden 47000$",
        "href": "/others/9901",
        "price": 47000,
        "parsed_price": None,
        "effective_price": 47000,
        "area_m2": 60.0,
        "price_per_m2": 783.3,
        "city_name": "Ашхабад",
        "description": "dokument tayyn propiska bosh",
        "image_url": None,
        "is_vip": False,
        "elapsed_time": "düýn",
    })
    db.record_match(radar["id"], 9901, is_baseline=False)
    match = db.list_matches(radar_id=radar["id"], include_baseline=True)[0]

    audit_payload = json.dumps({
        "verdict": "strong_buy",
        "headline": "Underpriced clean owner flat in 30 mkr",
        "pros": ["Below fair value", "Docs ready"],
        "red_flags": ["Verify floor level"],
        "included_items": [],
        "phone_questions": ["Which floor?", "Corner unit?", "Final cash price?"],
        "negotiation_tip": "Offer $45,000 cash.",
    })
    mock_call = AsyncMock(return_value=(audit_payload, 210, "gemini-3.5-flash-lite"))

    with patch.object(advisor, "_call_interactions", mock_call):
        r1 = await advisor.audit_listing(match, lang="en")
        assert r1["cached"] is False
        assert r1["data"]["verdict"] == "strong_buy"
        assert r1["status"]["daily_used"] == 1

        # 2nd call hits permanent DB cache -> 0 API calls!
        r2 = await advisor.audit_listing(match, lang="en")
        assert r2["cached"] is True
        assert mock_call.await_count == 1

    # Test Natural-Language Radar Builder strips invalid/hallucinated subCityIds
    parse_payload = json.dumps({
        "name": "30 mkr 2-room Owners",
        "deal_type": "sale",
        "city": "AG",
        "subCityIds": ["2497626275", "9999999999_FAKE"],
        "emlakgornush": ["kwartira", "fake_type"],
        "otagsany": ["ks2"],
        "priceStart": 45000,
        "priceEnd": 52000,
        "businessAd": "false",
        "includePhoto": True,
        "includeUnpriced": False,
        "explanation": "Matched 30 mkr 2-room flats from owners.",
    })
    with patch.object(advisor, "_call_interactions", AsyncMock(return_value=(parse_payload, 180, "gemini-3.5-flash-lite"))):
        pr = await advisor.parse_natural_radar("30 mkr 2 rooms owner 45k-52k", lang="en")
        assert pr["data"]["filters"]["subCityIds"] == ["2497626275"]
        assert pr["data"]["filters"]["opts"]["emlakgornush"] == ["kwartira"]
        assert "subCityIds=2497626275" in pr["data"]["target_url"]

    # Now daily_used == 2 == daily_limit -> 3rd uncached call MUST raise AiQuotaError!
    with pytest.raises(AiQuotaError):
        await advisor.audit_listing(match, lang="ru")


def test_perceptual_dhash_catches_same_photo_different_price(tmp_path: Path):
    import io
    from PIL import Image, ImageDraw
    from app.photo_hash import are_photos_visually_same, compute_dhash_from_bytes, dhash_hamming_distance

    # Build a distinctive synthetic apartment room photo (non-flat gradients + shapes)
    img = Image.new("RGB", (240, 180), (225, 220, 210))
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 15, 95, 110], fill=(70, 130, 180))   # window
    draw.rectangle([120, 95, 225, 165], fill=(140, 75, 45))  # sofa
    draw.ellipse([155, 20, 205, 70], fill=(245, 200, 70))    # lamp
    draw.polygon([(0, 145), (110, 120), (240, 175), (0, 180)], fill=(105, 85, 65))

    buf_jpeg = io.BytesIO()
    img.save(buf_jpeg, format="JPEG", quality=88)
    h_jpeg = compute_dhash_from_bytes(buf_jpeg.getvalue())

    # Simulate an agency re-uploading the SAME photo resized & recompressed as WebP
    buf_webp = io.BytesIO()
    img.resize((180, 135)).save(buf_webp, format="WEBP", quality=62)
    h_webp = compute_dhash_from_bytes(buf_webp.getvalue())

    # And a completely different photo
    img_other = Image.new("RGB", (240, 180), (40, 50, 70))
    d2 = ImageDraw.Draw(img_other)
    d2.polygon([(20, 10), (220, 30), (140, 170)], fill=(230, 235, 240))
    d2.rectangle([5, 130, 70, 175], fill=(220, 60, 60))
    buf_other = io.BytesIO()
    img_other.save(buf_other, format="WEBP", quality=80)
    h_other = compute_dhash_from_bytes(buf_other.getvalue())

    assert h_jpeg is not None and len(h_jpeg) == 16
    assert h_webp is not None and len(h_webp) == 16
    dist_same = dhash_hamming_distance(h_jpeg, h_webp)
    dist_diff = dhash_hamming_distance(h_jpeg, h_other)
    assert dist_same is not None and dist_same <= 6
    assert dist_diff is not None and dist_diff > 10
    assert are_photos_visually_same("https://a.example/1.jpg", h_jpeg, "https://b.example/2.webp", h_webp) is True
    assert are_photos_visually_same("https://a.example/1.jpg", h_jpeg, "https://c.example/3.webp", h_other) is False

    # End-to-end DB check: DIFFERENT titles, DIFFERENT districts, MISSING area — ONLY same photo links them!
    db = Database(db_path=tmp_path / "photo_dup.db")
    radar = db.create_radar("Ashgabat Shield", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    owner_ad = {
        "id": 9101,
        "title": "30 mkr gyssagly satlyk jay eyesinden",
        "href": "/others/9101",
        "price": 43000,
        "parsed_price": None,
        "effective_price": 43000,
        "area_m2": None,
        "price_per_m2": None,
        "city_name": "Ашхабад",
        "description": "eyesinden arassa",
        "image_url": "https://media.tapgo.biz/tmcars-images/thumbnail/2026/12/14/owner-a.webp",
        "is_vip": False,
        "elapsed_time": "1 sagat öň",
    }
    makler_ad = {
        "id": 9102,
        "title": "Srochno prodam otlichnuyu kvartiru v centre",
        "href": "/others/9102",
        "price": 49000,
        "parsed_price": None,
        "effective_price": 49000,
        "area_m2": None,
        "price_per_m2": None,
        "city_name": "Ашхабад",
        "description": "rieltor pomosh",
        "image_url": "https://media.tapgo.biz/tmcars-images/thumbnail/2026/12/14/agency-b.webp",
        "is_vip": True,
        "elapsed_time": "şu wagt",
    }
    unrelated_ad = {
        "id": 9103,
        "title": "Mir 7 2 kom 58m2",
        "href": "/others/9103",
        "price": 46000,
        "parsed_price": None,
        "effective_price": 46000,
        "area_m2": 58.0,
        "price_per_m2": 793.1,
        "city_name": "Ашхабад",
        "description": "mir 7",
        "image_url": "https://media.tapgo.biz/tmcars-images/thumbnail/2026/12/14/other-c.webp",
        "is_vip": False,
        "elapsed_time": "2 gün öň",
    }
    for it in (owner_ad, makler_ad, unrelated_ad):
        db.upsert_listing_and_check_price_drop(it)
        db.record_match(radar["id"], it["id"], is_baseline=False)

    assert db.count_listings_missing_image_hash() == 3
    updated = db.update_listing_image_hashes({9101: h_jpeg, 9102: h_webp, 9103: h_other})
    assert updated == 3
    assert db.count_listings_missing_image_hash() == 0

    matches = db.list_matches(radar_id=radar["id"], include_baseline=True)
    by_id = {m["id"]: m for m in matches}

    c_owner = by_id[9101]["duplicate_cluster"]
    c_makler = by_id[9102]["duplicate_cluster"]
    assert c_owner is not None and c_makler is not None
    assert c_owner["same_photo"] is True
    assert c_owner["same_photo_diff_price"] is True
    assert c_owner["match_reason"] == "same_photo"
    assert c_owner["cluster_min_usd"] == 43000
    assert c_owner["cluster_max_usd"] == 49000
    assert c_owner["savings_vs_highest_usd"] == 6000
    assert c_owner["is_cheapest_in_cluster"] is True
    assert c_makler["is_cheapest_in_cluster"] is False
    assert by_id[9103]["duplicate_cluster"] is None

    pulse = db.get_market_pulse(radar_id=radar["id"])
    assert pulse["summary"]["same_photo_conflicts_count"] == 1
    assert len(pulse["same_photo_conflicts"]) == 1
    conflict = pulse["same_photo_conflicts"][0]
    assert conflict["min_usd"] == 43000
    assert conflict["max_usd"] == 49000
    assert conflict["savings_usd"] == 6000


def test_market_history_1m_3m_1y_windows_and_zone_trends(tmp_path: Path):
    from datetime import datetime, timedelta, timezone

    db = Database(db_path=tmp_path / "hist_1y.db")
    now = datetime.now(timezone.utc)
    d_240 = (now - timedelta(days=240)).date().isoformat()
    d_60 = (now - timedelta(days=60)).date().isoformat()
    d_10 = (now - timedelta(days=10)).date().isoformat()
    d_0 = now.date().isoformat()

    for sdate, m30_price, mir_price in [
        (d_240, 48000, 42000),
        (d_60, 52000, 44000),
        (d_10, 56000, 46000),
        (d_0, 54000, 47000),
    ]:
        db.upsert_district_snapshots(
            [
                {
                    "district": "30 mkr",
                    "zone": "Center",
                    "sub_city_id": "2497626275",
                    "total_on_tmcars": 400,
                    "sample_size": 40,
                    "median_usd": m30_price,
                    "median_ppm2_usd": round(m30_price / 58.0, 1),
                    "budget_40_55_pct": 45.0,
                },
                {
                    "district": "Mir 7",
                    "zone": "East",
                    "sub_city_id": "2497626304",
                    "total_on_tmcars": 320,
                    "sample_size": 35,
                    "median_usd": mir_price,
                    "median_ppm2_usd": round(mir_price / 60.0, 1),
                    "budget_40_55_pct": 52.0,
                },
            ],
            snapshot_date=sdate,
        )

    h1m = db.get_market_history(days=30)
    h3m = db.get_market_history(days=90)
    h1y = db.get_market_history(days=365)

    assert h1m["days"] == 30
    assert h3m["days"] == 90
    assert h1y["days"] == 365

    # 1Y window captures all historical points while 1M only captures <=30d snapshots
    assert len(h1y["city"]) > len(h3m["city"]) >= len(h1m["city"])
    assert len(h1y["zone_summaries"]) >= 2
    assert any(d["district"] == "30 mkr" for d in h1y["priority_districts"])

    # Verify 30 mkr 1Y heating (+12.5% from 48k -> 54k) vs 1M cooling (56k -> 54k)
    d30_1y = db.get_district_history("30 mkr", days=365)
    assert d30_1y["summary"]["price_change_pct"] == 12.5
    assert d30_1y["summary"]["trend"] == "heating"
    d30_1m = db.get_district_history("30 mkr", days=30)
    assert d30_1m["summary"]["price_change_pct"] is not None
    assert d30_1m["summary"]["price_change_pct"] < 0
    assert d30_1m["summary"]["trend"] == "cooling"


def test_real_tmcars_slang_decoder_and_floor_pair():
    from app.extractor import (
        decode_listing_intel,
        extract_district,
        extract_floor_pair,
        extract_listing_tags,
        extract_rooms,
    )

    # 1. Reversed Ashgabat floor notation + Mir 7/3 immunity + converted 2->3 + furnished
    t1 = "MIR 7/3 9/2 ETAZ 2 kom 3 edilen"
    d1 = "MEBEL TEHNIKA GALYA. Propiska boş. Dokument tayyn. Oňuşyk bar."
    assert extract_district(t1, d1) == "Mir 7 (Parahat 7)"
    fl, tot = extract_floor_pair(t1, d1)
    assert (fl, tot) == (2, 9)
    intel1 = decode_listing_intel(t1, d1)
    assert intel1["floor_signal"] == "middle_best"
    assert intel1["converted_from_rooms"] == 2 and intel1["converted_to_rooms"] == 3
    assert intel1["furnishing"] == "full_included"
    assert intel1["clean_propiska"] is True
    assert intel1["negotiability"] == "negotiable"

    # 2. Live 30 mkr 3-room owner phrase + remont gerek + top floor check
    t2 = "3kom 30mkr 4/4 etaj Satlyk jaý"
    d2 = "Remont gerek. Dokumentler taýýar. Skidka bar. Rieltor bimaza etmesin!!!"
    tags2 = extract_listing_tags(t2, d2)
    assert tags2["is_owner_text"] is True
    assert tags2["is_karobka"] is True
    assert tags2["is_docs_ready"] is True
    intel2 = decode_listing_intel(t2, d2)
    assert intel2["floor"] == 4 and intel2["total_floors"] == 4
    assert intel2["floor_signal"] == "top_floor_risk"

    # 3. Turkmen debt-transfer ipoteka trap + district/room typo resilience ("9 mik", "2komnt")
    tags3 = extract_listing_tags("15 Tapgyr Elitka", "Bergisini atdan ada gecirip bolya")
    assert tags3["is_ipoteka"] is True
    assert extract_district("9 mik", "4/1 etaj 2komnt razdelny") == "9 mkr"
    assert extract_rooms("Satlyk Mir 7 2komnt", "") == 2
    intel3 = decode_listing_intel("6 mkr 4/1 этаж Панелька", "комнаты смежные прописка пустая")
    assert intel3["floor"] == 1 and intel3["total_floors"] == 4
    assert intel3["room_layout"] == "walkthrough"
    assert intel3["building_class"] == "panel"


@pytest.mark.anyio
async def test_ideal_match_sniper_and_same_photo_telegram_dedup(tmp_path: Path):
    db = Database(db_path=tmp_path / "sniper.db")
    db.update_settings(
        {
            "telegram_bot_token": "123:TEST",
            "telegram_chat_id": "999",
            "telegram_enabled": "true",
            "alert_mode": "sniper",
            "ideal_rooms": "3",
            "ideal_min_usd": "45000",
            "ideal_max_usd": "55000",
            "ideal_areas": "30 mkr,center,mir",
            "alert_skip_vip": "true",
            "alert_skip_risks": "true",
            "alert_bundle_multi": "false",
            "dnd_enabled": "false",
        }
    )
    notifier = TelegramNotifier(db.get_settings)
    notifier.send_new_listing_alert = AsyncMock(return_value=True)
    notifier.send_bundled_new_listings_alert = AsyncMock(return_value=True)
    scanner = RadarScanner(db, notifier)

    radar = db.create_radar("Ashgabat Sniper", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    def _ad(lid: int, price: int, title: str, desc: str = "", area: float = 72.0):
        return {
            "id": lid,
            "title": title,
            "href": f"/others/{lid}",
            "full_url": f"https://tmcars.info/others/{lid}",
            "price": price,
            "parsed_price": None,
            "effective_price": price,
            "area_m2": area,
            "price_per_m2": round(price / area, 1),
            "city_name": "Ашхабад",
            "description": desc,
            "image_url": f"https://media.tapgo.biz/tmcars-images/thumbnail/{lid}.webp",
            "is_vip": False,
            "elapsed_time": "şu wagt",
        }

    # Silent baseline
    base_feed = {"total_count": 2, "items": [_ad(7000, 50000, "Mir 1 2 kom", area=55.0)], "filter_chips": []}
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=base_feed)), patch(
        "app.scanner.fetch_and_hash_thumbnails", new=AsyncMock(return_value={})
    ):
        await scanner.scan_radar(radar["id"])
    assert notifier.send_new_listing_alert.await_count == 0

    # New scan: 1 Perfect Match, 1 Converted 2->3 Near, 1 Wrong Area, 1 Near Overbudget, 1 Ipoteka Trap
    scan_feed = {
        "total_count": 6,
        "items": [
            _ad(7001, 49000, "30 mkr 3 kom 3/4 etaj", "Eýesinden propiska boş razdelni"),
            _ad(7002, 48000, "Mir 4 2 kom 3 edilen", "2/4 etaj arassa"),
            _ad(7003, 50000, "Çoganly 3 kom plan jay", "Eýesinden"),
            _ad(7004, 59500, "Mir 7 3 kom 9/3 etaj", "arassa remont"),
            _ad(7005, 46000, "30 mkr 3 kom", "Bergisini atdan ada geçirip"),
        ],
        "filter_chips": [],
    }
    same_hash = "a1b2c3d4e5f60718"
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=scan_feed)), patch(
        "app.scanner.fetch_and_hash_thumbnails", new=AsyncMock(return_value={7001: same_hash})
    ):
        res = await scanner.scan_radar(radar["id"])

    # ONLY listing #7001 (true 3r in 30 mkr at $49k) triggers an instant Telegram buzz!
    assert res["alerts_sent"] == 1
    assert notifier.send_new_listing_alert.await_count == 1
    # Near matches (#7002 converted & #7004 slightly over budget) went silently to digest queue!
    assert len(db.get_unsent_notifications()) == 2

    # Now an agency re-posts the EXACT SAME photo as #7001 under a new ID #7009 at $51,000 -> BLOCKED from buzzing!
    repost_feed = {
        "total_count": 7,
        "items": [_ad(7009, 51000, "30 mkr 3 kom otlichnaya", "dokument tayyn")],
        "filter_chips": [],
    }
    with patch("app.scanner.fetch_tmcars_feed", new=AsyncMock(return_value=repost_feed)), patch(
        "app.scanner.fetch_and_hash_thumbnails", new=AsyncMock(return_value={7009: same_hash})
    ):
        res2 = await scanner.scan_radar(radar["id"])
    assert res2["alerts_sent"] == 0
    assert notifier.send_new_listing_alert.await_count == 1

    # Verify /alerts sniper & /ideal Telegram commands
    reply_ideal = await scanner.handle_telegram_command("/ideal")
    assert reply_ideal is not None and "45,000" in reply_ideal and "30 mkr" in reply_ideal


@pytest.mark.anyio
async def test_independent_wide_market_ai_top_picks(tmp_path: Path):
    """Independent wide-market Top 3 picks work with 0 radars, filter traps/rooms/budget, cover Ashgabat + Outskirts + Änew, and validate Gemini IDs."""
    from app.ai_advisor import GeminiAdvisor
    import json

    db = Database(db_path=tmp_path / "top_picks.db")
    # Zero radars created! Must still work completely independently.
    assert db.list_radars() == []
    advisor = GeminiAdvisor(db)

    def _raw(lid: int, price: int, title: str, desc: str = "", city: str = "Ашхабад", area: float | None = None):
        return {
            "id": lid,
            "title": title,
            "description": desc,
            "full_url": f"https://tmcars.info/others/{lid}",
            "image_url": f"https://media.tapgo.biz/tmcars-images/thumbnail/{lid}.webp",
            "effective_price": price,
            "area_m2": area,
            "elapsed_time": "2 gün öň",
            "city_name": city,
            "is_vip": False,
        }

    mock_groups = {
        "ag_t1": [
            _raw(8001, 31500, "Büzmeýin GRES 3 komnat", "Eýesinden arassa remont 72 m2", area=72.0),
            _raw(8002, 36000, "Gökje 4 kom plan jay", "6 sotok propiska boş", area=110.0),
            _raw(8005, 37500, "Köşi 3 kom plan jay", "3 sotok arassa", area=88.0),
            _raw(8003, 35000, "Hitrowka 3 kom", "Bergisini atdan ada ipoteka"),  # trap -> excluded!
            _raw(8004, 34000, "10 mkr 2 komnat", "arassa remont"),  # only 2 rooms -> excluded!
            _raw(8006, 33000, "Änew Magtymguly Mellek Ýer", "12 sotok"),  # bare land -> excluded!
        ],
        "ag_t2": [
            _raw(8101, 46500, "2 etaj 4 kom 76 m2 euro", "Eýesinden mebel tehnika galya 8 mkr", area=76.0),
            _raw(8102, 44000, "Çoganly plan jay 4 kom", "5 sotok dokument tayyn", area=130.0),
            _raw(8104, 42500, "Büzmeýin 4 komnat", "arassa 80 m2", area=80.0),
            _raw(8103, 45000, "9 mkr 3 kom pod snos", "срочно"),  # demolition -> excluded!
        ],
        "ag_t3": [
            _raw(8201, 55500, "30 mkr 3 kom 3/4 etaj", "Eýesinden propiska boş razdelni", area=74.0),
            _raw(8202, 51500, "Hitrowka plan jay 4 kom 4 sotok", "arassa remont gysagly", area=120.0),
            _raw(8203, 56000, "Mir 4 3 kom 2/9 etaj", "ewro remont mebel galya", area=78.0),
            _raw(8204, 62000, "30 mkr 3 kom luxury", "over budget"),  # > $57k -> excluded!
        ],
        "ag_houses": [
            _raw(8102, 44000, "Çoganly plan jay 4 kom", "5 sotok dokument tayyn", area=130.0),  # duplicate ID merged
            _raw(8301, 49000, "Bagyr plan jay 8 sotok", "Eýesinden täze salynan", area=145.0),  # untagged house rescued!
        ],
        "anew_rooms": [
            _raw(8401, 47500, "Änew 3 komnat", "Eýesinden ewro remont 82 m2", city="Анев", area=82.0),
            _raw(8402, 35000, "Änew 4 kom plan jay 12 sotok", "dokument tayyn", city="Анев", area=125.0),
        ],
        "anew_houses": [
            _raw(8403, 49000, "Howly jay Anew 10 sotuk", "Eýesinden 4 komnat arassa", city="Анев", area=140.0),
        ],
    }

    # 1. Zero-cost Smart Math mode (no Gemini API key set)
    db.update_settings({"gemini_api_key": "", "ai_enabled": "true"})
    res_math = await advisor.generate_market_top_picks(
        max_usd=57000, min_rooms=3, lang="ru", force=True, live_items_override=mock_groups
    )
    data = res_math["data"]
    assert data["ai_powered"] is False
    assert data["max_usd"] == 57000
    assert data["tier_bounds"] == {"budget_max": 38000, "mid_max": 48000, "prime_max": 57000}

    cats = {c["key"]: c for c in data["categories"]}
    assert set(cats.keys()) == {"tier_budget", "tier_mid", "tier_prime", "tier_anew"}

    all_picked_ids = {p["listing_id"] for c in cats.values() for p in c["picks"]}
    # Excluded traps, bare land & out-of-spec ads must NEVER appear
    assert 8003 not in all_picked_ids  # ipoteka
    assert 8004 not in all_picked_ids  # 2 rooms
    assert 8006 not in all_picked_ids  # bare land (Mellek Ýer)
    assert 8103 not in all_picked_ids  # pod snos
    assert 8204 not in all_picked_ids  # > $57k
    # Qualifying items across all 4 categories MUST produce 12 distinct picks (no Ashgabat/Änew repetition!)
    assert len(cats["tier_budget"]["picks"]) == 3  # 8001, 8002, 8005
    assert len(cats["tier_mid"]["picks"]) == 3     # 8101, 8102, 8104
    assert len(cats["tier_prime"]["picks"]) == 3   # top 3 of 8201, 8202, 8203, 8301
    assert len(cats["tier_anew"]["picks"]) == 3    # 8401, 8402, 8403
    assert len(all_picked_ids) == 12
    assert all(p["district"] == "Änew" for p in cats["tier_anew"]["picks"])

    # 2. Gemini AI mode with mocked Interactions API (verifies hallucinated IDs are rejected & real IDs hydrated!)
    db.update_settings({"gemini_api_key": "TEST-KEY", "ai_enabled": "true"})
    fake_ai_json = json.dumps(
        {
            "overall_verdict": "До $57k сейчас отличные 3-4 комн. дома в Аннау и окраинах, а в $48k-$57k есть сильные 3-комн. в 30 мкр и Мире.",
            "tier_budget": {
                "category_tip": "Лучшие бюджетные дома и квартиры.",
                "picks": [
                    {"listing_id": 8002, "badge": "6 соток в Гёкдже", "why_top": "Плановый дом 4 комн. за $36k.", "watch_out": "Проверить коммуникации.", "fair_offer_usd": 34000},
                    {"listing_id": 999999, "badge": "Fake ID", "why_top": "Should be dropped", "watch_out": "None", "fair_offer_usd": 20000},
                ],
            },
            "tier_mid": {
                "category_tip": "Золотая середина.",
                "picks": [
                    {"listing_id": 8101, "badge": "4 комн евро от хозяина", "why_top": "76 м² с мебелью и техникой.", "watch_out": "Уточнить прописку.", "fair_offer_usd": 44000},
                ],
            },
            "tier_prime": {
                "category_tip": "Лучшее до $57k.",
                "picks": [
                    {"listing_id": 8201, "badge": "30 мкр от хозяина", "why_top": "Чистая прописка и раздельные комнаты.", "watch_out": "Уточнить состояние сантехники.", "fair_offer_usd": 53000},
                ],
            },
            "tier_anew": {
                "category_tip": "Лучшие варианты Аннау.",
                "picks": [
                    {"listing_id": 8401, "badge": "Аннау 3к евро", "why_top": "82 м² от хозяина с евроремонтом.", "watch_out": "Проверить документы.", "fair_offer_usd": 45000},
                ],
            },
        },
        ensure_ascii=False,
    )
    with patch.object(advisor, "_call_interactions", new=AsyncMock(return_value=(fake_ai_json, 420, "gemini-3.5-flash-lite"))):
        res_ai = await advisor.generate_market_top_picks(
            max_usd=57000, min_rooms=3, lang="ru", force=True, live_items_override=mock_groups
        )
    ai_data = res_ai["data"]
    assert ai_data["ai_powered"] is True
    ai_cats = {c["key"]: c for c in ai_data["categories"]}
    # Fake ID 999999 must be rejected and backfilled up to 3 real listings!
    budget_ids = [p["listing_id"] for p in ai_cats["tier_budget"]["picks"]]
    assert 999999 not in budget_ids
    assert budget_ids[0] == 8002
    assert len(budget_ids) == 3
    assert ai_cats["tier_budget"]["picks"][0]["badge"] == "6 соток в Гёкдже"
    assert ai_cats["tier_prime"]["picks"][0]["listing_id"] == 8201
    assert ai_cats["tier_prime"]["picks"][0]["fair_offer_usd"] == 53000
    assert ai_cats["tier_anew"]["picks"][0]["listing_id"] == 8401


@pytest.mark.anyio
async def test_long_term_housekeeping_and_cron_fault_isolation(tmp_path: Path):
    """Verify automatic daily DB pruning keeps tables bounded and one failing radar never stops cron."""
    db = Database(db_path=tmp_path / "resilience.db")
    r1 = db.create_radar("Broken Radar", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})
    r2 = db.create_radar("Healthy Radar", REAL_ESTATE_SALE_SUBCAT_ID, {"city": "AG"})

    # Seed old expired rows (20-45 days ago) + fresh permanent rows
    old_20d = "2020-01-01T00:00:00+00:00"
    old_45d = "2019-12-01T00:00:00+00:00"
    with db.connect() as conn:
        for i in range(115):
            ts = old_20d if i < 15 else "2026-12-20T00:00:00+00:00"
            conn.execute(
                "INSERT INTO scan_runs (radar_id, started_at, duration_ms, status) VALUES (?, ?, 500, 'ok')",
                (r1["id"], ts),
            )
        conn.execute(
            "INSERT INTO notification_queue (event_type, radar_id, listing_id, payload_json, created_at, sent_at) VALUES ('new_listing', ?, 1, '{}', ?, ?)",
            (r1["id"], old_45d, old_45d),
        )
        conn.execute(
            "INSERT INTO ai_cache (cache_key, task_type, model, response_json, tokens_used, created_at) VALUES ('top_picks_v1:old', 'top_picks', 'm', '{}', 10, ?)",
            (old_20d,),
        )
        conn.execute(
            "INSERT INTO ai_cache (cache_key, task_type, model, response_json, tokens_used, created_at) VALUES ('audit:perm1', 'audit', 'm', '{}', 10, ?)",
            (old_20d,),
        )

    deleted = db.run_housekeeping()
    assert deleted["scan_runs"] == 15  # 15 old pruned, 100 newest preserved
    assert deleted["notification_queue"] == 1
    assert deleted["ai_cache"] == 1  # ephemeral top_picks pruned, permanent audit kept!
    assert db.get_ai_cache("audit:perm1") is not None
    assert db.get_ai_cache("top_picks_v1:old") is None
    # Running again within 24h is a zero-cost no-op
    assert db.run_housekeeping_if_due() is None
    stats = db.get_db_stats()
    assert stats["scan_runs"] == 100
    assert stats["ai_cache"] == 1

    # Cron fault isolation: Radar 1 throws unexpected exception -> Radar 2 still completes cleanly!
    notifier = TelegramNotifier(db.get_settings)
    scanner = RadarScanner(db, notifier)

    async def _fake_scan(radar_id: int):
        if radar_id == r1["id"]:
            raise RuntimeError("Simulated sudden crash")
        return {
            "radar_id": radar_id,
            "radar_name": "Healthy Radar",
            "status": "ok",
            "new_matches": 0,
            "price_drops": 0,
            "baseline_seeded": True,
            "duration_ms": 120,
        }

    with patch.object(scanner, "scan_radar", side_effect=_fake_scan), patch.object(
        scanner, "run_rolling_census_batch", new=AsyncMock(return_value=None)
    ):
        tick = await scanner.run_cron_tick(force=True)
    assert tick["scanned_count"] == 2
    statuses = {x["radar_id"]: x["status"] for x in tick["results"]}
    assert statuses[r1["id"]] == "error"
    assert statuses[r2["id"]] == "ok"




