@echo off
echo ====================================
echo Starting Price Tracker Application
echo ====================================
echo.

cd /d "%~dp0"

echo Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo.
echo Checking dependencies...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

echo.
echo Checking configuration...
if not exist "config.json" (
    echo ERROR: config.json not found!
    echo Please copy config.template.json to config.json and edit it with your settings.
    pause
    exit /b 1
)

echo.
echo Starting application...
echo.
echo Dashboard will be available at: http://localhost:5000
echo Press Ctrl+C to stop the application
echo.

python backend\app.py

pause
