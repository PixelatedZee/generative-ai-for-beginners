# Quick Start Guide

Get your Price Tracker up and running in 5 minutes!

## 1. Install Dependencies

Open a terminal/command prompt in the `price-tracker` folder and run:

**Windows:**
```batch
pip install -r requirements.txt
```

**Linux/Mac:**
```bash
pip3 install -r requirements.txt
```

## 2. Configure Email

### For Gmail Users (Recommended):

1. **Copy the config template:**
   ```bash
   # Windows
   copy config.template.json config.json

   # Linux/Mac
   cp config.template.json config.json
   ```

2. **Generate a Gmail App Password:**
   - Go to https://myaccount.google.com/security
   - Enable 2-Factor Authentication (if not already enabled)
   - Go to "App passwords" (search for it in settings)
   - Select "Mail" and your device
   - Click "Generate"
   - Copy the 16-character password

3. **Edit `config.json`:**
   ```json
   {
       "email": {
           "smtp_server": "smtp.gmail.com",
           "smtp_port": 587,
           "sender_email": "your-email@gmail.com",
           "sender_password": "your-16-char-app-password",
           "recipient_email": "your-email@gmail.com"
       },
       "scheduler": {
           "check_time": "06:00"
       }
   }
   ```

### For Other Email Providers:

**Outlook/Hotmail:**
```json
"smtp_server": "smtp-mail.outlook.com"
```

**Yahoo:**
```json
"smtp_server": "smtp.mail.yahoo.com"
```

## 3. Start the Application

**Windows:**
```batch
# Double-click start.bat
# OR run in command prompt:
python backend\app.py
```

**Linux/Mac:**
```bash
# Make the script executable (first time only):
chmod +x start.sh

# Run the application:
./start.sh
# OR:
python3 backend/app.py
```

## 4. Open the Dashboard

Open your web browser and go to:
```
http://localhost:5000
```

## 5. Add Your First Product

1. Go to Takealot or Amazon and find a product you want to track
2. Copy the product URL from your browser
3. Paste it into the "Add New Product" field on the dashboard
4. Click "Add Product"
5. Done! The app will start tracking this product

## 6. Test Email Notifications (Optional)

To verify your email settings are working:

1. Open the browser console (F12)
2. Run this command:
   ```javascript
   fetch('http://localhost:5000/api/test-email', {method: 'POST'})
   ```
3. Check your email inbox for a test message

## What Happens Next?

- ✅ The app checks prices daily at 6 AM (or your configured time)
- ✅ You'll receive email alerts when any price drops
- ✅ View price history graphs by clicking "History" on any product
- ✅ Manually refresh prices anytime with the "Refresh" button

## Common Issues

### "Email authentication failed"
- Make sure you're using an **App Password**, not your regular Gmail password
- Enable 2-Factor Authentication on your Google account first

### "Could not scrape product"
- Verify the URL is from Takealot or Amazon
- Make sure you copied the full product URL
- Try opening the URL in your browser to verify it works

### "Port 5000 already in use"
- Another application is using port 5000
- Close other applications or change the port in `backend/app.py`

## Need More Help?

See the full [README.md](README.md) for detailed documentation, troubleshooting, and deployment options.

---

**Happy price tracking! 🎉**
