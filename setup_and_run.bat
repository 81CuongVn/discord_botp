@echo off
echo ========================================
echo    Discord Bot Setup and Run Script
echo ========================================
echo.

REM Change to script directory to ensure correct working directory
cd /d "%~dp0"

echo [INFO] Working directory: %CD%
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo [INFO] Python found. Checking virtual environment...

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created.
) else (
    echo [INFO] Virtual environment already exists.
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
if exist "requirements.txt" (
    echo [INFO] Installing requirements...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install requirements!
        pause
        exit /b 1
    )
    echo [SUCCESS] Requirements installed.
) else (
    echo [WARNING] requirements.txt not found!
)

REM Check if .env file exists
if not exist ".env" (
    echo.
    echo [WARNING] .env file not found!
    echo Please create .env file with your API keys:
    echo.
    echo DISCORD_TOKEN=your_bot_token_here
    echo GEMINI_API_KEY=your_gemini_key_here
    echo WEATHER_API_KEY=your_weather_key_here
    echo POLLINATIONS_API_KEY=your_pollinations_key_here
    echo.
    echo Press any key to continue anyway...
    pause >nul
)

echo.
echo ========================================
echo    Starting Discord Bot
echo ========================================
echo [INFO] Press Ctrl+C to stop the bot
echo.

python main.py

echo.
echo [INFO] Bot stopped.
pause