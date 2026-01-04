@echo off
echo ========================================
echo AI Blog Automation System - Quick Start
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed. Please install Python 3.11 or higher.
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed. Please install Node.js 18 or higher.
    pause
    exit /b 1
)

echo Python and Node.js are installed
echo.

REM Setup Backend
echo Setting up backend...
cd backend

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

REM Check if .env exists
if not exist ".env" (
    echo .env file not found. Creating from example...
    copy .env.example .env
    echo.
    echo WARNING: Please edit backend\.env and add your API keys!
    echo See API_KEYS_GUIDE.md for instructions
    pause
)

echo Initializing database...
python -c "from app.database import init_db; init_db()"

cd ..

REM Setup Frontend
echo.
echo Setting up frontend...
cd frontend

if not exist "node_modules" (
    echo Installing Node.js dependencies...
    call npm install
)

cd ..

echo.
echo Setup complete!
echo.
echo To run the application:
echo.
echo Terminal 1 - Backend:
echo   cd backend
echo   venv\Scripts\activate.bat
echo   uvicorn app.main:app --reload --port 8000
echo.
echo Terminal 2 - Frontend:
echo   cd frontend
echo   npm run dev
echo.
echo Then open: http://localhost:5173
echo.

set /p START="Do you want to start the application now? (y/n): "
if /i "%START%"=="y" (
    echo Starting application...
    start cmd /k "cd backend && venv\Scripts\activate.bat && uvicorn app.main:app --reload --port 8000"
    timeout /t 3 >nul
    start cmd /k "cd frontend && npm run dev"
    
    echo.
    echo Application is starting!
    echo Backend: http://localhost:8000
    echo Frontend: http://localhost:5173
    echo API Docs: http://localhost:8000/docs
)

pause
