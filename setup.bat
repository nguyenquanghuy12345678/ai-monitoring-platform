@echo off
REM AI Monitoring Platform - Quick Setup Script (Windows)
REM This script sets up the entire full-stack application

setlocal enabledelayedexpansion

echo ==========================================
echo AI Monitoring Platform - Full Setup
echo ==========================================

REM Check prerequisites
echo.
echo [1/7] Checking prerequisites...

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed
    exit /b 1
)

where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js is not installed
    exit /b 1
)

where psql >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] PostgreSQL is not installed
    exit /b 1
)

echo [OK] All prerequisites found

REM Setup Python virtual environment
echo.
echo [2/7] Setting up Python virtual environment...

if not exist ".venv" (
    python -m venv .venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Install Python dependencies
echo.
echo [3/7] Installing Python dependencies...
pip install -r requirements.txt
echo [OK] Python dependencies installed

REM Setup database
echo.
echo [4/7] Setting up PostgreSQL database...

REM Create database if not exists
psql -U postgres -c "SELECT 1" >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    psql -U postgres -tc "SELECT 1 FROM pg_database WHERE datname = 'ai_monitoring'" | findstr /C:"1" >nul
    if %ERRORLEVEL% NEQ 0 (
        psql -U postgres -c "CREATE DATABASE ai_monitoring"
        echo [OK] Database created
    ) else (
        echo [OK] Database already exists
    )
) else (
    echo [ERROR] Cannot connect to PostgreSQL. Make sure it's running.
    exit /b 1
)

REM Copy environment file if not exists
if not exist ".env" (
    copy .env.example .env
    echo [WARNING] Created .env file from template. Please update with your settings.
)

REM Initialize database schema and seed data
echo.
echo [5/7] Initializing database schema...
python database\init_db.py
echo [OK] Database initialized with seed data

REM Setup frontend
echo.
echo [6/7] Setting up React frontend...
cd frontend

if not exist "node_modules" (
    npm install
    echo [OK] Frontend dependencies installed
) else (
    echo [OK] Frontend dependencies already installed
)

REM Copy frontend environment file if not exists
if not exist ".env" (
    copy .env.example .env
    echo [WARNING] Created frontend .env file
)

cd ..

REM Success message
echo.
echo ==========================================
echo [SUCCESS] Setup Complete!
echo ==========================================

echo.
echo Next Steps:
echo 1. Update .env files with your configuration
echo 2. Start the backend:
echo    python api\main.py
echo.
echo 3. In a new terminal, start the frontend:
echo    cd frontend ^&^& npm run dev
echo.
echo 4. Open your browser:
echo    Frontend: http://localhost:3000
echo    API Docs: http://localhost:8000/docs
echo.
echo Default Login:
echo    Username: admin
echo    Password: admin123
echo.
echo Documentation:
echo    - FULLSTACK_SETUP.md
echo    - PROJECT_SUMMARY.md
echo.
echo Happy monitoring! 🚀

endlocal
