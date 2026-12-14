# Deploying on Vercel

This setup runs on the Vercel Hobby (free) plan with persistent storage, scheduled 30-minute scans, password protection, and Telegram webhook commands.

## 1. Fork or Import the Repository

1. Fork this repository or push your own copy to GitHub.
2. Open [vercel.com/new](https://vercel.com/new) and import the repository.
3. Keep the defaults — Vercel picks up `vercel.json`, `api/index.py`, `api/edge_fetch.js`, and `requirements.txt` automatically.

## 2. Attach Persistent Storage

Serverless filesystems are ephemeral, so pick one free storage option in your Vercel project's **Storage** tab:

- **Option A — Private Vercel Blob (recommended for simplicity):** Create a Private Blob store and connect it to the project. Vercel injects `BLOB_READ_WRITE_TOKEN`, and the app automatically syncs its SQLite database to Blob storage.
- **Option B — Neon Postgres:** Create a Neon Postgres database and connect it to the project. Vercel injects `DATABASE_URL` and the app runs natively on PostgreSQL.

## 3. Configure Environment Variables

In **Project Settings → Environment Variables**, add:

| Variable | Required | Description |
|---|---|---|
| `APP_PASSWORD` | Recommended | Protects the web dashboard behind a login screen |
| `CRON_SECRET` | Required | Secret token guarding `/api/cron/scan` and `/api/edge_fetch` |
| `DEFAULT_TIMEZONE` | Optional | Timezone for Quiet Hours / digest (default `Asia/Ashgabat`) |
| `PUBLIC_APP_URL` | Optional | Your production URL, e.g. `https://your-app.vercel.app` (auto-detected on Vercel if omitted) |
| `TELEGRAM_BOT_TOKEN` | Optional | Can also be saved from the dashboard Settings tab |
| `TELEGRAM_CHAT_ID` | Optional | Can also be saved from the dashboard Settings tab |

Redeploy once after adding environment variables so they take effect.

## 4. Automated Scanning

`vercel.json` registers a native Vercel Schedule that calls `POST /api/cron/scan` every 30 minutes (`*/30 * * * *`).

If you prefer GitHub Actions or an external cron service:

- Copy `docs/radar-cron.yml.example` to `.github/workflows/radar-cron.yml` and add `RADAR_URL` and `CRON_SECRET` in GitHub repository secrets; or
- Point any cron service (such as `cron-job.org`) to `POST https://your-app.vercel.app/api/cron/scan` with header `X-Cron-Secret: <CRON_SECRET>`.

## 5. Connect Telegram & Install as a Mobile App

1. Create a bot with [@BotFather](https://t.me/BotFather) and get your numeric Chat ID from `@userinfobot`.
2. Open your deployed dashboard, unlock with `APP_PASSWORD`, and go to **Settings**.
3. Enter your Bot Token and Chat ID, enable alerts, save, and click **Send Test Alert**.
4. Click **Sync Webhook** so bot commands (`/status`, `/radars`, `/pulse`, `/deals`, `/alerts`, `/scan`, `/pause`, `/resume`, `/digest`) work directly from Telegram.
5. On iOS Safari tap **Share → Add to Home Screen** (or Chrome **Install app** on Android) to run it full-screen as a PWA.
