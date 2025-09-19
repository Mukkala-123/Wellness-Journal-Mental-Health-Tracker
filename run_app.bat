@echo off
setlocal

cd /d "%~dp0"

echo Checking Python...
python -V >nul 2>&1
if errorlevel 1 (
  echo Python is not installed or not in PATH. Please install Python 3 and retry.
  pause
  exit /b 1
)

if exist requirements.txt (
  echo Installing dependencies from requirements.txt (this may take a moment)...
  python -m pip install --upgrade pip >nul 2>&1
  python -m pip install -r requirements.txt
)

echo Starting Wellness Journal at http://localhost:5000/
python app.py

echo.
echo Server stopped. Press any key to close this window.
pause >nul

endlocal


