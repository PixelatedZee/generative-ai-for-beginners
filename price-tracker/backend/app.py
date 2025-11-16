"""
Main application entry point for the Price Tracker.
Runs both the Flask API and the APScheduler.
"""
import os
import json
import sys
from threading import Thread

from api import PriceTrackerAPI
from scheduler import PriceCheckScheduler
from notifications import EmailNotifier


def load_config():
    """Load configuration from config.json."""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')

    if not os.path.exists(config_path):
        print("⚠️  WARNING: config.json not found. Using default configuration.")
        print("   Please create config.json from config.template.json and add your settings.")
        return None

    with open(config_path, 'r') as f:
        return json.load(f)


def main():
    """Main application entry point."""
    print("="*60)
    print("Price Tracker Application")
    print("="*60)
    print()

    # Load configuration
    config = load_config()

    if not config:
        print("❌ Error: Please configure the application first.")
        print("   1. Copy config.template.json to config.json")
        print("   2. Edit config.json with your email settings")
        print("   3. Run the application again")
        sys.exit(1)

    # Check email configuration
    email_config = config.get('email', {})
    email_configured = all([
        email_config.get('smtp_server'),
        email_config.get('sender_email'),
        email_config.get('sender_password'),
        email_config.get('recipient_email')
    ])

    if not email_configured:
        print("⚠️  WARNING: Email not configured. Price alerts will not be sent.")
        print("   Edit config.json to add your email settings.")
        notifier = None
    else:
        # Initialize email notifier
        try:
            notifier = EmailNotifier(
                smtp_server=email_config['smtp_server'],
                smtp_port=email_config['smtp_port'],
                sender_email=email_config['sender_email'],
                sender_password=email_config['sender_password'],
                recipient_email=email_config['recipient_email']
            )
            print("✅ Email notifications configured")
        except Exception as e:
            print(f"⚠️  WARNING: Email configuration error: {e}")
            notifier = None

    # Initialize and start scheduler
    check_time = config.get('scheduler', {}).get('check_time', '06:00')
    scheduler = PriceCheckScheduler(check_time=check_time, notifier=notifier)

    try:
        scheduler.start()
        print()
    except Exception as e:
        print(f"⚠️  WARNING: Scheduler error: {e}")

    # Initialize API
    api = PriceTrackerAPI(config_path=os.path.join(os.path.dirname(__file__), '..', 'config.json'))

    print("="*60)
    print("Application Status")
    print("="*60)
    print(f"✅ API Server: http://localhost:5000")
    print(f"✅ Frontend: http://localhost:5000 (open in browser)")
    print(f"✅ Scheduled Checks: Daily at {check_time}")
    if email_configured:
        print(f"✅ Email Alerts: {email_config['recipient_email']}")
    else:
        print("⚠️  Email Alerts: Not configured")
    print("="*60)
    print()
    print("Press Ctrl+C to stop the application")
    print()

    # Run the Flask app (this will block)
    try:
        api.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        scheduler.stop()
        print("Goodbye!")


if __name__ == '__main__':
    main()
