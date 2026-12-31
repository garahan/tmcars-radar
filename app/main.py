from __future__ import annotations

import hashlib
import hmac
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.config import (
    APP_PASSWORD,
    CRON_SECRET,
    DATABASE_URL,
    DB_PATH,
    IS_VERCEL,
    get_catalog,
)
from app.ai_advisor import AiConfigError, AiQuotaError, GeminiAdvisor
from app.db import Database
from app.scanner import RadarScanner, is_in_quiet_hours
from app.telegram_notifier import TelegramNotifier
from app.url_builder import build_tmcars_url

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
MARKET_SNAPSHOT_PATH = Path(__file__).resolve().parent / "market_snapshot.json"
AUTH_COOKIE_NAME = "tmcars_radar_session"

_MARKET_SNAPSHOT_CACHE: Optional[Dict[str, Any]] = None


def _load_market_snapshot(usd_rate: float) -> Optional[Dict[str, Any]]:
    global _MARKET_SNAPSHOT_CACHE
    if _MARKET_SNAPSHOT_CACHE is None and MARKET_SNAPSHOT_PATH.exists():
        try:
            _MARKET_SNAPSHOT_CACHE = json.loads(MARKET_SNAPSHOT_PATH.read_text(encoding="utf-8"))
        except Exception:
            return None
    if not _MARKET_SNAPSHOT_CACHE:
        return None
    # Deep-copy lightweight dict and apply current user USD->TMT exchange rate cleanly
    snap = json.loads(json.dumps(_MARKET_SNAPSHOT_CACHE))
    rate = max(1.0, float(usd_rate or 19.5))
    s = snap.get("summary") or {}
    s["usd_to_tmt_rate"] = rate
    if s.get("median_usd"):
        s["median_tmt"] = int(round(s["median_usd"] * rate))
    if s.get("median_usd_per_m2"):
        s["median_tmt_per_m2"] = round(s["median_usd_per_m2"] * rate, 1)
    for d in snap.get("districts") or []:
        if d.get("median_usd"):
            d["median_tmt"] = int(round(d["median_usd"] * rate))
        if d.get("median_usd_per_m2"):
            d["median_tmt_per_m2"] = round(d["median_usd_per_m2"] * rate, 1)
    for grp_key in ("room_breakdown", "type_breakdown"):
        for r in snap.get(grp_key) or []:
            if r.get("median_usd"):
                r["median_tmt"] = int(round(r["median_usd"] * rate))
            if r.get("median_usd_per_m2"):
                r["median_tmt_per_m2"] = round(r["median_usd_per_m2"] * rate, 1)
    for pt in snap.get("scatter_points") or []:
        if pt.get("usd"):
            pt["tmt"] = int(round(pt["usd"] * rate))
        if pt.get("usd_per_m2"):
            pt["tmt_per_m2"] = round(pt["usd_per_m2"] * rate, 1)
    bm = snap.get("mkr30_vs_city") or {}
    if bm.get("mkr30_median_usd"):
        bm["mkr30_median_tmt"] = int(round(bm["mkr30_median_usd"] * rate))
    if bm.get("city_median_usd"):
        bm["city_median_tmt"] = int(round(bm["city_median_usd"] * rate))
    return snap

db = Database(db_path=DB_PATH, database_url=DATABASE_URL)
notifier = TelegramNotifier(db.get_settings)
ai_advisor = GeminiAdvisor(db)
scanner = RadarScanner(db, notifier, ai_advisor=ai_advisor)


def _session_token() -> str:
    if not APP_PASSWORD:
        return ""
    return hmac.new(APP_PASSWORD.encode("utf-8"), b"tmcars-radar-session-v1", hashlib.sha256).hexdigest()


def _is_authenticated(request: Request) -> bool:
    if not APP_PASSWORD:
        return True
    cookie_val = request.cookies.get(AUTH_COOKIE_NAME) or ""
    return bool(cookie_val) and hmac.compare_digest(cookie_val, _session_token())


def require_auth(request: Request) -> None:
    if not _is_authenticated(request):
        raise HTTPException(status_code=401, detail="Authentication required")


