@echo off
REM SafeEye AI - Quick Start Script for Backend Server

echo ========================================
echo    SafeEye AI - Backend Server
echo ========================================
echo.

REM Activate virtual environment
echo Activating virtual environment...
call ..\venv\Scripts\activate.bat

echo.
echo Starting FastAPI server...
echo Backend will be available at: http://localhost:8000
echo API docs at: http://localhost:8000/docs
echo.

REM Start uvicorn server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
