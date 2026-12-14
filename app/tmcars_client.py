from __future__ import annotations

import asyncio
import gzip
import json
import logging
import os
import re
import time
import urllib.request
from typing import Any, Dict, List, Optional

import httpx

from app.config import CRON_SECRET, IS_VERCEL, PUBLIC_APP_URL

from app.extractor import (
    compute_price_per_m2,
    effective_price,
    extract_area_m2,
    extract_price_from_text,
    normalize_sale_shorthand_price,
)
from app.url_builder import TMCARS_BASE

logger = logging.getLogger("tmcars_radar.client")

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Accept-Language": "ru-RU,ru;q=0.9,tk;q=0.8,en;q=0.7",
}

_RSC_CHUNK_RE = re.compile(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', re.DOTALL)
_TOTAL_COUNT_RE = re.compile(r'"totalCount":(\d+)')


def extract_rsc_payload(html: str) -> str:
    chunks = _RSC_CHUNK_RE.findall(html)
    out: List[str] = []
    for chunk in chunks:
        try:
            out.append(json.loads('"' + chunk + '"'))
        except Exception:
            out.append(chunk)
    return "".join(out)


def parse_feed_html(html: str, subcategory_id: Optional[int] = None) -> Dict[str, Any]:
    """
    Parse a tmcars.info SSR feed HTML page and extract:
    - total_count: total matching listings reported by TmCars
    - items: normalized list of up to 40 listing dicts
    - filter_chips: active chips reported by TmCars
    """
    rsc = extract_rsc_payload(html)
    if not rsc:
        raise ValueError("Missing Next.js RSC payload in TmCars response (layout may have changed)")

    tc_match = _TOTAL_COUNT_RE.search(rsc)
    total_count = int(tc_match.group(1)) if tc_match else None

    decoder = json.JSONDecoder()

    filter_chips: List[Dict[str, Any]] = []
    chips_pos = rsc.find('"filterChips":[')
    if chips_pos != -1:
        try:
            filter_chips, _ = decoder.raw_decode(rsc, chips_pos + len('"filterChips":'))
        except Exception:
            filter_chips = []

    raw_items: List[Dict[str, Any]] = []
    items_pos = rsc.find('"initialItems":[')
    if items_pos != -1:
        raw_items, _ = decoder.raw_decode(rsc, items_pos + len('"initialItems":'))
    elif total_count == 0:
        raw_items = []
    else:
        raise ValueError("Could not locate 'initialItems' in TmCars RSC payload")

    normalized: List[Dict[str, Any]] = []
    for raw in raw_items:
        if not isinstance(raw, dict) or raw.get("id") is None:
            continue
        listing_id = int(raw["id"])
        title = str(raw.get("name") or "").strip()
        href = str(raw.get("href") or f"/others/{listing_id}").strip()
        description = str(raw.get("description") or "").strip()
        image_url = raw.get("image")
        if image_url == "$undefined" or not isinstance(image_url, str):
            image_url = None

        official_price_raw = raw.get("price")
        official_price: Optional[int] = None
        if isinstance(official_price_raw, (int, float)) and not isinstance(official_price_raw, bool):
            val = int(official_price_raw)
            if val > 1:
                official_price, _ = normalize_sale_shorthand_price(val, subcategory_id=subcategory_id)

        parsed_price: Optional[int] = None
        if official_price is None:
            parsed_price = extract_price_from_text(title, description, subcategory_id)

        eff_price = effective_price(official_price, parsed_price)
        area_m2 = extract_area_m2(title, description)
        price_per_m2 = compute_price_per_m2(eff_price, area_m2)

        normalized.append(
            {
                "id": listing_id,
                "title": title,
                "href": href,
                "full_url": f"{TMCARS_BASE}{href}" if href.startswith("/") else href,
                "image_url": image_url,
                "price": official_price,
                "parsed_price": parsed_price,
                "effective_price": eff_price,
                "area_m2": area_m2,
                "price_per_m2": price_per_m2,
                "is_vip": bool(raw.get("vip")),
                "description": description,
                "elapsed_time": str(raw.get("elapsedTime") or "").strip(),
                "city_name": str(raw.get("cityName") or "").strip(),
            }
        )

    return {
        "total_count": total_count if total_count is not None else len(normalized),
        "items": normalized,
        "filter_chips": filter_chips,
    }


def _sync_urllib_get(url: str, timeout: float = 22.0) -> str:
    """Fallback pure-stdlib HTTP/1.1 fetch using a completely independent socket/TLS stack."""
    req_headers = dict(DEFAULT_HEADERS)
    req_headers["Connection"] = "close"
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if resp.status != 200:
            raise RuntimeError(f"TmCars HTTP {resp.status} for {url}")
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return raw.decode("utf-8", errors="replace")


async def _fetch_via_vercel_edge(url: str, timeout_seconds: float = 22.0) -> str:
    """
    Fallback fetch through our own Vercel Edge Function (`/api/edge_fetch`) which
    exits via the Vercel Edge Network instead of AWS Lambda NAT IPs that tmcars.info
    occasionally blocks with TCP RST (Connection refused).
    """
    if not IS_VERCEL or not CRON_SECRET:
        raise RuntimeError("Vercel Edge fallback unavailable outside Vercel")
    host = (
        PUBLIC_APP_URL
        or os.getenv("VERCEL_PROJECT_PRODUCTION_URL")
        or os.getenv("VERCEL_URL")
        or ""
    ).strip()
    if not host:
        raise RuntimeError("Vercel Edge fallback host is not configured")
    if not host.startswith("http"):
        host = f"https://{host}"
    edge_endpoint = f"{host.rstrip('/')}/api/edge_fetch"
    async with httpx.AsyncClient(timeout=httpx.Timeout(timeout_seconds, connect=8.0)) as client:
        resp = await client.post(
            edge_endpoint,
            json={"url": url},
            headers={"x-cron-secret": CRON_SECRET},
        )
        if resp.status_code != 200:
            raise RuntimeError(f"Edge relay HTTP {resp.status_code}: {resp.text[:160]}")
        return resp.text


_PREFER_EDGE_UNTIL: float = 0.0


async def fetch_tmcars_feed(
    url: str,
    subcategory_id: Optional[int] = None,
    *,
    timeout_seconds: float = 16.0,
    max_retries: int = 3,
) -> Dict[str, Any]:
    """
    Fetch a tmcars.info feed URL reliably and fast across cloud serverless & local networks:
    - If this container recently hit direct NAT refusal on Vercel, skip straight to EU Edge (`/api/edge_fetch`)!
    - Otherwise Attempt 1: fast direct httpx HTTP/1.1 (`connect=4.5s`, fails fast)
    - Attempt 2 (on Vercel): instant failover to our own EU `/api/edge_fetch` (Vercel Edge Network!)
    - Attempt 3: fresh httpx HTTP/1.1 (`www.tmcars.info`, Connection: close)
    - Attempt 4: pure-stdlib urllib HTTP/1.1 fallback
    """
    global _PREFER_EDGE_UNTIL
    last_exc: Optional[Exception] = None
    backoffs = (0.25, 0.7, 1.4)
    edge_ready = IS_VERCEL and bool(CRON_SECRET)
    prefer_edge_now = edge_ready and (time.monotonic() < _PREFER_EDGE_UNTIL)

    for attempt in range(max_retries + 1):
        target_url = url
        if attempt == 2 and "://tmcars.info/" in url:
            target_url = url.replace("://tmcars.info/", "://www.tmcars.info/", 1)
        try:
            use_edge = edge_ready and ((attempt == 0 and prefer_edge_now) or (attempt == 1 and not prefer_edge_now))
            if use_edge:
                html_text = await _fetch_via_vercel_edge(url, timeout_seconds=timeout_seconds)
                if not prefer_edge_now:
                    _PREFER_EDGE_UNTIL = time.monotonic() + 300.0
                return parse_feed_html(html_text, subcategory_id=subcategory_id)

            if attempt == max_retries:
                html_text = await asyncio.to_thread(_sync_urllib_get, target_url, timeout_seconds)
                return parse_feed_html(html_text, subcategory_id=subcategory_id)

            req_headers = dict(DEFAULT_HEADERS)
            if attempt > 0:
                req_headers["Connection"] = "close"

            connect_t = 4.5 if (attempt == 0 and edge_ready) else 7.0
            client_kwargs: Dict[str, Any] = {
                "headers": req_headers,
                "http2": False,
                "timeout": httpx.Timeout(timeout_seconds, connect=connect_t),
                "follow_redirects": True,
            }

            async with httpx.AsyncClient(**client_kwargs) as client:
                resp = await client.get(target_url)
                if resp.status_code != 200:
                    raise RuntimeError(f"TmCars HTTP {resp.status_code} for {target_url}")
                return parse_feed_html(resp.text, subcategory_id=subcategory_id)
        except Exception as exc:
            last_exc = exc
            logger.warning("TmCars fetch attempt %d/%d failed: %s", attempt + 1, max_retries + 1, exc)
            if attempt < max_retries:
                delay = backoffs[min(attempt, len(backoffs) - 1)]
                await asyncio.sleep(delay)

    raise RuntimeError(f"TmCars temporarily unreachable after {max_retries + 1} attempts: {last_exc}") from last_exc
