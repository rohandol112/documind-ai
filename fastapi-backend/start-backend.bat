@echo off
echo 🚀 Starting DocuMind FastAPI Backend...
echo.

:: Navigate to backend directory
cd /d "j:\Backend\document-processing-saas\fastapi-backend"

:: Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo.
)

:: Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate

:: Install dependencies if needed
if not exist "venv\Lib\site-packages\fastapi" (
    echo 📚 Installing dependencies...
    pip install -r requirements.txt
    echo.
)

:: Check if .env file exists
if not exist ".env" (
    echo ❌ .env file not found! Please create it with your API keys.
    pause
    exit /b 1
)

:: Start the FastAPI server
echo 🎯 Starting FastAPI server on http://localhost:8000
echo 📖 API Documentation: http://localhost:8000/docs
echo 🔍 ReDoc Documentation: http://localhost:8000/redoc
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py

pause
