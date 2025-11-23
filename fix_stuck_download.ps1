# Fix for stuck Hugging Face downloads
# Run this if downloads get stuck at 91% or 96%

Write-Host "Fixing Hugging Face Download Issues" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Stop any running Python processes
Write-Host "Stopping existing processes..." -ForegroundColor Yellow
Stop-Process -Name python -Force -ErrorAction SilentlyContinue

# Clear partial downloads from HF cache
Write-Host ""
Write-Host "Clearing partial downloads..." -ForegroundColor Yellow
$hfCache = "$env:USERPROFILE\.cache\huggingface\hub"
if (Test-Path $hfCache) {
    Get-ChildItem -Path $hfCache -Filter "*.incomplete" -Recurse | Remove-Item -Force
    Get-ChildItem -Path $hfCache -Filter "*.lock" -Recurse | Remove-Item -Force
    Write-Host "  Cleared incomplete downloads" -ForegroundColor Green
}

# Set environment variables for better download reliability
Write-Host ""
Write-Host "Setting download optimization flags..." -ForegroundColor Yellow
$env:HF_HUB_DOWNLOAD_TIMEOUT = "600"  # 10 minute timeout
$env:HF_HUB_ENABLE_HF_TRANSFER = "1"  # Enable faster transfer
$env:REQUESTS_CA_BUNDLE = ""          # Avoid SSL issues

Write-Host "  Timeout: 10 minutes" -ForegroundColor Green
Write-Host "  Fast transfer: Enabled" -ForegroundColor Green

# Activate venv and restart
Write-Host ""
Write-Host "Restarting UI with optimized settings..." -ForegroundColor Yellow
Write-Host ""

& .\venv\Scripts\Activate.ps1
python ui\main.py
