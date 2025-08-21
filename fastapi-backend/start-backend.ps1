# DocuMind FastAPI Backend Startup Script
Write-Host "🚀 Starting DocuMind FastAPI Backend..." -ForegroundColor Green
Write-Host ""

# Navigate to backend directory
Set-Location "j:\Backend\document-processing-saas\fastapi-backend"

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host ""
}

# Activate virtual environment
Write-Host "🔧 Activating virtual environment..." -ForegroundColor Cyan
& "venv\Scripts\Activate.ps1"

# Install dependencies if needed
if (-not (Test-Path "venv\Lib\site-packages\fastapi")) {
    Write-Host "📚 Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
    Write-Host ""
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "❌ .env file not found! Please create it with your API keys." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Start the FastAPI server
Write-Host "🎯 Starting FastAPI server on http://localhost:8000" -ForegroundColor Green
Write-Host "📖 API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "🔍 ReDoc Documentation: http://localhost:8000/redoc" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

Read-Host "Press Enter to exit""
