@echo off
REM Run Complete AI Pipeline - Windows version

echo ===================================
echo AI Monitoring Platform - Pipeline
echo ===================================

cd /d %~dp0\..

echo.
echo Step 1: Training anomaly detection models...
python scripts\train_anomaly.py

echo.
echo Step 2: Training prediction models...
python scripts\train_prediction.py

echo.
echo Step 3: Starting API server...
echo Run: python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

echo.
echo ===================================
echo Pipeline Complete!
echo ===================================

pause
