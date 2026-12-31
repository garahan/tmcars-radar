from __future__ import annotations

import hashlib
import json
import logging
import sqlite3
import statistics
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:
    psycopg = None  # type: ignore
    dict_row = None  # type: ignore

try:
    from vercel.blob import sync as vercel_blob_sync
except ImportError:
    vercel_blob_sync = None  # type: ignore

from app.config import (
    BLOB_DB_PATHNAME,
    BLOB_READ_WRITE_TOKEN,
    DATABASE_URL,
    DB_PATH,
    DEFAULT_TIMEZONE,
    ENV_GEMINI_API_KEY,
    ENV_TELEGRAM_BOT_TOKEN,
    ENV_TELEGRAM_CHAT_ID,
)
from app.extractor import (
    compute_negotiation_power,
    decode_listing_intel,
    estimate_all_in_and_yield,
    extract_district,
    extract_floor,
    extract_floor_pair,
    extract_land_sotok,
    extract_listing_tags,
    extract_renovation_tier,
    extract_rooms,
    normalize_price_usd_tmt,
    parse_days_on_market,
)
from app.photo_hash import are_photos_visually_same, dhash_hamming_distance, normalize_image_url
from app.url_builder import build_tmcars_url

logger = logging.getLogger("tmcars_radar.db")

_CENSUS_SNAPSHOT_PATH = Path(__file__).resolve().parent / "market_snapshot.json"
_CENSUS_BENCHMARKS_CACHE: Optional[Dict[str, Dict[str, Any]]] = None
_CENSUS_RAW_CACHE: Optional[Dict[str, Any]] = None


def _get_census_raw() -> Optional[Dict[str, Any]]:
    global _CENSUS_RAW_CACHE
    if _CENSUS_RAW_CACHE is None and _CENSUS_SNAPSHOT_PATH.exists():
        try:
            _CENSUS_RAW_CACHE = json.loads(_CENSUS_SNAPSHOT_PATH.read_text(encoding="utf-8"))
        except Exception:
            return None
    return _CENSUS_RAW_CACHE


def _get_census_benchmarks() -> Dict[str, Dict[str, Any]]:
    """Map lowercase district name -> census stats (median_usd, median_usd_per_m2, zone, median_by_rooms)."""
    global _CENSUS_BENCHMARKS_CACHE
    if _CENSUS_BENCHMARKS_CACHE is None:
        raw = _get_census_raw() or {}
        out: Dict[str, Dict[str, Any]] = {}
        for d in raw.get("districts") or []:
            name = str(d.get("district") or "").strip()
            if name:
                out[name.lower()] = d
        _CENSUS_BENCHMARKS_CACHE = out
    return _CENSUS_BENCHMARKS_CACHE


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


DEFAULT_SETTINGS: Dict[str, str] = {
    "telegram_bot_token": ENV_TELEGRAM_BOT_TOKEN,
    "telegram_chat_id": ENV_TELEGRAM_CHAT_ID,
    "telegram_enabled": "true" if (ENV_TELEGRAM_BOT_TOKEN and ENV_TELEGRAM_CHAT_ID) else "false",
    "alert_mode": "smart",          # sniper | smart | deals | all
    "alert_min_score": "70",        # minimum Opportunity Score (10..99) in smart mode
    "alert_skip_vip": "true",       # skip VIP/agency ads from Telegram buzzes
    "alert_skip_risks": "true",     # skip ipoteka & pod snos demolition ads from Telegram buzzes
    "alert_priority_district": "30 mkr",
    "alert_bundle_multi": "true",   # bundle 2+ worthy matches in a scan into 1 Telegram message
    "alert_max_per_scan": "2",      # hard anti-spam cap per radar scan
    "ideal_rooms": "3",             # target room count (e.g. "3", "2,3", or "any")
    "ideal_min_usd": "45000",       # ideal budget floor (USD)
    "ideal_max_usd": "55000",       # ideal budget ceiling (USD)
    "ideal_areas": "30 mkr,center,mir",  # target areas/zones (comma-separated)
    "dnd_enabled": "true",
    "dnd_start": "23:00",
    "dnd_end": "08:00",
    "timezone": DEFAULT_TIMEZONE,
    "health_alert_threshold": "5",
    "usd_to_tmt_rate": "19.5",
    "display_currency": "auto",
    "weekly_macro_enabled": "true",
    "weekly_macro_last_sent": "",
    "ui_theme": "midnight",
    "gemini_api_key": ENV_GEMINI_API_KEY,
    "ai_enabled": "true",
    "ai_daily_limit": "25",
    "ai_model_fast": "gemini-3.5-flash-lite",
    "ai_model_vision": "gemini-3.5-flash-lite",
}


