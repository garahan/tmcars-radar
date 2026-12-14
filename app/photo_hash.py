from __future__ import annotations

import asyncio
import hashlib
import io
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional

import httpx

from app.config import CRON_SECRET, IS_VERCEL

try:
    from PIL import Image
except ImportError:
    Image = None  # type: ignore

logger = logging.getLogger("tmcars_radar.photo_hash")

_DHASH_HEX_RE = re.compile(r"^[0-9a-f]{16}$")
_PREFER_EDGE_IMG_UNTIL: float = 0.0


def normalize_image_url(url: Optional[str]) -> str:
    """Normalize thumbnail URL for exact-URL duplicate comparison."""
    if not url:
        return ""
    s = str(url).strip()
    if not s:
        return ""
    # Strip query string and fragment
    s = s.split("?", 1)[0].split("#", 1)[0]
    s = re.sub(r"^https?://", "", s, flags=re.IGNORECASE)
    return s.rstrip("/").lower()


def compute_dhash_from_bytes(raw_bytes: bytes) -> Optional[str]:
    """
    Compute a 64-bit perceptual difference hash (dHash) as a 16-char lowercase hex string.
    Survives WebP/JPEG re-compression, resizing, and minor brightness/watermark changes.
    Falls back to a prefixed SHA-256 digest if Pillow is unavailable.
    """
    if not raw_bytes or len(raw_bytes) < 64:
        return None
    if Image is None:
        return "sha:" + hashlib.sha256(raw_bytes).hexdigest()[:16]
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            gray = img.convert("L")
            resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
            small = gray.resize((9, 8), resample)
            pixels = list(small.getdata())
        bits = 0
        for row in range(8):
            row_start = row * 9
            for col in range(8):
                bits = (bits << 1) | (1 if pixels[row_start + col] > pixels[row_start + col + 1] else 0)
        # Guard against flat/blank placeholder images (all-zero or all-one dHash causes false positives!)
        if bits == 0 or bits == 0xFFFFFFFFFFFFFFFF:
            return None
        return f"{bits:016x}"
    except Exception as exc:
        logger.debug("dHash failed for image bytes (%d B): %s", len(raw_bytes), exc)
        return None


def dhash_hamming_distance(h1: Optional[str], h2: Optional[str]) -> Optional[int]:
    """Return Hamming distance (0..64) between two 64-bit hex dHashes, or None if incomparable."""
    if not h1 or not h2:
        return None
    s1 = str(h1).strip().lower()
    s2 = str(h2).strip().lower()
    if s1 == s2:
        return 0
    if _DHASH_HEX_RE.match(s1) and _DHASH_HEX_RE.match(s2):
        return bin(int(s1, 16) ^ int(s2, 16)).count("1")
    return None


def are_photos_visually_same(
    url1: Optional[str],
    hash1: Optional[str],
    url2: Optional[str],
    hash2: Optional[str],
    *,
    max_distance: int = 6,
) -> bool:
    """True if two listings share the exact same image URL OR perceptual dHash within `max_distance` bits."""
    u1 = normalize_image_url(url1)
    u2 = normalize_image_url(url2)
    if u1 and u2 and u1 == u2:
        return True
    dist = dhash_hamming_distance(hash1, hash2)
    return dist is not None and dist <= max_distance


