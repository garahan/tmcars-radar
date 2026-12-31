# Architecture Overview

## Components

- **FastAPI Backend (`app/main.py`)**: Serves the REST API, authentication cookies, Telegram webhook endpoint, cron scan trigger, and static PWA assets.
- **TmCars Client (`app/tmcars_client.py` + `api/edge_fetch.js`)**: Fetches SSR HTML pages from `tmcars.info` and extracts structured `initialItems`, `totalCount`, and `filterChips` directly from the Next.js React Server Component (`self.__next_f.push`) payload. On Vercel, if direct serverless egress hits a connection reset, it automatically fails over to an EU-pinned Vercel Edge function (`/api/edge_fetch`) protected by `CRON_SECRET`.
- **URL Builder (`app/url_builder.py`)**: Converts structured filter JSON into exact `tmcars.info` query strings (including dual-pass shorthand price rescue when filtering listings that omit trailing zeros).
- **Extractor (`app/extractor.py`)**: Parses prices from titles/descriptions, normalizes USD/TMT values, extracts floor area (`m²`), land size (`sotok`), rooms, canonical Ashgabat districts, and seller/risk tags (`owner`, `urgent`, `docs`, `ipoteka`, `karobka`, `pod snos`).
- **Storage Layer (`app/db.py`)**: Triple-mode persistence:
  1. PostgreSQL when `DATABASE_URL` is configured.
  2. SQLite synced to Private Vercel Blob when `BLOB_READ_WRITE_TOKEN` is configured.
  3. Local SQLite (`data/radar.db`, WAL mode) for local development.
- **Scanner & Alert Engine (`app/scanner.py` + `app/telegram_notifier.py`)**: Seeds a silent baseline on first run, tracks canonical listing IDs across overlapping radars, records price history, computes Opportunity Scores (`0–99`), and routes alerts according to quality rules, Quiet Hours (DND), and bundling settings.
- **Frontend & Map (`app/static/`)**: Single-page vanilla HTML/CSS/JS PWA with EN/RU localization and an offline OpenStreetMap-derived WGS84 2D vector map of Ashgabat (`ashgabat-map.js`).

## Core Database Tables

| Table | Purpose |
|---|---|
| `radars` | Saved filter definitions, target URLs, scan intervals, baseline state, and health status |
| `listings` | Canonical deduplicated TmCars listings with extracted price, area, district, and tags |
| `radar_matches` | Many-to-many radar hits, match state (`baseline`, `new`, `active`, `hidden`), saved flag, and user notes |
| `price_history` | Historical price snapshots and percentage deltas per listing ID |
| `notification_queue` | Queued alerts held during Quiet Hours until Morning Digest flush |
| `scan_runs` | Execution log with duration, fetched count, and error diagnostics |
| `settings` | Runtime key-value settings (Telegram rules, DND window, timezone, USD/TMT rate) |
