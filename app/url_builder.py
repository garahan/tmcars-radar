from __future__ import annotations

from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

from app.config import REAL_ESTATE_RENT_SUBCAT_ID, get_region_by_code, get_subcategory_by_id

TMCARS_BASE = "https://tmcars.info"


def build_tmcars_url(
    subcategory_id: Optional[int],
    filters: Dict[str, Any],
    *,
    force_remote_price: bool = False,
) -> str:
    """
    Build the exact verified tmcars.info Real Estate search URL from structured filters.

    Note on Blank-Price Rescue (`includeUnpriced=True`):
    When `includeUnpriced` is enabled and `force_remote_price` is False, `priceStart` and
    `priceEnd` are intentionally omitted from the remote URL so TmCars still returns
    listings where the seller left the numeric price field empty (`price: null`), and the
    radar applies the price range locally (including extracted description prices).
    """
    path = "/others/all/nedvijimost"
    sub = get_subcategory_by_id(subcategory_id)
    if sub and sub.get("slugRu"):
        path = f"{path}/{sub['slugRu']}"

    params: List[tuple[str, str]] = []

    city = (filters.get("city") or "all").strip()
    if city:
        params.append(("city", city))

    sub_city_ids = [str(x).strip() for x in (filters.get("subCityIds") or []) if str(x).strip()]
    if sub_city_ids and city != "all":
        region = get_region_by_code(city)
        all_region_ids = {str(c["id"]) for c in (region.get("cities") or [])} if region else set()
        # Optimization: if user selected ALL districts of the city, omit subCityIds so URL stays clean & fast!
        if not (all_region_ids and set(sub_city_ids) >= all_region_ids):
            params.append(("subCityIds", ",".join(sub_city_ids)))

    # Dynamic Real Estate opts.<code_name>=val1,val2
    opts = filters.get("opts") or {}
    if isinstance(opts, dict):
        for opt_code in sorted(opts.keys()):
            vals = [str(v).strip() for v in (opts.get(opt_code) or []) if str(v).strip()]
            if vals:
                params.append((f"opts.{opt_code}", ",".join(vals)))

    # Price bounds (sent to TmCars unless Blank-Price Rescue is active)
    include_unpriced = bool(filters.get("includeUnpriced", False))
    if force_remote_price or not include_unpriced:
        price_start = filters.get("priceStart")
        price_end = filters.get("priceEnd")
        if price_start is not None and str(price_start).strip() != "":
            params.append(("priceStart", str(int(price_start))))
        if price_end is not None and str(price_end).strip() != "":
            params.append(("priceEnd", str(int(price_end))))

    business_ad = filters.get("businessAd")
    if business_ad in ("true", "false", True, False):
        val = "true" if (business_ad is True or business_ad == "true") else "false"
        params.append(("businessAd", val))

    pub_range = str(filters.get("publishedDateRange") or "").strip()
    if pub_range in ("1", "2", "3", "4"):
        params.append(("publishedDateRange", pub_range))

    if filters.get("includePhoto"):
        params.append(("includePhoto", "true"))

    if filters.get("isNewProducts"):
        params.append(("isNewProducts", "true"))

    sort = str(filters.get("sort") or "").strip()
    order = str(filters.get("order") or "").strip()
    if sort == "price" and order in ("asc", "desc"):
        params.append(("sort", "price"))
        params.append(("order", order))

    qs = urlencode(params, safe=",.")
    return f"{TMCARS_BASE}{path}?{qs}" if qs else f"{TMCARS_BASE}{path}"


def build_shorthand_price_url(
    subcategory_id: Optional[int],
    filters: Dict[str, Any],
) -> Optional[str]:
    """
    On TmCars Real Estate Sale, ~10-28% of sellers type prices in thousands shorthand
    (e.g., `42` or `54` instead of `42000` or `54000`). When a Sale radar uses remote
    price filtering (`includeUnpriced=False`) with bounds >= 1000, build a companion
    shorthand URL (`40..55` for `40000..55000`) so those hidden listings are never missed!
    """
    if subcategory_id == REAL_ESTATE_RENT_SUBCAT_ID:
        return None
    if bool(filters.get("includeUnpriced", False)):
        # Remote price bounds are already omitted; shorthand prices are normalized locally
        return None

    ps_raw = filters.get("priceStart")
    pe_raw = filters.get("priceEnd")
    ps = int(ps_raw) if (ps_raw is not None and str(ps_raw).strip() != "") else None
    pe = int(pe_raw) if (pe_raw is not None and str(pe_raw).strip() != "") else None

    if (ps is None or ps < 5000) and (pe is None or pe < 5000):
        return None
    if ps is not None and ps >= 700_000:
        return None

    sh_filters = dict(filters)
    if ps is not None and ps >= 5000:
        sh_filters["priceStart"] = max(10, ps // 1000)
    else:
        sh_filters["priceStart"] = 10
    if pe is not None and pe >= 5000:
        sh_filters["priceEnd"] = min(999, (pe + 999) // 1000)
    else:
        sh_filters["priceEnd"] = 999

    if sh_filters["priceStart"] > sh_filters["priceEnd"]:
        return None
    return build_tmcars_url(subcategory_id, sh_filters, force_remote_price=True)


def passes_local_filters(item: Dict[str, Any], filters: Dict[str, Any]) -> bool:
    """
    Apply local post-filters after fetching TmCars listings:
    - ignoreVip: skip VIP-badged listings if requested
    - local priceStart/priceEnd when `includeUnpriced=True` (Blank-Price Rescue):
      keeps listings with no price at all, and filters priced listings (official or
      extracted from text) against the configured min/max range.
    """
    if filters.get("ignoreVip") and item.get("is_vip"):
        return False

    include_unpriced = bool(filters.get("includeUnpriced", False))
    if include_unpriced:
        eff_price = item.get("effective_price")
        if eff_price is not None:
            price_start = filters.get("priceStart")
            price_end = filters.get("priceEnd")
            if price_start is not None and str(price_start).strip() != "":
                if eff_price < int(price_start):
                    return False
            if price_end is not None and str(price_end).strip() != "":
                if eff_price > int(price_end):
                    return False

    return True
