from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

# Cloud persistence: Postgres (DATABASE_URL) or Private Vercel Blob (BLOB_READ_WRITE_TOKEN)
DATABASE_URL = (
    os.getenv("DATABASE_URL")
    or os.getenv("POSTGRES_URL")
    or os.getenv("NEON_DATABASE_URL")
    or ""
).strip()
BLOB_READ_WRITE_TOKEN = os.getenv("BLOB_READ_WRITE_TOKEN", "").strip()
BLOB_DB_PATHNAME = os.getenv("BLOB_DB_PATHNAME", "tmcars-radar/radar.db").strip()

if IS_VERCEL and not DATABASE_URL:
    DATA_DIR = Path("/tmp/tmcars-radar-data")
else:
    DATA_DIR = BASE_DIR / "data"

if not DATABASE_URL:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path(os.getenv("DB_PATH", str(DATA_DIR / "radar.db")))
_APP_CATALOG = Path(__file__).resolve().parent / "tmcars-catalog.json"
CATALOG_PATH = _APP_CATALOG if _APP_CATALOG.exists() else (BASE_DIR / "docs" / "tmcars-catalog.json")

HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8765"))

APP_PASSWORD = os.getenv("APP_PASSWORD", "").strip()
CRON_SECRET = os.getenv("CRON_SECRET", "").strip()

ENV_TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ENV_TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
ENV_GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
DEFAULT_TIMEZONE = os.getenv("DEFAULT_TIMEZONE", "Asia/Ashgabat").strip()

_RAW_PUBLIC_URL = (
    os.getenv("PUBLIC_APP_URL")
    or os.getenv("VERCEL_PROJECT_PRODUCTION_URL")
    or ""
).strip()
if _RAW_PUBLIC_URL and not _RAW_PUBLIC_URL.startswith(("http://", "https://")):
    _RAW_PUBLIC_URL = f"https://{_RAW_PUBLIC_URL}"
PUBLIC_APP_URL = _RAW_PUBLIC_URL.rstrip("/")

# Subcategory IDs verified on tmcars.info
REAL_ESTATE_CATEGORY_ID = 1446384987
REAL_ESTATE_SALE_SUBCAT_ID = 1446384988
REAL_ESTATE_RENT_SUBCAT_ID = 1446384990


@lru_cache(maxsize=1)
def get_catalog() -> Dict[str, Any]:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # Enrich Rent subcategory (1446384990) with its verified 7 dynamic options
    # (same as Sale options except 'swap'), since TmCars loads Rent options dynamically.
    subcats = raw.get("realEstate", {}).get("subCategories", [])
    sale_opts: List[Dict[str, Any]] = []
    for sub in subcats:
        if sub.get("id") == REAL_ESTATE_SALE_SUBCAT_ID:
            sale_opts = sub.get("options") or []
            break
    rent_opts = [opt for opt in sale_opts if opt.get("code") != "swap"]
    for sub in subcats:
        if sub.get("id") == REAL_ESTATE_RENT_SUBCAT_ID and not sub.get("options"):
            sub["options"] = rent_opts

    return raw


def get_subcategories() -> List[Dict[str, Any]]:
    return get_catalog().get("realEstate", {}).get("subCategories", [])


def get_subcategory_by_id(subcat_id: Optional[int]) -> Optional[Dict[str, Any]]:
    if subcat_id is None:
        return None
    for sub in get_subcategories():
        if int(sub["id"]) == int(subcat_id):
            return sub
    return None


def get_regions() -> List[Dict[str, Any]]:
    return get_catalog().get("regions", [])


def get_region_by_code(code: Optional[str]) -> Optional[Dict[str, Any]]:
    if not code or code == "all":
        return None
    for region in get_regions():
        if region.get("code") == code:
            return region
    return None
