# Cardmarket Monitor

A Python CLI tool that tracks trading card listings on Cardmarket (MKM) and sends Discord alerts when prices drop below your target thresholds.

Supports Pokémon, Yu-Gi-Oh!, and other TCGs available on Cardmarket.

## Setup

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure credentials

Copy the example env file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your Cardmarket API (MKM OAuth1) credentials and Discord webhook URL:

```
MKM_APP_TOKEN=your_app_token
MKM_APP_SECRET=your_app_secret
MKM_ACCESS_TOKEN=your_access_token
MKM_ACCESS_SECRET=your_access_secret
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/your_webhook
CHECK_INTERVAL_MINUTES=30
```

You can obtain MKM API credentials from the [Cardmarket developer portal](https://www.cardmarket.com/en/Pokemon/Developer).

## Usage

### Add a card to your watchlist

```bash
python monitor.py add --name "Umbreon ex SAR" --set "SV8a" --target-price 45.00 --condition "NM" --language "Japanese"
```

Options:
- `--name` (required): Card name
- `--set`: Set/expansion name or abbreviation
- `--target-price` (required): Alert when price is at or below this (EUR)
- `--condition`: Minimum condition — MT, NM, EX, GD, LP, PL, PO (default: NM)
- `--language`: Language filter — English, Japanese, French, German, etc.
- `--max-results`: Number of listings to fetch per check (default: 10)
- `--product-id`: Cardmarket product ID (auto-resolved from name if omitted)

### View your watchlist

```bash
python monitor.py list
```

### Remove a card

```bash
python monitor.py remove --id 3
```

### Run a one-shot price check

```bash
python monitor.py check
```

### Start continuous monitoring

```bash
python monitor.py run
```

Optionally override the check interval:

```bash
python monitor.py run --interval 15
```

### View price history

```bash
python monitor.py history --id 1 --limit 20
```

## How it works

1. Cards are stored in a local SQLite database (`cardmarket_monitor.db`)
2. On each check, the tool queries the MKM API for current listings matching your filters
3. All fetched prices are recorded in the price history table for trend analysis
4. If the lowest price is at or below your target, a Discord notification is sent
5. Activity is logged to `cardmarket_monitor.log`

## Project structure

```
monitor.py                  # CLI entry point
cardmarket_monitor/
  __init__.py
  config.py                 # Environment config & constants
  db.py                     # SQLite database operations
  api.py                    # MKM API client (OAuth1)
  alerts.py                 # Discord webhook notifications
  checker.py                # Price checking logic
  scheduler.py              # Scheduled monitoring loop
```

## Notes

- The MKM API has rate limits. The tool handles 429 responses with automatic retries and backoff.
- All API errors are retried up to 3 times with exponential backoff.
- The `.env` file, database, and log files are excluded from git via `.gitignore`.
