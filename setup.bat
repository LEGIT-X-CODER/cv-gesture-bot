@echo off
echo ========================================
echo Gesture Control HUD - Setup Script
echo ========================================
echo.

echo Step 1: Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.8-3.12 first.
    pause
    exit /b 1
)

echo.
echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 3: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 4: Installing required libraries...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install libraries!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To run the code, use:
echo   1. Activate virtual environment: venv\Scripts\activate
echo   2. Run code: python HUD.py
echo.
pause


