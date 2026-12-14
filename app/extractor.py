from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from app.config import REAL_ESTATE_RENT_SUBCAT_ID, REAL_ESTATE_SALE_SUBCAT_ID

# Ashgabat & major Turkmenistan district aliases -> canonical clean display label
_DISTRICT_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("Mir 1 (Parahat 1)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*1\b", re.I)),
    ("Mir 2 (Parahat 2)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*2\b", re.I)),
    ("Mir 3 (Parahat 3)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*3\b", re.I)),
    ("Mir 4 (Parahat 4)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*4\b", re.I)),
    ("Mir 5 (Parahat 5)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*5\b", re.I)),
    ("Mir 6 (Parahat 6)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*6\b", re.I)),
    ("Mir 7 (Parahat 7)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*7\b", re.I)),
    ("Mir 8 (Parahat 8)", re.compile(r"\b(?:mir|мир|parahat|парахат)\s*[-]?\s*8\b", re.I)),
    ("30 mkr", re.compile(r"\b30\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|мкл|mikr|микр)", re.I)),
    ("11 mkr", re.compile(r"\b11\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("10 mkr", re.compile(r"\b10\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("9 mkr", re.compile(r"\b9\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("8 mkr", re.compile(r"\b8\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("6 mkr", re.compile(r"\b6\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("5 mkr", re.compile(r"\b5\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("4 mkr", re.compile(r"\b4\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("3 mkr", re.compile(r"\b3\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("2 mkr", re.compile(r"\b2\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("1 mkr", re.compile(r"\b1\s*[-]?\s*(?:njy\s*|й\s*)?(?:mkr|мкр|mikr|микр)", re.I)),
    ("16-nji tapgyr", re.compile(r"\b16\s*[-]?\s*(?:nji\s*tapgyr|tapgyr|й?\s*этап|etap)\b", re.I)),
    ("15-nji tapgyr", re.compile(r"\b15\s*[-]?\s*(?:nji\s*tapgyr|tapgyr|й?\s*этап|etap)\b", re.I)),
    ("14-nji tapgyr", re.compile(r"\b14\s*[-]?\s*(?:nji\s*tapgyr|tapgyr|й?\s*этап|etap)|sowhoz|совхоз", re.I)),
    ("13-nji tapgyr", re.compile(r"\b13\s*[-]?\s*(?:nji\s*tapgyr|tapgyr|й?\s*этап|etap)\b", re.I)),
    ("Howdan A", re.compile(r"(?:howdan|гаудан|gowdan)\s*[\"«]?\s*(?:a|а)\b", re.I)),
    ("Howdan B", re.compile(r"(?:howdan|гаудан|gowdan)\s*[\"«]?\s*(?:b|б)\b", re.I)),
    ("Howdan W", re.compile(r"(?:howdan|гаудан|gowdan)\s*[\"«]?\s*(?:w|в|v)\b", re.I)),
    ("Howdan", re.compile(r"\b(?:howdan|гаудан|gowdan)\b", re.I)),
    ("Nebitgaz", re.compile(r"nebit\s*gaz|newti\s*gaz|нефте\s*газ|андалиб|andalib|юбилейн", re.I)),
    ("Podwoýski", re.compile(r"podwo[ýy]sk|подвойск|bitarap", re.I)),
    ("Berkarar", re.compile(r"berkarar|беркарар", re.I)),
    ("Gurtly", re.compile(r"gurtl[yi]|гуртл[иы]", re.I)),
    ("Berzeňňi", re.compile(r"berze[nň]|берзенг", re.I)),
    ("Büzmeýin", re.compile(r"b[üu]zme[ýy]in|безмеин|бузмеин", re.I)),
    ("Hitrowka", re.compile(r"hitrowk|хитровк", re.I)),
    ("Çoganly", re.compile(r"[çc]oganl|чоганл", re.I)),
    ("Köşi", re.compile(r"k[öo][şs]i|к[её]ши", re.I)),
    ("Täze zaman", re.compile(r"t[äa]ze\s*zaman|тязе\s*заман", re.I)),
    ("Olimpiýa", re.compile(r"olimpi[ýy]|олимпийск", re.I)),
    ("Garadamak", re.compile(r"garadamak|гарадамак", re.I)),
    ("Bagyr", re.compile(r"\bbagyr\b|багир", re.I)),
    ("Bekrewe", re.compile(r"bekrewe|бекреве", re.I)),
    ("Gökje", re.compile(r"g[öo]kje|г[её]кдже", re.I)),
    ("Moskowskiý", re.compile(r"moskow|московск|10\s*yyl|10\s*йыл", re.I)),
    ("Sowetskiý", re.compile(r"sowetsk|советск|gara[şs]syzlyk|гарашсызлык", re.I)),
    ("Çehow / Nyýazow", re.compile(r"[çc]ehow|чехов|ny[ýy]azow|ниязов", re.I)),
    ("Aýtakow / Oguzhan", re.compile(r"a[ýy]takow|айтаков|oguzhan|огузхан", re.I)),
    ("Türkmenbaşy", re.compile(r"t[üu]rkmenba[şs]y|туркменбаши|ленин", re.I)),
    ("Atatürk", re.compile(r"atat[üu]rk|ататюрк|ататурк", re.I)),
    ("Arçabil", re.compile(r"ar[çc]abil|арчабил", re.I)),
    ("Dosaaf", re.compile(r"dosaaf|досааф", re.I)),
    ("Kim raýon", re.compile(r"\bkim\b|ким\s*район", re.I)),
    ("Gagarin / Aeroport", re.compile(r"gagarin|гагарин|aeroport|аэропорт", re.I)),
    ("Ýalkym", re.compile(r"[ýy]alkym|ялкым|eksbaza|эксбаза", re.I)),
    ("Köne Gämi", re.compile(r"k[öo]ne\s*g[äa]mi|g[äa]mi\b|к[её]не\s*гями", re.I)),
    ("Herrikgala", re.compile(r"herrikgala|херрикгала", re.I)),
    ("Gypjak", re.compile(r"gypjak|кипджак|кыпчак", re.I)),
    ("Ruhabat", re.compile(r"ruhabat|рухабат|90\s*[-]?\s*(?:njy|й)?\s*raz", re.I)),
    ("Bedew", re.compile(r"\bbedew\b|бедев", re.I)),
    ("Şor daça", re.compile(r"[şs]or\s*da[çc]a|шор\s*дача", re.I)),
    ("Kemine", re.compile(r"\bkemin[eä]", re.I)),
    ("Änew", re.compile(r"\b[äa]new\b|аннау|анев", re.I)),
    ("Arkadag", re.compile(r"\barkadag\b|аркадаг", re.I)),
    ("Türkmenbaşy (Balkan)", re.compile(r"красноводск|awaza|аваза", re.I)),
    ("Mary", re.compile(r"\bmary\b|мары", re.I)),
    ("Türkmenabat", re.compile(r"t[üu]rkmenabat|туркменабат|чарджоу", re.I)),
    ("Daşoguz", re.compile(r"da[şs]oguz|дашогуз", re.I)),
    ("Balkanabat", re.compile(r"balkanabat|балканабат", re.I)),
]


def extract_district(title: str = "", description: str = "", city_name: str = "") -> Optional[str]:
    """Extract normalized neighborhood/district name from listing title/description/city."""
    text = f"{title or ''} {description or ''}"
    for label, pat in _DISTRICT_PATTERNS:
        if pat.search(text):
            return label
    city = (city_name or "").strip()
    if city:
        return city
    return None


_DATE_DMY_RE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")
_DAYS_AGO_RE = re.compile(r"\b(\d{1,3})\s*(?:g[üu]n|дн|ден)", re.I)


def parse_days_on_market(
    elapsed_time: str = "",
    first_seen_at: Optional[str] = None,
    now_utc: Optional[datetime] = None,
) -> Optional[int]:
    """Estimate how many days a listing has been on the market."""
    now = now_utc or datetime.now(timezone.utc)
    et = (elapsed_time or "").strip().lower()

    if et:
        if any(k in et for k in ("şu wagt", "su wagt", "только что", "min", "мин", "sag", "час", "сегодня", "şu gün")):
            return 0
        if any(k in et for k in ("düýn", "duyn", "вчера")):
            return 1
        m_days = _DAYS_AGO_RE.search(et)
        if m_days:
            return max(0, int(m_days.group(1)))
        m_date = _DATE_DMY_RE.search(et)
        if m_date:
            try:
                day, month, year = int(m_date.group(1)), int(m_date.group(2)), int(m_date.group(3))
                posted = datetime(year, month, day, tzinfo=timezone.utc)
                return max(0, (now - posted).days)
            except ValueError:
                pass

    if first_seen_at:
        try:
            fs = datetime.fromisoformat(first_seen_at)
            if fs.tzinfo is None:
                fs = fs.replace(tzinfo=timezone.utc)
            return max(0, (now - fs).days)
        except Exception:
            pass
    return None


def normalize_sale_shorthand_price(
    price: Optional[int],
    subcategory_id: Optional[int] = None,
) -> tuple[Optional[int], bool]:
    """
    On TmCars Real Estate Sale (`Satlyk jaýlar`), ~10-28% of sellers type prices in
    thousands shorthand (e.g. `42`, `45`, `54`, `105` meaning $42,000, $45,000, $54,000).
    Returns `(normalized_price, was_shorthand)`.
    """
    if price is None or price <= 1:
        return None, False
    if subcategory_id != REAL_ESTATE_RENT_SUBCAT_ID and 10 <= int(price) <= 999:
        return int(price) * 1000, True
    return int(price), False


def normalize_price_usd_tmt(
    price: Optional[int],
    subcategory_id: Optional[int] = None,
    usd_to_tmt_rate: float = 19.5,
    area_m2: Optional[float] = None,
    text_hint: str = "",
) -> Dict[str, Any]:
    """
    Normalize TmCars mixed-currency real estate prices into unified USD & TMT figures.
    - Sale listings: shorthand 10..999 is expanded to *1000 USD; values in [5_000 .. 699_999]
      are USD; >= 700_000 are TMT unless text indicates luxury USD villa (e.g. Çyzgy Kottej).
    - Rent listings: values in [500 .. 100_000] are typically monthly TMT.
    """
    rate = max(1.0, float(usd_to_tmt_rate or 19.5))
    norm_price, _ = normalize_sale_shorthand_price(price, subcategory_id=subcategory_id)
    if norm_price is None or norm_price < 500:
        return {
            "detected_currency": None,
            "usd": None,
            "tmt": None,
            "usd_per_m2": None,
            "tmt_per_m2": None,
        }

    low_hint = (text_hint or "").lower()
    explicit_tmt = any(k in low_hint for k in ("manat", "манат", "tmt", "mlrd", "млрд", "новыми"))
    luxury_usd_cue = any(k in low_hint for k in ("çyzgy", "cyzgy", "чызгы", "luxury", "люкс"))

    if subcategory_id == REAL_ESTATE_RENT_SUBCAT_ID:
        # Monthly rent in Turkmenistan is overwhelmingly listed in TMT (e.g. 3000 - 25000 TMT)
        detected = "TMT"
        tmt = int(norm_price)
        usd = int(round(tmt / rate))
    else:
        # Sale (or unspecified Real Estate)
        if norm_price >= 700_000 and (explicit_tmt or not luxury_usd_cue or norm_price >= 1_200_000):
            detected = "TMT"
            tmt = int(norm_price)
            usd = int(round(tmt / rate))
        elif norm_price >= 5_000:
            detected = "USD"
            usd = int(norm_price)
            tmt = int(round(usd * rate))
        else:
            detected = "TMT"
            tmt = int(norm_price)
            usd = int(round(tmt / rate))

    usd_per_m2 = round(usd / area_m2, 1) if (area_m2 and area_m2 > 0 and usd > 0) else None
    tmt_per_m2 = round(tmt / area_m2, 1) if (area_m2 and area_m2 > 0 and tmt > 0) else None
    return {
        "detected_currency": detected,
        "usd": usd,
        "tmt": tmt,
        "usd_per_m2": usd_per_m2,
        "tmt_per_m2": tmt_per_m2,
    }


# Matches e.g. "93.2m²", "93,2 м2", "251-KW", "250-м2", "150 MR²", "350 m/2", "320 kwm²", "📐200"
_AREA_PATTERNS = [
    re.compile(
        r"(?<!\d)(\d{2,4}(?:[.,]\d{1,2})?)[\s\-_]*(?:m²|m2|m/2|м²|м2|м/2|mr²|kwm²|кв\.?\s*м?|kv\.?\s*m?|kw\.?\s*m?|sqm|sq\.?\s*m)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?:пл(?:ощадь)?\.?|meýdany|meydany|📐)\s*[:=\-]?\s*(\d{2,4}(?:[.,]\d{1,2})?)\s*(?:м²|м2|м|m)?\b",
        re.IGNORECASE,
    ),
]

# Matches land area for houses / plots in sotok ("2 sotok", "4SOTAK", "6 соток", "10_SOTOK", "2.5 sotok", "4-сотки")
_SOTOK_RE = re.compile(
    r"(?<!\d)(\d{1,2}(?:[.,]\d{1,2})?)[\s\-_]*(?:sot[oaуu]?k|sotga|sotag|sotyk|sot\b|сот(?:ок|ки|ка|ку|ык)?\b)",
    re.IGNORECASE,
)

# Matches room count ("1kom", "2 комн", "3--KOMNAT", "4_KOMNAT", "3+1 комнаты", "5 ком", "2 otag")
_ROOMS_RE = re.compile(
    r"(?<!\d)([1-9])(?:\s*\+\s*1)?[\s\-_]*(?:kom(?:nat|lut|n)?|ком(?:н(?:ат[а-я]*)?)?|otag(?:ly)?)\b",
    re.IGNORECASE,
)

# Matches explicit price patterns in title/description when seller left TmCars price blank.
# Careful to ignore phone numbers (+993..., 65xxxxxx) and years (2020-2026).
_PRICE_USD_BEFORE = re.compile(r"\$\s*(\d{1,3}(?:[\s.,]\d{3})+|\d{4,6})\b")
_PRICE_USD_AFTER = re.compile(r"(?<!\d)(\d{1,3}(?:[\s.,]\d{3})+|\d{4,6})\s*(?:\$|usd|долл|у\.?\s*е\.?)\b", re.IGNORECASE)
_PRICE_MUN = re.compile(r"(?<!\d)(\d{1,4}(?:[.,]\d{1,2})?)\s*(?:müň|mun|тыс\.?|tys\.?)\b", re.IGNORECASE)
_PRICE_TMT = re.compile(
    r"(?<!\d)(\d{1,3}(?:[\s.,]\d{3})+|\d{3,7})\s*(?:tmt|mnt|manat|манат|ман\.?)\b",
    re.IGNORECASE,
)
_PRICE_OLD_MLRD = re.compile(r"(?<!\d)(\d{1,2}(?:[.,]\d{1,2})?)\s*(?:mlrd|млрд)\b", re.IGNORECASE)
_PRICE_OLD_MLN = re.compile(r"(?<!\d)(\d{2,4}(?:[.,]\d{1,2})?)\s*(?:mln|млн)\b", re.IGNORECASE)
# Explicit price cue words: "baha 40000", "bahasy 45", "baha 40ooo", "цена 52000", "по цене 150+"
_PRICE_BAHA_CUE = re.compile(
    r"(?:bahasy|baha|цена|цене)\s*[:=\-]?\s*(\d{2,6}(?:[oO]{3}|[\s.,]\d{3})?)\b",
    re.IGNORECASE,
)

# Real-world property type & buyer risk/signal regexes discovered from live TmCars research
_HOUSE_RE = re.compile(
    r"\b(?:plan\s*ja[ýyÿ]|plon\s*ja[ýyÿ]|plan\b|планов[а-я]*\s*дом|kotte[jžz]|kote[jžz]|kate[jžz]|коттедж|котедж|howly|двор|sotok|sotak|sotuk|sotga|соток|сотки|wrem[ýy]anka|времянка)",
    re.IGNORECASE,
)
_DACHA_RE = re.compile(r"\b(?:da[çc]a|дача|дачн)\b", re.IGNORECASE)
_ELITKA_RE = re.compile(r"\b(?:elitk[aä]|элитк[аи]|элитн[а-я]*|polu[\s\-]?elitk|полуэлитк)", re.IGNORECASE)
_LAND_RE = re.compile(r"\b(?:mellek|ekin\s*yer|бош\s*меллек|bo[şs]\s*mellek|участок|gektar|гектар)\b", re.IGNORECASE)
_OWNER_TEXT_RE = re.compile(
    r"(?:e[ýyÿ]esinden|e[ýyÿ]esi\s*[öo]z[üu]m|от\s*хозяин|хозяин\s*сам|собственник|rieltor\s*d[äa]l|риелтор\s*дал|без\s*посредник|rieltorlar\s*bimaza|риелторам\s*не)",
    re.IGNORECASE,
)
_URGENT_RE = re.compile(r"(?:gys+agly|срочно|очень\s*срочно|gyssag)", re.IGNORECASE)
_IPOTEKA_RE = re.compile(r"(?:ip[oa]tek|ипотек|bergi\b|\+\s*bergi|в\s*кредит|kredit)", re.IGNORECASE)
_KAROBKA_RE = re.compile(r"(?:karo[bp]k|коробк|remontsyz|без\s*ремонт|чернов[а-я]*\s*отделк|недостроен)", re.IGNORECASE)
_DEMOLITION_RE = re.compile(r"(?:под\s*снос|d[öo]w[üu]lmeli|dowulmeli|снос\b)", re.IGNORECASE)
_DOCS_READY_RE = re.compile(
    r"(?:d[oa]k(?:ument|ment|umend)?\s*(?:ta[ýyÿ][ýyÿ]?[anr]|tayyn|tayyar|gotov|ба|bar)|документ[а-я]*\s*готов|pr[oa]pisk[aä]?\s*(?:bo[şs]|пуст)|прописк[ае]\s*пуст)",
    re.IGNORECASE,
)


def extract_land_sotok(title: str = "", description: str = "") -> Optional[float]:
    """Extract house land plot area in sotok (1 sotok = 100 m²) from title/description."""
    text = f"{title or ''} {description or ''}"
    m = _SOTOK_RE.search(text)
    if m:
        try:
            val = float(m.group(1).replace(",", "."))
            if 0.5 <= val <= 50.0:
                return round(val, 1)
        except ValueError:
            pass
    return None


def extract_rooms(title: str = "", description: str = "") -> Optional[int]:
    """Extract room count (1..9) from title/description."""
    text = f"{title or ''} {description or ''}"
    m = _ROOMS_RE.search(text)
    if m:
        try:
            val = int(m.group(1))
            if 1 <= val <= 9:
                return val
        except ValueError:
            pass
    return None


def extract_listing_tags(title: str = "", description: str = "") -> Dict[str, Any]:
    """Classify property type and detect high-value buyer signals/risks from listing text."""
    text = f"{title or ''} {description or ''}"
    if _LAND_RE.search(text) and not _HOUSE_RE.search(text):
        prop_type = "land"
    elif _DACHA_RE.search(text):
        prop_type = "dacha"
    elif _HOUSE_RE.search(text):
        prop_type = "house"
    elif _ELITKA_RE.search(text):
        prop_type = "elitka"
    else:
        prop_type = "flat"

    return {
        "property_type": prop_type,
        "is_owner_text": bool(_OWNER_TEXT_RE.search(text)),
        "is_urgent": bool(_URGENT_RE.search(text)),
        "is_ipoteka": bool(_IPOTEKA_RE.search(text)),
        "is_karobka": bool(_KAROBKA_RE.search(text)),
        "is_demolition": bool(_DEMOLITION_RE.search(text)),
        "is_docs_ready": bool(_DOCS_READY_RE.search(text)),
    }


def _clean_int(num_str: str) -> Optional[int]:
    digits = re.sub(r"[^\d]", "", num_str)
    if not digits:
        return None
    try:
        return int(digits)
    except ValueError:
        return None


def extract_area_m2(title: str = "", description: str = "") -> Optional[float]:
    """Extract plausible property area in square meters from title/description."""
    text = f"{title or ''} {description or ''}"
    for pat in _AREA_PATTERNS:
        m = pat.search(text)
        if m:
            raw = m.group(1).replace(",", ".")
            try:
                val = float(raw)
                if 12.0 <= val <= 2000.0:
                    return round(val, 1)
            except ValueError:
                continue
    return None


def extract_price_from_text(
    title: str = "",
    description: str = "",
    subcategory_id: Optional[int] = None,
) -> Optional[int]:
    """
    Best-effort price parser when the official TmCars `price` field is blank/0/1.
    Returns integer in the same scale sellers write (e.g., 72000 for '$72,000' or '72 müň',
    or 6000 for '6000 manat').
    """
    text = f"{title or ''}\n{description or ''}"

    # 1. Explicit USD ($72000, 72 000$, 72.000 usd)
    for pat in (_PRICE_USD_BEFORE, _PRICE_USD_AFTER):
        m = pat.search(text)
        if m:
            val = _clean_int(m.group(1))
            if val and 100 <= val <= 5_000_000:
                return val

    # 2. Explicit TMT / Manat ("6000 manat", "5 500 tmt", "1 200 000 manat")
    m = _PRICE_TMT.search(text)
    if m:
        val = _clean_int(m.group(1))
        if val and 500 <= val <= 50_000_000:
            return val

    # 3. "72 müň" / "72.5 тыс" (thousands)
    m = _PRICE_MUN.search(text)
    if m:
        raw = m.group(1).replace(",", ".")
        try:
            num = float(raw)
            val = int(round(num * 1000))
            if subcategory_id == REAL_ESTATE_RENT_SUBCAT_ID:
                if 1_000 <= val <= 100_000:
                    return val
            else:
                if 5_000 <= val <= 50_000_000:
                    return val
        except ValueError:
            pass

    # 4. Old Turkmenistan manat: "4.5 mlrd" (= 900,000 new TMT) or "800 mln" (= 160,000 new TMT)
    m = _PRICE_OLD_MLRD.search(text)
    if m:
        try:
            new_tmt = int(round(float(m.group(1).replace(",", ".")) * 200_000))
            if 50_000 <= new_tmt <= 50_000_000:
                return new_tmt
        except ValueError:
            pass

    m = _PRICE_OLD_MLN.search(text)
    if m:
        try:
            new_tmt = int(round(float(m.group(1).replace(",", ".")) * 200))
            if 5_000 <= new_tmt <= 50_000_000:
                return new_tmt
        except ValueError:
            pass

    # 5. Explicit price cue word: "baha 40000", "bahasy 45", "baha 40ooo", "цена 52000", "цене 150"
    m = _PRICE_BAHA_CUE.search(text)
    if m:
        raw = re.sub(r"[oO]", "0", m.group(1))
        val = _clean_int(raw)
        if val:
            if subcategory_id != REAL_ESTATE_RENT_SUBCAT_ID and 10 <= val <= 999:
                return val * 1000
            if 1_000 <= val <= 50_000_000:
                return val

    return None


def effective_price(official_price: Optional[int], parsed_price: Optional[int]) -> Optional[int]:
    """Treat official prices <= 1 (like 0 or 1 placeholder) as missing."""
    if official_price is not None and official_price > 1:
        return int(official_price)
    if parsed_price is not None and parsed_price > 1:
        return int(parsed_price)
    return None


def compute_price_per_m2(price: Optional[int], area_m2: Optional[float]) -> Optional[float]:
    if not price or not area_m2 or area_m2 <= 0:
        return None
    return round(price / area_m2, 1)


_FLOOR_PATTERNS = [
    re.compile(r"(?<!\d)(\d{1,2})\s*/\s*(\d{1,2})\b"),
    re.compile(r"(?<!\d)(\d{1,2})\s*(?:-?(?:nji|нжи)?\s*)?(?:etaj|etaž|эт(?:аж)?|gat)\b", re.IGNORECASE),
    re.compile(r"\b(?:etaj|etaž|этаж|gat)\s*[:=\-]?\s*(\d{1,2})\b", re.IGNORECASE),
]

_EURO_RE = re.compile(
    r"(?:ewro|yewro|ýewro|евро|dizayn|дизайн|lyuks|люкс|t[äa]ze\s*remont|свеж[а-я]*\s*ремонт|full\s*remont|super\s*remont|gowy\s*remont)",
    re.IGNORECASE,
)
_COSMETIC_RE = re.compile(
    r"(?:arassa|orta\s*remont|средн[а-я]*\s*ремонт|жил[а-я]*\s*состоян|косметик|kosmetik|ýaşamaga\s*taýyn|заходи\s*и\s*живи)",
    re.IGNORECASE,
)

# Calibrated Ashgabat monthly rental estimates (USD/month) by zone & rooms
_RENT_BENCH_BY_ZONE: Dict[str, Dict[int, int]] = {
    "Center": {1: 290, 2: 410, 3: 530, 4: 680},
    "East": {1: 300, 2: 430, 3: 560, 4: 720},
    "South": {1: 480, 2: 720, 3: 980, 4: 1350},
    "West": {1: 230, 2: 320, 3: 420, 4: 540},
    "North": {1: 220, 2: 310, 3: 410, 4: 520},
}

_DEFAULT_AREA_BY_ROOMS: Dict[int, float] = {
    1: 42.0,
    2: 58.0,
    3: 76.0,
    4: 105.0,
    5: 135.0,
}

_REPAIR_USD_PER_M2: Dict[str, int] = {
    "karobka": 185,   # Shell/unfinished -> full turnkey finish
    "cosmetic": 65,   # Livable / dated -> light refresh
    "euro": 0,        # Move-in ready
    "unknown": 40,    # Minor touch-up allowance
}


def extract_floor(title: str = "", description: str = "") -> Optional[int]:
    """Extract apartment floor number (1..25) from title/description."""
    text = f"{title or ''} {description or ''}"
    for pat in _FLOOR_PATTERNS:
        m = pat.search(text)
        if m:
            try:
                fl = int(m.group(1))
                if 1 <= fl <= 25:
                    # Reject date-like tokens like "12/2026"
                    if m.lastindex and m.lastindex >= 2:
                        total = int(m.group(2))
                        if total < fl or total > 25:
                            continue
                    return fl
            except ValueError:
                continue
    return None


def extract_renovation_tier(title: str = "", description: str = "") -> str:
    """Classify renovation state: 'karobka' | 'euro' | 'cosmetic' | 'unknown'."""
    text = f"{title or ''} {description or ''}"
    if _KAROBKA_RE.search(text):
        return "karobka"
    if _EURO_RE.search(text):
        return "euro"
    if _COSMETIC_RE.search(text):
        return "cosmetic"
    return "unknown"


def estimate_all_in_and_yield(
    *,
    usd: Optional[int],
    area_m2: Optional[float],
    zone: Optional[str],
    property_type: str = "flat",
    renovation_tier: str = "unknown",
    rooms: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """
    Compute turnkey All-In Cost (purchase + estimated renovation + docs) and
    estimated gross rental yield / payback years for Ashgabat real estate.
    """
    if not usd or usd <= 0:
        return None
    r_key = min(4, max(1, int(rooms or 2)))
    assumed_area = False
    eff_area = float(area_m2) if (area_m2 and area_m2 > 0) else _DEFAULT_AREA_BY_ROOMS.get(r_key, 60.0)
    if not area_m2 or area_m2 <= 0:
        assumed_area = True

    tier = renovation_tier if renovation_tier in _REPAIR_USD_PER_M2 else "unknown"
    repair_per_m2 = _REPAIR_USD_PER_M2[tier]
    if property_type in ("house", "dacha") and tier == "karobka":
        repair_per_m2 = 210
    elif property_type == "land":
        repair_per_m2 = 0

    repair_est = int(round(eff_area * repair_per_m2 / 500.0) * 500)
    docs_est = 600
    all_in_usd = int(usd + repair_est + docs_est)

    z_key = zone if zone in _RENT_BENCH_BY_ZONE else "Center"
    base_rent = _RENT_BENCH_BY_ZONE[z_key][r_key]
    if property_type == "elitka":
        base_rent = int(round(base_rent * 1.25))
    elif property_type == "house":
        base_rent = int(round(base_rent * 1.15))
    elif property_type == "land":
        base_rent = 0

    if base_rent > 0 and all_in_usd > 0:
        annual_rent = base_rent * 12
        gross_yield_pct = round((annual_rent / all_in_usd) * 100.0, 1)
        payback_years = round(all_in_usd / annual_rent, 1)
    else:
        gross_yield_pct = None
        payback_years = None

    return {
        "renovation_tier": tier,
        "area_used_m2": round(eff_area, 1),
        "area_assumed": assumed_area,
        "repair_est_usd": repair_est,
        "docs_est_usd": docs_est,
        "all_in_usd": all_in_usd,
        "est_rent_usd_mo": base_rent if base_rent > 0 else None,
        "gross_yield_pct": gross_yield_pct,
        "payback_years": payback_years,
    }


def compute_negotiation_power(
    *,
    usd: Optional[int],
    days_on_market: Optional[int],
    price_drops_count: int = 0,
    is_urgent: bool = False,
    is_owner_text: bool = False,
    fair_diff_pct: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Estimate buyer negotiation leverage (0..100) and realistic target offer range
    from seller fatigue signals (DOM, prior price cuts, urgency, overpricing).
    """
    power = 20
    reasons: List[str] = []
    dom = int(days_on_market) if days_on_market is not None else 0

    if dom >= 45:
        power += 32
        reasons.append("sitting_45d")
    elif dom >= 21:
        power += 22
        reasons.append("sitting_21d")
    elif dom >= 10:
        power += 10
        reasons.append("sitting_10d")

    if price_drops_count >= 2:
        power += 24
        reasons.append("multi_drop")
    elif price_drops_count == 1:
        power += 14
        reasons.append("price_dropped")

    if is_urgent:
        power += 18
        reasons.append("urgent")

    if is_owner_text:
        power += 8
        reasons.append("owner_direct")

    if fair_diff_pct is not None and fair_diff_pct >= 8.0:
        power += 15
        reasons.append("above_fair")
    elif fair_diff_pct is not None and fair_diff_pct <= -12.0:
        power -= 10
        reasons.append("already_cheap")

    power = max(10, min(95, power))
    if power >= 65:
        level = "high"
        disc_min, disc_max = 7, 12
    elif power >= 40:
        level = "medium"
        disc_min, disc_max = 4, 7
    else:
        level = "low"
        disc_min, disc_max = 2, 4

    target_low = int(round((usd * (1.0 - disc_max / 100.0)) / 500.0) * 500) if usd else None
    target_high = int(round((usd * (1.0 - disc_min / 100.0)) / 500.0) * 500) if usd else None

    return {
        "score": power,
        "level": level,
        "discount_min_pct": disc_min,
        "discount_max_pct": disc_max,
        "target_offer_low_usd": target_low,
        "target_offer_high_usd": target_high,
        "reasons": reasons[:4],
    }
