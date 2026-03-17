import logging
import time

import schedule

from .config import CHECK_INTERVAL_MINUTES
from .checker import run_check

logger = logging.getLogger("cardmarket_monitor")


def start_scheduler(interval_minutes=None):
    """Start the monitoring scheduler loop."""
    interval = interval_minutes or CHECK_INTERVAL_MINUTES

    logger.info("Starting scheduler, checking every %d minutes", interval)
    print(f"Scheduler started. Checking every {interval} minutes. Press Ctrl+C to stop.")

    # Run immediately on start
    run_check()

    schedule.every(interval).minutes.do(run_check)

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
        logger.info("Scheduler stopped by user")
