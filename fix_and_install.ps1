# OpenVoice Python 3.12 Compatibility Fix Script
# This script fixes the numpy compatibility issue and downloads checkpoints

Write-Host "OpenVoice Python 3.12 Fix and Installation" -ForegroundColor Cyan
Write-Host "===========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Upgrade pip and setuptools
Write-Host ""
Write-Host "Upgrading pip, setuptools, and wheel..." -ForegroundColor Yellow
python -m pip install --upgrade pip setuptools wheel

# Install fixed requirements
Write-Host ""
Write-Host "Installing Python 3.12 compatible dependencies..." -ForegroundColor Yellow
pip install -r requirements_openvoice_fixed.txt

# Install main requirements (if not already installed)
Write-Host ""
Write-Host "Installing main application requirements..." -ForegroundColor Yellow
pip install -r requirements.txt

# Install MeloTTS for OpenVoice V2
Write-Host ""
Write-Host "Installing MeloTTS for OpenVoice V2..." -ForegroundColor Yellow
pip install git+https://github.com/myshell-ai/MeloTTS.git

Write-Host ""
Write-Host "Downloading unidic for Japanese support..." -ForegroundColor Yellow
python -m unidic download

# Download checkpoints if not present
Write-Host ""
Write-Host "Checking for model checkpoints..." -ForegroundColor Yellow

if (Test-Path "checkpoints\converter") {
    Write-Host "Checkpoints already exist" -ForegroundColor Green
} else {
    Write-Host "Downloading OpenVoice V2 checkpoints..." -ForegroundColor Yellow
    Write-Host "This is a large file (~1GB), please be patient..." -ForegroundColor Gray
    
    $checkpointUrl = "https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip"
    $zipFile = "checkpoints_v2.zip"
    
    try {
        # Download with progress
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -Uri $checkpointUrl -OutFile $zipFile
        $ProgressPreference = 'Continue'
        
        Write-Host "Download complete" -ForegroundColor Green
        Write-Host "Extracting checkpoints..." -ForegroundColor Yellow
        
        # Extract
        Expand-Archive -Path $zipFile -DestinationPath "." -Force
        
        # Rename if needed
        if (Test-Path "checkpoints_v2") {
            if (Test-Path "checkpoints") {
                Remove-Item -Path "checkpoints" -Recurse -Force
            }
            Rename-Item -Path "checkpoints_v2" -NewName "checkpoints"
        }
        
        # Clean up zip
        Remove-Item -Path $zipFile -Force
        
        Write-Host "Checkpoints extracted successfully" -ForegroundColor Green
        
    } catch {
        Write-Host "Failed to download checkpoints automatically" -ForegroundColor Red
        Write-Host "Please download manually from:" -ForegroundColor Yellow
        Write-Host $checkpointUrl -ForegroundColor Cyan
        Write-Host "And extract to the checkpoints folder" -ForegroundColor Yellow
    }
}

# Verify installation
Write-Host ""
Write-Host "Verifying installation..." -ForegroundColor Yellow

Write-Host "Checking NumPy..." -ForegroundColor Gray
python -c "import numpy; print(f'  NumPy {numpy.__version__}')"

Write-Host "Checking PyTorch..." -ForegroundColor Gray
python -c "import torch; print(f'  PyTorch {torch.__version__}'); print(f'  CUDA Available: {torch.cuda.is_available()}')"

Write-Host "Checking Gradio..." -ForegroundColor Gray
python -c "import gradio; print(f'  Gradio {gradio.__version__}')"

Write-Host "Checking MeloTTS..." -ForegroundColor Gray
python -c "try:`n    from melo.api import TTS`n    print('  MeloTTS installed')`nexcept:`n    print('  MeloTTS not found (optional)')"

# Final message
Write-Host ""
Write-Host "===========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host ""

if (Test-Path "checkpoints\converter") {
    Write-Host "Everything is ready! You can now run:" -ForegroundColor Green
    Write-Host ""
    Write-Host "  Option 1: Double-click run_ui.bat" -ForegroundColor White
    Write-Host "  Option 2: python ui\main.py" -ForegroundColor White
    Write-Host ""
    Write-Host "Then open: http://localhost:7860" -ForegroundColor Cyan
} else {
    Write-Host "Note: Checkpoints not found" -ForegroundColor Yellow
    Write-Host "Please download manually from:" -ForegroundColor Yellow
    Write-Host "https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip" -ForegroundColor Cyan
    Write-Host "Extract to: checkpoints folder" -ForegroundColor Yellow
}

Write-Host ""
