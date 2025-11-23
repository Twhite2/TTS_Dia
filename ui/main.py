import os
import sys
import gradio as gr
import torch
from pathlib import Path
import logging
import time

# Add OpenVoice to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root / "OpenVoice"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Directories
CHECKPOINTS_DIR = project_root / "checkpoints"
VOICES_DIR = project_root / "voices"
OUTPUTS_DIR = project_root / "outputs"

# Create directories
for directory in [CHECKPOINTS_DIR, VOICES_DIR, OUTPUTS_DIR]:
    directory.mkdir(exist_ok=True)

# Device detection
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
GPU_NAME = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "N/A"

# Global model holder
openvoice_model = None


def load_model():
    """Load Dia TTS model for high-quality voice cloning"""
    global openvoice_model
    
    try:
        from transformers import AutoProcessor, DiaForConditionalGeneration
        
        logger.info("Loading Dia TTS model...")
        
        model_checkpoint = "nari-labs/Dia-1.6B-0626"
        
        # Load processor
        logger.info("Loading processor...")
        processor = AutoProcessor.from_pretrained(model_checkpoint)
        
        # Load model
        logger.info("Loading model (this may take a moment)...")
        model = DiaForConditionalGeneration.from_pretrained(model_checkpoint).to(DEVICE)
        
        openvoice_model = {
            'processor': processor,
            'model': model,
            'checkpoint': model_checkpoint
        }
        
        logger.info("✅ Dia TTS loaded successfully!")
        return openvoice_model, "✅ Dia TTS loaded successfully!"
        
    except Exception as e:
        error_msg = f"❌ Failed to load model: {str(e)}"
        logger.error(error_msg)
        return None, error_msg


def get_system_status():
    """Get current system status"""
    gpu_status = "✅ GPU Available" if torch.cuda.is_available() else "❌ CPU Only"
    model_status = "✅ Loaded" if openvoice_model is not None else "❌ Not Loaded"
    
    voices_count = len(list(VOICES_DIR.glob("*.*")))
    outputs_count = len(list(OUTPUTS_DIR.glob("*.wav")))
    
    status_text = f"""
### System Status
- **Device**: {DEVICE.upper()}
- **GPU**: {gpu_status}
- **GPU Name**: {GPU_NAME}
- **Model**: {model_status}
- **Voices Uploaded**: {voices_count}
- **Outputs Generated**: {outputs_count}
"""
    return status_text


def upload_voice(audio_file):
    """Upload and save voice sample"""
    try:
        if audio_file is None:
            return "❌ No file uploaded", None
        
        # Generate unique voice ID
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        voice_id = f"voice_{timestamp}"
        
        # Get file extension
        file_ext = Path(audio_file).suffix if isinstance(audio_file, str) else ".wav"
        voice_path = VOICES_DIR / f"{voice_id}{file_ext}"
        
        # Copy file
        if isinstance(audio_file, str):
            import shutil
            shutil.copy(audio_file, voice_path)
        else:
            with open(voice_path, "wb") as f:
                f.write(audio_file)
        
        logger.info(f"✅ Voice uploaded: {voice_id}")
        
        return f"✅ Voice uploaded successfully!\nVoice ID: {voice_id}", voice_id
        
    except Exception as e:
        error_msg = f"❌ Upload failed: {str(e)}"
        logger.error(error_msg)
        return error_msg, None