def _verify_cron_secret(
    request: Request,
    x_cron_secret: Optional[str] = None,
    authorization: Optional[str] = None,
    secret_qs: Optional[str] = None,
) -> None:
    if not CRON_SECRET:
        if IS_VERCEL:
            raise HTTPException(status_code=500, detail="CRON_SECRET env var must be set on Vercel")
        return
    candidates = [x_cron_secret or "", secret_qs or ""]
    if authorization and authorization.lower().startswith("bearer "):
        candidates.append(authorization[7:].strip())
    if not any(c and hmac.compare_digest(c, CRON_SECRET) for c in candidates):
        raise HTTPException(status_code=401, detail="Invalid cron secret")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # On local/container hosts, run background polling loops.
    # On Vercel serverless, scanning is driven by /api/cron/scan and bot commands by /api/telegram/webhook.
    if not IS_VERCEL:
        scanner.start()
    try:
        yield
    finally:
        if not IS_VERCEL:
            await scanner.stop()


app = FastAPI(title="TmCars Real Estate Radar", version="1.3.0", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=500)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.exception_handler(Exception)
async def global_unexpected_exception_handler(request: Request, exc: Exception):
    """Ensure unexpected errors never crash ASGI or break frontend JSON parsing."""
    logging.getLogger("tmcars_radar.api").exception(
        "Unhandled error on %s %s: %s", request.method, request.url.path, exc
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Temporary server error — please retry in a moment."},
    )


@app.middleware("http")
async def sync_blob_and_cache_headers(request: Request, call_next):
    path = request.url.path
    # Ensure serverless requests see the latest SQLite snapshot from Private Vercel Blob.
    # Read-only GET requests share a 30s TTL to slash Blob Advanced `list` ops & speed up tab switching;
    # write/cron requests ALWAYS pull fresh!
    if db.is_blob_backed and path.startswith("/api/") and path not in (
        "/api/catalog",
        "/api/preview-url",
        "/api/auth/status",
        "/api/auth/login",
        "/api/auth/logout",
    ):
        ttl = 30.0 if request.method == "GET" else 0.0
        db.sync_pull(min_age_seconds=ttl)

    response = await call_next(request)

    # Smart Edge CDN caching for static assets & immutable catalog
    if path.startswith("/static/"):
        if "v" in request.query_params:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        else:
            response.headers["Cache-Control"] = "public, max-age=3600, stale-while-revalidate=86400"
    elif path == "/api/catalog" and response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=86400, stale-while-revalidate=604800"
    return response


# ---------- Pydantic Models (Python 3.9 compatible) ----------
class LoginRequest(BaseModel):
    password: str


class PreviewUrlRequest(BaseModel):
    subcategory_id: Optional[int] = None
    filters: Dict[str, Any] = Field(default_factory=dict)


class RadarCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    subcategory_id: Optional[int] = None
    filters: Dict[str, Any] = Field(default_factory=dict)
    interval_seconds: int = Field(default=1800, ge=60, le=86400)
    enabled: bool = True
    scan_immediately: bool = True


class RadarUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    enabled: Optional[bool] = None
    subcategory_id: Optional[int] = None
    update_subcategory: bool = False
    filters: Optional[Dict[str, Any]] = None
    interval_seconds: Optional[int] = Field(default=None, ge=60, le=86400)
    reset_baseline: bool = False


class MatchStatusRequest(BaseModel):
    user_status: Optional[str] = None
    user_note: Optional[str] = None
    update_note: bool = False
    pipeline_status: Optional[str] = None
    inspection_checklist: Optional[Dict[str, bool]] = None
    update_inspection: bool = False
    inspection_score: Optional[int] = Field(default=None, ge=1, le=10)
    update_inspection_score: bool = False


class SettingsUpdateRequest(BaseModel):
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    telegram_enabled: Optional[bool] = None
    alert_mode: Optional[str] = None
    alert_min_score: Optional[int] = Field(default=None, ge=10, le=95)
    alert_skip_vip: Optional[bool] = None
    alert_skip_risks: Optional[bool] = None
    alert_priority_district: Optional[str] = None
    alert_bundle_multi: Optional[bool] = None
    alert_max_per_scan: Optional[int] = Field(default=None, ge=1, le=10)
    ideal_rooms: Optional[str] = None
    ideal_min_usd: Optional[int] = Field(default=None, ge=5000, le=1000000)
    ideal_max_usd: Optional[int] = Field(default=None, ge=5000, le=1000000)
    ideal_areas: Optional[str] = None
    dnd_enabled: Optional[bool] = None
    dnd_start: Optional[str] = None
    dnd_end: Optional[str] = None
    timezone: Optional[str] = None
    health_alert_threshold: Optional[int] = Field(default=None, ge=1, le=50)
    usd_to_tmt_rate: Optional[float] = Field(default=None, gt=0.1, le=1000.0)
    display_currency: Optional[str] = None
    weekly_macro_enabled: Optional[bool] = None
    ui_theme: Optional[str] = None
    gemini_api_key: Optional[str] = None
    ai_enabled: Optional[bool] = None
    ai_daily_limit: Optional[int] = Field(default=None, ge=1, le=200)


