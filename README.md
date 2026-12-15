# OSINT Console Bot

Production Telegram bot for Indian mobile-number OSINT aggregation.

## Stack

- aiogram 3.x (async)
- MongoDB via Motor
- Icmr-and-hitek `/search` as primary source
- truecallerpy as optional fallback
- Inline-first UI, premium HTML formatting

## Features

- `/start` — premium menu with inline buttons
- 🔍 Lookup — FSM flow, validation, credits, aggregation
- 📜 History — paginated inline history
- 👤 Profile — credits and usage
- ℹ️ Help — inline help
- 🛡️ Admin — `/admin`, `/grant`, `/broadcast`
- Throttling middleware, user upsert middleware, DB middleware
- Error handler
- Pytest suite

## Setup

```bash
git clone <repo>
cd osint_bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env
python -m bot.main
```

## Environment variables

| Variable | Required | Purpose | Default |
|---|---|---|---|
| `BOT_TOKEN` | yes | Telegram bot token from @BotFather | none |
| `MONGO_URI` | yes | MongoDB connection string | `mongodb://localhost:27017` |
| `MONGO_DB` | no | Database name | `osint_bot` |
| `ADMIN_IDS` | no | Comma-separated Telegram user IDs | empty |
| `ICMR_BASE_URL` | no | Icmr-and-hitek base URL | Render URL |
| `ICMR_TIMEOUT` | no | HTTP timeout seconds | 20 |
| `ICMR_LIMIT` | no | Max records per query | 10 |
| `TRUECALLER_INSTALLATION_ID` | no | Truecaller installation ID | empty |
| `ENABLE_TRUECALLER_FALLBACK` | no | Enable fallback | true |
| `DEFAULT_CREDITS` | no | `-1` unlimited, otherwise integer | -1 |
| `LOOKUP_COST` | no | Credits per lookup | 1 |
| `THROTTLE_RATE` | no | Min seconds between events per handler | 1.0 |
| `ENVIRONMENT` | no | Logging label | production |

## Deployment

### Docker

```bash
docker build -t osint-bot .
docker run --env-file .env osint-bot
```

### Railway

```bash
railway up
```

Set variables in the Railway dashboard. `Procfile` + `railway.toml` are included.

### Render

Create a **Worker** service, point to the repo, use Docker runtime. Set env vars in dashboard.

> Polling mode is used; no public HTTP port is required. If you later switch to webhooks, add an aiohttp server and set `WEBHOOK_HOST`.

## Tests

```bash
pytest -q
```

## Notes

- Motor client is initialized inside the running event loop to avoid the classic “attached to a different loop” failure.
- `truecallerpy` requires a valid installation ID and may rate-limit; the bot degrades to Icmr-only if it fails.
- `DEFAULT_CREDITS=-1` means unlimited lookups for everyone. Set `0` and grant per-user credits if you want metering.
- Aadhaar/father fields are only populated when the upstream source returns them.
