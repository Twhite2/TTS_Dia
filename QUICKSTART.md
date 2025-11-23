# 🚀 Quick Start Guide

## Step-by-Step Installation

### 1️⃣ Install Dependencies

Open PowerShell in this directory and run:

```powershell
# Run the setup script
.\setup.ps1
```

**OR** manually:

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install PyTorch with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install dependencies
pip install -r requirements.txt

# Install OpenVoice requirements
cd OpenVoice
pip install -r requirements.txt
cd ..
```

### 2️⃣ Download Checkpoints (REQUIRED!)

**You MUST download the model checkpoints before running the app.**

1. Go to: https://github.com/myshell-ai/OpenVoice/releases
2. Download the latest checkpoint ZIP file
3. Extract to the `checkpoints/` folder

Expected structure:
```
checkpoints/
├── converter/
│   ├── config.json
│   └── checkpoint.pth
└── base_speakers/
    └── EN/
        ├── config.json
        └── checkpoint.pth
```

### 3️⃣ Run the Application

**Option A: Using Batch Files (Easiest)**

- Double-click `run_ui.bat` for Gradio interface
- Double-click `run_api.bat` for FastAPI backend

**Option B: Command Line**

```powershell
# For Gradio UI
.\venv\Scripts\Activate.ps1
python ui\main.py

# For FastAPI
.\venv\Scripts\Activate.ps1
uvicorn app:app --reload
```

### 4️⃣ Access the Application

- **Gradio UI**: http://localhost:7860
- **FastAPI Docs**: http://localhost:8000/docs

## 🎯 First Time Usage

1. **Load Model**: Click "Load Model" button in the UI
2. **Upload Voice**: 
   - Click on "Upload voice sample"
   - Record or upload a WAV/MP3 file (3-10 seconds recommended)
   - Click "Save Voice" and note the Voice ID
3. **Generate Speech**:
   - Enter your text in the text box
   - Paste the Voice ID
   - Click "Generate Speech"
4. **Listen**: Play the generated audio directly in the browser

## ⚡ Tips

- **Voice Quality**: Use clear, high-quality voice samples (3-10 seconds)
- **Text Length**: Start with short texts to test (1-2 sentences)
- **GPU Usage**: Check the system status to confirm GPU is detected
- **First Run**: Initial model loading takes 10-30 seconds

## 🐛 Common Issues

### "Checkpoints not found"
➡️ Download checkpoints from OpenVoice releases and extract to `checkpoints/`

### "CUDA out of memory"
➡️ Use shorter texts or switch to CPU mode

### Port already in use
➡️ Change the port in `ui/main.py` or `app.py`

## 📚 Need Help?

- See full documentation: `README.md`
- Check the setup plan: `PLAN.md`
- OpenVoice repo: https://github.com/myshell-ai/OpenVoice

---

Happy voice cloning! 🎙️
