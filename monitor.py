#!/usr/bin/env python3
"""Cardmarket Monitor CLI — Track trading card prices and get alerts."""

import logging
import os

import click

from cardmarket_monitor import db
from cardmarket_monitor.checker import run_check
from cardmarket_monitor.scheduler import start_scheduler

# --- Logging setup ---
LOG_FILE = os.path.join(os.path.dirname(__file__), "cardmarket_monitor.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
    ],
)
logger = logging.getLogger("cardmarket_monitor")

# Initialize database on import
db.init_db()


@click.group()
def cli():
    """Cardmarket Monitor — Track TCG card prices and get Discord alerts."""
    pass


@cli.command()
@click.option("--name", required=True, help="Card name (e.g. 'Umbreon ex SAR')")
@click.option("--set", "set_name", default=None, help="Set/expansion name or code (e.g. 'SV8a')")
@click.option("--target-price", required=True, type=float, help="Target price in EUR")
@click.option("--condition", default="NM", help="Minimum condition (MT, NM, EX, GD, LP, PL, PO)")
@click.option("--language", default=None, help="Language filter (e.g. 'Japanese', 'English')")
@click.option("--max-results", default=10, type=int, help="Max listings to check per card")
@click.option("--product-id", default=None, type=int, help="Cardmarket product ID (optional, auto-resolved if omitted)")
def add(name, set_name, target_price, condition, language, max_results, product_id):
    """Add a card to the watchlist."""
    card_id = db.add_card(
        name=name,
        set_name=set_name,
        target_price=target_price,
        min_condition=condition,
        language=language,
        max_results=max_results,
        product_id=product_id,
    )
    print(f"Added card '{name}' to watchlist (ID: {card_id}, target: {target_price:.2f} EUR)")
    logger.info("Added card '%s' (ID: %d, target: %.2f EUR)", name, card_id, target_price)


@cli.command("list")
def list_cards():
    """Show all cards in the watchlist."""
    cards = db.list_cards()
    if not cards:
        print("Watchlist is empty.")
        return

    print(f"{'ID':<5} {'Name':<30} {'Set':<12} {'Target':>8} {'Cond':<5} {'Lang':<10} {'Product ID':<12}")
    print("-" * 85)
    for c in cards:
        print(
            f"{c['id']:<5} "
            f"{c['name']:<30} "
            f"{(c['set_name'] or 'N/A'):<12} "
            f"{c['target_price']:>7.2f}€ "
            f"{(c['min_condition'] or 'NM'):<5} "
            f"{(c['language'] or 'Any'):<10} "
            f"{(c['product_id'] or 'auto')!s:<12}"
        )


@cli.command()
@click.option("--id", "card_id", required=True, type=int, help="Watchlist card ID to remove")
def remove(card_id):
    """Remove a card from the watchlist."""
    if db.remove_card(card_id):
        print(f"Removed card ID {card_id} from watchlist.")
        logger.info("Removed card ID %d", card_id)
    else:
        print(f"Card ID {card_id} not found.")


@cli.command()
def check():
    """Run a one-shot price check for all watched cards."""
    run_check()


@cli.command()
@click.option("--interval", default=None, type=int, help="Check interval in minutes (overrides .env)")
def run(interval):
    """Start the scheduler loop for continuous monitoring."""
    start_scheduler(interval_minutes=interval)


@cli.command()
@click.option("--id", "card_id", required=True, type=int, help="Watchlist card ID")
@click.option("--limit", default=20, type=int, help="Number of history entries to show")
def history(card_id, limit):
    """Show price history for a watched card."""
    card = db.get_card(card_id)
    if not card:
        print(f"Card ID {card_id} not found.")
        return

    entries = db.get_price_history(card_id, limit=limit)
    if not entries:
        print(f"No price history for '{card['name']}'.")
        return

    print(f"Price history for '{card['name']}' (last {limit} entries):\n")
    print(f"{'Date':<22} {'Price':>8} {'Condition':<5} {'Seller':<20} {'Language':<10}")
    print("-" * 70)
    for e in entries:
        print(
            f"{e['checked_at']:<22} "
            f"{e['price']:>7.2f}€ "
            f"{(e['condition'] or 'N/A'):<5} "
            f"{(e['seller_name'] or 'N/A'):<20} "
            f"{(e['language'] or 'N/A'):<10}"
        )


if __name__ == "__main__":
    cli()
