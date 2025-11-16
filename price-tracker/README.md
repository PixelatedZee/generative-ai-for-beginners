# 💰 Price Tracker Application

A complete price tracking application that automatically monitors product prices from Takealot and Amazon, sends email alerts on price drops, and provides a beautiful web dashboard for tracking your items.

## Features

- ✅ Auto-scrape daily prices from Takealot and Amazon at 6 AM
- ✅ Track price history over time with interactive graphs
- ✅ Email alerts when ANY price drops
- ✅ Beautiful web dashboard showing all tracked items
- ✅ Add/remove items easily by pasting product URLs
- ✅ View current, lowest, and highest prices
- ✅ Price trend analysis (great deal, average, or high price)
- ✅ SQLite database for reliable data storage

## Prerequisites

- Python 3.8 or higher
- Gmail account (or other SMTP email provider)
- Internet connection

## Installation

### Step 1: Install Python Dependencies

Open a terminal/command prompt and navigate to the `price-tracker` directory:

```bash
cd price-tracker
pip install -r requirements.txt
```

### Step 2: Configure Email Settings

1. Copy the template configuration file:
   ```bash
   cp config.template.json config.json
   ```

2. Edit `config.json` with your email settings:

   ```json
   {
       "email": {
           "smtp_server": "smtp.gmail.com",
           "smtp_port": 587,
           "sender_email": "your-email@gmail.com",
           "sender_password": "your-app-password",
           "recipient_email": "your-email@gmail.com"
       },
       "scheduler": {
           "check_time": "06:00"
       }
   }
   ```

   **Important for Gmail users:**
   - You need to use an "App Password" instead of your regular Gmail password
   - Follow these steps to generate an app password:
     1. Go to your Google Account settings
     2. Enable 2-Factor Authentication if not already enabled
     3. Go to Security → 2-Step Verification → App passwords
     4. Generate a new app password for "Mail"
     5. Use this 16-character password in the `sender_password` field

3. Customize settings:
   - `smtp_server`: Your email provider's SMTP server (Gmail: `smtp.gmail.com`)
   - `smtp_port`: SMTP port (usually 587 for TLS)
   - `sender_email`: Your email address
   - `sender_password`: Your app password (NOT your regular password)
   - `recipient_email`: Email address to receive alerts (can be the same)
   - `check_time`: Time for daily price checks in HH:MM format (24-hour)

## Running the Application

### Start the Application

From the `price-tracker` directory, run:

```bash
python backend/app.py
```

You should see:
```
✅ API Server: http://localhost:5000
✅ Frontend: http://localhost:5000 (open in browser)
✅ Scheduled Checks: Daily at 06:00
✅ Email Alerts: your-email@gmail.com
```

### Access the Dashboard

Open your web browser and go to:
```
http://localhost:5000
```

## Using the Application

### Adding Products

1. Copy a product URL from Takealot or Amazon
2. Paste it into the "Add New Product" field on the dashboard
3. Click "Add Product"
4. The app will scrape the product information and start tracking it

**Example URLs:**
- Takealot: `https://www.takealot.com/...`
- Amazon: `https://www.amazon.com/...` or `https://www.amazon.co.uk/...`

### Managing Products

- **View Price History**: Click the "History" button to see price graphs
- **Refresh Price**: Click "Refresh" to manually check the current price
- **Remove Product**: Click "Remove" to stop tracking an item

### Email Notifications

You'll automatically receive email alerts when:
- ANY tracked product's price drops
- The email includes the old price, new price, and savings

## Automatic Daily Price Checks

The application automatically checks all tracked products daily at 6 AM (or your configured time).

To change the check time, edit `config.json`:
```json
{
    "scheduler": {
        "check_time": "14:30"
    }
}
```

## Running on Startup (Windows)

### Option 1: Windows Task Scheduler

1. Open Task Scheduler (search for it in Start menu)
2. Click "Create Basic Task"
3. Name: "Price Tracker"
4. Trigger: "When I log on"
5. Action: "Start a program"
6. Program: Path to Python (e.g., `C:\Python39\python.exe`)
7. Arguments: Full path to `backend/app.py` (e.g., `C:\path\to\price-tracker\backend\app.py`)
8. Start in: Full path to `backend` directory (e.g., `C:\path\to\price-tracker\backend`)
9. Finish and test the task

### Option 2: Startup Folder

1. Create a batch file `start-price-tracker.bat`:
   ```batch
   @echo off
   cd /d "C:\path\to\price-tracker"
   python backend\app.py
   ```