class Database:
    """
    Triple-mode database layer:
    1. PostgreSQL (Neon / Supabase) when `database_url` starts with postgres:// or postgresql://
    2. SQLite + Private Vercel Blob sync when `blob_token` is set (zero external DB, free on Vercel!)
    3. Local SQLite (WAL mode) otherwise
    """

    def __init__(
        self,
        db_path: Path = DB_PATH,
        database_url: Optional[str] = None,
        blob_token: Optional[str] = None,
    ) -> None:
        raw_url = DATABASE_URL if database_url is None else database_url
        self.database_url = (raw_url or "").strip()
        self.is_postgres = self.database_url.startswith(("postgres://", "postgresql://"))
        self.db_path = Path(db_path)

        raw_blob = BLOB_READ_WRITE_TOKEN if blob_token is None else blob_token
        self.blob_token = (raw_blob or "").strip()
        self.is_blob_backed = (not self.is_postgres) and bool(self.blob_token) and (vercel_blob_sync is not None)
        self._batch_depth = 0
        self._batch_dirty = False
        self._last_blob_url: Optional[str] = None
        self._last_blob_pull_mono: float = 0.0
        self._blob_err_until_mono: float = 0.0
        self._last_pushed_sha256: Optional[str] = None
        self._push_count: int = 0
        self.last_blob_error: Optional[str] = None
        self.last_blob_synced_at: Optional[str] = None

        if self.is_postgres:
            if psycopg is None:
                raise RuntimeError("psycopg is required for PostgreSQL DATABASE_URL")
        else:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            if self.is_blob_backed:
                self.sync_pull()

        self.init_schema()

    @property
    def backend_name(self) -> str:
        if self.is_postgres:
            return "postgres"
        if self.is_blob_backed:
            return "sqlite+blob"
        return "sqlite"

    def sync_pull(self, *, min_age_seconds: float = 0.0) -> bool:
        """
        Strongly consistent pull from Private Vercel Blob using immutable timestamped
        snapshots (`tmcars-radar/snap-*.sqlite`) with optional short read TTL.
        """
        if not self.is_blob_backed or vercel_blob_sync is None:
            return False
        now_mono = time.monotonic()
        if min_age_seconds > 0.0 and now_mono < self._blob_err_until_mono:
            return False
        if (
            min_age_seconds > 0.0
            and self._last_blob_pull_mono > 0.0
            and self.db_path.exists()
            and (now_mono - self._last_blob_pull_mono) < min_age_seconds
        ):
            return True
        try:
            snaps = list(vercel_blob_sync.query_blobs(prefix="tmcars-radar/snap-"))
            target_url: Optional[str] = None
            if snaps:
                # Sort by pathname (lexicographic ms timestamp) and uploaded_at descending
                snaps.sort(
                    key=lambda b: (getattr(b, "pathname", ""), str(getattr(b, "uploaded_at", ""))),
                    reverse=True,
                )
                target_url = snaps[0].url
            else:
                # Legacy fallback on first migration
                target_url = BLOB_DB_PATHNAME

            if target_url and target_url == self._last_blob_url and self.db_path.exists():
                self._last_blob_pull_mono = time.monotonic()
                return True

            res = vercel_blob_sync.get_blob(target_url, access="private")
            body = getattr(res, "body", None) if res is not None else None
            if body:
                tmp_file = self.db_path.with_suffix(".db.tmp")
                tmp_file.write_bytes(body)
                tmp_file.replace(self.db_path)
                self._last_blob_url = target_url
                self._last_blob_pull_mono = time.monotonic()
                self._blob_err_until_mono = 0.0
                self._last_pushed_sha256 = hashlib.sha256(body).hexdigest()
                self.last_blob_error = None
                self.last_blob_synced_at = utc_now_iso()
                # Ensure additive schema migrations exist on freshly pulled snapshots
                try:
                    c = sqlite3.connect(str(self.db_path), timeout=10.0)
                    cols = {r[1] for r in c.execute("PRAGMA table_info(radar_matches)").fetchall()}
                    if cols:
                        if "user_note" not in cols:
                            c.execute("ALTER TABLE radar_matches ADD COLUMN user_note TEXT")
                        if "pipeline_status" not in cols:
                            c.execute("ALTER TABLE radar_matches ADD COLUMN pipeline_status TEXT NOT NULL DEFAULT 'watching'")
                        if "inspection_json" not in cols:
                            c.execute("ALTER TABLE radar_matches ADD COLUMN inspection_json TEXT")
                        if "inspection_score" not in cols:
                            c.execute("ALTER TABLE radar_matches ADD COLUMN inspection_score INTEGER")
                    lcols = {r[1] for r in c.execute("PRAGMA table_info(listings)").fetchall()}
                    if lcols and "image_hash" not in lcols:
                        c.execute("ALTER TABLE listings ADD COLUMN image_hash TEXT")
                    c.execute(
                        """
                        CREATE TABLE IF NOT EXISTS district_snapshots (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            snapshot_date TEXT NOT NULL,
                            district TEXT NOT NULL,
                            zone TEXT NOT NULL DEFAULT 'Center',
                            sub_city_id TEXT,
                            total_on_tmcars INTEGER NOT NULL DEFAULT 0,
                            sample_size INTEGER NOT NULL DEFAULT 0,
                            median_usd INTEGER,
                            p25_usd INTEGER,
                            p75_usd INTEGER,
                            median_ppm2_usd REAL,
                            budget_40_55_pct REAL,
                            owner_pct REAL,
                            avg_days_on_market REAL,
                            captured_at TEXT NOT NULL,
                            UNIQUE(snapshot_date, district)
                        )
                        """
                    )
                    c.execute(
                        "CREATE INDEX IF NOT EXISTS idx_district_snapshots_dist_date ON district_snapshots(district, snapshot_date DESC)"
                    )
                    c.execute(
                        """
                        CREATE TABLE IF NOT EXISTS ai_cache (
                            cache_key TEXT PRIMARY KEY,
                            task_type TEXT NOT NULL,
                            model TEXT NOT NULL,
                            response_json TEXT NOT NULL,
                            tokens_used INTEGER NOT NULL DEFAULT 0,
                            created_at TEXT NOT NULL
                        )
                        """
                    )
                    c.execute(
                        """
                        CREATE TABLE IF NOT EXISTS ai_usage (
                            usage_date TEXT PRIMARY KEY,
                            calls_count INTEGER NOT NULL DEFAULT 0,
                            tokens_total INTEGER NOT NULL DEFAULT 0
                        )
                        """
                    )
                    c.commit()
                    c.close()
                except Exception:
                    pass
                return True
        except Exception as exc:
            msg = str(exc)
            if "not found" not in msg.lower() and "404" not in msg.lower():
                self.last_blob_error = f"pull: {msg}"
                # Back off 60s on 403/quota errors so read requests stay instant instead of waiting on doomed retries
                self._blob_err_until_mono = time.monotonic() + 60.0
                logger.warning("Blob sync_pull warning: %s", exc)
        return False

    def sync_push(self) -> bool:
        """
        Upload a new immutable SQLite snapshot (`tmcars-radar/snap-<ms>.sqlite`) so reads
        are 100% consistent immediately. Deduplicates identical bytes via SHA-256 and prunes
        older snapshots every 10 pushes to stay well within Vercel Blob's free-tier op limits.
        """
        if not self.is_blob_backed or vercel_blob_sync is None:
            return False
        if not self.db_path.exists():
            return False
        if time.monotonic() < self._blob_err_until_mono:
            return False
        try:
            data = self.db_path.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            if digest == self._last_pushed_sha256:
                return True
            ts_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
            pathname = f"tmcars-radar/snap-{ts_ms:015d}.sqlite"
            uploaded = vercel_blob_sync.put_blob(
                pathname,
                data,
                access="private",
                add_random_suffix=True,
                allow_overwrite=False,
                content_type="application/x-sqlite3",
            )
            self._last_blob_url = getattr(uploaded, "url", None)
            self._last_pushed_sha256 = digest
            self._push_count += 1
            self._blob_err_until_mono = 0.0
            self.last_blob_error = None
            self.last_blob_synced_at = utc_now_iso()

            # Best-effort prune every 10 pushes (saves 90% of Blob Advanced `list` ops on free tier!)
            if self._push_count % 10 == 0:
                try:
                    snaps = list(vercel_blob_sync.query_blobs(prefix="tmcars-radar/snap-"))
                    if len(snaps) > 3:
                        snaps.sort(
                            key=lambda b: (getattr(b, "pathname", ""), str(getattr(b, "uploaded_at", ""))),
                            reverse=True,
                        )
                        old_urls = [b.url for b in snaps[3:]]
                        if old_urls:
                            vercel_blob_sync.delete_blob(old_urls)
                except Exception:
                    pass
            return True
        except Exception as exc:
            self.last_blob_error = f"push: {exc}"
            self._blob_err_until_mono = time.monotonic() + 60.0
            logger.error("Blob sync_push failed: %s", exc)
            return False

    @contextmanager
    def batch_writes(self) -> Iterator[None]:
        """Defer Blob uploads until the entire batch (e.g. 40-listing scan) finishes -> 1 PUT total."""
        self._batch_depth += 1
        try:
            yield
        finally:
            self._batch_depth -= 1
            if self._batch_depth == 0 and self._batch_dirty:
                self._batch_dirty = False
                self.sync_push()

    def _sql(self, query: str) -> str:
        if self.is_postgres:
            return query.replace("?", "%s")
        return query

    @contextmanager
    def connect(self, *, write: bool = True) -> Iterator[Any]:
        if self.is_postgres:
            # Serverless Postgres (e.g. Neon free tier) auto-suspends when idle and takes ~1-3s to wake.
            # Retry transient OperationalError up to 3 times so cold wakes never cause 500s.
            conn = None
            last_exc: Optional[Exception] = None
            for attempt in range(3):
                try:
                    conn = psycopg.connect(
                        self.database_url,
                        row_factory=dict_row,
                        connect_timeout=10,
                    )
                    break
                except Exception as exc:
                    last_exc = exc
                    if attempt < 2:
                        time.sleep(0.4 * (attempt + 1))
            if conn is None:
                assert last_exc is not None
                raise last_exc
            try:
                yield conn
                conn.commit()
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        else:
            conn = sqlite3.connect(str(self.db_path), timeout=30.0)
            conn.row_factory = sqlite3.Row
            # DELETE journal mode keeps SQLite in a single self-contained file for clean Blob sync
            journal = "DELETE" if self.is_blob_backed else "WAL"
            conn.execute(f"PRAGMA journal_mode={journal};")
            conn.execute("PRAGMA foreign_keys=ON;")
            mutated = False
            try:
                before_changes = conn.total_changes
                yield conn
                conn.commit()
                mutated = write and (conn.total_changes > before_changes)
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
            if mutated and self.is_blob_backed:
                if self._batch_depth > 0:
                    self._batch_dirty = True
                else:
                    self.sync_push()

    def _exec(self, conn: Any, query: str, params: Sequence[Any] = ()) -> Any:
        return conn.execute(self._sql(query), tuple(params))

    def _fetchone(self, conn: Any, query: str, params: Sequence[Any] = ()) -> Optional[Dict[str, Any]]:
        row = self._exec(conn, query, params).fetchone()
        return dict(row) if row is not None else None

    def _fetchall(self, conn: Any, query: str, params: Sequence[Any] = ()) -> List[Dict[str, Any]]:
        rows = self._exec(conn, query, params).fetchall()
        return [dict(r) for r in rows]

    def _insert_returning_id(self, conn: Any, query: str, params: Sequence[Any] = ()) -> int:
        if self.is_postgres:
            row = self._exec(conn, f"{query} RETURNING id", params).fetchone()
            return int(row["id"])
        cur = self._exec(conn, query, params)
        return int(cur.lastrowid)

    def init_schema(self) -> None:
        id_pk = "BIGSERIAL PRIMARY KEY" if self.is_postgres else "INTEGER PRIMARY KEY AUTOINCREMENT"
        bigint_pk = "BIGINT PRIMARY KEY" if self.is_postgres else "INTEGER PRIMARY KEY"
        bigint_col = "BIGINT" if self.is_postgres else "INTEGER"
        double_col = "DOUBLE PRECISION" if self.is_postgres else "REAL"

        statements = [
            f"""
            CREATE TABLE IF NOT EXISTS radars (
                id {id_pk},
                name TEXT NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1,
                subcategory_id {bigint_col},
                filters_json TEXT NOT NULL DEFAULT '{{}}',
                target_url TEXT NOT NULL,
                interval_seconds INTEGER NOT NULL DEFAULT 180,
                baseline_done INTEGER NOT NULL DEFAULT 0,
                last_scanned_at TEXT,
                last_total_count INTEGER,
                last_error TEXT,
                consecutive_failures INTEGER NOT NULL DEFAULT 0,
                health_alert_sent INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS listings (
                id {bigint_pk},
                title TEXT NOT NULL,
                href TEXT NOT NULL,
                price {bigint_col},
                parsed_price {bigint_col},
                effective_price {bigint_col},
                area_m2 {double_col},
                price_per_m2 {double_col},
                city_name TEXT,
                description TEXT,
                image_url TEXT,
                image_hash TEXT,
                is_vip INTEGER NOT NULL DEFAULT 0,
                elapsed_time TEXT,
                first_seen_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS price_history (
                id {id_pk},
                listing_id {bigint_col} NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
                price {bigint_col} NOT NULL,
                previous_price {bigint_col},
                delta {bigint_col},
                delta_pct {double_col},
                recorded_at TEXT NOT NULL
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_price_history_listing
                ON price_history(listing_id, recorded_at DESC)
            """,
            f"""
            CREATE TABLE IF NOT EXISTS radar_matches (
                id {id_pk},
                radar_id {bigint_col} NOT NULL REFERENCES radars(id) ON DELETE CASCADE,
                listing_id {bigint_col} NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
                is_baseline INTEGER NOT NULL DEFAULT 0,
                notified_at TEXT,
                user_status TEXT NOT NULL DEFAULT 'new',
                user_note TEXT,
                pipeline_status TEXT NOT NULL DEFAULT 'watching',
                inspection_json TEXT,
                inspection_score INTEGER,
                matched_at TEXT NOT NULL,
                UNIQUE(radar_id, listing_id)
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_matches_radar_matched
                ON radar_matches(radar_id, matched_at DESC)
            """,
            f"""
            CREATE TABLE IF NOT EXISTS scan_runs (
                id {id_pk},
                radar_id {bigint_col} NOT NULL REFERENCES radars(id) ON DELETE CASCADE,
                started_at TEXT NOT NULL,
                duration_ms INTEGER NOT NULL,
                status TEXT NOT NULL,
                items_fetched INTEGER NOT NULL DEFAULT 0,
                new_matches INTEGER NOT NULL DEFAULT 0,
                price_drops INTEGER NOT NULL DEFAULT 0,
                error_message TEXT
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_scan_runs_started
                ON scan_runs(started_at DESC)
            """,
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS notification_queue (
                id {id_pk},
                event_type TEXT NOT NULL,
                radar_id {bigint_col},
                listing_id {bigint_col},
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                sent_at TEXT
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_notif_queue_unsent
                ON notification_queue(sent_at, created_at)
            """,
            f"""
            CREATE TABLE IF NOT EXISTS district_snapshots (
                id {id_pk},
                snapshot_date TEXT NOT NULL,
                district TEXT NOT NULL,
                zone TEXT NOT NULL DEFAULT 'Center',
                sub_city_id TEXT,
                total_on_tmcars INTEGER NOT NULL DEFAULT 0,
                sample_size INTEGER NOT NULL DEFAULT 0,
                median_usd INTEGER,
                p25_usd INTEGER,
                p75_usd INTEGER,
                median_ppm2_usd {double_col},
                budget_40_55_pct {double_col},
                owner_pct {double_col},
                avg_days_on_market {double_col},
                captured_at TEXT NOT NULL,
                UNIQUE(snapshot_date, district)
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_district_snapshots_dist_date
                ON district_snapshots(district, snapshot_date DESC)
            """,
            """
            CREATE TABLE IF NOT EXISTS ai_cache (
                cache_key TEXT PRIMARY KEY,
                task_type TEXT NOT NULL,
                model TEXT NOT NULL,
                response_json TEXT NOT NULL,
                tokens_used INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS ai_usage (
                usage_date TEXT PRIMARY KEY,
                calls_count INTEGER NOT NULL DEFAULT 0,
                tokens_total INTEGER NOT NULL DEFAULT 0
            )
            """,
        ]

        with self.batch_writes():
            with self.connect() as conn:
                for stmt in statements:
                    self._exec(conn, stmt)
                # Safe additive migrations for existing SQLite/Postgres DBs
                try:
                    if self.is_postgres:
                        self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN IF NOT EXISTS user_note TEXT")
                        self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN IF NOT EXISTS pipeline_status TEXT NOT NULL DEFAULT 'watching'")
                        self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN IF NOT EXISTS inspection_json TEXT")
                        self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN IF NOT EXISTS inspection_score INTEGER")
                        self._exec(conn, "ALTER TABLE listings ADD COLUMN IF NOT EXISTS image_hash TEXT")
                    else:
                        cols = {r["name"] for r in self._fetchall(conn, "PRAGMA table_info(radar_matches)")}
                        if "user_note" not in cols:
                            self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN user_note TEXT")
                        if "pipeline_status" not in cols:
                            self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN pipeline_status TEXT NOT NULL DEFAULT 'watching'")
                        if "inspection_json" not in cols:
                            self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN inspection_json TEXT")
                        if "inspection_score" not in cols:
                            self._exec(conn, "ALTER TABLE radar_matches ADD COLUMN inspection_score INTEGER")
                        lcols = {r["name"] for r in self._fetchall(conn, "PRAGMA table_info(listings)")}
                        if "image_hash" not in lcols:
                            self._exec(conn, "ALTER TABLE listings ADD COLUMN image_hash TEXT")
                except Exception:
                    pass
                for k, v in DEFAULT_SETTINGS.items():
                    self._exec(
                        conn,
                        "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO NOTHING",
                        (k, v),
                    )
            try:
                self.seed_district_snapshots_from_census()
            except Exception as exc:
                logger.debug("Census snapshot seed skipped: %s", exc)

    # ---------- Settings ----------
    def get_settings(self) -> Dict[str, str]:
        with self.connect(write=False) as conn:
            rows = self._fetchall(conn, "SELECT key, value FROM settings")
        out = dict(DEFAULT_SETTINGS)
        for row in rows:
            out[row["key"]] = row["value"]
        return out

    def update_settings(self, updates: Dict[str, Any]) -> Dict[str, str]:
        with self.connect() as conn:
            for k, v in updates.items():
                if k not in DEFAULT_SETTINGS:
                    continue
                if isinstance(v, bool):
                    val = "true" if v else "false"
                else:
                    val = "" if v is None else str(v).strip()
                self._exec(
                    conn,
                    "INSERT INTO settings (key, value) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (k, val),
                )
        return self.get_settings()

    # ---------- Radars ----------
    def _row_to_radar(self, row: Dict[str, Any]) -> Dict[str, Any]:
        d = dict(row)
        d["id"] = int(d["id"])
        d["enabled"] = bool(d["enabled"])
        d["baseline_done"] = bool(d["baseline_done"])
        d["health_alert_sent"] = bool(d["health_alert_sent"])
        try:
            d["filters"] = json.loads(d.pop("filters_json") or "{}")
        except Exception:
            d["filters"] = {}
        return d

    def list_radars(self) -> List[Dict[str, Any]]:
        with self.connect(write=False) as conn:
            rows = self._fetchall(conn, "SELECT * FROM radars ORDER BY id DESC")
            if not rows:
                return []
            # Single batched query for all radar match counts (eliminates N+1 queries)
            count_rows = self._fetchall(
                conn,
                """
                SELECT
                    radar_id,
                    SUM(CASE WHEN is_baseline = 0 THEN 1 ELSE 0 END) AS new_total,
                    SUM(CASE WHEN is_baseline = 0 AND user_status = 'new' THEN 1 ELSE 0 END) AS unread_count,
                    COUNT(*) AS total_tracked
                FROM radar_matches
                GROUP BY radar_id
                """,
            )
            counts_by_radar = {int(c["radar_id"]): c for c in count_rows}

            # Single batched query for all radar medians
            med_rows = self._fetchall(
                conn,
                """
                SELECT rm.radar_id, l.effective_price, l.price_per_m2
                FROM radar_matches rm
                JOIN listings l ON l.id = rm.listing_id
                WHERE l.effective_price IS NOT NULL
                  AND l.effective_price >= 1000
                """,
            )
            prices_by_radar: Dict[int, List[int]] = {}
            ppm2_by_radar: Dict[int, List[float]] = {}
            for mr in med_rows:
                rid = int(mr["radar_id"])
                prices_by_radar.setdefault(rid, []).append(int(mr["effective_price"]))
                if mr["price_per_m2"] and float(mr["price_per_m2"]) >= 20.0:
                    ppm2_by_radar.setdefault(rid, []).append(float(mr["price_per_m2"]))

            radars: List[Dict[str, Any]] = []
            for row in rows:
                r = self._row_to_radar(row)
                rid = r["id"]
                counts = counts_by_radar.get(rid) or {}
                r["new_total"] = int(counts.get("new_total") or 0)
                r["unread_count"] = int(counts.get("unread_count") or 0)
                r["total_tracked"] = int(counts.get("total_tracked") or 0)
                ps = prices_by_radar.get(rid) or []
                pms = ppm2_by_radar.get(rid) or []
                r["median_stats"] = {
                    "sample_size": len(ps),
                    "median_price": int(round(statistics.median(ps))) if len(ps) >= 5 else None,
                    "median_price_per_m2": round(statistics.median(pms), 1) if len(pms) >= 5 else None,
                }
                radars.append(r)
            return radars

    def get_radar(self, radar_id: int) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            row = self._fetchone(conn, "SELECT * FROM radars WHERE id = ?", (radar_id,))
            if not row:
                return None
            r = self._row_to_radar(row)
            r["median_stats"] = self._compute_radar_median_conn(conn, radar_id)
            return r

    def create_radar(
        self,
        name: str,
        subcategory_id: Optional[int],
        filters: Dict[str, Any],
        interval_seconds: int = 180,
        enabled: bool = True,
    ) -> Dict[str, Any]:
        interval = max(60, int(interval_seconds))
        target_url = build_tmcars_url(subcategory_id, filters)
        now = utc_now_iso()
        with self.connect() as conn:
            radar_id = self._insert_returning_id(
                conn,
                """
                INSERT INTO radars (
                    name, enabled, subcategory_id, filters_json, target_url,
                    interval_seconds, baseline_done, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    name.strip(),
                    1 if enabled else 0,
                    subcategory_id,
                    json.dumps(filters, ensure_ascii=False),
                    target_url,
                    interval,
                    now,
                ),
            )
        return self.get_radar(radar_id)  # type: ignore[return-value]

    def update_radar(
        self,
        radar_id: int,
        *,
        name: Optional[str] = None,
        enabled: Optional[bool] = None,
        subcategory_id: Any = ...,
        filters: Optional[Dict[str, Any]] = None,
        interval_seconds: Optional[int] = None,
        reset_baseline: bool = False,
    ) -> Optional[Dict[str, Any]]:
        existing = self.get_radar(radar_id)
        if not existing:
            return None

        new_name = name.strip() if name is not None else existing["name"]
        new_enabled = existing["enabled"] if enabled is None else bool(enabled)
        new_subcat = existing["subcategory_id"] if subcategory_id is ... else subcategory_id
        new_filters = existing["filters"] if filters is None else filters
        new_interval = existing["interval_seconds"] if interval_seconds is None else max(60, int(interval_seconds))
        new_url = build_tmcars_url(new_subcat, new_filters)

        url_changed = new_url != existing["target_url"]
        new_baseline_done = 0 if (reset_baseline or url_changed) else (1 if existing["baseline_done"] else 0)

        with self.connect() as conn:
            self._exec(
                conn,
                """
                UPDATE radars
                SET name = ?, enabled = ?, subcategory_id = ?, filters_json = ?,
                    target_url = ?, interval_seconds = ?, baseline_done = ?
                WHERE id = ?
                """,
                (
                    new_name,
                    1 if new_enabled else 0,
                    new_subcat,
                    json.dumps(new_filters, ensure_ascii=False),
                    new_url,
                    new_interval,
                    new_baseline_done,
                    radar_id,
                ),
            )
        return self.get_radar(radar_id)

    def delete_radar(self, radar_id: int) -> bool:
        with self.connect() as conn:
            cur = self._exec(conn, "DELETE FROM radars WHERE id = ?", (radar_id,))
            return cur.rowcount > 0

    # ---------- Listings, Price Drops & Matches ----------
    def upsert_listing_and_check_price_drop(
        self,
        item: Dict[str, Any],
    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
        now = utc_now_iso()
        lid = int(item["id"])
        new_eff_price: Optional[int] = item.get("effective_price")

        with self.connect() as conn:
            existing = self._fetchone(
                conn,
                "SELECT id, price, parsed_price, effective_price FROM listings WHERE id = ?",
                (lid,),
            )

            price_drop_info: Optional[Dict[str, Any]] = None

            if existing is None:
                self._exec(
                    conn,
                    """
                    INSERT INTO listings (
                        id, title, href, price, parsed_price, effective_price,
                        area_m2, price_per_m2, city_name, description, image_url,
                        is_vip, elapsed_time, first_seen_at, last_seen_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        lid,
                        item["title"],
                        item["href"],
                        item.get("price"),
                        item.get("parsed_price"),
                        new_eff_price,
                        item.get("area_m2"),
                        item.get("price_per_m2"),
                        item.get("city_name"),
                        item.get("description"),
                        item.get("image_url"),
                        1 if item.get("is_vip") else 0,
                        item.get("elapsed_time"),
                        now,
                        now,
                    ),
                )
                if new_eff_price is not None:
                    self._exec(
                        conn,
                        """
                        INSERT INTO price_history (listing_id, price, previous_price, delta, delta_pct, recorded_at)
                        VALUES (?, ?, NULL, NULL, NULL, ?)
                        """,
                        (lid, new_eff_price, now),
                    )
                return True, None

            old_eff_price: Optional[int] = existing["effective_price"]
            self._exec(
                conn,
                """
                UPDATE listings
                SET title = ?, href = ?, price = ?, parsed_price = ?, effective_price = ?,
                    area_m2 = COALESCE(?, area_m2), price_per_m2 = COALESCE(?, price_per_m2),
                    city_name = ?, description = ?, image_url = COALESCE(?, image_url),
                    is_vip = ?, elapsed_time = ?, last_seen_at = ?
                WHERE id = ?
                """,
                (
                    item["title"],
                    item["href"],
                    item.get("price"),
                    item.get("parsed_price"),
                    new_eff_price,
                    item.get("area_m2"),
                    item.get("price_per_m2"),
                    item.get("city_name"),
                    item.get("description"),
                    item.get("image_url"),
                    1 if item.get("is_vip") else 0,
                    item.get("elapsed_time"),
                    now,
                    lid,
                ),
            )

            if new_eff_price is not None and old_eff_price != new_eff_price:
                delta = (new_eff_price - old_eff_price) if old_eff_price is not None else None
                delta_pct = (
                    round((delta / old_eff_price) * 100.0, 1)
                    if (delta is not None and old_eff_price and old_eff_price > 0)
                    else None
                )
                self._exec(
                    conn,
                    """
                    INSERT INTO price_history (listing_id, price, previous_price, delta, delta_pct, recorded_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (lid, new_eff_price, old_eff_price, delta, delta_pct, now),
                )
                if (
                    old_eff_price is not None
                    and delta is not None
                    and delta < 0
                    and delta_pct is not None
                    and delta_pct <= -1.0
                    and delta_pct >= -70.0
                ):
                    price_drop_info = {
                        "listing_id": lid,
                        "old_price": int(old_eff_price),
                        "new_price": int(new_eff_price),
                        "delta": int(delta),
                        "delta_pct": float(delta_pct),
                    }

            return False, price_drop_info

    # ---------- Perceptual Photo Fingerprinting (Same-Photo, Different-Price Shield) ----------
    def get_listings_missing_image_hash(
        self,
        *,
        listing_ids: Optional[Sequence[int]] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        with self.connect(write=False) as conn:
            if listing_ids is not None:
                ids = [int(x) for x in listing_ids]
                if not ids:
                    return []
                placeholders = ",".join("?" for _ in ids)
                return self._fetchall(
                    conn,
                    f"""
                    SELECT id, image_url
                    FROM listings
                    WHERE id IN ({placeholders})
                      AND image_url IS NOT NULL
                      AND TRIM(image_url) != ''
                      AND (image_hash IS NULL OR TRIM(image_hash) = '')
                    LIMIT ?
                    """,
                    [*ids, int(limit)],
                )
            return self._fetchall(
                conn,
                """
                SELECT id, image_url
                FROM listings
                WHERE image_url IS NOT NULL
                  AND TRIM(image_url) != ''
                  AND (image_hash IS NULL OR TRIM(image_hash) = '')
                ORDER BY last_seen_at DESC, id DESC
                LIMIT ?
                """,
                (int(limit),),
            )

    def count_listings_missing_image_hash(self) -> int:
        with self.connect(write=False) as conn:
            row = self._fetchone(
                conn,
                """
                SELECT COUNT(*) AS c
                FROM listings
                WHERE image_url IS NOT NULL
                  AND TRIM(image_url) != ''
                  AND (image_hash IS NULL OR TRIM(image_hash) = '')
                """,
            )
            return int((row or {}).get("c") or 0)

    def get_hashed_listing_ids(self, listing_ids: Sequence[int]) -> set[int]:
        ids = [int(x) for x in listing_ids]
        if not ids:
            return set()
        placeholders = ",".join("?" for _ in ids)
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                f"SELECT id FROM listings WHERE id IN ({placeholders}) AND image_hash IS NOT NULL AND TRIM(image_hash) != ''",
                ids,
            )
            return {int(r["id"]) for r in rows}

    def update_listing_image_hashes(self, hashes: Dict[int, str]) -> int:
        if not hashes:
            return 0
        updated = 0
        with self.connect() as conn:
            for lid, h in hashes.items():
                if not h:
                    continue
                cur = self._exec(
                    conn,
                    "UPDATE listings SET image_hash = ? WHERE id = ?",
                    (str(h).strip(), int(lid)),
                )
                updated += max(0, int(cur.rowcount or 0))
        return updated

    def record_match(
        self,
        radar_id: int,
        listing_id: int,
        *,
        is_baseline: bool,
    ) -> bool:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = self._exec(
                conn,
                """
                INSERT INTO radar_matches (
                    radar_id, listing_id, is_baseline, user_status, matched_at
                ) VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(radar_id, listing_id) DO NOTHING
                """,
                (
                    radar_id,
                    listing_id,
                    1 if is_baseline else 0,
                    "seen" if is_baseline else "new",
                    now,
                ),
            )
            return cur.rowcount > 0

    def mark_match_notified(self, radar_id: int, listing_id: int) -> None:
        with self.connect() as conn:
            self._exec(
                conn,
                "UPDATE radar_matches SET notified_at = ? WHERE radar_id = ? AND listing_id = ?",
                (utc_now_iso(), radar_id, listing_id),
            )

    def was_listing_ever_notified(self, listing_id: int) -> bool:
        """Cross-radar dedup: True if ANY radar already sent a Telegram alert for this listing."""
        with self.connect(write=False) as conn:
            row = self._fetchone(
                conn,
                "SELECT 1 AS hit FROM radar_matches WHERE listing_id = ? AND notified_at IS NOT NULL LIMIT 1",
                (listing_id,),
            )
            return row is not None

    def was_photo_ever_notified(
        self,
        image_hash: Optional[str],
        current_usd: Optional[int] = None,
    ) -> bool:
        """
        Anti-spam Same-Photo Telegram Dedup: returns True if a visually identical photo
        (Hamming distance <= 6) was ALREADY sent to Telegram at the same or cheaper price.
        Allows an alert through ONLY if the new re-post is >= $2,000 cheaper!
        """
        if not image_hash:
            return False
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                """
                SELECT DISTINCT l.id, l.image_hash, l.effective_price
                FROM radar_matches rm
                JOIN listings l ON l.id = rm.listing_id
                WHERE rm.notified_at IS NOT NULL
                  AND l.image_hash IS NOT NULL
                  AND TRIM(l.image_hash) != ''
                LIMIT 400
                """,
            )
        for r in rows:
            dist = dhash_hamming_distance(image_hash, r.get("image_hash"))
            if dist is not None and dist <= 6:
                prev_p = r.get("effective_price")
                # If the new posting is dramatically cheaper ($2,000+ less), DO alert the buyer!
                if current_usd and prev_p and int(prev_p) >= 5_000 and int(current_usd) <= int(prev_p) - 2_000:
                    continue
                return True
        return False

    def mark_radar_scan_result(
        self,
        radar_id: int,
        *,
        duration_ms: int,
        status: str,
        total_count: Optional[int] = None,
        items_fetched: int = 0,
        new_matches: int = 0,
        price_drops: int = 0,
        baseline_completed: bool = False,
        error_message: Optional[str] = None,
    ) -> Dict[str, Any]:
        now = utc_now_iso()
        with self.connect() as conn:
            self._exec(
                conn,
                """
                INSERT INTO scan_runs (
                    radar_id, started_at, duration_ms, status,
                    items_fetched, new_matches, price_drops, error_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    radar_id,
                    now,
                    duration_ms,
                    status,
                    items_fetched,
                    new_matches,
                    price_drops,
                    error_message,
                ),
            )
            self._exec(
                conn,
                """
                DELETE FROM scan_runs
                WHERE id NOT IN (SELECT id FROM scan_runs ORDER BY id DESC LIMIT 500)
                """,
            )
            if status == "ok":
                self._exec(
                    conn,
                    """
                    UPDATE radars
                    SET last_scanned_at = ?,
                        last_total_count = COALESCE(?, last_total_count),
                        last_error = NULL,
                        consecutive_failures = 0,
                        baseline_done = CASE WHEN ? = 1 THEN 1 ELSE baseline_done END
                    WHERE id = ?
                    """,
                    (now, total_count, 1 if baseline_completed else 0, radar_id),
                )
            else:
                self._exec(
                    conn,
                    """
                    UPDATE radars
                    SET last_scanned_at = ?,
                        last_error = ?,
                        consecutive_failures = consecutive_failures + 1
                    WHERE id = ?
                    """,
                    (now, error_message, radar_id),
                )
        return self.get_radar(radar_id)  # type: ignore[return-value]

    def set_health_alert_sent(self, radar_id: int, sent: bool) -> None:
        with self.connect() as conn:
            self._exec(
                conn,
                "UPDATE radars SET health_alert_sent = ? WHERE id = ?",
                (1 if sent else 0, radar_id),
            )

    # ---------- Opportunity Scoring & Median Benchmark ----------
    @staticmethod
    def compute_opportunity_score(item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute a 10..99 buyer Opportunity Score with transparent reason codes
        so the user immediately sees which listings deserve a phone call first.
        """
        score = 50.0
        reasons: List[str] = []
        tags = item.get("tags") or {}
        np = item.get("normalized_price") or {}
        usd = np.get("usd")

        deal_pct = item.get("deal_vs_median_pct")
        if deal_pct is not None:
            dp = float(deal_pct)
            if dp <= -20.0:
                score += 28.0
                reasons.append("deep_discount")
            elif dp <= -10.0:
                score += 20.0
                reasons.append("below_median")
            elif dp <= -5.0:
                score += 12.0
                reasons.append("good_value")
            elif dp >= 20.0:
                score -= 16.0
                reasons.append("overpriced")
            elif dp >= 10.0:
                score -= 8.0

        if item.get("latest_price_drop"):
            score += 14.0
            reasons.append("price_drop")

        if tags.get("is_owner_text"):
            score += 10.0
            reasons.append("owner")

        if tags.get("is_urgent"):
            score += 8.0
            reasons.append("urgent")

        if tags.get("is_docs_ready"):
            score += 6.0
            reasons.append("docs_ready")

        dom = item.get("days_on_market")
        if dom is not None:
            if int(dom) >= 14:
                score += 9.0
                reasons.append("negotiate_long")
            elif int(dom) >= 7:
                score += 5.0
                reasons.append("negotiate")

        if usd is not None and 40_000 <= int(usd) <= 55_000:
            score += 4.0

        if item.get("area_m2"):
            score += 2.0
        if item.get("image_url"):
            score += 2.0

        # Risk & friction deductions
        if tags.get("is_ipoteka"):
            score -= 16.0
            reasons.append("risk_ipoteka")
        if tags.get("is_demolition"):
            score -= 22.0
            reasons.append("risk_demolition")
        if tags.get("is_karobka"):
            score -= 7.0
            reasons.append("risk_karobka")
        if item.get("is_vip"):
            score -= 3.0

        final_score = int(max(10, min(99, round(score))))
        if final_score >= 76:
            grade = "A+"
        elif final_score >= 63:
            grade = "B+"
        elif final_score >= 46:
            grade = "C"
        else:
            grade = "D"

        return {
            "score": final_score,
            "grade": grade,
            "reasons": reasons[:4],
        }

    @staticmethod
    def evaluate_ideal_match(item: Dict[str, Any], settings: Dict[str, str]) -> Dict[str, Any]:
        """
        Evaluate how closely a listing matches the buyer's personal Ideal Target Profile
        (default: 3 rooms · $45,000–$55,000 · Center / 30 mkr / Mir 1–8).
        Returns `{tier: 'perfect' | 'near' | 'other', fit_score: 0..100, area_match: bool,
                  rooms_match: bool, budget_match: bool, reasons: [...], blockers: [...]}`.
        """
        raw_rooms = str(settings.get("ideal_rooms") or "3").strip().lower()
        target_rooms: set[int] = set()
        if raw_rooms and raw_rooms != "any":
            for tok in raw_rooms.replace(";", ",").split(","):
                tok = tok.strip().replace("+", "")
                if tok.isdigit():
                    target_rooms.add(int(tok))

        try:
            min_usd = int(float(settings.get("ideal_min_usd") or 45000))
        except ValueError:
            min_usd = 45000
        try:
            max_usd = int(float(settings.get("ideal_max_usd") or 55000))
        except ValueError:
            max_usd = 55000

        raw_areas = str(settings.get("ideal_areas") or "30 mkr,center,mir").strip().lower()
        area_tokens = [x.strip() for x in raw_areas.split(",") if x.strip()]

        dist = str(item.get("district") or "").strip().lower()
        zone = str(item.get("zone") or "").strip().lower()
        rooms = item.get("rooms")
        usd = (item.get("normalized_price") or {}).get("usd")
        tags = item.get("tags") or {}
        intel = item.get("listing_intel") or {}
        fv = item.get("fair_value") or {}
        neg = item.get("negotiation") or {}

        # 1. Area match (30 mkr, Center 1-11 mkr + central streets, Mir/Parahat 1-8)
        center_districts = {
            "30 mkr", "1 mkr", "2 mkr", "3 mkr", "4 mkr", "5 mkr", "6 mkr",
            "8 mkr", "9 mkr", "10 mkr", "11 mkr", "kim raýon", "kemine",
            "türkmenbaşy", "podwoýski", "sowetskiý", "aýtakow / oguzhan",
            "çehow / nyýazow", "dosaaf",
        }
        area_match = False
        is_top_priority_area = False
        if not area_tokens or "all" in area_tokens:
            area_match = True
        else:
            for tok in area_tokens:
                if tok == "center" and (zone == "center" or dist in center_districts):
                    area_match = True
                elif tok in ("mir", "mirs", "parahat") and ("mir " in dist or "parahat" in dist or dist == "moskowskiý"):
                    area_match = True
                    is_top_priority_area = True
                elif tok == "east" and zone == "east":
                    area_match = True
                elif tok == "south" and zone == "south":
                    area_match = True
                elif tok == "west" and zone == "west":
                    area_match = True
                elif tok == "north" and zone == "north":
                    area_match = True
                elif tok and dist and tok in dist:
                    area_match = True
                    if tok == "30 mkr":
                        is_top_priority_area = True

        # 2. Room match (also detect converted 2->3 so buyer isn't fooled!)
        conv_from = intel.get("converted_from_rooms")
        conv_to = intel.get("converted_to_rooms")
        is_converted_to_target = bool(conv_from and conv_to and conv_to in target_rooms and conv_from not in target_rooms)
        rooms_match = (not target_rooms) or (rooms is not None and int(rooms) in target_rooms and not is_converted_to_target)
        rooms_near = bool(
            not rooms_match
            and target_rooms
            and (
                is_converted_to_target
                or (rooms is not None and (int(rooms) + 1) in target_rooms and float(item.get("area_m2") or 0) >= 62.0)
            )
        )

        # 3. Budget match ($45k-$55k exact; up to +$3k if negotiable/below fair; under min_usd is a bargain if clean!)
        negotiable_flex = bool(
            intel.get("negotiability") == "negotiable"
            or tags.get("is_urgent")
            or neg.get("level") == "high"
            or (fv.get("diff_pct") is not None and float(fv["diff_pct"]) <= -5.0)
        )
        budget_match = False
        budget_near = False
        if usd is not None:
            u = int(usd)
            if (min_usd - 7000) <= u <= max_usd:
                budget_match = True
            elif max_usd < u <= (max_usd + 3000) and negotiable_flex:
                budget_match = True
            elif max_usd < u <= (max_usd + 6000):
                budget_near = True

        # 4. Hard risk blockers
        blockers: List[str] = []
        if tags.get("is_ipoteka"):
            blockers.append("ipoteka")
        if tags.get("is_demolition"):
            blockers.append("demolition")
        if is_converted_to_target:
            blockers.append("converted_rooms")

        # 5. Compute Fit Score (0..100) & Tier
        fit = 0
        reasons: List[str] = []
        if area_match:
            fit += 34 if is_top_priority_area else 30
            reasons.append("target_area")
        if rooms_match:
            fit += 34
            reasons.append("target_rooms")
        elif rooms_near:
            fit += 16
        if budget_match:
            fit += 30
            reasons.append("target_budget")
        elif budget_near:
            fit += 14
        if tags.get("is_owner_text"):
            fit += 6
            reasons.append("owner")
        if intel.get("clean_propiska") or tags.get("is_docs_ready"):
            fit += 4
        if intel.get("furnishing") == "full_included":
            fit += 4
        if blockers:
            fit = max(5, fit - 35)

        fit = max(0, min(100, fit))

        if area_match and rooms_match and budget_match and not blockers:
            tier = "perfect"
        elif (
            not ("ipoteka" in blockers or "demolition" in blockers)
            and area_match
            and (
                (rooms_match and (budget_near or usd is None))
                or (rooms_near and budget_match)
            )
        ):
            tier = "near"
        else:
            tier = "other"

        return {
            "tier": tier,
            "fit_score": fit,
            "area_match": area_match,
            "rooms_match": rooms_match,
            "budget_match": budget_match,
            "reasons": reasons,
            "blockers": blockers,
        }

    def _compute_radar_median_conn(self, conn: Any, radar_id: int) -> Dict[str, Any]:
        rows = self._fetchall(
            conn,
            """
            SELECT l.effective_price, l.price_per_m2
            FROM radar_matches rm
            JOIN listings l ON l.id = rm.listing_id
            WHERE rm.radar_id = ?
              AND l.effective_price IS NOT NULL
              AND l.effective_price >= 1000
            """,
            (radar_id,),
        )
        prices = [int(r["effective_price"]) for r in rows if r["effective_price"]]
        ppm2 = [
            float(r["price_per_m2"])
            for r in rows
            if r["price_per_m2"] and float(r["price_per_m2"]) >= 20.0
        ]
        return {
            "sample_size": len(prices),
            "median_price": int(round(statistics.median(prices))) if len(prices) >= 5 else None,
            "median_price_per_m2": round(statistics.median(ppm2), 1) if len(ppm2) >= 5 else None,
        }

    def get_radar_median(self, radar_id: int) -> Dict[str, Any]:
        with self.connect() as conn:
            return self._compute_radar_median_conn(conn, radar_id)

    def list_matches(
        self,
        *,
        radar_id: Optional[int] = None,
        include_baseline: bool = False,
        status_filter: Optional[str] = None,
        price_drops_only: bool = False,
        limit: int = 80,
    ) -> List[Dict[str, Any]]:
        where = ["1=1"]
        params: List[Any] = []
        if radar_id is not None:
            where.append("rm.radar_id = ?")
            params.append(radar_id)
        if not include_baseline:
            where.append("rm.is_baseline = 0")
        if status_filter and status_filter != "all":
            where.append("rm.user_status = ?")
            params.append(status_filter)
        else:
            where.append("rm.user_status != 'hidden'")
        if price_drops_only:
            where.append(
                "EXISTS (SELECT 1 FROM price_history ph WHERE ph.listing_id = l.id AND ph.delta < 0)"
            )

        query = f"""
            SELECT
                rm.id AS match_id,
                rm.radar_id,
                r.name AS radar_name,
                r.subcategory_id AS radar_subcategory_id,
                rm.is_baseline,
                rm.notified_at,
                rm.user_status,
                rm.user_note,
                rm.pipeline_status,
                rm.inspection_json,
                rm.inspection_score,
                rm.matched_at,
                l.*
            FROM radar_matches rm
            JOIN listings l ON l.id = rm.listing_id
            JOIN radars r ON r.id = rm.radar_id
            WHERE {' AND '.join(where)}
            ORDER BY rm.matched_at DESC, rm.id DESC
            LIMIT ?
        """
        params.append(limit)
        settings = self.get_settings()
        try:
            usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
        except ValueError:
            usd_rate = 19.5

        with self.connect(write=False) as conn:
            rows = self._fetchall(conn, query, params)
            if not rows:
                return []
            # Batch-fetch ALL price_history rows in 1 query (eliminates N+1 queries!)
            listing_ids = list({int(r["id"]) for r in rows})
            ph_by_listing: Dict[int, List[Dict[str, Any]]] = {}
            if listing_ids:
                placeholders = ",".join("?" for _ in listing_ids)
                all_ph = self._fetchall(
                    conn,
                    f"""
                    SELECT listing_id, price, previous_price, delta, delta_pct, recorded_at
                    FROM price_history
                    WHERE listing_id IN ({placeholders})
                    ORDER BY recorded_at ASC, id ASC
                    """,
                    listing_ids,
                )
                for ph in all_ph:
                    lid = int(ph.pop("listing_id"))
                    ph_by_listing.setdefault(lid, []).append(ph)

            medians_cache: Dict[int, Dict[str, Any]] = {}
            results: List[Dict[str, Any]] = []
            for d in rows:
                rid = int(d["radar_id"])
                if rid not in medians_cache:
                    medians_cache[rid] = self._compute_radar_median_conn(conn, rid)
                med = medians_cache[rid]
                d["is_vip"] = bool(d["is_vip"])
                d["is_baseline"] = bool(d["is_baseline"])
                d["full_url"] = (
                    f"https://tmcars.info{d['href']}"
                    if str(d["href"]).startswith("/")
                    else d["href"]
                )
                title_s = d.get("title") or ""
                desc_s = d.get("description") or ""
                d["district"] = extract_district(
                    title_s,
                    desc_s,
                    d.get("city_name") or "",
                )
                d["days_on_market"] = parse_days_on_market(
                    d.get("elapsed_time") or "",
                    d.get("first_seen_at"),
                )
                d["land_sotok"] = extract_land_sotok(title_s, desc_s)
                d["rooms"] = extract_rooms(title_s, desc_s)
                fl_num, fl_tot = extract_floor_pair(title_s, desc_s)
                d["floor"] = fl_num
                d["total_floors"] = fl_tot
                d["renovation_tier"] = extract_renovation_tier(title_s, desc_s)
                tags = extract_listing_tags(title_s, desc_s)
                d["property_type"] = tags["property_type"]
                d["tags"] = tags
                d["listing_intel"] = decode_listing_intel(
                    title_s,
                    desc_s,
                    floor=fl_num,
                    total_floors=fl_tot,
                    rooms=d["rooms"],
                    area_m2=d.get("area_m2"),
                    property_type=d["property_type"],
                )
                d["pipeline_status"] = d.get("pipeline_status") or "watching"
                raw_insp = d.pop("inspection_json", None)
                if raw_insp:
                    try:
                        d["inspection_checklist"] = json.loads(raw_insp)
                    except Exception:
                        d["inspection_checklist"] = {}
                else:
                    d["inspection_checklist"] = {}
                d["normalized_price"] = normalize_price_usd_tmt(
                    d.get("effective_price"),
                    subcategory_id=d.get("radar_subcategory_id"),
                    usd_to_tmt_rate=usd_rate,
                    area_m2=d.get("area_m2"),
                    text_hint=f"{title_s} {desc_s}",
                )

                ph_rows = ph_by_listing.get(int(d["id"])) or []
                d["price_history"] = ph_rows
                drops_count = sum(1 for p in ph_rows if p["delta"] is not None and p["delta"] < 0)
                latest_drop = next(
                    (p for p in reversed(ph_rows) if p["delta"] is not None and p["delta"] < 0),
                    None,
                )
                d["latest_price_drop"] = latest_drop

                deal_vs_median_pct: Optional[float] = None
                deal_basis: Optional[str] = None
                if d.get("price_per_m2") and med.get("median_price_per_m2"):
                    pct = round(
                        ((d["price_per_m2"] - med["median_price_per_m2"]) / med["median_price_per_m2"])
                        * 100.0,
                        1,
                    )
                    if -65.0 <= pct <= 150.0:
                        deal_vs_median_pct = pct
                        deal_basis = "m2"
                elif d.get("effective_price") and med.get("median_price"):
                    pct = round(
                        ((d["effective_price"] - med["median_price"]) / med["median_price"])
                        * 100.0,
                        1,
                    )
                    if -65.0 <= pct <= 150.0:
                        deal_vs_median_pct = pct
                        deal_basis = "price"
                d["deal_vs_median_pct"] = deal_vs_median_pct
                d["deal_basis"] = deal_basis
                d["radar_median"] = med
                opp = self.compute_opportunity_score(d)
                d["opportunity_score"] = opp["score"]
                d["opportunity_grade"] = opp["grade"]
                d["opportunity_reasons"] = opp["reasons"]

                # Pro Decision Intelligence: Fair Value AVM, Turnkey All-In + Rent ROI, Negotiation Power
                fv = self.compute_fair_value(d)
                d["fair_value"] = fv
                bench = _get_census_benchmarks().get((d.get("district") or "").lower()) or {}
                d["zone"] = bench.get("zone") or None
                np_info = d.get("normalized_price") or {}
                usd_val = np_info.get("usd")
                d["economics"] = estimate_all_in_and_yield(
                    usd=usd_val,
                    area_m2=d.get("area_m2"),
                    zone=d.get("zone"),
                    property_type=d.get("property_type") or "flat",
                    renovation_tier=d.get("renovation_tier") or "unknown",
                    rooms=d.get("rooms"),
                )
                d["negotiation"] = compute_negotiation_power(
                    usd=usd_val,
                    days_on_market=d.get("days_on_market"),
                    price_drops_count=drops_count,
                    is_urgent=bool(tags.get("is_urgent")),
                    is_owner_text=bool(tags.get("is_owner_text")),
                    fair_diff_pct=fv.get("diff_pct") if fv else deal_vs_median_pct,
                )
                d["ideal_match"] = self.evaluate_ideal_match(d, settings)
                results.append(d)
            self._attach_duplicate_clusters(results)
            return results

    def update_match_status(
        self,
        match_id: int,
        status: Optional[str] = None,
        user_note: Any = ...,
        pipeline_status: Any = ...,
        inspection_checklist: Any = ...,
        inspection_score: Any = ...,
    ) -> bool:
        sets: List[str] = []
        params: List[Any] = []
        if status is not None:
            if status not in ("new", "seen", "saved", "hidden"):
                raise ValueError("Invalid status")
            sets.append("user_status = ?")
            params.append(status)
        if user_note is not ...:
            clean_note = (str(user_note).strip()[:280] if user_note is not None else "") or None
            sets.append("user_note = ?")
            params.append(clean_note)
        if pipeline_status is not ...:
            ps = str(pipeline_status or "watching").strip().lower()
            if ps not in ("watching", "called", "visited", "negotiating", "rejected"):
                raise ValueError("Invalid pipeline_status")
            sets.append("pipeline_status = ?")
            params.append(ps)
        if inspection_checklist is not ...:
            if isinstance(inspection_checklist, dict):
                clean_cl = {str(k)[:32]: bool(v) for k, v in inspection_checklist.items()}
                sets.append("inspection_json = ?")
                params.append(json.dumps(clean_cl, ensure_ascii=False))
            elif inspection_checklist is None:
                sets.append("inspection_json = ?")
                params.append(None)
        if inspection_score is not ...:
            if inspection_score is None:
                sets.append("inspection_score = ?")
                params.append(None)
            else:
                sc = int(inspection_score)
                if not (1 <= sc <= 10):
                    raise ValueError("inspection_score must be 1..10")
                sets.append("inspection_score = ?")
                params.append(sc)
        if not sets:
            return False
        params.append(match_id)
        with self.connect() as conn:
            cur = self._exec(
                conn,
                f"UPDATE radar_matches SET {', '.join(sets)} WHERE id = ?",
                params,
            )
            return cur.rowcount > 0

    def get_market_pulse(
        self,
        *,
        radar_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Compute Market Pulse analytics: KPIs, District $/m² leaderboard, Top Deals, Price Drops & Days on Market."""
        settings = self.get_settings()
        try:
            usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
        except ValueError:
            usd_rate = 19.5

        items = self.list_matches(
            radar_id=radar_id,
            include_baseline=True,
            status_filter="all",
            limit=400,
        )

        # Deduplicate by canonical listing ID when viewing across all radars
        unique_map: Dict[int, Dict[str, Any]] = {}
        for it in items:
            lid = int(it["id"])
            if lid not in unique_map:
                unique_map[lid] = it
        unique_items = list(unique_map.values())

        usd_prices: List[int] = []
        tmt_prices: List[int] = []
        usd_ppm2_list: List[float] = []
        tmt_ppm2_list: List[float] = []
        days_list: List[int] = []
        district_buckets: Dict[str, Dict[str, Any]] = {}

        for it in unique_items:
            np = it.get("normalized_price") or {}
            u = np.get("usd")
            tm = np.get("tmt")
            upm2 = np.get("usd_per_m2")
            tpm2 = np.get("tmt_per_m2")
            dom = it.get("days_on_market")
            dist = it.get("district") or "Other"

            if u:
                usd_prices.append(int(u))
            if tm:
                tmt_prices.append(int(tm))
            if upm2 and upm2 >= 5.0:
                usd_ppm2_list.append(float(upm2))
            if tpm2 and tpm2 >= 20.0:
                tmt_ppm2_list.append(float(tpm2))
            if dom is not None:
                days_list.append(int(dom))

            b = district_buckets.setdefault(
                dist,
                {"district": dist, "count": 0, "usd": [], "tmt": [], "usd_per_m2": [], "tmt_per_m2": []},
            )
            b["count"] += 1
            if u:
                b["usd"].append(int(u))
            if tm:
                b["tmt"].append(int(tm))
            if upm2 and upm2 >= 5.0:
                b["usd_per_m2"].append(float(upm2))
            if tpm2 and tpm2 >= 20.0:
                b["tmt_per_m2"].append(float(tpm2))

        districts: List[Dict[str, Any]] = []
        for dist_name, b in district_buckets.items():
            districts.append(
                {
                    "district": dist_name,
                    "count": b["count"],
                    "priced_count": len(b["usd"]),
                    "median_usd": int(round(statistics.median(b["usd"]))) if b["usd"] else None,
                    "median_tmt": int(round(statistics.median(b["tmt"]))) if b["tmt"] else None,
                    "median_usd_per_m2": round(statistics.median(b["usd_per_m2"]), 1) if b["usd_per_m2"] else None,
                    "median_tmt_per_m2": round(statistics.median(b["tmt_per_m2"]), 1) if b["tmt_per_m2"] else None,
                    "min_usd": min(b["usd"]) if b["usd"] else None,
                    "max_usd": max(b["usd"]) if b["usd"] else None,
                }
            )
        districts.sort(key=lambda x: (x["median_usd_per_m2"] is None, x["median_usd_per_m2"] or 1e9, -x["count"]))

        # Top Deals Spotlight (lowest deal_vs_median_pct <= -5%)
        deals = [
            it for it in unique_items
            if it.get("deal_vs_median_pct") is not None and float(it["deal_vs_median_pct"]) <= -5.0
        ]
        deals.sort(key=lambda x: float(x["deal_vs_median_pct"]))

        # Recent Price Drops
        drops = [it for it in unique_items if it.get("latest_price_drop") is not None]
        drops.sort(key=lambda x: str(x["latest_price_drop"].get("recorded_at") or ""), reverse=True)

        # Longest on Market (best negotiation targets)
        sitting = [it for it in unique_items if it.get("days_on_market") is not None and int(it["days_on_market"]) >= 3]
        sitting.sort(key=lambda x: (-int(x["days_on_market"]), x.get("effective_price") or 1e12))

        # 1. AI Opportunity Board ("Call These First!")
        opp_ranked = sorted(
            unique_items,
            key=lambda x: (
                -int(x.get("opportunity_score") or 0),
                float(x["deal_vs_median_pct"]) if x.get("deal_vs_median_pct") is not None else 999.0,
                (x.get("normalized_price") or {}).get("usd") or 1e12,
            ),
        )
        a_plus_count = sum(1 for x in unique_items if int(x.get("opportunity_score") or 0) >= 76)

        # 2. Price Distribution Histogram (USD brackets with $40k-$55k sweet spot highlighted)
        hist_defs = [
            ("<$40k", 0, 39_999, False),
            ("$40k–45k", 40_000, 44_999, True),
            ("$45k–50k", 45_000, 49_999, True),
            ("$50k–55k", 50_000, 55_000, True),
            ("$55k–65k", 55_001, 65_000, False),
            ("$65k+", 65_001, 10_000_000, False),
        ]
        price_histogram: List[Dict[str, Any]] = []
        for label, lo, hi, in_target in hist_defs:
            cnt = sum(1 for p in usd_prices if lo <= p <= hi)
            price_histogram.append(
                {
                    "label": label,
                    "min_usd": lo if lo > 0 else None,
                    "max_usd": hi if hi < 10_000_000 else None,
                    "count": cnt,
                    "in_target": in_target,
                }
            )

        # Quartiles (P25 / P50 / P75)
        sorted_usd = sorted(usd_prices)
        p25_usd = sorted_usd[len(sorted_usd) // 4] if len(sorted_usd) >= 4 else (min(sorted_usd) if sorted_usd else None)
        p75_usd = sorted_usd[(3 * len(sorted_usd)) // 4] if len(sorted_usd) >= 4 else (max(sorted_usd) if sorted_usd else None)

        # 3. Value Scatter Plot Points (Area m² vs Price USD)
        scatter_points: List[Dict[str, Any]] = []
        for it in unique_items:
            np = it.get("normalized_price") or {}
            if it.get("area_m2") and np.get("usd") and float(it["area_m2"]) >= 15.0:
                scatter_points.append(
                    {
                        "id": it["id"],
                        "title": it["title"],
                        "district": it.get("district") or it.get("city_name") or "—",
                        "area_m2": float(it["area_m2"]),
                        "usd": int(np["usd"]),
                        "tmt": int(np["tmt"]) if np.get("tmt") else None,
                        "usd_per_m2": np.get("usd_per_m2"),
                        "tmt_per_m2": np.get("tmt_per_m2"),
                        "property_type": it.get("property_type") or "flat",
                        "rooms": it.get("rooms"),
                        "land_sotok": it.get("land_sotok"),
                        "opportunity_score": int(it.get("opportunity_score") or 50),
                        "full_url": it["full_url"],
                    }
                )

        # 4. Room-Count & Property-Type Price Matrix
        def _summarize_group(key: str, group_items: List[Dict[str, Any]]) -> Dict[str, Any]:
            us = [int((x.get("normalized_price") or {})["usd"]) for x in group_items if (x.get("normalized_price") or {}).get("usd")]
            ts = [int((x.get("normalized_price") or {})["tmt"]) for x in group_items if (x.get("normalized_price") or {}).get("tmt")]
            up = [float((x.get("normalized_price") or {})["usd_per_m2"]) for x in group_items if (x.get("normalized_price") or {}).get("usd_per_m2")]
            tp = [float((x.get("normalized_price") or {})["tmt_per_m2"]) for x in group_items if (x.get("normalized_price") or {}).get("tmt_per_m2")]
            return {
                "key": key,
                "count": len(group_items),
                "priced_count": len(us),
                "min_usd": min(us) if us else None,
                "median_usd": int(round(statistics.median(us))) if us else None,
                "max_usd": max(us) if us else None,
                "median_tmt": int(round(statistics.median(ts))) if ts else None,
                "median_usd_per_m2": round(statistics.median(up), 1) if up else None,
                "median_tmt_per_m2": round(statistics.median(tp), 1) if tp else None,
            }

        room_groups: Dict[str, List[Dict[str, Any]]] = {"1": [], "2": [], "3": [], "4": []}
        type_groups: Dict[str, List[Dict[str, Any]]] = {"house": [], "flat": [], "elitka": [], "dacha": []}
        for it in unique_items:
            r = it.get("rooms")
            if r:
                rk = "4" if int(r) >= 4 else str(int(r))
                room_groups[rk].append(it)
            pt = it.get("property_type") or "flat"
            if pt in type_groups:
                type_groups[pt].append(it)

        room_breakdown = [_summarize_group(k, v) for k, v in room_groups.items() if v]
        type_breakdown = [_summarize_group(k, v) for k, v in type_groups.items() if v]

        # 5. Market Signals & Buyer Risk Composition
        total_n = max(1, len(unique_items))
        sig_counts = {
            "owner": sum(1 for x in unique_items if (x.get("tags") or {}).get("is_owner_text")),
            "urgent": sum(1 for x in unique_items if (x.get("tags") or {}).get("is_urgent")),
            "docs_ready": sum(1 for x in unique_items if (x.get("tags") or {}).get("is_docs_ready")),
            "ipoteka": sum(1 for x in unique_items if (x.get("tags") or {}).get("is_ipoteka")),
            "karobka": sum(1 for x in unique_items if (x.get("tags") or {}).get("is_karobka")),
            "demolition": sum(1 for x in unique_items if (x.get("tags") or {}).get("is_demolition")),
            "vip": sum(1 for x in unique_items if x.get("is_vip")),
            "unpriced": sum(1 for x in unique_items if (x.get("normalized_price") or {}).get("usd") is None),
        }
        signals = {
            k: {"count": v, "pct": round((v / total_n) * 100.0, 1)}
            for k, v in sig_counts.items()
        }

        # 6. Reference District (30 mkr) vs Rest of Ashgabat Benchmark
        mkr30_usd = [
            int((x.get("normalized_price") or {})["usd"])
            for x in unique_items
            if (x.get("district") or "").lower() == "30 mkr" and (x.get("normalized_price") or {}).get("usd")
        ]
        other_usd = [
            int((x.get("normalized_price") or {})["usd"])
            for x in unique_items
            if (x.get("district") or "").lower() != "30 mkr" and (x.get("normalized_price") or {}).get("usd")
        ]
        mkr30_med = int(round(statistics.median(mkr30_usd))) if mkr30_usd else None
        other_med = int(round(statistics.median(other_usd))) if other_usd else None
        diff_pct = (
            round(((mkr30_med - other_med) / other_med) * 100.0, 1)
            if (mkr30_med and other_med and other_med > 0)
            else None
        )
        mkr30_vs_city = {
            "mkr30_count": sum(1 for x in unique_items if (x.get("district") or "").lower() == "30 mkr"),
            "mkr30_median_usd": mkr30_med,
            "mkr30_median_tmt": int(round(mkr30_med * usd_rate)) if mkr30_med else None,
            "city_count": sum(1 for x in unique_items if (x.get("district") or "").lower() != "30 mkr"),
            "city_median_usd": other_med,
            "city_median_tmt": int(round(other_med * usd_rate)) if other_med else None,
            "diff_pct": diff_pct,
        }

        # 7. Daily Supply Flow (Last 7 UTC days from first_seen_at / matched_at)
        daily_counts: Dict[str, int] = {}
        for it in unique_items:
            ts = str(it.get("first_seen_at") or it.get("matched_at") or "")
            day = ts[:10]
            if len(day) == 10 and day[4] == "-":
                daily_counts[day] = daily_counts.get(day, 0) + 1
        daily_activity = [
            {"date": d, "count": daily_counts[d]}
            for d in sorted(daily_counts.keys())[-7:]
        ]

        avg_opp = (
            round(sum(int(x.get("opportunity_score") or 50) for x in unique_items) / len(unique_items), 1)
            if unique_items
            else None
        )

        same_photo_conflicts = self.extract_same_photo_price_conflicts(unique_items)
        unhashed_photos_count = self.count_listings_missing_image_hash()

        return {
            "summary": {
                "total_listings": len(unique_items),
                "priced_listings": len(usd_prices),
                "area_listings": len(usd_ppm2_list),
                "median_usd": int(round(statistics.median(usd_prices))) if usd_prices else None,
                "median_tmt": int(round(statistics.median(tmt_prices))) if tmt_prices else None,
                "p25_usd": p25_usd,
                "p75_usd": p75_usd,
                "min_usd": min(usd_prices) if usd_prices else None,
                "max_usd": max(usd_prices) if usd_prices else None,
                "median_usd_per_m2": round(statistics.median(usd_ppm2_list), 1) if usd_ppm2_list else None,
                "median_tmt_per_m2": round(statistics.median(tmt_ppm2_list), 1) if tmt_ppm2_list else None,
                "hot_deals_count": len(deals),
                "a_plus_count": a_plus_count,
                "avg_opportunity_score": avg_opp,
                "price_drops_count": len(drops),
                "same_photo_conflicts_count": len(same_photo_conflicts),
                "unhashed_photos_count": unhashed_photos_count,
                "avg_days_on_market": round(sum(days_list) / len(days_list), 1) if days_list else None,
                "usd_to_tmt_rate": usd_rate,
                "display_currency": settings.get("display_currency") or "auto",
            },
            "opportunity_board": opp_ranked[:8],
            "price_histogram": price_histogram,
            "scatter_points": scatter_points[:80],
            "room_breakdown": room_breakdown,
            "type_breakdown": type_breakdown,
            "signals": signals,
            "mkr30_vs_city": mkr30_vs_city,
            "daily_activity": daily_activity,
            "districts": districts[:25],
            "top_deals": deals[:8],
            "recent_drops": drops[:8],
            "same_photo_conflicts": same_photo_conflicts[:12],
            "longest_on_market": sitting[:8],
        }

    def get_market_pulse_overlay(self, matches: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Lightweight overlay (same-photo conflicts, sitting >3d, 7d activity) for full-market pulse."""
        settings = self.get_settings()
        try:
            usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
        except ValueError:
            usd_rate = 19.5
        items = matches if matches is not None else self.list_matches(include_baseline=True, status_filter="all", limit=200)
        seen_ids: set[int] = set()
        unique_items: List[Dict[str, Any]] = []
        drops: List[Dict[str, Any]] = []
        sitting: List[Dict[str, Any]] = []
        day_counts: Dict[str, int] = {}
        for it in items:
            lid = int(it["id"])
            if lid in seen_ids:
                continue
            seen_ids.add(lid)
            unique_items.append(it)
            if it.get("latest_price_drop"):
                drops.append(it)
            if it.get("days_on_market") is not None and int(it["days_on_market"]) >= 3:
                sitting.append(it)
            day_key = str(it.get("first_seen_at") or it.get("matched_at") or "")[:10]
            if len(day_key) == 10:
                day_counts[day_key] = day_counts.get(day_key, 0) + 1
        drops.sort(key=lambda x: str((x.get("latest_price_drop") or {}).get("recorded_at") or ""), reverse=True)
        sitting.sort(key=lambda x: int(x.get("days_on_market") or 0), reverse=True)
        daily_activity = [{"date": d, "count": day_counts[d]} for d in sorted(day_counts.keys())[-7:]]
        same_photo_conflicts = self.extract_same_photo_price_conflicts(unique_items)
        return {
            "usd_to_tmt_rate": usd_rate,
            "recent_drops": drops[:8],
            "same_photo_conflicts": same_photo_conflicts[:12],
            "same_photo_conflicts_count": len(same_photo_conflicts),
            "unhashed_photos_count": self.count_listings_missing_image_hash(),
            "longest_on_market": sitting[:8],
            "daily_activity": daily_activity,
            "price_drops_count": len(drops),
        }

    def list_scan_runs(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self.connect(write=False) as conn:
            return self._fetchall(
                conn,
                """
                SELECT sr.*, r.name AS radar_name
                FROM scan_runs sr
                LEFT JOIN radars r ON r.id = sr.radar_id
                ORDER BY sr.id DESC
                LIMIT ?
                """,
                (limit,),
            )

    # ---------- Quiet Hours Notification Queue ----------
    def enqueue_notification(
        self,
        event_type: str,
        radar_id: Optional[int],
        listing_id: Optional[int],
        payload: Dict[str, Any],
    ) -> int:
        with self.connect() as conn:
            return self._insert_returning_id(
                conn,
                """
                INSERT INTO notification_queue (event_type, radar_id, listing_id, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (event_type, radar_id, listing_id, json.dumps(payload, ensure_ascii=False), utc_now_iso()),
            )

    def get_unsent_notifications(self) -> List[Dict[str, Any]]:
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                """
                SELECT * FROM notification_queue
                WHERE sent_at IS NULL
                ORDER BY id ASC
                """,
            )
            for d in rows:
                d["payload"] = json.loads(d.pop("payload_json"))
            return rows

    def mark_notifications_sent(self, ids: List[int]) -> None:
        if not ids:
            return
        now = utc_now_iso()
        placeholders = ",".join("?" for _ in ids)
        with self.connect() as conn:
            self._exec(
                conn,
                f"UPDATE notification_queue SET sent_at = ? WHERE id IN ({placeholders})",
                [now, *ids],
            )

    # ---------- Pro Analytics: Fair Value AVM & Duplicate/Makler Clusters ----------
    def compute_fair_value(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Estimate Fair Market Value (USD) for a listing using the 58-district Ashgabat
        market census (district + room-count median + district $/m² + property adjustments).
        """
        np_info = item.get("normalized_price") or {}
        usd = np_info.get("usd")
        if not usd or usd < 5_000:
            return None
        tags = item.get("tags") or {}
        if tags.get("is_ipoteka") and usd < 38_000:
            return None

        dist_key = str(item.get("district") or "").strip().lower()
        bench = _get_census_benchmarks().get(dist_key)
        if not bench:
            return None

        rooms = item.get("rooms")
        area = item.get("area_m2")
        med_by_rooms = bench.get("median_by_rooms") or {}
        room_est: Optional[float] = None
        if rooms is not None and str(rooms) in med_by_rooms:
            room_est = float(med_by_rooms[str(rooms)])

        m2_est: Optional[float] = None
        ppm2 = bench.get("median_usd_per_m2")
        if area and float(area) >= 16.0 and ppm2 and float(ppm2) >= 250.0:
            m2_est = float(area) * float(ppm2)

        dist_med = float(bench["median_usd"]) if bench.get("median_usd") else None

        basis = "district"
        confidence = "low"
        if room_est and m2_est:
            fair = 0.55 * m2_est + 0.45 * room_est
            basis = "district+rooms+m2"
            confidence = "high"
        elif m2_est:
            fair = m2_est
            basis = "district+m2"
            confidence = "high" if (bench.get("area_count") or 0) >= 6 else "medium"
        elif room_est:
            fair = room_est
            basis = "district+rooms"
            confidence = "medium"
        elif dist_med:
            fair = dist_med
            basis = "district"
            confidence = "low"
        else:
            return None

        # Mild property condition & class adjustment
        prop_type = item.get("property_type") or "flat"
        reno = item.get("renovation_tier") or "unknown"
        if prop_type == "elitka" and basis != "district+m2":
            fair *= 1.12
        if reno == "karobka":
            fair *= 0.90
        elif reno == "euro":
            fair *= 1.04

        fair_usd = int(round(fair / 500.0) * 500)
        if fair_usd <= 0:
            return None
        diff_usd = int(usd - fair_usd)
        diff_pct = round(((usd - fair_usd) / fair_usd) * 100.0, 1)
        if diff_pct < -65.0 or diff_pct > 180.0:
            return None
        return {
            "fair_usd": fair_usd,
            "diff_usd": diff_usd,
            "diff_pct": diff_pct,
            "confidence": confidence,
            "basis": basis,
        }

    @staticmethod
    def _attach_duplicate_clusters(items: List[Dict[str, Any]]) -> None:
        """
        Detect duplicate / multi-agency postings of the same property using TWO signals:
          1. Visual Photo Match (`same_photo`): identical normalized thumbnail URL OR
             perceptual 64-bit dHash Hamming distance <= 6 (works across ANY district,
             missing m², or rewritten title — catches agency re-posts at different prices!).
          2. Spec Match (`same_specs`): same canonical district + same rooms + compatible floor
             + area within ±3m² (or similar price within ±16% on same floor).
        Deduplicates by canonical listing ID so overlapping radars never flag a listing against itself.
        """
        for it in items:
            it["duplicate_cluster"] = None

        # Deduplicate by canonical listing id first
        by_lid: Dict[int, List[Dict[str, Any]]] = {}
        unique_reps: List[Dict[str, Any]] = []
        for it in items:
            lid = int(it["id"])
            if lid not in by_lid:
                by_lid[lid] = []
                unique_reps.append(it)
            by_lid[lid].append(it)

        n = len(unique_reps)
        if n < 2:
            return

        parent = list(range(n))

        def _find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def _union(x: int, y: int) -> None:
            rx, ry = _find(x), _find(y)
            if rx != ry:
                parent[ry] = rx

        photo_matched_indices: set[int] = set()

        # Pass 1A: Fast exact normalized image URL grouping
        url_groups: Dict[str, List[int]] = {}
        parsed_dhash_ints: List[Optional[int]] = []
        for idx, it in enumerate(unique_reps):
            nu = normalize_image_url(it.get("image_url"))
            if nu:
                url_groups.setdefault(nu, []).append(idx)
            ih = str(it.get("image_hash") or "").strip().lower()
            if len(ih) == 16:
                try:
                    parsed_dhash_ints.append(int(ih, 16))
                except ValueError:
                    parsed_dhash_ints.append(None)
            else:
                parsed_dhash_ints.append(None)

        for idxs in url_groups.values():
            if len(idxs) >= 2:
                first_i = idxs[0]
                photo_matched_indices.add(first_i)
                for other_i in idxs[1:]:
                    _union(first_i, other_i)
                    photo_matched_indices.add(other_i)

        # Pass 1B: Perceptual 64-bit dHash comparison (Hamming distance <= 6)
        hashed_indices = [i for i, v in enumerate(parsed_dhash_ints) if v is not None]
        for pos_a in range(len(hashed_indices)):
            i = hashed_indices[pos_a]
            hi = parsed_dhash_ints[i]
            assert hi is not None
            for pos_b in range(pos_a + 1, len(hashed_indices)):
                j = hashed_indices[pos_b]
                hj = parsed_dhash_ints[j]
                assert hj is not None
                if bin(hi ^ hj).count("1") <= 6:
                    _union(i, j)
                    photo_matched_indices.add(i)
                    photo_matched_indices.add(j)

        # Also catch prefixed sha: fallback hashes if Pillow wasn't available
        sha_groups: Dict[str, List[int]] = {}
        for idx, it in enumerate(unique_reps):
            ih = str(it.get("image_hash") or "").strip().lower()
            if ih.startswith("sha:"):
                sha_groups.setdefault(ih, []).append(idx)
        for idxs in sha_groups.values():
            if len(idxs) >= 2:
                first_i = idxs[0]
                photo_matched_indices.add(first_i)
                for other_i in idxs[1:]:
                    _union(first_i, other_i)
                    photo_matched_indices.add(other_i)

        # Pass 2: Spec-based duplicate matching (district + rooms + floor + area)
        spec_buckets: Dict[Tuple[str, int], List[int]] = {}
        for idx, it in enumerate(unique_reps):
            dist = str(it.get("district") or "").strip().lower()
            rooms = it.get("rooms")
            if not dist or dist in ("ashgabat", "ашхабад", "other", "unknown") or rooms is None:
                continue
            spec_buckets.setdefault((dist, int(rooms)), []).append(idx)

        for idxs in spec_buckets.values():
            if len(idxs) < 2:
                continue
            for pos_a in range(len(idxs)):
                i = idxs[pos_a]
                a = unique_reps[i]
                a_area = a.get("area_m2")
                a_floor = a.get("floor")
                a_usd = (a.get("normalized_price") or {}).get("usd")
                for pos_b in range(pos_a + 1, len(idxs)):
                    j = idxs[pos_b]
                    b = unique_reps[j]
                    b_area = b.get("area_m2")
                    b_floor = b.get("floor")
                    b_usd = (b.get("normalized_price") or {}).get("usd")
                    if a_floor is not None and b_floor is not None and a_floor != b_floor:
                        continue
                    same_unit = False
                    if a_area is not None and b_area is not None:
                        if abs(float(a_area) - float(b_area)) <= 3.0:
                            if not (a_usd and b_usd) or abs(a_usd - b_usd) / max(a_usd, b_usd) <= 0.25:
                                same_unit = True
                    elif a_floor is not None and b_floor is not None and a_floor == b_floor:
                        if a_usd and b_usd and abs(a_usd - b_usd) / max(a_usd, b_usd) <= 0.16:
                            same_unit = True
                    if same_unit:
                        _union(i, j)

        # Group connected components
        comps: Dict[int, List[int]] = {}
        for idx in range(n):
            comps.setdefault(_find(idx), []).append(idx)

        cluster_seq = 0
        for comp_idxs in comps.values():
            if len(comp_idxs) < 2:
                continue
            cluster_seq += 1
            has_photo_match = any(idx in photo_matched_indices for idx in comp_idxs)
            cid = f"{'photo' if has_photo_match else 'dup'}-{cluster_seq}"
            members = [unique_reps[idx] for idx in comp_idxs]
            priced = [
                (m, (m.get("normalized_price") or {}).get("usd"))
                for m in members
            ]
            valid_prices = [p for _, p in priced if p and p > 0]
            min_usd = min(valid_prices) if valid_prices else None
            max_usd = max(valid_prices) if valid_prices else None
            savings = (max_usd - min_usd) if (min_usd and max_usd and max_usd > min_usd) else 0
            same_photo_diff_price = bool(has_photo_match and savings > 0)

            peers = []
            for m, u in sorted(priced, key=lambda x: (x[1] is None, x[1] or 0)):
                peers.append(
                    {
                        "match_id": m.get("match_id"),
                        "listing_id": m.get("id"),
                        "usd": u,
                        "district": m.get("district") or m.get("city_name") or "",
                        "is_owner": bool((m.get("tags") or {}).get("is_owner_text")),
                        "is_vip": bool(m.get("is_vip")),
                        "title": str(m.get("title") or "")[:72],
                        "full_url": m.get("full_url"),
                        "image_url": m.get("image_url"),
                        "elapsed_time": m.get("elapsed_time"),
                    }
                )

            for rep in members:
                lid = int(rep["id"])
                for item_copy in by_lid[lid]:
                    m_usd = (item_copy.get("normalized_price") or {}).get("usd")
                    item_copy["duplicate_cluster"] = {
                        "cluster_id": cid,
                        "match_reason": "same_photo" if has_photo_match else "same_specs",
                        "same_photo": has_photo_match,
                        "same_photo_diff_price": same_photo_diff_price,
                        "cluster_size": len(members),
                        "cluster_min_usd": min_usd,
                        "cluster_max_usd": max_usd,
                        "savings_vs_highest_usd": savings,
                        "is_cheapest_in_cluster": bool(min_usd and m_usd and m_usd <= min_usd),
                        "peers": peers,
                    }

    @staticmethod
    def extract_same_photo_price_conflicts(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Return deduplicated photo-duplicate clusters where the SAME photo is listed
        at DIFFERENT prices (ordered by biggest potential savings first).
        """
        seen_cids: set[str] = set()
        conflicts: List[Dict[str, Any]] = []
        for it in items:
            dup = it.get("duplicate_cluster")
            if not dup or not dup.get("same_photo_diff_price"):
                continue
            cid = str(dup.get("cluster_id") or "")
            if not cid or cid in seen_cids:
                continue
            seen_cids.add(cid)
            peers = dup.get("peers") or []
            thumb = next((p.get("image_url") for p in peers if p.get("image_url")), it.get("image_url"))
            dist = next((p.get("district") for p in peers if p.get("district")), it.get("district") or "")
            min_u = dup.get("cluster_min_usd")
            max_u = dup.get("cluster_max_usd")
            sav = int(dup.get("savings_vs_highest_usd") or 0)
            pct = round((sav / max_u) * 100.0, 1) if (max_u and max_u > 0 and sav > 0) else None
            conflicts.append(
                {
                    "cluster_id": cid,
                    "cluster_size": dup.get("cluster_size", len(peers)),
                    "image_url": thumb,
                    "district": dist,
                    "min_usd": min_u,
                    "max_usd": max_u,
                    "savings_usd": sav,
                    "spread_pct": pct,
                    "peers": peers,
                }
            )
        conflicts.sort(key=lambda x: (-int(x.get("savings_usd") or 0), -int(x.get("cluster_size") or 0)))
        return conflicts

    # ---------- District Price History & Rolling Census Snapshots ----------
    def seed_district_snapshots_from_census(self) -> int:
        """Seed initial baseline rows into `district_snapshots` from `app/market_snapshot.json` if empty."""
        raw = _get_census_raw()
        if not raw:
            return 0
        captured_at = str(raw.get("captured_at") or utc_now_iso())
        snap_date = captured_at[:10]
        districts = raw.get("districts") or []
        if not districts:
            return 0
        with self.connect(write=False) as conn:
            cnt = self._fetchone(conn, "SELECT COUNT(*) AS c FROM district_snapshots")
            if cnt and int(cnt["c"]) > 0:
                return 0
        rows = []
        for d in districts:
            rows.append(
                {
                    "district": d.get("district"),
                    "zone": d.get("zone") or "Center",
                    "sub_city_id": str(d.get("sub_city_id") or ""),
                    "total_on_tmcars": int(d.get("count") or 0),
                    "sample_size": int(d.get("sample_size") or 0),
                    "median_usd": d.get("median_usd"),
                    "p25_usd": d.get("p25_usd"),
                    "p75_usd": d.get("p75_usd"),
                    "median_ppm2_usd": d.get("median_usd_per_m2"),
                    "budget_40_55_pct": d.get("budget_40_55_pct"),
                    "owner_pct": d.get("owner_pct"),
                    "avg_days_on_market": d.get("avg_days_on_market"),
                }
            )
        return self.upsert_district_snapshots(rows, snapshot_date=snap_date, captured_at=captured_at)

    def upsert_district_snapshots(
        self,
        rows: List[Dict[str, Any]],
        *,
        snapshot_date: Optional[str] = None,
        captured_at: Optional[str] = None,
    ) -> int:
        if not rows:
            return 0
        now_iso = captured_at or utc_now_iso()
        sdate = snapshot_date or now_iso[:10]
        inserted = 0
        with self.connect() as conn:
            for r in rows:
                dist = str(r.get("district") or "").strip()
                if not dist:
                    continue
                self._exec(
                    conn,
                    """
                    INSERT INTO district_snapshots (
                        snapshot_date, district, zone, sub_city_id,
                        total_on_tmcars, sample_size, median_usd, p25_usd, p75_usd,
                        median_ppm2_usd, budget_40_55_pct, owner_pct, avg_days_on_market, captured_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(snapshot_date, district) DO UPDATE SET
                        zone = excluded.zone,
                        sub_city_id = excluded.sub_city_id,
                        total_on_tmcars = excluded.total_on_tmcars,
                        sample_size = excluded.sample_size,
                        median_usd = excluded.median_usd,
                        p25_usd = excluded.p25_usd,
                        p75_usd = excluded.p75_usd,
                        median_ppm2_usd = excluded.median_ppm2_usd,
                        budget_40_55_pct = excluded.budget_40_55_pct,
                        owner_pct = excluded.owner_pct,
                        avg_days_on_market = excluded.avg_days_on_market,
                        captured_at = excluded.captured_at
                    """,
                    (
                        sdate,
                        dist,
                        str(r.get("zone") or "Center"),
                        str(r.get("sub_city_id") or "") or None,
                        int(r.get("total_on_tmcars") or 0),
                        int(r.get("sample_size") or 0),
                        r.get("median_usd"),
                        r.get("p25_usd"),
                        r.get("p75_usd"),
                        r.get("median_ppm2_usd"),
                        r.get("budget_40_55_pct"),
                        r.get("owner_pct"),
                        r.get("avg_days_on_market"),
                        now_iso,
                    ),
                )
                inserted += 1
        return inserted

    def get_districts_missing_today(self, snapshot_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return census districts that have not yet been refreshed for `snapshot_date` (UTC today)."""
        sdate = snapshot_date or utc_now_iso()[:10]
        raw = _get_census_raw() or {}
        all_dists = raw.get("districts") or []
        with self.connect(write=False) as conn:
            done_rows = self._fetchall(
                conn,
                "SELECT district FROM district_snapshots WHERE snapshot_date = ?",
                (sdate,),
            )
        done = {str(r["district"]).lower() for r in done_rows}
        # Prioritize high-inventory & popular districts first
        missing = [
            {
                "district": d["district"],
                "zone": d.get("zone") or "Center",
                "sub_city_id": str(d.get("sub_city_id") or ""),
                "priority": int(d.get("count") or 0),
            }
            for d in all_dists
            if d.get("sub_city_id") and str(d.get("district") or "").lower() not in done
        ]
        missing.sort(key=lambda x: x["priority"], reverse=True)
        return missing

    def get_census_status(self) -> Dict[str, Any]:
        today = utc_now_iso()[:10]
        raw = _get_census_raw() or {}
        total_districts = len(raw.get("districts") or [])
        with self.connect(write=False) as conn:
            today_row = self._fetchone(
                conn,
                "SELECT COUNT(*) AS c, MAX(captured_at) AS last_at FROM district_snapshots WHERE snapshot_date = ?",
                (today,),
            )
            days_row = self._fetchone(
                conn,
                "SELECT COUNT(DISTINCT snapshot_date) AS days, MIN(snapshot_date) AS first_day, MAX(snapshot_date) AS last_day FROM district_snapshots",
            )
        return {
            "today": today,
            "districts_total": total_districts,
            "districts_updated_today": int((today_row or {}).get("c") or 0),
            "last_captured_at": (today_row or {}).get("last_at") or (raw.get("captured_at") if raw else None),
            "history_days": int((days_row or {}).get("days") or 0),
            "first_date": (days_row or {}).get("first_day"),
            "last_date": (days_row or {}).get("last_day"),
        }

    def get_latest_district_snapshots_map(self) -> Dict[str, Dict[str, Any]]:
        """Latest snapshot per district plus change vs earliest available snapshot (for trend badges)."""
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                """
                SELECT snapshot_date, district, zone, total_on_tmcars, sample_size,
                       median_usd, p25_usd, p75_usd, median_ppm2_usd,
                       budget_40_55_pct, owner_pct, avg_days_on_market, captured_at
                FROM district_snapshots
                ORDER BY snapshot_date ASC
                """,
            )
        by_dist: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            by_dist.setdefault(str(r["district"]).lower(), []).append(r)

        out: Dict[str, Dict[str, Any]] = {}
        for key, series in by_dist.items():
            latest = dict(series[-1])
            first = series[0]
            price_chg_pct: Optional[float] = None
            ppm2_chg_pct: Optional[float] = None
            supply_chg_pct: Optional[float] = None
            if len(series) >= 2:
                if first.get("median_usd") and latest.get("median_usd"):
                    price_chg_pct = round(
                        ((latest["median_usd"] - first["median_usd"]) / first["median_usd"]) * 100.0,
                        1,
                    )
                if first.get("median_ppm2_usd") and latest.get("median_ppm2_usd"):
                    ppm2_chg_pct = round(
                        ((latest["median_ppm2_usd"] - first["median_ppm2_usd"]) / first["median_ppm2_usd"]) * 100.0,
                        1,
                    )
                if first.get("total_on_tmcars") and latest.get("total_on_tmcars"):
                    supply_chg_pct = round(
                        ((latest["total_on_tmcars"] - first["total_on_tmcars"]) / first["total_on_tmcars"]) * 100.0,
                        1,
                    )
            trend = "stable"
            if price_chg_pct is not None:
                if price_chg_pct <= -2.0:
                    trend = "cooling"
                elif price_chg_pct >= 2.0:
                    trend = "heating"
            dom = float(latest.get("avg_days_on_market") or 0)
            if dom > 0 and dom <= 3.0:
                liquidity = "high"
            elif dom <= 8.0:
                liquidity = "medium"
            else:
                liquidity = "slow"
            latest["history_points"] = len(series)
            latest["price_change_pct"] = price_chg_pct
            latest["ppm2_change_pct"] = ppm2_chg_pct
            latest["supply_change_pct"] = supply_chg_pct
            latest["trend"] = trend
            latest["liquidity"] = liquidity
            out[key] = latest
        return out

    def _compute_listing_monthly_cohorts(
        self,
        *,
        district_filter: Optional[str] = None,
        max_months: int = 12,
    ) -> List[Dict[str, Any]]:
        """
        Compute honest observed monthly median prices (`YYYY-MM`) from real TmCars listing
        post dates (`elapsed_time` / `first_seen_at`) stored in `listings`.
        Never fabricates data — only returns months with >= 2 clean priced listings.
        """
        settings = self.get_settings()
        try:
            usd_rate = float(settings.get("usd_to_tmt_rate") or 19.5)
        except ValueError:
            usd_rate = 19.5
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                """
                SELECT id, title, description, city_name, effective_price, area_m2,
                       elapsed_time, first_seen_at
                FROM listings
                WHERE effective_price IS NOT NULL AND effective_price > 0
                """,
            )
        now = datetime.now(timezone.utc)
        dl_filter = district_filter.strip().lower() if district_filter else None
        buckets: Dict[str, Dict[str, Any]] = {}
        for r in rows:
            title_s = r.get("title") or ""
            desc_s = r.get("description") or ""
            if dl_filter:
                dist = extract_district(title_s, desc_s, r.get("city_name") or "") or ""
                if dist.strip().lower() != dl_filter:
                    continue
            dom = parse_days_on_market(r.get("elapsed_time") or "", r.get("first_seen_at"))
            if dom is None or dom < 0 or dom > 420:
                continue
            tags = extract_listing_tags(title_s, desc_s)
            np_info = normalize_price_usd_tmt(
                r.get("effective_price"),
                subcategory_id=479,
                usd_to_tmt_rate=usd_rate,
                area_m2=r.get("area_m2"),
                text_hint=f"{title_s} {desc_s}",
            )
            usd = np_info.get("usd")
            if not usd or usd < 8_000 or usd > 1_500_000:
                continue
            if tags.get("is_ipoteka") and usd < 38_000:
                continue
            post_dt = now - timedelta(days=int(dom))
            ym = post_dt.strftime("%Y-%m")
            b = buckets.setdefault(ym, {"usd": [], "ppm2": []})
            b["usd"].append(int(usd))
            ppm2 = np_info.get("usd_per_m2")
            if ppm2 and 250.0 <= float(ppm2) <= 4500.0:
                b["ppm2"].append(float(ppm2))

        cohorts: List[Dict[str, Any]] = []
        for ym in sorted(buckets.keys())[-max_months:]:
            b = buckets[ym]
            if len(b["usd"]) < 2:
                continue
            cohorts.append(
                {
                    "snapshot_date": ym,
                    "month": ym,
                    "count": len(b["usd"]),
                    "median_usd": int(round(statistics.median(b["usd"]))),
                    "median_ppm2_usd": round(statistics.median(b["ppm2"]), 1) if b["ppm2"] else None,
                }
            )
        return cohorts

    def get_district_history(self, district: str, days: int = 90) -> Dict[str, Any]:
        dl = district.strip().lower()
        days_clamped = max(2, min(int(days or 90), 365))
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days_clamped)).date().isoformat()
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                """
                SELECT snapshot_date, district, zone, total_on_tmcars, sample_size,
                       median_usd, p25_usd, p75_usd, median_ppm2_usd,
                       budget_40_55_pct, owner_pct, avg_days_on_market, captured_at
                FROM district_snapshots
                WHERE LOWER(district) = ?
                ORDER BY snapshot_date ASC
                """,
                (dl,),
            )
        windowed = [r for r in rows if str(r.get("snapshot_date") or "") >= cutoff]
        series = windowed if windowed else (rows[-1:] if rows else [])
        latest = series[-1] if series else None
        first = series[0] if series else None
        price_chg = None
        ppm2_chg = None
        supply_chg = None
        if len(series) >= 2 and first and latest:
            if first.get("median_usd") and latest.get("median_usd"):
                price_chg = round(((latest["median_usd"] - first["median_usd"]) / first["median_usd"]) * 100.0, 1)
            if first.get("median_ppm2_usd") and latest.get("median_ppm2_usd"):
                ppm2_chg = round(
                    ((latest["median_ppm2_usd"] - first["median_ppm2_usd"]) / first["median_ppm2_usd"]) * 100.0,
                    1,
                )
            if first.get("total_on_tmcars") and latest.get("total_on_tmcars"):
                supply_chg = round(
                    ((latest["total_on_tmcars"] - first["total_on_tmcars"]) / first["total_on_tmcars"]) * 100.0,
                    1,
                )
        trend = "stable"
        if price_chg is not None:
            trend = "cooling" if price_chg <= -2.0 else ("heating" if price_chg >= 2.0 else "stable")

        # Estimate rental yield for a typical 2-room flat in this district
        est_yield = None
        if latest and latest.get("median_usd"):
            econ = estimate_all_in_and_yield(
                usd=int(latest["median_usd"]),
                area_m2=60.0,
                zone=latest.get("zone"),
                property_type="flat",
                renovation_tier="unknown",
                rooms=2,
            )
            if econ:
                est_yield = {
                    "est_rent_usd_mo": econ["est_rent_usd_mo"],
                    "gross_yield_pct": econ["gross_yield_pct"],
                    "payback_years": econ["payback_years"],
                }

        dom = float((latest or {}).get("avg_days_on_market") or 0)
        liquidity = "high" if (0 < dom <= 3.0) else ("medium" if dom <= 8.0 else "slow")
        max_months = 2 if days_clamped <= 35 else (4 if days_clamped <= 100 else 12)
        monthly_cohorts = self._compute_listing_monthly_cohorts(district_filter=dl, max_months=max_months)

        return {
            "district": (latest or {}).get("district") or district,
            "zone": (latest or {}).get("zone"),
            "days": days_clamped,
            "points": series,
            "monthly_cohorts": monthly_cohorts,
            "summary": {
                "points_count": len(series),
                "latest_median_usd": (latest or {}).get("median_usd"),
                "latest_ppm2_usd": (latest or {}).get("median_ppm2_usd"),
                "latest_supply": (latest or {}).get("total_on_tmcars"),
                "price_change_pct": price_chg,
                "ppm2_change_pct": ppm2_chg,
                "supply_change_pct": supply_chg,
                "trend": trend,
                "liquidity": liquidity,
                "rent_yield": est_yield,
            },
        }

    def get_market_history(self, days: int = 90) -> Dict[str, Any]:
        """
        Aggregate calendar-accurate daily citywide, 5-zone & priority-district curves
        from `district_snapshots` (supporting 1M=30d, 3M=90d, 1Y=365d), plus honest
        observed listing-date monthly cohorts.
        """
        days_clamped = max(2, min(int(days or 90), 365))
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days_clamped)).date().isoformat()
        with self.connect(write=False) as conn:
            rows = self._fetchall(
                conn,
                """
                SELECT snapshot_date, district, zone, total_on_tmcars,
                       median_usd, median_ppm2_usd, budget_40_55_pct
                FROM district_snapshots
                ORDER BY snapshot_date ASC
                """,
            )
        by_date: Dict[str, List[Dict[str, Any]]] = {}
        by_zone_date: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
        by_dist: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            dt = str(r["snapshot_date"])
            z = str(r.get("zone") or "Center")
            dist_k = str(r.get("district") or "").strip().lower()
            by_date.setdefault(dt, []).append(r)
            by_zone_date.setdefault(z, {}).setdefault(dt, []).append(r)
            if dist_k:
                by_dist.setdefault(dist_k, []).append(r)

        def _agg_day(dt: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
            meds = [int(x["median_usd"]) for x in items if x.get("median_usd")]
            ppm2s = [float(x["median_ppm2_usd"]) for x in items if x.get("median_ppm2_usd")]
            b40 = [float(x["budget_40_55_pct"]) for x in items if x.get("budget_40_55_pct") is not None]
            return {
                "snapshot_date": dt,
                "districts_count": len(items),
                "total_on_tmcars": sum(int(x.get("total_on_tmcars") or 0) for x in items),
                "median_usd": int(round(statistics.median(meds))) if meds else None,
                "median_ppm2_usd": round(statistics.median(ppm2s), 1) if ppm2s else None,
                "budget_40_55_pct": round(statistics.mean(b40), 1) if b40 else None,
            }

        def _filter_window(pts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            w = [p for p in pts if str(p.get("snapshot_date") or "") >= cutoff]
            return w if w else (pts[-1:] if pts else [])

        def _summarize_series(pts: List[Dict[str, Any]]) -> Dict[str, Any]:
            if not pts:
                return {
                    "points_count": 0,
                    "latest_median_usd": None,
                    "first_median_usd": None,
                    "change_pct": None,
                    "latest_ppm2_usd": None,
                    "ppm2_change_pct": None,
                    "latest_supply": 0,
                    "trend": "stable",
                }
            first, latest = pts[0], pts[-1]
            chg = None
            ppm2_chg = None
            if len(pts) >= 2:
                if first.get("median_usd") and latest.get("median_usd"):
                    chg = round(((latest["median_usd"] - first["median_usd"]) / first["median_usd"]) * 100.0, 1)
                if first.get("median_ppm2_usd") and latest.get("median_ppm2_usd"):
                    ppm2_chg = round(
                        ((latest["median_ppm2_usd"] - first["median_ppm2_usd"]) / first["median_ppm2_usd"]) * 100.0,
                        1,
                    )
            trend = "stable"
            if chg is not None:
                trend = "cooling" if chg <= -2.0 else ("heating" if chg >= 2.0 else "stable")
            return {
                "points_count": len(pts),
                "first_date": first.get("snapshot_date"),
                "latest_date": latest.get("snapshot_date"),
                "latest_median_usd": latest.get("median_usd"),
                "first_median_usd": first.get("median_usd"),
                "change_pct": chg,
                "latest_ppm2_usd": latest.get("median_ppm2_usd"),
                "ppm2_change_pct": ppm2_chg,
                "latest_supply": latest.get("total_on_tmcars") or 0,
                "trend": trend,
            }

        all_city = [_agg_day(dt, items) for dt, items in sorted(by_date.items())]
        city_series = _filter_window(all_city)
        zones_series: Dict[str, List[Dict[str, Any]]] = {}
        zone_summaries: List[Dict[str, Any]] = []
        for z in ("Center", "East", "South", "West", "North"):
            dmap = by_zone_date.get(z) or {}
            z_all = [_agg_day(dt, items) for dt, items in sorted(dmap.items())]
            z_pts = _filter_window(z_all)
            if z_pts:
                zones_series[z] = z_pts
                zs = _summarize_series(z_pts)
                zs["zone"] = z
                zone_summaries.append(zs)
        # Include any extra zones if present
        for z, dmap in by_zone_date.items():
            if z not in zones_series:
                z_pts = _filter_window([_agg_day(dt, items) for dt, items in sorted(dmap.items())])
                if z_pts:
                    zones_series[z] = z_pts
                    zs = _summarize_series(z_pts)
                    zs["zone"] = z
                    zone_summaries.append(zs)

        priority_keys = ("30 mkr", "mir 7", "11 mkr", "howdan a", "hitrowka", "çoganly", "mir 2", "3 mkr")
        priority_districts: List[Dict[str, Any]] = []
        for pk in priority_keys:
            d_rows = by_dist.get(pk)
            if not d_rows:
                continue
            d_pts = _filter_window(d_rows)
            ds = _summarize_series(d_pts)
            ds["district"] = d_pts[-1].get("district") or pk
            ds["zone"] = d_pts[-1].get("zone") or "Center"
            ds["budget_40_55_pct"] = d_pts[-1].get("budget_40_55_pct")
            priority_districts.append(ds)

        max_months = 2 if days_clamped <= 35 else (4 if days_clamped <= 100 else 12)
        monthly_cohorts = self._compute_listing_monthly_cohorts(max_months=max_months)

        return {
            "days": days_clamped,
            "city": city_series,
            "city_summary": _summarize_series(city_series),
            "zones": zones_series,
            "zone_summaries": zone_summaries,
            "priority_districts": priority_districts,
            "monthly_cohorts": monthly_cohorts,
            "census_status": self.get_census_status(),
        }

    def get_weekly_macro_summary(self) -> Dict[str, Any]:
        """Compile a concise weekly real estate macro briefing for Telegram `/macro` & Sunday digest."""
        latest_map = self.get_latest_district_snapshots_map()
        meds = [int(d["median_usd"]) for d in latest_map.values() if d.get("median_usd")]
        ppm2s = [float(d["median_ppm2_usd"]) for d in latest_map.values() if d.get("median_ppm2_usd")]
        cooling = sorted(
            [d for d in latest_map.values() if d.get("price_change_pct") is not None and d["price_change_pct"] < 0],
            key=lambda x: x["price_change_pct"],
        )[:5]
        heating = sorted(
            [d for d in latest_map.values() if d.get("price_change_pct") is not None and d["price_change_pct"] > 0],
            key=lambda x: x["price_change_pct"],
            reverse=True,
        )[:5]
        matches = self.list_matches(include_baseline=True, status_filter="all", limit=200)
        bargains = sorted(
            [m for m in matches if (m.get("fair_value") or {}).get("diff_pct") is not None and m["fair_value"]["diff_pct"] <= -8.0],
            key=lambda x: x["fair_value"]["diff_pct"],
        )[:5]
        sitting_long = [m for m in matches if (m.get("days_on_market") or 0) >= 21]
        dup_clusters = len({(m.get("duplicate_cluster") or {}).get("cluster_id") for m in matches if m.get("duplicate_cluster")})
        return {
            "districts_tracked": len(latest_map),
            "city_median_usd": int(round(statistics.median(meds))) if meds else None,
            "city_median_ppm2": round(statistics.median(ppm2s), 1) if ppm2s else None,
            "mkr30": latest_map.get("30 mkr"),
            "cooling_districts": cooling,
            "heating_districts": heating,
            "top_avm_bargains": bargains,
            "sitting_21d_count": len(sitting_long),
            "duplicate_clusters_count": dup_clusters,
            "census_status": self.get_census_status(),
        }


    # ---------- AI Advisor Cache & Strict Daily Free-Tier Quota ----------
    def get_match_by_id(self, match_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single fully-enriched match (with Fair Value, Duplicates, ROI, Negotiation)."""
        matches = self.list_matches(include_baseline=True, status_filter="all", limit=300)
        for m in matches:
            if int(m.get("match_id") or 0) == int(match_id):
                return m
        # Fallback: also check hidden/saved beyond 300 if needed
        saved = self.list_matches(include_baseline=True, status_filter="saved", limit=200)
        for m in saved:
            if int(m.get("match_id") or 0) == int(match_id):
                return m
        return None

    def get_ai_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        with self.connect(write=False) as conn:
            row = self._fetchone(
                conn,
                "SELECT cache_key, task_type, model, response_json, tokens_used, created_at FROM ai_cache WHERE cache_key = ?",
                (cache_key,),
            )
            if not row:
                return None
            try:
                data = json.loads(row["response_json"])
            except Exception:
                return None
            return {
                "cache_key": row["cache_key"],
                "task_type": row["task_type"],
                "model": row["model"],
                "data": data,
                "tokens_used": int(row["tokens_used"] or 0),
                "created_at": row["created_at"],
                "cached": True,
            }

    def set_ai_cache(
        self,
        cache_key: str,
        task_type: str,
        model: str,
        data: Dict[str, Any],
        tokens_used: int = 0,
    ) -> None:
        now = utc_now_iso()
        with self.connect() as conn:
            self._exec(
                conn,
                """
                INSERT INTO ai_cache (cache_key, task_type, model, response_json, tokens_used, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    model = excluded.model,
                    response_json = excluded.response_json,
                    tokens_used = excluded.tokens_used,
                    created_at = excluded.created_at
                """,
                (cache_key, task_type, model, json.dumps(data, ensure_ascii=False), int(tokens_used or 0), now),
            )

    def get_ai_usage_today(self) -> Dict[str, int]:
        today = utc_now_iso()[:10]
        with self.connect(write=False) as conn:
            row = self._fetchone(
                conn,
                "SELECT calls_count, tokens_total FROM ai_usage WHERE usage_date = ?",
                (today,),
            )
            cnt_row = self._fetchone(conn, "SELECT COUNT(*) AS c FROM ai_cache")
        return {
            "calls_today": int((row or {}).get("calls_count") or 0),
            "tokens_today": int((row or {}).get("tokens_total") or 0),
            "cache_entries": int((cnt_row or {}).get("c") or 0),
        }

    def increment_ai_usage(self, tokens_used: int = 0) -> None:
        today = utc_now_iso()[:10]
        with self.connect() as conn:
            self._exec(
                conn,
                """
                INSERT INTO ai_usage (usage_date, calls_count, tokens_total)
                VALUES (?, 1, ?)
                ON CONFLICT(usage_date) DO UPDATE SET
                    calls_count = ai_usage.calls_count + 1,
                    tokens_total = ai_usage.tokens_total + excluded.tokens_total
                """,
                (today, int(tokens_used or 0)),
            )

    # ---------- Long-Term Self-Healing Housekeeping (Keeps Free-Tier DB Lean Forever) ----------
    def get_db_stats(self) -> Dict[str, int]:
        """Lightweight row-count summary for long-term health monitoring."""
        tables = ("radars", "listings", "radar_matches", "scan_runs", "district_snapshots", "ai_cache", "notification_queue")
        out: Dict[str, int] = {}
        try:
            with self.connect(write=False) as conn:
                for tbl in tables:
                    row = self._fetchone(conn, f"SELECT COUNT(*) AS c FROM {tbl}")
                    out[tbl] = int((row or {}).get("c") or 0)
        except Exception:
            pass
        return out

    def run_housekeeping(self) -> Dict[str, int]:
        """
        Bounded retention cleanup so SQLite+Blob and Free-Tier Neon Postgres (0.5 GB)
        can run unattended for 12+ months without ever bloating or slowing down.
        """
        now = datetime.now(timezone.utc)
        cut_14d = (now - timedelta(days=14)).replace(microsecond=0).isoformat()
        cut_30d = (now - timedelta(days=30)).replace(microsecond=0).isoformat()
        cut_7d = (now - timedelta(days=7)).replace(microsecond=0).isoformat()
        cut_90d_date = (now - timedelta(days=90)).date().isoformat()
        cut_400d_iso = (now - timedelta(days=400)).replace(microsecond=0).isoformat()
        cut_400d_date = (now - timedelta(days=400)).date().isoformat()

        deleted: Dict[str, int] = {}
        with self.connect() as conn:
            # 1. Keep last 14 days of scan_runs (always preserving at least newest 100 rows)
            cur = self._exec(
                conn,
                """
                DELETE FROM scan_runs
                WHERE started_at < ?
                  AND id NOT IN (SELECT id FROM scan_runs ORDER BY id DESC LIMIT 100)
                """,
                (cut_14d,),
            )
            deleted["scan_runs"] = max(0, int(getattr(cur, "rowcount", 0) or 0))

            # 2. Prune sent notifications >30d and stale unsent backlog >14d (never spam ancient queue after downtime)
            cur = self._exec(
                conn,
                "DELETE FROM notification_queue WHERE (sent_at IS NOT NULL AND sent_at < ?) OR (sent_at IS NULL AND created_at < ?)",
                (cut_30d, cut_14d),
            )
            deleted["notification_queue"] = max(0, int(getattr(cur, "rowcount", 0) or 0))

            # 3. Prune expired time-bucketed AI cache (>7d) and cap permanent AI cache at 2,000 newest rows
            cur = self._exec(
                conn,
                """
                DELETE FROM ai_cache
                WHERE (task_type IN ('briefing', 'top_picks', 'macro_note') AND created_at < ?)
                   OR cache_key NOT IN (SELECT cache_key FROM ai_cache ORDER BY created_at DESC LIMIT 2000)
                """,
                (cut_7d,),
            )
            deleted["ai_cache"] = max(0, int(getattr(cur, "rowcount", 0) or 0))

            # 4. Keep >1 full year (400 days) of district snapshots & price history; 90 days of ai_usage counters
            cur = self._exec(conn, "DELETE FROM district_snapshots WHERE snapshot_date < ?", (cut_400d_date,))
            deleted["district_snapshots"] = max(0, int(getattr(cur, "rowcount", 0) or 0))

            cur = self._exec(conn, "DELETE FROM price_history WHERE recorded_at < ?", (cut_400d_iso,))
            deleted["price_history"] = max(0, int(getattr(cur, "rowcount", 0) or 0))

            cur = self._exec(conn, "DELETE FROM ai_usage WHERE usage_date < ?", (cut_90d_date,))
            deleted["ai_usage"] = max(0, int(getattr(cur, "rowcount", 0) or 0))

            if not self.is_postgres:
                try:
                    conn.execute("PRAGMA optimize;")
                except Exception:
                    pass

            # Record last housekeeping timestamp
            self._exec(
                conn,
                "INSERT INTO settings (key, value) VALUES ('housekeeping_last_run', ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (now.replace(microsecond=0).isoformat(),),
            )
        return deleted

    def run_housekeeping_if_due(self) -> Optional[Dict[str, int]]:
        """Run automatic housekeeping at most once every 24 hours."""
        last_str = (self.get_settings().get("housekeeping_last_run") or "").strip()
        if last_str:
            try:
                last_dt = datetime.fromisoformat(last_str)
                if last_dt.tzinfo is None:
                    last_dt = last_dt.replace(tzinfo=timezone.utc)
                if (datetime.now(timezone.utc) - last_dt).total_seconds() < 86400:
                    return None
            except Exception:
                pass
        return self.run_housekeeping()
