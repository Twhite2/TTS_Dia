# 🔧 Python 3.12 Compatibility Fix

## Problem
OpenVoice's `requirements.txt` uses `numpy==1.22.0` which is incompatible with Python 3.12, causing:
```
AttributeError: module 'pkgutil' has no attribute 'ImpImporter'
```

## Solution - Option 1: Use Fixed Requirements (Recommended)

Instead of using OpenVoice's original requirements, use our fixed version:

```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Install fixed OpenVoice requirements
pip install -r requirements_openvoice_fixed.txt

# Install MeloTTS for V2 (optional but recommended)
pip install git+https://github.com/myshell-ai/MeloTTS.git
python -m unidic download
```

## Solution - Option 2: Upgrade pip and setuptools

```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Upgrade pip and setuptools
python -m pip install --upgrade pip setuptools wheel

# Try installing again with newer numpy
cd OpenVoice
pip install -r requirements.txt --no-build-isolation

# If numpy 1.22.0 still fails, upgrade it:
pip install "numpy>=1.24.0" --force-reinstall

cd ..
```

## Solution - Option 3: Use Python 3.9 or 3.10

OpenVoice officially recommends Python 3.9:

```bash
# Create new environment with Python 3.9
conda create -n openvoice python=3.9
conda activate openvoice

# Then follow normal installation
```

## Download Model Checkpoints

After dependencies are installed, download the checkpoints:

### For OpenVoice V2 (Recommended)
```powershell
# Download V2 checkpoints
Invoke-WebRequest -Uri "https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip" -OutFile "checkpoints_v2.zip"

# Extract
Expand-Archive -Path "checkpoints_v2.zip" -DestinationPath "." -Force

# Rename folder
Rename-Item -Path "checkpoints_v2" -NewName "checkpoints"
```

### For OpenVoice V1
```powershell
# Download V1 checkpoints
Invoke-WebRequest -Uri "https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_1226.zip" -OutFile "checkpoints.zip"

# Extract
Expand-Archive -Path "checkpoints.zip" -DestinationPath "." -Force
```

## Expected Checkpoint Structure

After downloading and extracting:

```
checkpoints/
├── converter/
│   ├── config.json
│   └── checkpoint.pth
└── base_speakers/
    ├── EN/
    ├── ES/
    ├── FR/
    ├── ZH/
    ├── JP/
    └── KR/
```

## Verify Installation

```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Test imports
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
python -c "import gradio; print(f'Gradio: {gradio.__version__}')"

# Run the UI
python ui\main.py
```

## Quick Fix Script

Run this to apply all fixes automatically:

```powershell
# Install fixed requirements
.\venv\Scripts\Activate.ps1
pip install --upgrade pip setuptools wheel
pip install -r requirements_openvoice_fixed.txt
pip install git+https://github.com/myshell-ai/MeloTTS.git

# Download V2 checkpoints
Invoke-WebRequest -Uri "https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip" -OutFile "checkpoints_v2.zip"
Expand-Archive -Path "checkpoints_v2.zip" -DestinationPath "." -Force

echo "✅ Setup complete! Run: python ui\main.py"
```

---

**Note**: The models are hosted on AWS S3, NOT Hugging Face. The error you encountered is purely a Python version compatibility issue, not related to model downloading.
