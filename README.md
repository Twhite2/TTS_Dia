# 🎙️ OpenVoice UI - Voice Cloning & Text-to-Speech

A complete web-based interface for OpenVoice voice cloning and text-to-speech synthesis with GPU acceleration support.

## ✨ Features

- 🎤 **Voice Cloning**: Upload any voice sample and clone it
- 📝 **Text-to-Speech**: Convert text to natural-sounding speech
- 🚀 **GPU Acceleration**: Automatic CUDA detection for faster processing
- 🎨 **Modern UI**: Clean Gradio interface with dark theme
- 🔌 **REST API**: FastAPI backend for programmatic access
- 📊 **Real-time Status**: Monitor GPU usage and processing progress

## 📋 Prerequisites

- Python 3.8 or higher
- NVIDIA GPU with CUDA support (optional, but recommended)
- Git

## 🚀 Quick Start

### Step 1: Install Dependencies

Activate the virtual environment and install packages:

```bash
# Activate virtual environment
.\venv\Scripts\activate    # Windows
source venv/bin/activate   # Linux/Mac

# Install PyTorch with CUDA support (for GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install other dependencies
pip install -r requirements.txt

# Install OpenVoice requirements
cd OpenVoice
pip install -r requirements.txt
cd ..
```

### Step 2: Download Model Checkpoints

**IMPORTANT**: You must download the pretrained checkpoints before running the application.

1. Visit the OpenVoice releases page:
   https://github.com/myshell-ai/OpenVoice/releases

2. Download the latest checkpoint file (e.g., `checkpoint_v2.zip`)

3. Extract the contents into the `checkpoints/` folder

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

### Step 3: Run the Application

You can run either the Gradio UI or the FastAPI backend:

#### Option A: Gradio UI (Recommended)

```bash
python ui/main.py
```

Then open your browser at: **http://localhost:7860**

#### Option B: FastAPI Backend

```bash
uvicorn app:app --reload --port 8000
```

API documentation available at: **http://localhost:8000/docs**

## 📖 Usage Guide

### Using the Gradio UI

1. **Load Model**: Click "Load Model" to initialize OpenVoice
2. **Upload Voice**: Record or upload a voice sample (WAV, MP3, or M4A)
3. **Save Voice**: Click "Save Voice" and note the Voice ID
4. **Generate Speech**:
   - Enter your text
   - Paste the Voice ID
   - Click "Generate Speech"
5. **Play/Download**: Listen to or download the generated audio

### Using the API

#### Upload a Voice

```bash
curl -X POST "http://localhost:8000/clone-voice" \
  -F "file=@path/to/voice.wav"
```

#### Synthesize Speech

```bash
curl -X POST "http://localhost:8000/synthesize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a test of voice cloning!",
    "voice_id": "voice_20240112_123456"
  }'
```

#### Check Status

```bash
curl http://localhost:8000/status
```

## 📁 Project Structure

```
openvoice-ui/
├── venv/                  # Virtual environment
├── OpenVoice/            # Cloned OpenVoice repository
├── checkpoints/          # Model checkpoints (download required)
├── voices/               # Uploaded voice samples
├── outputs/              # Generated audio files
├── processed/            # Temporary processing files
├── ui/
│   └── main.py          # Gradio UI
├── app.py               # FastAPI backend
├── requirements.txt     # Python dependencies
├── PLAN.md             # Setup plan
└── README.md           # This file
```

## 🔧 Configuration

### GPU Settings

The application automatically detects CUDA availability. To force CPU mode:

```python
# In app.py or ui/main.py
DEVICE = "cpu"  # Change from automatic detection
```

### Port Configuration

- Gradio UI: Default port 7860 (configurable in `ui/main.py`)
- FastAPI: Default port 8000 (configurable in `app.py`)

## 🐛 Troubleshooting

### Model Not Loading

**Issue**: "Checkpoints not found" error

**Solution**:
1. Ensure you downloaded the checkpoints from OpenVoice releases
2. Verify the folder structure matches the expected layout
3. Check that `config.json` and `checkpoint.pth` exist in the correct locations

### CUDA Out of Memory

**Issue**: GPU memory error during synthesis

**Solution**:
- Use shorter text inputs
- Switch to CPU mode
- Close other GPU-intensive applications

### Import Errors

**Issue**: "No module named 'openvoice'" error

**Solution**:
```bash
cd OpenVoice
pip install -r requirements.txt
cd ..
```

## 📊 System Requirements

### Minimum
- CPU: 4+ cores
- RAM: 8GB
- Storage: 5GB

### Recommended
- CPU: 8+ cores
- RAM: 16GB
- GPU: NVIDIA RTX 3060 or better (8GB+ VRAM)
- Storage: 10GB

## ⚠️ Note on Dia TTS

This project was tested with Dia TTS 1.6B as an alternative TTS engine. However, Dia requires **~10GB VRAM** (RTX 3070+ recommended) and was not compatible with lower-end GPUs. The Dia-related files (`ui/main_modern.py`, `ui/main_improved.py`, and documentation) are included for reference but require significant GPU resources.

For GPUs with 4-6GB VRAM, stick with the original OpenVoice implementation.

## 🔮 Future Enhancements

Potential features to add:
- 🎭 Emotion control (happy, sad, neutral)
- 👥 Voice profile manager
- 🎵 Background ambient sounds
- 📄 Batch processing for scripts
- 🌐 Multi-language support
- 📱 Mobile-responsive UI
- 🔧 Quantized TTS models for lower-end GPUs

## 📝 API Documentation

Once the FastAPI backend is running, visit:
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## 🤝 Contributing

Based on OpenVoice by MyShell.ai:
https://github.com/myshell-ai/OpenVoice

## 📄 License

This project uses OpenVoice which is licensed under MIT License.

## 🙏 Acknowledgments

- OpenVoice team at MyShell.ai for the amazing voice cloning model
- Gradio for the easy-to-use UI framework
- FastAPI for the robust backend framework

## 📧 Support

For issues related to:
- **This UI**: Create an issue in this repository
- **OpenVoice model**: Visit https://github.com/myshell-ai/OpenVoice

---

Made with ❤️ for the voice cloning community