2. Press `Win + R`, type `shell:startup`, and press Enter
3. Copy the batch file to the Startup folder

## Running on Startup (Linux/Mac)

### Create a systemd service (Linux)

1. Create a service file:
   ```bash
   sudo nano /etc/systemd/system/price-tracker.service
   ```

2. Add the following content:
   ```ini
   [Unit]
   Description=Price Tracker Application
   After=network.target

   [Service]
   Type=simple
   User=yourusername
   WorkingDirectory=/path/to/price-tracker
   ExecStart=/usr/bin/python3 /path/to/price-tracker/backend/app.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

3. Enable and start the service:
   ```bash
   sudo systemctl enable price-tracker
   sudo systemctl start price-tracker
   ```

4. Check status:
   ```bash
   sudo systemctl status price-tracker
   ```

### Using cron (Linux/Mac)

1. Edit crontab:
   ```bash
   crontab -e
   ```

2. Add this line to run on reboot:
   ```
   @reboot cd /path/to/price-tracker && python3 backend/app.py
   ```

### Using launchd (Mac)

1. Create a plist file:
   ```bash
   nano ~/Library/LaunchAgents/com.pricetracker.app.plist
   ```

2. Add content:
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.pricetracker.app</string>
       <key>ProgramArguments</key>
       <array>
           <string>/usr/bin/python3</string>
           <string>/path/to/price-tracker/backend/app.py</string>
       </array>
       <key>RunAtLoad</key>
       <true/>
       <key>KeepAlive</key>
       <true/>
   </dict>
   </plist>
   ```

3. Load the service:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.pricetracker.app.plist
   ```

## Troubleshooting

### Email Not Sending

- **Gmail users**: Make sure you're using an App Password, not your regular password
- **2FA**: Enable 2-Factor Authentication on your Google account first
- **Less secure apps**: Gmail no longer supports "less secure apps" - you MUST use app passwords
- **Test email**: Use the "Test Email" button in the dashboard to verify settings

### Scraping Not Working

- **Anti-bot measures**: Some websites may block scraping. The app includes user-agent headers to help
- **URL format**: Make sure you're using the full product URL from the product page
- **Website changes**: If a site changes its HTML structure, the scraper may need updates

### Application Won't Start

- **Port in use**: Make sure port 5000 isn't already being used
- **Python version**: Ensure you have Python 3.8 or higher
- **Dependencies**: Run `pip install -r requirements.txt` again

### Database Issues

- The SQLite database is created automatically in the `data` folder
- If you get database errors, delete `data/price_tracker.db` and restart (you'll lose your data)

## Manual Price Checks

To run price checks immediately without waiting for the scheduled time:

```bash
python backend/scheduler.py
```

This will check all tracked products and send email alerts if any prices dropped.

## File Structure

```
price-tracker/
├── backend/
│   ├── app.py              # Main application entry point
│   ├── api.py              # Flask API endpoints
│   ├── database.py         # SQLite database operations
│   ├── scraper.py          # Web scraping logic
│   ├── scheduler.py        # APScheduler for daily checks
│   └── notifications.py    # Email notification system
├── frontend/
│   ├── index.html          # Main dashboard HTML
│   ├── styles.css          # Dashboard styles
│   └── app.js              # Dashboard JavaScript
├── data/
│   └── price_tracker.db    # SQLite database (created automatically)
├── config.json             # Your configuration (create from template)
├── config.template.json    # Configuration template
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## API Endpoints

The application provides a REST API at `http://localhost:5000/api`:

- `GET /api/health` - Health check
- `GET /api/products` - Get all tracked products
- `GET /api/products/:id` - Get a specific product
- `POST /api/products` - Add a new product
- `DELETE /api/products/:id` - Remove a product
- `GET /api/products/:id/history` - Get price history
- `POST /api/products/:id/refresh` - Manually refresh price
- `POST /api/test-email` - Send a test email

## Security Notes

- **Never commit config.json**: It contains sensitive passwords
- **App passwords**: Always use app-specific passwords, never your main password
- **Local only**: By default, the app only runs on localhost (127.0.0.1)
- **Rate limiting**: The scraper includes delays between requests to be respectful

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Ensure all dependencies are installed correctly
3. Verify your email configuration

## License

This is a personal use application. Use responsibly and respect website terms of service.

---

**Enjoy tracking your prices and saving money! 💰**