def synthesize_speech(text, voice_id, quality_mode="Balanced", progress=gr.Progress()):
    """Synthesize speech from text with quality controls"""
    try:
        # Quality mode settings - Optimized for naturalness
        quality_params = {
            "High Quality": {
                "sdp_ratio": 0.5,        # Maximum prosody variation for naturalness
                "noise_scale": 0.35,     # Very low noise for clean output
                "noise_scale_w": 0.5,    # Stable duration prediction
                "speed": 0.88            # Slower for clear articulation
            },
            "Balanced": {
                "sdp_ratio": 0.35,       # Good prosody
                "noise_scale": 0.45,     # Moderate noise
                "noise_scale_w": 0.65,   # Balanced timing
                "speed": 0.93            # Slightly slower
            },
            "Fast": {
                "sdp_ratio": 0.2,        # Standard prosody
                "noise_scale": 0.6,      # Quick generation
                "noise_scale_w": 0.8,    # Standard timing
                "speed": 1.0             # Normal speed
            }
        }
        
        params = quality_params.get(quality_mode, quality_params["Balanced"])
        logger.info(f"Using quality mode: {quality_mode} - {params}")
        
        if not text or not text.strip():
            return "❌ Please enter text to synthesize", None
        
        if not voice_id:
            return "❌ Please upload a voice sample first", None
        
        if openvoice_model is None:
            return "❌ Model not loaded. Click 'Load Model' first.", None
        
        progress(0, desc="Finding voice file...")
        
        # Find voice file
        voice_files = list(VOICES_DIR.glob(f"{voice_id}.*"))
        if not voice_files:
            return f"❌ Voice '{voice_id}' not found", None
        
        voice_path = voice_files[0]
        logger.info(f"Using voice: {voice_path}")
        
        progress(0.2, desc="Loading reference audio...")
        
        # Load reference audio
        import torchaudio
        audio, sr = torchaudio.load(str(voice_path))
        
        # Resample to 44100 if needed
        if sr != 44100:
            progress(0.3, desc="Resampling audio...")
            resampler = torchaudio.transforms.Resample(sr, 44100)
            audio = resampler(audio)
            sr = 44100
        
        # Save resampled audio temporarily
        temp_ref = OUTPUTS_DIR / f"temp_ref_{voice_id}.wav"
        torchaudio.save(str(temp_ref), audio, sr)
        
        progress(0.4, desc="Generating speech with Dia TTS...")
        
        # Generate output path
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_filename = f"output_{timestamp}.wav"
        output_path = OUTPUTS_DIR / output_filename
        
        # Use Dia TTS for voice cloning
        processor = openvoice_model['processor']
        model = openvoice_model['model']
        
        # Load audio for cloning - convert to numpy array
        # Dia processor expects raw numpy array, not tensor
        clone_audio, clone_sr = torchaudio.load(str(temp_ref))
        
        # Convert to mono if stereo
        if clone_audio.shape[0] > 1:
            clone_audio = clone_audio.mean(dim=0, keepdim=True)
        
        # Convert tensor to numpy array (this is what Dia expects)
        clone_audio_array = clone_audio.squeeze().cpu().numpy()
        
        logger.info(f"Audio loaded: {clone_audio_array.shape} samples at {clone_sr}Hz")
        
        # Format text with audio prompt for voice cloning
        formatted_text = [f"[S1] {text}"]
        
        progress(0.5, desc="Processing inputs...")
        
        # Process text with audio prompt for cloning
        # Pass audio as numpy array (not tensor!)
        inputs = processor(
            text=formatted_text,
            audio=clone_audio_array,
            padding=True,
            return_tensors="pt"
        ).to(DEVICE)
        
        # Get the prompt length to strip from output
        prompt_len = processor.get_audio_prompt_len(inputs["decoder_attention_mask"])
        
        progress(0.6, desc="Generating natural speech...")
        
        # Optimal parameters based on official Dia docs and community feedback
        # Formula: 1 second of audio ≈ 86 tokens
        # Lower temperature = more stable, natural speech
        if quality_mode == "High Quality":
            max_tokens = 3072  # ~35 seconds max
            guidance = 3.0     # Default from docs
            temp = 1.0         # Lower = more natural, less random
            top_p = 0.95
            top_k = 50
        elif quality_mode == "Balanced":
            max_tokens = 2048  # ~24 seconds
            guidance = 3.0
            temp = 1.2         # Slightly more variation
            top_p = 0.93
            top_k = 50
        else:  # Fast
            max_tokens = 1024  # ~12 seconds
            guidance = 2.5
            temp = 1.3
            top_p = 0.90
            top_k = 45
        
        logger.info(f"Generating with: max_tokens={max_tokens} (~{max_tokens/86:.1f}s), temp={temp}, guidance={guidance}")
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                guidance_scale=guidance,
                temperature=temp,
                top_p=top_p,
                top_k=top_k
            )
        
        progress(0.9, desc="Saving audio...")
        
        # Decode and save (strip out the audio prompt)
        outputs = processor.batch_decode(outputs, audio_prompt_len=prompt_len)
        processor.save_audio(outputs, str(output_path))
        
        # Clean up temp file
        if temp_ref.exists():
            temp_ref.unlink()
        
        progress(1.0, desc="Complete!")
        
        logger.info(f"✅ Speech synthesized: {output_path}")
        
        return f"✅ Speech generated successfully!\n\nOutput: {output_filename}", str(output_path)
        
    except Exception as e:
        error_msg = f"❌ Synthesis failed: {str(e)}"
        logger.error(error_msg)
        return error_msg, None


