import logging

import requests

from .config import DISCORD_WEBHOOK_URL

logger = logging.getLogger("cardmarket_monitor")


def send_discord_alert(card_name, set_name, current_price, target_price,
                       seller_name, condition, product_id):
    """Send a Discord webhook notification for a price alert."""
    if not DISCORD_WEBHOOK_URL:
        logger.warning("DISCORD_WEBHOOK_URL not configured, skipping alert")
        return False

    listing_url = f"https://www.cardmarket.com/en/Pokemon/Products/Singles/{product_id}" if product_id else "N/A"

    embed = {
        "title": f"Price Alert: {card_name}",
        "color": 0x00CC66,
        "fields": [
            {"name": "Set", "value": set_name or "N/A", "inline": True},
            {"name": "Current Price", "value": f"{current_price:.2f} EUR", "inline": True},
            {"name": "Target Price", "value": f"{target_price:.2f} EUR", "inline": True},
            {"name": "Seller", "value": seller_name or "N/A", "inline": True},
            {"name": "Condition", "value": condition or "N/A", "inline": True},
            {"name": "Listing", "value": f"[View on Cardmarket]({listing_url})", "inline": False},
        ],
    }

    payload = {
        "username": "Cardmarket Monitor",
        "embeds": [embed],
    }

    try:
        resp = requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=10)
        resp.raise_for_status()
        logger.info("Discord alert sent for %s (%.2f EUR)", card_name, current_price)
        return True
    except requests.exceptions.RequestException as exc:
        logger.error("Failed to send Discord alert: %s", exc)
        return False
