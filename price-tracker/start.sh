#!/bin/bash

echo "===================================="
echo "Starting Price Tracker Application"
echo "===================================="
echo ""

# Change to script directory
cd "$(dirname "$0")"

echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

python3 --version

echo ""
echo "Checking dependencies..."
if ! python3 -c "import flask" 2>/dev/null; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
fi

echo ""
echo "Checking configuration..."
if [ ! -f "config.json" ]; then
    echo "ERROR: config.json not found!"
    echo "Please copy config.template.json to config.json and edit it with your settings."
    exit 1
fi

echo ""
echo "Starting application..."
echo ""
echo "Dashboard will be available at: http://localhost:5000"
echo "Press Ctrl+C to stop the application"
echo ""

python3 backend/app.py
