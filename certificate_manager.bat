@echo off
cd /d "%~dp0"

REM Use Windows Python launcher ('py'); 'python' may not be in PATH
where py >nul 2>&1 || (
    echo [ERROR] Python not found. Install Python from https://www.python.org/ and check "Add to PATH".
    pause
    exit /b 1
)

REM Install dependencies if missing (PySide6, cryptography)
echo Checking dependencies...
py -m pip install -r requirements.txt -q

REM Run the app
py certificate_manager.py

if errorlevel 1 pause
