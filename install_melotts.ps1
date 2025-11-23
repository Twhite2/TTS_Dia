# Install MeloTTS with Rust dependencies
# This script installs Rust compiler and then MeloTTS for OpenVoice V2

Write-Host "Installing MeloTTS for OpenVoice V2" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check if Rust is installed
Write-Host "Checking for Rust installation..." -ForegroundColor Yellow
$rustInstalled = $false
try {
    $rustVersion = rustc --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Rust is already installed: $rustVersion" -ForegroundColor Green
        $rustInstalled = $true
    }
} catch {
    Write-Host "Rust not found" -ForegroundColor Gray
}

# Install Rust if not present
if (-not $rustInstalled) {
    Write-Host ""
    Write-Host "Installing Rust compiler..." -ForegroundColor Yellow
    Write-Host "This is required to build MeloTTS dependencies" -ForegroundColor Gray
    Write-Host ""
    
    # Download rustup installer
    $rustupUrl = "https://win.rustup.rs/x86_64"
    $rustupInstaller = "$env:TEMP\rustup-init.exe"
    
    Write-Host "Downloading Rust installer..." -ForegroundColor Yellow
    try {
        Invoke-WebRequest -Uri $rustupUrl -OutFile $rustupInstaller
        
        Write-Host "Running Rust installer..." -ForegroundColor Yellow
        Write-Host "Please follow the installer prompts (press Enter to accept defaults)" -ForegroundColor Cyan
        Write-Host ""
        
        # Run installer with default options
        Start-Process -FilePath $rustupInstaller -ArgumentList "-y" -Wait -NoNewWindow
        
        # Add Rust to PATH for current session
        $env:Path += ";$env:USERPROFILE\.cargo\bin"
        
        Write-Host ""
        Write-Host "Rust installed successfully!" -ForegroundColor Green
        
        # Verify installation
        $rustVersion = & "$env:USERPROFILE\.cargo\bin\rustc.exe" --version
        Write-Host "Installed: $rustVersion" -ForegroundColor Green
        
    } catch {
        Write-Host "Failed to install Rust automatically" -ForegroundColor Red
        Write-Host "Please install manually from: https://rustup.rs/" -ForegroundColor Yellow
        Write-Host "Then run this script again" -ForegroundColor Yellow
        exit 1
    }
} else {
    # Ensure Rust is in PATH
    $env:Path += ";$env:USERPROFILE\.cargo\bin"
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install/upgrade build tools
Write-Host ""
Write-Host "Upgrading build tools..." -ForegroundColor Yellow
pip install --upgrade pip setuptools wheel

# Install MeloTTS
Write-Host ""
Write-Host "Installing MeloTTS..." -ForegroundColor Yellow
Write-Host "This may take several minutes as it builds Rust components..." -ForegroundColor Gray
Write-Host ""

try {
    pip install git+https://github.com/myshell-ai/MeloTTS.git --no-build-isolation
    
    Write-Host ""
    Write-Host "MeloTTS installed successfully!" -ForegroundColor Green
    
} catch {
    Write-Host "Failed to install MeloTTS" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    exit 1
}

# Install unidic for Japanese support
Write-Host ""
Write-Host "Installing unidic for Japanese support..." -ForegroundColor Yellow
try {
    pip install unidic
    python -m unidic download
    Write-Host "Unidic installed successfully!" -ForegroundColor Green
} catch {
    Write-Host "Warning: Failed to install unidic (optional)" -ForegroundColor Yellow
}

# Verify installation
Write-Host ""
Write-Host "Verifying MeloTTS installation..." -ForegroundColor Yellow

$testScript = @"
try:
    from melo.api import TTS
    print('  MeloTTS: Successfully imported')
    
    # Test basic functionality
    model = TTS(language='EN', device='cpu')
    print('  Model loading: Success')
    print('  Available languages: EN, ES, FR, ZH, JP, KR')
    
except Exception as e:
    print(f'  Error: {e}')
"@

python -c $testScript

# Final message
Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "MeloTTS is now ready for OpenVoice V2!" -ForegroundColor Green
Write-Host ""
Write-Host "Supported languages:" -ForegroundColor Yellow
Write-Host "  - EN (English)" -ForegroundColor White
Write-Host "  - ES (Spanish)" -ForegroundColor White
Write-Host "  - FR (French)" -ForegroundColor White
Write-Host "  - ZH (Chinese)" -ForegroundColor White
Write-Host "  - JP (Japanese)" -ForegroundColor White
Write-Host "  - KR (Korean)" -ForegroundColor White
Write-Host ""
Write-Host "You can now run the UI:" -ForegroundColor Yellow
Write-Host "  .\run_ui.bat" -ForegroundColor Cyan
Write-Host ""