def list_voices():
    """List all available voices"""
    voices = []
    for voice_file in VOICES_DIR.glob("*"):
        if voice_file.suffix in ['.wav', '.mp3', '.m4a']:
            voices.append(voice_file.stem)
    
    return "\n".join(voices) if voices else "No voices uploaded yet"


# Create Gradio interface
with gr.Blocks(theme=gr.themes.Soft(primary_hue="blue"), title="Dia TTS - Voice Cloning") as demo:
    gr.Markdown(
        """
        # 🎙️ Dia TTS - Ultra-Realistic Voice Cloning
        Professional-quality voice cloning and text-to-speech powered by Dia 1.6B
        """
    )
    
    with gr.Row():
        with gr.Column(scale=2):
            # System Status
            status_display = gr.Markdown(get_system_status())
            
            with gr.Group():
                gr.Markdown("### 🔧 Model Control")
                load_btn = gr.Button("🔄 Load Model", variant="primary", size="lg")
                load_status = gr.Textbox(label="Status", interactive=False, lines=2)
            
            # Voice Upload Section
            with gr.Group():
                gr.Markdown("### 📤 Upload Voice Sample")
                voice_upload = gr.Audio(
                    label="Upload voice sample (WAV, MP3, or M4A)",
                    type="filepath",
                    sources=["upload", "microphone"]
                )
                upload_btn = gr.Button("💾 Save Voice", variant="primary", size="lg")
                upload_status = gr.Textbox(label="Upload Status", interactive=False)
                voice_id_output = gr.Textbox(label="Voice ID", interactive=False)
        
        with gr.Column(scale=3):
            # Text-to-Speech Section
            with gr.Group():
                gr.Markdown("### 🎤 Generate Speech")
                
                text_input = gr.Textbox(
                    label="Enter text to synthesize",
                    placeholder="Type or paste your text here...",
                    lines=6
                )
                
                voice_id_input = gr.Textbox(
                    label="Voice ID (from upload)",
                    placeholder="Enter the voice ID or upload a new voice"
                )
                
                quality_dropdown = gr.Dropdown(
                    choices=["High Quality", "Balanced", "Fast"],
                    value="Balanced",
                    label="Quality Mode",
                    info="High Quality: Best for long-form (slower) | Balanced: Good quality (recommended) | Fast: Quick generation"
                )
                
                synthesize_btn = gr.Button("🚀 Generate Speech", variant="primary", size="lg")
                
                synthesis_status = gr.Textbox(label="Synthesis Status", interactive=False)
                
                audio_output = gr.Audio(
                    label="Generated Speech",
                    type="filepath"
                )
    
    # Additional Features
    with gr.Row():
        with gr.Column():
            gr.Markdown("### 📋 Available Voices")
            voices_list = gr.Textbox(label="Uploaded Voices", interactive=False, lines=5)
            refresh_btn = gr.Button("🔄 Refresh List")
        
        with gr.Column():
            gr.Markdown("### 📊 Logs")
            log_output = gr.Textbox(label="Recent Activity", interactive=False, lines=5, value="Ready to start...")
    
    # Event Handlers
    def load_and_update():
        model, status = load_model()
        return status, get_system_status()
    
    load_btn.click(
        fn=load_and_update,
        outputs=[load_status, status_display]
    )
    
    def upload_and_update(audio):
        status, voice_id = upload_voice(audio)
        voices = list_voices()
        return status, voice_id or "", voices
    
    upload_btn.click(
        fn=upload_and_update,
        inputs=[voice_upload],
        outputs=[upload_status, voice_id_output, voices_list]
    )
    
    # Auto-fill voice ID when uploaded
    voice_id_output.change(
        fn=lambda x: x,
        inputs=[voice_id_output],
        outputs=[voice_id_input]
    )
    
    synthesize_btn.click(
        fn=synthesize_speech,
        inputs=[text_input, voice_id_input, quality_dropdown],
        outputs=[synthesis_status, audio_output]
    )
    
    refresh_btn.click(
        fn=list_voices,
        outputs=[voices_list]
    )
    
    # Load initial status
    demo.load(
        fn=lambda: [get_system_status(), list_voices()],
        outputs=[status_display, voices_list]
    )

if __name__ == "__main__":
    logger.info("Starting OpenVoice UI...")
    logger.info(f"Device: {DEVICE}")
    logger.info(f"GPU: {GPU_NAME}")
    
    # Try to load model on startup
    load_model()
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