class AiRadarPromptRequest(BaseModel):
    prompt: str = Field(..., min_length=2, max_length=500)
    lang: str = Field(default="en")


class AiCompareRequest(BaseModel):
    lang: str = Field(default="en")
    force: bool = False


class AiTopPicksRequest(BaseModel):
    max_usd: int = Field(default=57000, ge=25000, le=150000)
    min_rooms: int = Field(default=3, ge=1, le=5)
    lang: str = Field(default="ru")
    force: bool = False


class SavePhotoHashesRequest(BaseModel):
    hashes: Dict[str, str] = Field(default_factory=dict)


class AiPhotoRequest(BaseModel):
    image_b64: Optional[str] = None
    mime_type: Optional[str] = None


class AiTestRequest(BaseModel):
    gemini_api_key: Optional[str] = None


class TestTelegramRequest(BaseModel):
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None


class RegisterWebhookRequest(BaseModel):
    base_url: str
    telegram_bot_token: Optional[str] = None


# ---------- Dashboard & PWA ----------
@app.get("/", include_in_schema=False)
async def serve_dashboard():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/manifest.json", include_in_schema=False)
async def serve_manifest():
    return FileResponse(str(STATIC_DIR / "manifest.json"), media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
async def serve_service_worker():
    return FileResponse(
        str(STATIC_DIR / "sw.js"),
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"},
    )


@app.get("/apple-touch-icon.png", include_in_schema=False)
@app.get("/apple-touch-icon-precomposed.png", include_in_schema=False)
async def serve_apple_touch_icon():
    return FileResponse(str(STATIC_DIR / "apple-touch-icon.png"), media_type="image/png")


# ---------- Auth Routes ----------
@app.get("/api/auth/status")
async def api_auth_status(request: Request):
    return {
        "password_enabled": bool(APP_PASSWORD),
        "authenticated": _is_authenticated(request),
    }


@app.post("/api/auth/login")
async def api_auth_login(body: LoginRequest, response: Response):
    if not APP_PASSWORD:
        return {"ok": True, "authenticated": True}
    if not hmac.compare_digest(body.password.strip(), APP_PASSWORD):
        raise HTTPException(status_code=401, detail="Wrong password")
    response.set_cookie(
        key=AUTH_COOKIE_NAME,
        value=_session_token(),
        httponly=True,
        samesite="lax",
        secure=IS_VERCEL,
        max_age=60 * 60 * 24 * 30,  # 30 days on phone
    )
    return {"ok": True, "authenticated": True}


@app.post("/api/auth/logout")
async def api_auth_logout(response: Response):
    response.delete_cookie(AUTH_COOKIE_NAME)
    return {"ok": True}


# ---------- Cron & Telegram Webhook (Serverless 24/7) ----------
@app.api_route("/api/cron/scan", methods=["GET", "POST"])
async def api_cron_scan(
    request: Request,
    force: bool = Query(default=False),
    secret: Optional[str] = Query(default=None),
    x_cron_secret: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
):
    _verify_cron_secret(request, x_cron_secret, authorization, secret)
    return await scanner.run_cron_tick(force=force)


@app.post("/api/telegram/webhook")
async def api_telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: Optional[str] = Header(default=None),
):
    expected = notifier.webhook_secret()
    if not expected:
        raise HTTPException(status_code=400, detail="Telegram bot token not configured")
    if not x_telegram_bot_api_secret_token or not hmac.compare_digest(
        x_telegram_bot_api_secret_token, expected
    ):
        raise HTTPException(status_code=403, detail="Invalid webhook secret token")
    update = await request.json()
    handled = await notifier.process_webhook_update(update, scanner.handle_telegram_command)
    return {"ok": True, "handled": handled}


# ---------- Protected Dashboard API ----------
@app.get("/api/catalog", dependencies=[Depends(require_auth)])
async def api_catalog():
    return get_catalog()


