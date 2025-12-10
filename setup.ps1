# SafeEye AI - Automated Setup Script
# Run this script to set up the complete environment

Write-Host "🛡️  SafeEye AI - Setup Script" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "📌 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.9+ from https://www.python.org/" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host ""
Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "⚠️  Virtual environment already exists. Skipping..." -ForegroundColor Yellow
} else {
    python -m venv venv
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "⚡ Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host ""
Write-Host "📥 Installing Python dependencies..." -ForegroundColor Yellow
Write-Host "   This may take a few minutes..." -ForegroundColor Gray
pip install --upgrade pip
pip install -r backend\requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Create directories
Write-Host ""
Write-Host "📁 Creating required directories..." -ForegroundColor Yellow
$directories = @("models", "test_images", "uploads")
foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "   Created: $dir" -ForegroundColor Gray
    }
}
Write-Host "✅ Directories ready" -ForegroundColor Green

# Configure environment
Write-Host ""
Write-Host "⚙️  Configuring environment..." -ForegroundColor Yellow
if (-not (Test-Path "backend\.env")) {
    Copy-Item "backend\.env.example" "backend\.env"
    Write-Host "✅ Created .env file from template" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Edit backend\.env and add your GEMINI_API_KEY" -ForegroundColor Yellow
    Write-Host "   Get API key from: https://makersuite.google.com/app/apikey" -ForegroundColor Gray
} else {
    Write-Host "⚠️  .env file already exists. Skipping..." -ForegroundColor Yellow
}

# Download YOLO model
Write-Host ""
Write-Host "🤖 Checking YOLO model..." -ForegroundColor Yellow
if (-not (Test-Path "models\yolov8n.pt")) {
    Write-Host "   YOLO model will be downloaded automatically on first run" -ForegroundColor Gray
    Write-Host "✅ YOLO setup ready" -ForegroundColor Green
} else {
    Write-Host "✅ YOLO model already exists" -ForegroundColor Green
}

# Setup complete
Write-Host ""
Write-Host "=================================" -ForegroundColor Cyan
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 Next Steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Edit backend\.env and add your GEMINI_API_KEY" -ForegroundColor White
Write-Host "   notepad backend\.env" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start the backend server:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Gray
Write-Host ""
Write-Host "3. In a new terminal, serve the frontend:" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   python -m http.server 8080" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Open browser to: http://localhost:8080" -ForegroundColor White
Write-Host ""
Write-Host "🎉 Happy monitoring!" -ForegroundColor Cyan