async def download_image_bytes(
    url: str,
    *,
    timeout_seconds: float = 8.0,
) -> tuple[Optional[bytes], str]:
    """
    Download a single image URL with automatic EU Vercel Edge relay failover
    so AI Vision Photo Checks work reliably even when CDN blocks US Lambda IPs.
    Returns `(raw_bytes, content_type)`.
    """
    global _PREFER_EDGE_IMG_UNTIL
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
        "Accept": "image/webp,image/jpeg,image/png,image/*,*/*;q=0.8",
        "Referer": "https://tmcars.info/",
    }
    edge_ready = IS_VERCEL and bool(CRON_SECRET)
    edge_endpoint = ""
    if edge_ready:
        host = (
            os.getenv("VERCEL_PROJECT_PRODUCTION_URL")
            or os.getenv("VERCEL_URL")
            or ""
        ).strip()
        if host:
            if not host.startswith("http"):
                host = f"https://{host}"
            edge_endpoint = f"{host.rstrip('/')}/api/edge_fetch"
        else:
            edge_ready = False

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(timeout_seconds, connect=4.5),
        follow_redirects=True,
        headers=headers,
    ) as client:
        prefer_edge = edge_ready and (time.monotonic() < _PREFER_EDGE_IMG_UNTIL)
        if not prefer_edge:
            try:
                resp = await client.get(url)
                if resp.status_code == 200 and resp.content and len(resp.content) <= 4_000_000:
                    ct = (resp.headers.get("content-type") or "image/webp").split(";")[0].strip().lower()
                    return resp.content, ct
            except Exception:
                pass
        if edge_ready and url.startswith("https://media.tapgo.biz/"):
            try:
                resp = await client.post(
                    edge_endpoint,
                    json={"url": url},
                    headers={"x-cron-secret": CRON_SECRET},
                )
                if resp.status_code == 200 and resp.content and len(resp.content) <= 4_000_000:
                    _PREFER_EDGE_IMG_UNTIL = time.monotonic() + 300.0
                    ct = (resp.headers.get("content-type") or "image/webp").split(";")[0].strip().lower()
                    return resp.content, ct
            except Exception:
                pass
    return None, "image/jpeg"


async def fetch_and_hash_thumbnails(
    items: List[Dict[str, Any]],
    *,
    max_concurrent: int = 8,
    timeout_seconds: float = 4.5,
) -> Dict[int, str]:
    """
    Download small listing thumbnails concurrently and compute 64-bit dHashes.
    Uses direct HTTP first and automatically fails over to our EU Vercel Edge relay
    (`/api/edge_fetch`) when running on Vercel if direct CDN fetches are blocked.
    Returns {listing_id: dhash_hex}. Silently skips failed/missing thumbnails.
    """
    global _PREFER_EDGE_IMG_UNTIL
    targets = [
        (int(it["id"]), str(it["image_url"]).strip())
        for it in items
        if it.get("id") is not None and it.get("image_url") and str(it["image_url"]).strip().startswith("http")
    ]
    if not targets:
        return {}

    sem = asyncio.Semaphore(max(1, min(max_concurrent, 16)))
    results: Dict[int, str] = {}
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
        "Accept": "image/webp,image/jpeg,image/png,image/*,*/*;q=0.8",
        "Referer": "https://tmcars.info/",
    }
    edge_ready = IS_VERCEL and bool(CRON_SECRET)
    edge_endpoint = ""
    if edge_ready:
        host = (
            os.getenv("VERCEL_PROJECT_PRODUCTION_URL")
            or os.getenv("VERCEL_URL")
            or ""
        ).strip()
        if not host.startswith("http"):
            host = f"https://{host}"
        edge_endpoint = f"{host.rstrip('/')}/api/edge_fetch"

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(timeout_seconds),
        follow_redirects=True,
        headers=headers,
    ) as client:

        async def _download(url: str) -> Optional[bytes]:
            global _PREFER_EDGE_IMG_UNTIL
            prefer_edge = edge_ready and (time.monotonic() < _PREFER_EDGE_IMG_UNTIL)
            if not prefer_edge:
                try:
                    resp = await client.get(url)
                    if resp.status_code == 200 and resp.content and len(resp.content) <= 2_000_000:
                        return resp.content
                except Exception:
                    pass
            if edge_ready and url.startswith("https://media.tapgo.biz/"):
                try:
                    resp = await client.post(
                        edge_endpoint,
                        json={"url": url},
                        headers={"x-cron-secret": CRON_SECRET},
                    )
                    if resp.status_code == 200 and resp.content and len(resp.content) <= 2_000_000:
                        _PREFER_EDGE_IMG_UNTIL = time.monotonic() + 300.0
                        return resp.content
                except Exception:
                    pass
            return None

        async def _worker(lid: int, url: str) -> None:
            async with sem:
                raw = await _download(url)
                if not raw:
                    return
                h = compute_dhash_from_bytes(raw)
                if h:
                    results[lid] = h

        await asyncio.gather(*(_worker(lid, url) for lid, url in targets))

    return results
