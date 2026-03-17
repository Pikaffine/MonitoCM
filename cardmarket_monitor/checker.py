import logging

from . import db
from .api import get_articles, resolve_product_id
from .alerts import send_discord_alert

logger = logging.getLogger("cardmarket_monitor")


def run_check():
    """Run a price check for all cards in the watchlist."""
    cards = db.list_cards()
    if not cards:
        print("Watchlist is empty. Add cards with the 'add' command.")
        logger.info("Check skipped: watchlist is empty")
        return

    logger.info("Starting price check for %d card(s)", len(cards))
    print(f"Checking prices for {len(cards)} card(s)...")

    alerts_sent = 0

    for card in cards:
        card_name = card["name"]
        set_name = card["set_name"]
        target_price = card["target_price"]
        product_id = card["product_id"]

        # Resolve product ID if not already set
        if not product_id:
            logger.info("Resolving product ID for '%s' (set: %s)", card_name, set_name)
            product_id, resolved_name = resolve_product_id(card_name, set_name)
            if not product_id:
                logger.warning("Could not find product for '%s'", card_name)
                print(f"  [!] Could not find product: {card_name}")
                continue
            # Update the watchlist entry with the resolved product ID
            conn = db.get_connection()
            conn.execute("UPDATE watchlist SET product_id = ? WHERE id = ?",
                         (product_id, card["id"]))
            conn.commit()
            conn.close()
            logger.info("Resolved '%s' -> product ID %d", card_name, product_id)

        # Fetch articles
        try:
            articles = get_articles(
                product_id,
                min_condition=card["min_condition"],
                language=card["language"],
                max_results=card["max_results"],
            )
        except Exception as exc:
            logger.error("Failed to fetch articles for '%s': %s", card_name, exc)
            print(f"  [!] Error fetching articles for {card_name}: {exc}")
            continue

        if not articles:
            print(f"  [-] {card_name}: No matching listings found")
            logger.info("No articles found for '%s' (ID: %d)", card_name, product_id)
            continue

        lowest = articles[0]
        lowest_price = lowest.get("price", 0)
        seller = lowest.get("seller", {})
        seller_name = seller.get("username", "Unknown")
        condition = lowest.get("condition", "N/A")
        language = lowest.get("language", {}).get("languageName", "N/A")

        print(f"  [*] {card_name} ({set_name or 'N/A'}): "
              f"lowest = {lowest_price:.2f} EUR (target: {target_price:.2f} EUR) "
              f"[{condition}, {seller_name}]")

        # Record all fetched prices in history
        for article in articles:
            db.record_price(
                watchlist_id=card["id"],
                card_name=card_name,
                set_name=set_name,
                price=article.get("price", 0),
                seller_name=article.get("seller", {}).get("username", "Unknown"),
                condition=article.get("condition", "N/A"),
                language=article.get("language", {}).get("languageName", "N/A"),
                product_id=product_id,
            )

        # Alert if price is at or below target
        if lowest_price <= target_price:
            print(f"  [!] ALERT: {card_name} is at {lowest_price:.2f} EUR "
                  f"(<= target {target_price:.2f} EUR)")
            send_discord_alert(
                card_name=card_name,
                set_name=set_name,
                current_price=lowest_price,
                target_price=target_price,
                seller_name=seller_name,
                condition=condition,
                product_id=product_id,
            )
            alerts_sent += 1

    print(f"Check complete. {alerts_sent} alert(s) sent.")
    logger.info("Check complete. %d alert(s) sent.", alerts_sent)
