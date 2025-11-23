import os
import sys
import time
import logging
from pathlib import Path
from typing import Optional
import torch
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from datetime import datetime
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Add OpenVoice to path
sys.path.append(str(Path(__file__).parent / "OpenVoice"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="OpenVoice TTS API")

# Configuration
CHECKPOINTS_DIR = Path("checkpoints")
VOICES_DIR = Path("voices")
OUTPUTS_DIR = Path("outputs")

# Create directories if they don't exist
for directory in [CHECKPOINTS_DIR, VOICES_DIR, OUTPUTS_DIR]:
    directory.mkdir(exist_ok=True)

# Detect device
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
logger.info(f"Using device: {DEVICE}")

# Global model holder
openvoice_model = None
executor = ThreadPoolExecutor(max_workers=2)


class SynthesisRequest(BaseModel):
    text: str
    voice_id: str


def load_openvoice_model():
    """Load OpenVoice model from checkpoints"""
    global openvoice_model
    try:
        # Import OpenVoice modules
        from openvoice import se_extractor
        from openvoice.api import ToneColorConverter
        
        logger.info("Loading OpenVoice model...")
        
        # Check if checkpoints exist
        checkpoint_path = CHECKPOINTS_DIR / "converter"
        if not checkpoint_path.exists():
            logger.warning(f"Checkpoint not found at {checkpoint_path}")
            logger.warning("Please download checkpoints from https://github.com/myshell-ai/OpenVoice/releases")
            return None
        
        # Load model
        tone_color_converter = ToneColorConverter(
            f'{checkpoint_path}/config.json',
            device=DEVICE
        )
        tone_color_converter.load_ckpt(f'{checkpoint_path}/checkpoint.pth')
        
        openvoice_model = {
            'converter': tone_color_converter,
            'se_extractor': se_extractor
        }
        
        logger.info("OpenVoice model loaded successfully!")
        return openvoice_model
        
    except Exception as e:
        logger.error(f"Failed to load OpenVoice model: {e}")
        logger.info("Make sure you have downloaded the checkpoints from the OpenVoice releases")
        return None


@app.on_event("startup")
async def startup_event():
    """Initialize model on startup"""
    load_openvoice_model()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "OpenVoice TTS API",
        "device": DEVICE,
        "model_loaded": openvoice_model is not None,
        "endpoints": {
            "clone_voice": "/clone-voice",
            "synthesize": "/synthesize",
            "status": "/status"
        }
    }


@app.get("/status")
async def get_status():
    """Get system status"""
    gpu_available = torch.cuda.is_available()
    gpu_name = torch.cuda.get_device_name(0) if gpu_available else "N/A"
    
    return {
        "device": DEVICE,
        "gpu_available": gpu_available,
        "gpu_name": gpu_name,
        "model_loaded": openvoice_model is not None,
        "voices_count": len(list(VOICES_DIR.glob("*.wav"))),
        "outputs_count": len(list(OUTPUTS_DIR.glob("*.wav")))
    }


@app.post("/clone-voice")
async def clone_voice(file: UploadFile = File(...)):
    """
    Upload and save a voice sample for cloning
    """
    try:
        # Validate file type
        if not file.filename.endswith(('.wav', '.mp3', '.m4a')):
            raise HTTPException(status_code=400, detail="Only .wav, .mp3, or .m4a files are supported")
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        voice_id = f"voice_{timestamp}"
        file_extension = Path(file.filename).suffix
        voice_path = VOICES_DIR / f"{voice_id}{file_extension}"
        
        # Save file
        content = await file.read()
        with open(voice_path, "wb") as f:
            f.write(content)
        
        logger.info(f"Voice saved: {voice_path}")
        
        return {
            "voice_id": voice_id,
            "filename": str(voice_path),
            "size": len(content),
            "message": "Voice uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"Error saving voice: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def synthesize_speech(text: str, voice_path: Path, output_path: Path):
    """
    Synthesize speech using OpenVoice (runs in thread)
    """
    try:
        if openvoice_model is None:
            raise Exception("OpenVoice model not loaded. Please check checkpoints.")
        
        logger.info(f"Starting synthesis: '{text[:50]}...'")
        start_time = time.time()
        
        # Import required modules
        from openvoice import se_extractor
        from openvoice.api import BaseSpeakerTTS, ToneColorConverter
        import torchaudio
        
        # Extract tone color from reference voice
        target_se, audio_name = se_extractor.get_se(
            str(voice_path),
            openvoice_model['converter'],
            target_dir='processed',
            vad=True
        )
        
        # Use base speaker for initial TTS
        # Note: You'll need to configure this based on your checkpoint structure
        base_speaker_tts = BaseSpeakerTTS(
            f'{CHECKPOINTS_DIR}/base_speakers/EN/config.json',
            device=DEVICE
        )
        base_speaker_tts.load_ckpt(f'{CHECKPOINTS_DIR}/base_speakers/EN/checkpoint.pth')
        
        # Generate base audio
        src_path = output_path.parent / f"tmp_{output_path.name}"
        base_speaker_tts.tts(text, str(src_path), speaker='default', language='English', speed=1.0)
        
        # Convert tone color
        encode_message = "@MyShell"
        openvoice_model['converter'].convert(
            audio_src_path=str(src_path),
            src_se=base_speaker_tts.hps.data.spk2id['default'],
            tgt_se=target_se,
            output_path=str(output_path),
            message=encode_message
        )
        
        # Clean up temporary file
        if src_path.exists():
            src_path.unlink()
        
        elapsed_time = time.time() - start_time
        logger.info(f"Synthesis completed in {elapsed_time:.2f}s: {output_path}")
        
        return str(output_path)
        
    except Exception as e:
        logger.error(f"Synthesis error: {e}")
        raise


@app.post("/synthesize")
async def synthesize(request: SynthesisRequest):
    """
    Synthesize speech from text using a cloned voice
    """
    try:
        # Find voice file
        voice_files = list(VOICES_DIR.glob(f"{request.voice_id}.*"))
        if not voice_files:
            raise HTTPException(status_code=404, detail=f"Voice '{request.voice_id}' not found")
        
        voice_path = voice_files[0]
        
        # Generate output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"output_{timestamp}.wav"
        output_path = OUTPUTS_DIR / output_filename
        
        # Run synthesis in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            synthesize_speech,
            request.text,
            voice_path,
            output_path
        )
        
        return {
            "output_file": str(output_path),
            "voice_id": request.voice_id,
            "text": request.text,
            "message": "Speech synthesized successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Synthesis request failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download a generated audio file
    """
    file_path = OUTPUTS_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        media_type="audio/wav",
        filename=filename
    )


@app.get("/voices")
async def list_voices():
    """
    List all uploaded voices
    """
    voices = []
    for voice_file in VOICES_DIR.glob("*"):
        if voice_file.suffix in ['.wav', '.mp3', '.m4a']:
            voices.append({
                "voice_id": voice_file.stem,
                "filename": voice_file.name,
                "size": voice_file.stat().st_size
            })
    
    return {"voices": voices}


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
