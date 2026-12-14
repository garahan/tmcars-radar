#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
fi
PORT="${PORT:-8765}"
HOST="${HOST:-127.0.0.1}"
echo "🚀 Starting TmCars Real Estate Radar at http://${HOST}:${PORT}"
exec .venv/bin/uvicorn app.main:app --host "${HOST}" --port "${PORT}"
