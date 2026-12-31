# 01 — TmCars (`tmcars.info`) Complete Platform Map & Real Estate Deep Dive

> Verified live against `https://tmcars.info` on 2026-12-13.
> Machine-readable regions (7 regions, 128 sub-locations), categories, and Real Estate filter options are exported in [tmcars-catalog.json](../app/tmcars-catalog.json).

---

## 1. Technical Architecture of `tmcars.info`

| Aspect | Observed Behavior | What It Means for Our Radar |
|---|---|---|
| **Web Stack** | **Next.js App Router (Turbopack)** with Server-Side Rendering (SSR) | No headless browser needed! A plain HTTP GET returns full data. |
| **Data Extraction** | Every feed & detail page embeds pristine JSON inside React Server Component (`self.__next_f.push(...)`) payloads + Schema.org `JSON-LD` on detail pages | Clean, structured JSON parsing (`initialItems`, `totalCount`, `filterChips`) instead of fragile HTML CSS selectors. |
| **Performance** | `Accept-Encoding: gzip` returns 40 listings in **~2–4 seconds** (`200 OK`) | Lightweight, fast, low bandwidth. Always enable `gzip` + polite delays/timeouts (30s). |
| **Access / `robots.txt`** | `Allow: /` (public listings `/cars`, `/parts`, `/others`, `/businessprofile`); `Disallow: /profile/`, `/api/`, `/chat/`, `/tmcars/`, `/search`, `/*mask=` | Stick strictly to public SSR listing routes (`/others/all/...`) and respect rate limits. |
| **TmCars Native Limits** | Built-in saved searches & notifications are capped (even Premium lists *"10 saved searches and 5 notifications"*), no keyword include/exclude, no price-history tracking | Our custom Radar removes all caps and adds price-drop history, keyword rules, and Telegram alerts. |
| **Languages** | Turkmen (`tm`) and Russian (`ru`) via `NEXT_LOCALE` cookie and localized slugs (e.g., `/emlak/satlyk-jaylar` vs `/nedvijimost/prodaja-kvartir-i-domov`) | Both slug variants resolve cleanly. |

---

## 2. All Top-Level Sections of TmCars

| Section | URL Path | Scale (Observed) | Notes & Filter Capabilities |
|---|---|---|---|
| **Home** | `/` | — | Highlights news, featured business profiles, recent cars & ads |
| **Cars (`Автомобили / Awtoulaglar`)** | `/cars/all` | ~50,208 listings | Filters: `brandIds`, `modelIds`, `carColorIds`, `driveTypes`, `transmissionType`, `bodyTypes`, `engines`, `yearStart`, `yearEnd`, `priceStart`, `priceEnd`, `businessAd`, `publishedDateRange`, `isSwap`, `isCredit`, `isVinExists`, `isNewProducts`, `tagIds`, `trim` |
| **Special Equipment (`Спецтехника`)** | `/cars/all/spestehnika` | Included in Cars | Specialized vehicle subgroup with dedicated filter behavior |
| **Auto Parts (`Автозапчасти / Awto şaýlar`)** | `/parts/all` | ~63,654 listings | Filters: `categoryId`, `typeId`, `brandIds`, `modelIds`, `businessAd`, `publishedDateRange`, `isNewProducts`, plus category `opts.*` |
| **Classifieds (`Объявления / Beýlekiler`)** | `/others/all` | 20 top categories | Houses **Real Estate (`Emläk / Недвижимость`)**, Phones, Jobs, Services, Appliances, Clothing, Electronics, Computers, Pets, Sports, Lost & Found, etc. |
| **Business Profiles (`Продавцы / Biznes`)** | `/businessprofile/sections` | Directory | Commercial storefronts (including Real Estate agencies, shops, services) |
| **News (`Новости / Täzelikler`)** | `https://news.tmcars.info/posts/novosti` | Separate subdomain | Local & world news feed (`Lenta`) |
| **Mobile Apps** | iOS App Store (`id1326620429`) & Android | Native apps | Mirrors the same backend database & categories |

---

## 3. Deep Dive: Real Estate (`Emläk / Недвижимость`)

Real Estate lives under `/others/all` as Category ID **`1446384987`** (`slug: emlak` / `slugRu: nedvijimost`).

### 3.1 All 7 Real Estate Subcategories

