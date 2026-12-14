# TmCars Radar

Real estate monitor, market analytics dashboard, and Telegram notifier for [tmcars.info](https://tmcars.info) (`Jaýlar / Недвижимость`).

Built with FastAPI, SQLite / Postgres (or Vercel Blob), vanilla JS PWA frontend, and a direct Telegram Bot integration. Works locally or deployed for free on Vercel.

## What It Does

- **Full TmCars Filter Builder**: Mirrors all 7 Real Estate subcategories, 7 regions / 128 sub-locations (with 5-zone Ashgabat quick grouping), and dynamic property attributes (`Emläk görnüşi`, `Otag sany`, `Gat`, `Meýdany`, `Binadaky Gat Sany`, `Remont`, `Obmen`, `Lift`).
- **Continuous Radar Scanning & Price Drops**: First scan seeds a quiet baseline; subsequent scans detect genuinely new listing IDs (ignoring VIP re-pins), record price changes, and flag drops (`-X%`).
- **Price & Spec Extraction**: Handles blank-price listings, shorthand prices (`45 -> $45,000`), floor area (`m²`), land size (`sotok`), rooms, owner/urgent/docs signals, and risk tags (ipoteka down-payments, demolition / `pod snos`).
- **Ashgabat 2D Vector Map & District Price History**: Interactive OpenStreetMap-based Ashgabat map with percentile (`P10–P90`) district heatmaps, price/m² and `$40k–$55k` availability layers, rolling daily 58-district snapshots (`district_snapshots`), trend sparklines, liquidity & cooling/heating badges, and 5-zone comparisons.
- **Fair Value AVM, Duplicate Shield & Turnkey ROI**: Estimates fair market value per listing against district/room/`$/m²` benchmarks, clusters multi-agency duplicate postings to surface the cheapest/owner copy, scores seller negotiation leverage from days-on-market and price cuts, and calculates all-in renovation cost + estimated rental yield.
- **Deal Pipeline & Inspection Checklist**: Track shortlisted properties across stages (`Watching → Called → Visited → Negotiating → Rejected`), score a 6-point viewing checklist, and compare finalists side-by-side.
- **Anti-Spam Telegram Alerts**: Cross-radar deduplication, smart quality filtering (`smart` / `deals` / `all`), priority district alerts, multi-match bundling, Quiet Hours + Morning Digest, weekly macro briefing (`/macro`), and interactive commands (`/status`, `/radars`, `/pulse`, `/deals`, `/alerts`, `/scan`, `/pause`, `/resume`, `/digest`).
- **Mobile-Ready PWA (TM / RU / EN)**: Responsive web UI designed to be added to an iPhone or Android home screen, with compact cheapest-first list view, grouping, and personal notes per listing.

## Quick Start (Local)

Requires Python 3.9+.

```bash
git clone https://github.com/garahan/tmcars-radar.git
cd tmcars-radar
cp .env.example .env
./run.sh
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765):

1. Open **Radars** and create a filter preset (with live preview of the exact `tmcars.info` URL).
2. Open **Settings** to add your Telegram bot token (from `@BotFather`) and Chat ID (from `@userinfobot`), then send a test alert.

## Deploying on Vercel (Free Tier)

The repo is ready for Vercel out of the box (`vercel.json`, `api/index.py`, `api/edge_fetch.js`):

- **Storage**: Attach either **Neon Postgres** (`DATABASE_URL`) or a **Private Vercel Blob** store (`BLOB_READ_WRITE_TOKEN`).
- **Scheduling**: `vercel.json` schedules `POST /api/cron/scan` every 30 minutes via Vercel Schedules. An example GitHub Actions cron workflow is also included in `docs/radar-cron.yml.example`.
- **Resilient Fetching**: Includes an EU-pinned Vercel Edge failover endpoint (`api/edge_fetch.js`) gated by `CRON_SECRET` in case serverless NAT IPs hit connection resets against `tmcars.info`.

See [docs/deploy-vercel.md](docs/deploy-vercel.md) for the complete setup walkthrough.

## Project Structure

```text
tmcars-radar/
├── api/
│   ├── index.py                # Vercel ASGI entrypoint
│   └── edge_fetch.js           # EU Edge failover relay for tmcars.info
├── app/
│   ├── main.py                 # FastAPI app, REST API & webhook handlers
│   ├── config.py               # Environment & catalog loader
│   ├── db.py                   # SQLite / Postgres / Vercel Blob storage layer
│   ├── tmcars_client.py        # SSR HTML fetcher & Next.js RSC parser
│   ├── url_builder.py          # Filter JSON <-> tmcars.info URL builder
│   ├── extractor.py            # Price, area, district, and signal extractors
│   ├── scanner.py              # Radar scan loop, scoring & alert routing
│   ├── telegram_notifier.py    # Telegram Bot API client & formatting
│   ├── tmcars-catalog.json     # Regions, districts & filter metadata
│   ├── market_snapshot.json    # Baseline 58-district Ashgabat census
│   └── static/                 # PWA frontend (HTML, CSS, JS, 2D Ashgabat map)
├── docs/
│   ├── architecture.md         # System overview & schema
│   ├── deploy-vercel.md        # Cloud deployment guide
│   ├── platform-map.md         # tmcars.info SSR & filter parameter reference
│   └── radar-cron.yml.example  # Optional GitHub Actions scheduler
├── tests/
│   └── test_radar.py           # Unit & async integration tests
├── vercel.json
├── requirements.txt
└── run.sh
```

## Running Tests

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest -v
```

## Disclaimer

This project reads publicly accessible listing pages from `tmcars.info` for personal tracking and market analysis. Please keep scan intervals reasonable and respect the site's rate limits.

## License

[MIT](LICENSE)