@app.post("/api/preview-url", dependencies=[Depends(require_auth)])
async def api_preview_url(body: PreviewUrlRequest):
    return {"target_url": build_tmcars_url(body.subcategory_id, body.filters)}


@app.get("/api/radars", dependencies=[Depends(require_auth)])
async def api_list_radars():
    return {"radars": db.list_radars()}


@app.post("/api/radars", dependencies=[Depends(require_auth)])
async def api_create_radar(body: RadarCreateRequest):
    radar = db.create_radar(
        name=body.name,
        subcategory_id=body.subcategory_id,
        filters=body.filters,
        interval_seconds=body.interval_seconds,
        enabled=body.enabled,
    )
    scan_result = None
    if body.scan_immediately:
        try:
            scan_result = await scanner.scan_radar(radar["id"])
        except Exception as exc:
            scan_result = {"radar_id": radar["id"], "status": "error", "error": str(exc)}
        radar = db.get_radar(radar["id"])
    return {"radar": radar, "initial_scan": scan_result}


@app.put("/api/radars/{radar_id}", dependencies=[Depends(require_auth)])
async def api_update_radar(radar_id: int, body: RadarUpdateRequest):
    updated = db.update_radar(
        radar_id,
        name=body.name,
        enabled=body.enabled,
        subcategory_id=body.subcategory_id if body.update_subcategory else ...,
        filters=body.filters,
        interval_seconds=body.interval_seconds,
        reset_baseline=body.reset_baseline,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Radar not found")
    return {"radar": updated}


@app.delete("/api/radars/{radar_id}", dependencies=[Depends(require_auth)])
async def api_delete_radar(radar_id: int):
    if not db.delete_radar(radar_id):
        raise HTTPException(status_code=404, detail="Radar not found")
    return {"deleted": True, "id": radar_id}


@app.post("/api/radars/{radar_id}/scan", dependencies=[Depends(require_auth)])
async def api_scan_radar(radar_id: int):
    if not db.get_radar(radar_id):
        raise HTTPException(status_code=404, detail="Radar not found")
    return await scanner.scan_radar(radar_id)


@app.post("/api/radars/scan-all", dependencies=[Depends(require_auth)])
async def api_scan_all():
    return {"results": await scanner.scan_all_enabled()}


@app.get("/api/matches", dependencies=[Depends(require_auth)])
async def api_list_matches(
    radar_id: Optional[int] = Query(default=None),
    include_baseline: bool = Query(default=False),
    status: str = Query(default="all"),
    price_drops_only: bool = Query(default=False),
    district: Optional[str] = Query(default=None),
    limit: int = Query(default=80, ge=1, le=300),
):
    matches = db.list_matches(
        radar_id=radar_id,
        include_baseline=include_baseline,
        status_filter=status,
        price_drops_only=price_drops_only,
        limit=300 if district else limit,
    )
    if district:
        dl = district.strip().lower()
        matches = [m for m in matches if (m.get("district") or "").lower() == dl][:limit]
    return {"matches": matches, "count": len(matches)}


def _build_health_payload(settings: Optional[Dict[str, str]] = None, radars: Optional[list] = None) -> Dict[str, Any]:
    s = settings if settings is not None else db.get_settings()
    rads = radars if radars is not None else db.list_radars()
    return {
        "deployment_mode": "vercel" if IS_VERCEL else "local",
        "db_backend": db.backend_name,
        "blob_last_error": db.last_blob_error,
        "blob_last_synced_at": db.last_blob_synced_at,
        "ephemeral_db_warning": IS_VERCEL and db.backend_name == "sqlite",
        "password_enabled": bool(APP_PASSWORD),
        "cron_secret_configured": bool(CRON_SECRET),
        "scanner_running": True if IS_VERCEL else scanner.is_running,
        "telegram_configured": notifier.is_configured(),
        "quiet_hours_active": is_in_quiet_hours(s),
        "dnd_window": f"{s.get('dnd_start')}–{s.get('dnd_end')} ({s.get('timezone')})",
        "queued_notifications": len(db.get_unsent_notifications()),
        "radars_total": len(rads),
        "radars_enabled": sum(1 for r in rads if r["enabled"]),
        "radars_unhealthy": sum(1 for r in rads if r["consecutive_failures"] > 0),
        "housekeeping_last_run": s.get("housekeeping_last_run") or "",
        "db_stats": db.get_db_stats(),
        "recent_runs": db.list_scan_runs(limit=40),
    }


def _build_market_pulse_payload(
    *,
    radar_id: Optional[int] = None,
    scope: str = "market",
    preloaded_matches: Optional[list] = None,
) -> Dict[str, Any]:
    if radar_id is not None or scope == "radars":
        radar_pulse = db.get_market_pulse(radar_id=radar_id)
        radar_pulse["scope"] = "radars"
        return radar_pulse

    overlay = db.get_market_pulse_overlay(matches=preloaded_matches)
    usd_rate = float(overlay.get("usd_to_tmt_rate") or 19.5)
    snap = _load_market_snapshot(usd_rate)
    if not snap:
        radar_pulse = db.get_market_pulse(radar_id=radar_id)
        radar_pulse["scope"] = "radars"
        return radar_pulse

    snap["scope"] = "market"
    snap["recent_drops"] = overlay.get("recent_drops") or []
    snap["same_photo_conflicts"] = overlay.get("same_photo_conflicts") or []
    snap["longest_on_market"] = overlay.get("longest_on_market") or []
    snap["daily_activity"] = overlay.get("daily_activity") or []
    snap["summary"]["price_drops_count"] = int(overlay.get("price_drops_count") or 0)
    snap["summary"]["same_photo_conflicts_count"] = int(overlay.get("same_photo_conflicts_count") or 0)
    snap["summary"]["unhashed_photos_count"] = int(overlay.get("unhashed_photos_count") or 0)
    snap["census_status"] = db.get_census_status()

    live_hist = db.get_latest_district_snapshots_map()
    for d in snap.get("districts") or []:
        lh = live_hist.get(str(d.get("district") or "").lower())
        if lh:
            d["history_points"] = lh.get("history_points", 1)
            d["price_change_pct"] = lh.get("price_change_pct")
            d["ppm2_change_pct"] = lh.get("ppm2_change_pct")
            d["supply_change_pct"] = lh.get("supply_change_pct")
            d["trend"] = lh.get("trend", "stable")
            d["liquidity"] = lh.get("liquidity", "medium")
            if lh.get("snapshot_date") and str(lh["snapshot_date"]) > str(snap.get("captured_at") or "")[:10]:
                if lh.get("median_usd"):
                    d["median_usd"] = int(lh["median_usd"])
                    d["median_tmt"] = int(round(d["median_usd"] * usd_rate))
                if lh.get("median_ppm2_usd"):
                    d["median_usd_per_m2"] = float(lh["median_ppm2_usd"])
                    d["median_tmt_per_m2"] = round(d["median_usd_per_m2"] * usd_rate, 1)
                if lh.get("total_on_tmcars"):
                    d["count"] = int(lh["total_on_tmcars"])
                if lh.get("budget_40_55_pct") is not None:
                    d["budget_40_55_pct"] = float(lh["budget_40_55_pct"])
    return snap


@app.get("/api/bootstrap", dependencies=[Depends(require_auth)])
async def api_bootstrap(
    scope: str = Query(default="market"),
    lite: bool = Query(default=False),
):
    """Single-round-trip dashboard state hydration (replaces 6-7 sequential/parallel API calls on load)."""
    settings = db.get_settings()
    radars = db.list_radars()
    matches = db.list_matches(include_baseline=True, status_filter="all", limit=120)
    saved_matches = [m for m in matches if m.get("user_status") == "saved"]
    if len(saved_matches) < 20:
        # Ensure older saved items beyond the newest 120 matches are also included
        saved_matches = db.list_matches(include_baseline=True, status_filter="saved", limit=120)
    health = _build_health_payload(settings=settings, radars=radars)
    payload: Dict[str, Any] = {
        "radars": radars,
        "matches": matches,
        "saved_matches": saved_matches,
        "health": health,
    }
    if not lite:
        payload["settings"] = settings
        payload["pulse"] = _build_market_pulse_payload(scope=scope, preloaded_matches=matches)
        payload["market_history"] = db.get_market_history(days=365)
        payload["ai_status"] = ai_advisor.get_status()
    return payload


@app.get("/api/market-pulse", dependencies=[Depends(require_auth)])
async def api_market_pulse(
    radar_id: Optional[int] = Query(default=None),
    scope: str = Query(default="market"),
):
    return _build_market_pulse_payload(radar_id=radar_id, scope=scope)


@app.get("/api/districts/{district}/history", dependencies=[Depends(require_auth)])
async def api_district_history(
    district: str,
    days: int = Query(default=90, ge=2, le=365),
):
    return db.get_district_history(district, days=days)


@app.get("/api/market-history", dependencies=[Depends(require_auth)])
async def api_market_history(
    days: int = Query(default=90, ge=2, le=365),
):
    return db.get_market_history(days=days)


@app.post("/api/census/tick", dependencies=[Depends(require_auth)])
async def api_census_tick(
    batch_size: int = Query(default=10, ge=1, le=20),
):
    return await scanner.run_rolling_census_batch(batch_size=batch_size)


@app.post("/api/listings/hash-photos", dependencies=[Depends(require_auth)])
async def api_hash_listing_photos(
    limit: int = Query(default=40, ge=1, le=80),
):
    """Perceptually fingerprint tracked listing photos (64-bit dHash) to catch same-photo different-price reposts."""
    return await scanner.backfill_photo_hashes(limit=limit)


@app.get("/api/listings/unhashed-photos", dependencies=[Depends(require_auth)])
async def api_unhashed_listing_photos(
    limit: int = Query(default=60, ge=1, le=120),
):
    """List tracked listings missing a photo fingerprint (for zero-block browser-assisted Canvas dHash)."""
    items = db.get_listings_missing_image_hash(limit=limit)
    return {"items": items, "remaining": db.count_listings_missing_image_hash()}


@app.post("/api/listings/save-photo-hashes", dependencies=[Depends(require_auth)])
async def api_save_photo_hashes(body: SavePhotoHashesRequest):
    """Save validated 64-bit hex dHashes computed by the user's browser directly into the DB."""
    import re
    hex_re = re.compile(r"^[0-9a-f]{16}$")
    clean: Dict[int, str] = {}
    for k, v in (body.hashes or {}).items():
        if not str(k).isdigit():
            continue
        hv = str(v or "").strip().lower()
        if hex_re.match(hv) and hv not in ("0000000000000000", "ffffffffffffffff"):
            clean[int(k)] = hv
    saved = db.update_listing_image_hashes(clean) if clean else 0
    return {"saved": saved, "remaining": db.count_listings_missing_image_hash()}


@app.patch("/api/matches/{match_id}", dependencies=[Depends(require_auth)])
async def api_update_match_status(match_id: int, body: MatchStatusRequest):
    try:
        ok = db.update_match_status(
            match_id,
            status=body.user_status,
            user_note=body.user_note if body.update_note else ...,
            pipeline_status=body.pipeline_status if body.pipeline_status is not None else ...,
            inspection_checklist=body.inspection_checklist if body.update_inspection else ...,
            inspection_score=body.inspection_score if body.update_inspection_score else ...,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not ok:
        raise HTTPException(status_code=404, detail="Match not found")
    return {
        "ok": True,
        "match_id": match_id,
        "user_status": body.user_status,
        "user_note": body.user_note,
        "pipeline_status": body.pipeline_status,
        "inspection_checklist": body.inspection_checklist,
        "inspection_score": body.inspection_score,
    }


@app.get("/api/health", dependencies=[Depends(require_auth)])
async def api_health():
    return _build_health_payload()


@app.get("/api/settings", dependencies=[Depends(require_auth)])
async def api_get_settings():
    return {"settings": db.get_settings()}


@app.put("/api/settings", dependencies=[Depends(require_auth)])
async def api_update_settings(body: SettingsUpdateRequest):
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    return {"settings": db.update_settings(updates)}


@app.post("/api/settings/test-telegram", dependencies=[Depends(require_auth)])
async def api_test_telegram(body: TestTelegramRequest):
    s = db.get_settings()
    token = (body.telegram_bot_token or s.get("telegram_bot_token") or "").strip()
    chat_id = (body.telegram_chat_id or s.get("telegram_chat_id") or "").strip()
    if not token or not chat_id:
        raise HTTPException(status_code=400, detail="Enter both Telegram Bot Token and Chat ID first.")
    try:
        await notifier.send_test_alert(token=token, chat_id=chat_id)
        return {"ok": True, "message": "Test alert sent to Telegram!"}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/settings/register-webhook", dependencies=[Depends(require_auth)])
async def api_register_webhook(body: RegisterWebhookRequest):
    base = body.base_url.strip().rstrip("/")
    if not base.startswith("https://"):
        raise HTTPException(status_code=400, detail="Telegram webhooks require an https:// URL (e.g. your Vercel URL).")
    webhook_url = f"{base}/api/telegram/webhook"
    try:
        await notifier.register_webhook(webhook_url, token_override=body.telegram_bot_token)
        return {"ok": True, "webhook_url": webhook_url}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/settings/flush-digest", dependencies=[Depends(require_auth)])
async def api_flush_digest():
    count = await scanner.flush_morning_digest_if_ready(force=True)
    return {"sent_events": count}


@app.post("/api/settings/send-weekly-macro", dependencies=[Depends(require_auth)])
async def api_send_weekly_macro():
    sent = await scanner.send_weekly_macro_if_due(force=True)
    return {"sent": sent}



# ---------- Gemini AI Advisor Endpoints (Free-Tier First, Cached & Quota-Guarded) ----------
@app.get("/api/ai/status", dependencies=[Depends(require_auth)])
async def api_ai_status():
    return ai_advisor.get_status()


@app.post("/api/ai/test", dependencies=[Depends(require_auth)])
async def api_ai_test(body: AiTestRequest):
    try:
        return await ai_advisor.test_connection(api_key_override=body.gemini_api_key)
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/ai/audit/{match_id}", dependencies=[Depends(require_auth)])
async def api_ai_audit(
    match_id: int,
    lang: str = Query(default="en"),
    force: bool = Query(default=False),
):
    match = db.get_match_by_id(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Listing match not found")
    try:
        return await ai_advisor.audit_listing(match, lang=lang, force=force)
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/ai/photo/{match_id}", dependencies=[Depends(require_auth)])
async def api_ai_photo(
    match_id: int,
    body: Optional[AiPhotoRequest] = None,
    lang: str = Query(default="en"),
    force: bool = Query(default=False),
):
    match = db.get_match_by_id(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Listing match not found")
    try:
        return await ai_advisor.inspect_listing_photo(
            match,
            lang=lang,
            force=force,
            image_b64_override=body.image_b64 if body else None,
            mime_type_override=body.mime_type if body else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/ai/negotiate/{match_id}", dependencies=[Depends(require_auth)])
async def api_ai_negotiate(
    match_id: int,
    lang: str = Query(default="en"),
    force: bool = Query(default=False),
):
    match = db.get_match_by_id(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Listing match not found")
    try:
        return await ai_advisor.generate_negotiation_script(match, lang=lang, force=force)
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/ai/parse-radar", dependencies=[Depends(require_auth)])
async def api_ai_parse_radar(body: AiRadarPromptRequest):
    try:
        return await ai_advisor.parse_natural_radar(body.prompt, lang=body.lang)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/ai/compare-saved", dependencies=[Depends(require_auth)])
async def api_ai_compare_saved(body: AiCompareRequest):
    saved = db.list_matches(include_baseline=True, status_filter="saved", limit=50)
    try:
        return await ai_advisor.compare_saved_finalists(saved, lang=body.lang, force=body.force)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))



@app.post("/api/ai/briefing", dependencies=[Depends(require_auth)])
async def api_ai_briefing(body: AiCompareRequest):
    matches = db.list_matches(include_baseline=True, status_filter="all", limit=120)
    saved = db.list_matches(include_baseline=True, status_filter="saved", limit=50)
    macro = db.get_weekly_macro_summary()
    try:
        return await ai_advisor.generate_daily_briefing(
            matches, saved, macro, lang=body.lang, force=body.force
        )
    except AiConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except AiQuotaError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.get("/api/ai/top-picks", dependencies=[Depends(require_auth)])
async def api_ai_top_picks_get(
    max_usd: int = Query(default=57000, ge=25000, le=150000),
    min_rooms: int = Query(default=3, ge=1, le=5),
    lang: str = Query(default="ru"),
    force: bool = Query(default=False),
):
    """Independent wide-market AI Top 3 picks across ALL Ashgabat districts, outskirts & Änew city."""
    try:
        return await ai_advisor.generate_market_top_picks(
            max_usd=max_usd,
            min_rooms=min_rooms,
            lang=lang,
            force=force,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/ai/top-picks", dependencies=[Depends(require_auth)])
async def api_ai_top_picks_post(body: AiTopPicksRequest):
    """Force-refresh or fetch Independent wide-market AI Top 3 picks across ALL Ashgabat, outskirts & Änew."""
    try:
        return await ai_advisor.generate_market_top_picks(
            max_usd=body.max_usd,
            min_rooms=body.min_rooms,
            lang=body.lang,
            force=body.force,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