| Subcategory ID | Turkmen Name | Russian Name | URL Path (RU) | Observed Volume | Dynamic `opts.*` |
|---|---|---|---|---|---|
| `1446384988` | **Satlyk jaýlar** | Продажа квартир и домов | `/others/all/nedvijimost/prodaja-kvartir-i-domov` | ~30,379 | **8 attributes** (all below) |
| `1446384989` | Satlyk söwda we hususy emläkler | Продажа коммерческой и частной недвижимости | `/others/all/nedvijimost/prodaja-kommerceskoy-i-castnoy-nedvijimosti` | — | Category-level filters |
| `1446384990` | **Kireýne jaýlar** | Аренда комнаты, квартиры и дома | `/others/all/nedvijimost/arenda-komnaty-kvartiry-i-doma` | ~9,424 | **7 attributes** (all except `swap`) |
| `1446384991` | Kireýine ofislar | Аренда офиса | `/others/all/nedvijimost/arenda-ofisa` | — | Category-level filters |
| `1446384992` | Kireýine söwda we hususy emläkler | Аренда коммерческой и частной недвижимости | `/others/all/nedvijimost/arenda-kommerceskoy-i-castnoy-nedvijimosti` | — | Category-level filters |
| `1446384993` | Beýleki emläkler | Другая недвижимость | `/others/all/nedvijimost/drugaya-nedvijimost` | — | Category-level filters |
| `1472416114` | Kireýne jaý gözleýänler | Спрос на аренду комнаты, квартиры.. | `/others/all/nedvijimost/spros-na-arendu-komnaty-kvartiry..` | — | Category-level filters |

---

### 3.2 Complete Real Estate Filter Grammar (100% Verified)

#### A. Base Path
- All Real Estate: `/others/all/nedvijimost`
- Specific Subcategory: `/others/all/nedvijimost/<subcategory-slugRu>` (e.g., `/others/all/nedvijimost/prodaja-kvartir-i-domov`)
- Multiple Subcategories: `/others/all/nedvijimost?subCategoryId=1446384988,1446384990`

#### B. Location Parameters (7 Regions + 128 Sub-Locations)
- `city=<CODE>` — `all`, `AG` (Ashgabat, 68 sub-locations), `ARKADAG` (2), `AH` (Ahal, 9), `BL001` (Balkan, 11), `MR002` (Mary, 12), `LB` (Lebap, 16), `DZ006` (Dashoguz, 10)
- `subCityIds=<id1>,<id2>` — Multi-select specific neighborhoods / mikrorayons (e.g., `2497626296` = Parahat 1 / Мир 1, `2497626274` = 11 mkr, `2497626282` = 15-nji tapgyr). Full list in [tmcars-catalog.json](../app/tmcars-catalog.json).

#### C. Standard Query Filters
| Query Param | Type / Values | Meaning |
|---|---|---|
| `priceStart` | integer (≥ 0) | Minimum price |
| `priceEnd` | integer (≥ 0) | Maximum price |
| `businessAd` | `""` \| `false` \| `true` | All \| **Owner (`Владелец`)** \| **Business/Agency (`Магазин`)** |
| `publishedDateRange` | `""` \| `1` \| `2` \| `3` \| `4` | All \| **1 hour** \| **5 hours** \| **1 day** \| **3 days** |
| `includePhoto` | `true` | Only listings with photos |
| `isNewProducts` | `true` | Only new items |
| `sort` & `order` | omitted \| `sort=price&order=asc` \| `sort=price&order=desc` | Default (newest/VIP) \| Price low→high \| Price high→low |

#### D. Dynamic Real Estate Attribute Filters (`opts.<code>=<val1>,<val2>`)
All 8 attributes support **comma-separated multi-select**:

| Query Param | TM / RU Label | Valid `optVal` Codes |
|---|---|---|
| `opts.emlakgornush` | Emläk görnüşi / Тип недвижимости | `kwartira` (Квартира), `elitka` (Элитка), `polelitka` (Полуэлитка), `planjay` (Плановый дом / Коттедж), `dacha` (Дача) |
| `opts.otagsany` | Otag sany / Количество комнат | `ks1` (1), `ks2` (2), `ks3` (3), `ks4` (4), `ks5pl` (5+) |
| `opts.gat` | Gat / Этаж | `g1` (1), `g2` (2), `g3` (3), `g5` (4), `g51` (5), `g6`–`g14` (6–14), `g15pl` (15+) |
| `opts.meydany` | Umumy meýdany / Общая площадь | `md1` (30–50), `md2` (50–80), `md3` (80–110), `md4` (110–140), `md5` (140–170), `md6` (170–220), `md7` (220–300), `md8` (300–500), `md9` (500+) |
| `opts.bgat` | Binadaky Gat Sany / Этажность дома | `bg1` (1), `bg2` (2), `bg3` (3), `bg5` (4), `bg51` (5), `bg6`–`bg14` (6–14), `bg15pl` (15+) |
| `opts.rem` | Remont / Ремонт | `rkosm` (Косметический), `rgos` (Гос. ремонт), `ryewro` (Евроремонт), `rdiz` (Дизайнерский), `rorta` (Средний), `rgerek` (Требуется ремонт) |
| `opts.swap` | Obmen / Обмен *(Sale only)* | `oyes` (Да), `ono` (Нет) |
| `opts.lift` | Lift / Лифт | `lyes` (Есть), `lno` (Нет) |

