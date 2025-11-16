"""
Price check scheduler using APScheduler.
"""
import time
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from database import Database
from scraper import PriceScraper
from notifications import EmailNotifier


class PriceCheckScheduler:
    """Scheduler for automatic price checks."""

    def __init__(self, check_time: str = "06:00", notifier: EmailNotifier = None):
        """
        Initialize scheduler.

        Args:
            check_time: Time to run daily checks (HH:MM format)
            notifier: Email notifier instance
        """
        self.db = Database()
        self.scraper = PriceScraper()
        self.notifier = notifier
        self.scheduler = BackgroundScheduler()
        self.check_time = check_time

    def check_all_prices(self):
        """Check prices for all tracked products."""
        print(f"\n{'='*60}")
        print(f"Starting price check at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        products = self.db.get_products_needing_update()
        total_products = len(products)
        price_drops = []
        errors = []

        print(f"Checking {total_products} product(s)...\n")

        for i, product in enumerate(products, 1):
            try:
                print(f"[{i}/{total_products}] Checking: {product['name'][:50]}...")

                # Scrape current price
                _, price, _ = self.scraper.scrape_product(product['url'])

                if price is None:
                    error_msg = f"Could not scrape price for: {product['name']}"
                    print(f"  ⚠️  {error_msg}")
                    errors.append(error_msg)
                    continue

                # Update price in database
                old_price = product['current_price']
                success, price_dropped = self.db.update_product_price(product['id'], price)

                if success:
                    if price_dropped and old_price:
                        drop_amount = old_price - price
                        drop_percent = (drop_amount / old_price) * 100
                        print(f"  📉 Price dropped! ${old_price:.2f} → ${price:.2f} "
                              f"(${drop_amount:.2f}, {drop_percent:.1f}% off)")

                        # Send email notification
                        if self.notifier:
                            updated_product = self.db.get_product_by_id(product['id'])
                            self.notifier.send_price_drop_alert(updated_product, old_price, price)
                            price_drops.append(updated_product)
                    else:
                        if old_price and price > old_price:
                            print(f"  📈 Price increased: ${old_price:.2f} → ${price:.2f}")
                        elif old_price and price == old_price:
                            print(f"  ➡️  Price unchanged: ${price:.2f}")
                        else:
                            print(f"  ✅ Price updated: ${price:.2f}")

                # Small delay between requests to be polite to servers
                time.sleep(2)

            except Exception as e:
                error_msg = f"Error checking {product['name']}: {str(e)}"
                print(f"  ❌ {error_msg}")
                errors.append(error_msg)

        # Print summary
        print(f"\n{'='*60}")
        print("Price Check Summary")
        print(f"{'='*60}")
        print(f"Total products checked: {total_products}")
        print(f"Price drops detected: {len(price_drops)}")
        print(f"Errors encountered: {len(errors)}")
        print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        if errors:
            print("Errors:")
            for error in errors:
                print(f"  - {error}")
            print()

    def start(self):
        """Start the scheduler."""
        # Parse check time
        hour, minute = map(int, self.check_time.split(':'))

        # Schedule daily price check
        self.scheduler.add_job(
            self.check_all_prices,
            trigger=CronTrigger(hour=hour, minute=minute),
            id='daily_price_check',
            name='Daily Price Check',
            replace_existing=True
        )

        # Optional: Add a job to run every 6 hours as a backup
        # self.scheduler.add_job(
        #     self.check_all_prices,
        #     trigger=CronTrigger(hour='*/6'),
        #     id='backup_price_check',
        #     name='Backup Price Check (every 6 hours)'
        # )

        self.scheduler.start()
        print(f"✅ Scheduler started! Daily price checks will run at {self.check_time}")
        print(f"   Next scheduled run: {self.scheduler.get_jobs()[0].next_run_time}")

    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        print("Scheduler stopped")

    def run_now(self):
        """Run price check immediately (for testing)."""
        print("Running immediate price check...")
        self.check_all_prices()


def main():
    """Main function for testing the scheduler."""
    import json
    import os

    # Load configuration
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')

    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = json.load(f)
    else:
        config = {'scheduler': {'check_time': '06:00'}}

    # Initialize notifier if email is configured
    notifier = None
    email_config = config.get('email', {})
    if all([email_config.get('smtp_server'),
            email_config.get('sender_email'),
            email_config.get('sender_password'),
            email_config.get('recipient_email')]):
        notifier = EmailNotifier(
            smtp_server=email_config['smtp_server'],
            smtp_port=email_config['smtp_port'],
            sender_email=email_config['sender_email'],
            sender_password=email_config['sender_password'],
            recipient_email=email_config['recipient_email']
        )

    # Create and start scheduler
    check_time = config.get('scheduler', {}).get('check_time', '06:00')
    scheduler = PriceCheckScheduler(check_time=check_time, notifier=notifier)

    # Run immediate check for testing
    scheduler.run_now()


if __name__ == '__main__':
    main()
