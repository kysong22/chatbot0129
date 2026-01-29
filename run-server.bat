@echo off
cd /d "%~dp0backend"
echo Installing dependencies...
python -m pip install -r requirements.txt -q
if errorlevel 1 (
    echo Python not found. Please install Python and add it to PATH.
    pause
    exit /b 1
)
echo Starting server at http://127.0.0.1:8000
echo Press Ctrl+C to stop.
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