> **Verified Live Example URL:**
> `https://tmcars.info/others/all/nedvijimost/prodaja-kvartir-i-domov?city=AG&opts.emlakgornush=kwartira,elitka&opts.otagsany=ks2,ks3&businessAd=false&publishedDateRange=4&includePhoto=true`
> Returned `200 OK` in `2.2s` with `totalCount=229` and `40` structured items in `initialItems`.

---

## 4. Listing Data Anatomy

### 4.1 Feed Card Object (`initialItems[]` — 40 items per fetch)
Every item in the SSR RSC payload already includes:
```json
{
  "id": 4458931957,
  "name": "🇹🇲МИР 4 ул Московская",
  "href": "/others/4458931957/mir-4-ul-moskovskaya",
  "image": "https://media.tapgo.biz/tmcars-images/thumbnail/2026/12/03/21/14/...webp",
  "price": 79000,
  "vip": false,
  "description": "🇹🇲МИР 4 ✨LUXURY HOME✨ 🇹🇲2 ком 2 эт общ Пл 63 м ...",
  "elapsedTime": "07.12.2026",
  "cityName": "Ашхабад",
  "reviewEnabled": false,
  "reviewCount": 0,
  "badgeLabel": null
}
```

### 4.2 Detail Page (`/others/<id>/<slug>`)
Adds full structured data (via JSON-LD `Product` + RSC attributes):
- Full untruncated `description`
- All gallery image URLs (`media.tapgo.biz/tmcars-images/...`)
- Individual attribute tiles (Price, Floor, Total Floors, Renovation, Rooms, Area, Property Type, Lift, Exchange, Location)
- Author / Business Profile link (if posted by a business account)
- Phone number is click-to-reveal (`showPhoneNumber` component) — not exposed directly in initial HTML

---

## 5. Critical Real-World Market Quirks (Design Takeaways for Our Radar!)

1. **Blank / Missing Prices (`price: null` or `0`/`1`):**
   Many owners leave the numeric `price` field empty and write the price in the description (or ask to call). If you set `priceStart`/`priceEnd` directly on TmCars, TmCars hides all `price: null` listings!
   → **Radar feature:** Give each radar an **"Include unpriced listings"** option, plus an optional **description price regex parser**.
2. **Mixed Price Scales (USD vs. TMT):**
   On `Satlyk jaýlar`, sellers frequently enter `79000` (meaning `$79,000` USD) while others enter full TMT (e.g., `1500000`). On `Kireýne jaýlar`, numbers like `6000` are monthly TMT.
   → **Radar feature:** Let users set price bounds carefully per subcategory and show raw price clearly without blindly assuming currency.
3. **VIP & Bumped Ads:**
   VIP ads (`vip: true`) stay pinned at the top of default feeds even when posted days/weeks ago.
   → **Radar feature:** Deduplicate strictly by canonical listing `id` (never alert twice on the same `id` unless the price drops!), and allow a toggle to **suppress/tag VIP ads**.
4. **Realtor ("Makler") Listings Inside `businessAd=false`:**
   Even when filtering `businessAd=false` (Owner), some realtors post using personal accounts (often using emojis like `✨LUXURY HOME✨` or posting 5+ properties).
   → **Radar feature:** Our custom **Keyword Exclude** list (e.g. `makler`, `rieltor`, `agentstvo`, `luxury home`) + future **Realtor Heuristic** will filter noise TmCars itself can't catch.
5. **Fastest Scanning Strategy for Fresh Deals:**
   Because the first page returns **40 items** sorted by newest (after pinned VIPs), polling page 1 with `publishedDateRange=1` (last 1h) or `publishedDateRange=2` (last 5h) — or default page 1 every 2–5 minutes — catches **every brand-new listing in 1 single HTTP GET (~2 seconds)** with zero heavy crawling!
