@echo off
REM SafeEye AI - Quick Start Script for Frontend

echo ========================================
echo    SafeEye AI - Frontend Server
echo ========================================
echo.

echo Starting HTTP server...
echo Frontend will be available at: http://localhost:8080
echo.
echo Open your browser and navigate to: http://localhost:8080
echo.

REM Start Python HTTP server
python -m http.server 8080

pause
