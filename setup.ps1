# OpenVoice UI Setup Script for Windows
# This script automates the installation process

Write-Host "🎙️ OpenVoice UI Setup Script" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8 or higher." -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists
if (Test-Path "venv") {
    Write-Host "✅ Virtual environment already exists" -ForegroundColor Green
} else {
    Write-Host "❌ Virtual environment not found. Please run the initial setup first." -ForegroundColor Red
    exit 1
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install PyTorch with CUDA support
Write-Host ""
Write-Host "Installing PyTorch with CUDA support..." -ForegroundColor Yellow
Write-Host "This may take a while..." -ForegroundColor Gray
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install main requirements
Write-Host ""
Write-Host "Installing main dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Install OpenVoice requirements
Write-Host ""
Write-Host "Installing OpenVoice dependencies..." -ForegroundColor Yellow
Set-Location OpenVoice
pip install -r requirements.txt
Set-Location ..

# Check for checkpoints
Write-Host ""
Write-Host "Checking for model checkpoints..." -ForegroundColor Yellow
if (Test-Path "checkpoints\converter") {
    Write-Host "✅ Checkpoints found" -ForegroundColor Green
} else {
    Write-Host "⚠️  WARNING: Checkpoints not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please download checkpoints from:" -ForegroundColor Yellow
    Write-Host "https://github.com/myshell-ai/OpenVoice/releases" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Extract the checkpoint files to: checkpoints\" -ForegroundColor Yellow
}

# Setup complete
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To run the application:" -ForegroundColor Yellow
Write-Host "  1. Make sure checkpoints are downloaded" -ForegroundColor White
Write-Host "  2. Activate venv: .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "  3. Run UI: python ui\main.py" -ForegroundColor White
Write-Host "     OR" -ForegroundColor Gray
Write-Host "     Run API: uvicorn app:app --reload" -ForegroundColor White
Write-Host ""
Write-Host "Open in browser:" -ForegroundColor Yellow
Write-Host "  Gradio UI: http://localhost:7860" -ForegroundColor Cyan
Write-Host "  FastAPI: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
