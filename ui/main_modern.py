"""
Dia TTS - Modern Web UI
Clean, professional interface with fixed model loading
"""
import gradio as gr
import torch
import torchaudio
import logging
from pathlib import Path
from datetime import datetime
from transformers import AutoProcessor, DiaForConditionalGeneration

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Directories
BASE_DIR = Path(__file__).parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

# Device configuration
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
GPU_NAME = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "N/A"

class ModelManager:
    """Manages Dia model loading and inference"""
    
    def __init__(self):
        self.device = DEVICE
        self.dtype = torch.float16 if DEVICE == "cuda" else torch.float32
        self.model = None
        self.processor = None
        self.model_id = "nari-labs/Dia-1.6B-0626"
        
    def load_model(self):
        """Load the Dia model and processor"""
        try:
            logger.info(f"Loading model with {self.dtype} on {self.device}")
            
            # Load processor
            self.processor = AutoProcessor.from_pretrained(self.model_id)
            
            # Load model - use .to(device) instead of device_map to avoid accelerate dependency
            self.model = DiaForConditionalGeneration.from_pretrained(
                self.model_id,
                torch_dtype=self.dtype
            ).to(self.device)
            
            logger.info("✅ Model and processor loaded successfully")
            return "✅ Model loaded successfully!"
        except Exception as e:
            error_msg = f"❌ Error loading model: {e}"
            logger.error(error_msg)
            return error_msg
            
    def unload_model(self):
        """Cleanup and unload model"""
        try:
            if self.model:
                del self.model
                self.model = None
            if self.processor:
                del self.processor
                self.processor = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("Model unloaded and memory cleared")
            return "✅ Model unloaded successfully"
        except Exception as e:
            logger.error(f"Error unloading model: {e}")
            return f"❌ Error: {e}"
            
    def is_loaded(self):
        """Check if model is loaded"""
        return self.model is not None and self.processor is not None
        
    def generate(
        self,
        text_input,
        audio_prompt=None,
        max_new_tokens=1024,
        cfg_scale=3.0,
        temperature=1.2,
        top_p=0.9,
        cfg_filter_top_k=32,
        progress=None
    ):
        """Generate speech with Dia TTS"""
        if not self.is_loaded():
            return None, "❌ Model not loaded. Please load model first."
            
        try:
            # Format text for single speaker
            formatted_text = f"[S1] {text_input}" if not text_input.startswith("[S") else text_input
            
            logger.info(f"Generating: {formatted_text[:50]}...")
            if progress:
                progress(0.1, desc="Processing text...")
            
            # Prepare inputs
            processor_inputs = self.processor(
                text=[formatted_text],
                padding=True,
                return_tensors="pt"
            )
            processor_inputs = {k: v.to(self.device) for k, v in processor_inputs.items()}
            
            # Add audio prompt if provided
            prompt_len = None
            if audio_prompt is not None:
                if progress:
                    progress(0.3, desc="Processing reference audio...")
                    
                # Load and process audio
                audio, sr = torchaudio.load(audio_prompt)
                if audio.shape[0] > 1:  # Convert to mono
                    audio = audio.mean(dim=0, keepdim=True)
                audio_array = audio.squeeze().cpu().numpy()
                
                # Add to inputs
                processor_inputs_with_audio = self.processor(
                    text=[formatted_text],
                    audio=audio_array,
                    padding=True,
                    return_tensors="pt"
                )
                processor_inputs = {k: v.to(self.device) for k, v in processor_inputs_with_audio.items()}
                prompt_len = self.processor.get_audio_prompt_len(processor_inputs["decoder_attention_mask"])
            
            if progress:
                progress(0.5, desc="Generating speech...")
            
            # Generate
            with torch.inference_mode():
                outputs = self.model.generate(
                    **processor_inputs,
                    max_new_tokens=max_new_tokens,
                    guidance_scale=cfg_scale,
                    temperature=temperature,
                    top_p=top_p,
                    top_k=cfg_filter_top_k
                )
            
            if progress:
                progress(0.8, desc="Saving audio...")
            
            # Decode and save
            if prompt_len:
                decoded = self.processor.batch_decode(outputs, audio_prompt_len=prompt_len)
            else:
                decoded = self.processor.batch_decode(outputs)
                
            # Save output
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = OUTPUTS_DIR / f"output_{timestamp}.wav"
            self.processor.save_audio(decoded, str(output_path))
            
            if progress:
                progress(1.0, desc="Complete!")
            
            logger.info(f"✅ Audio saved to {output_path}")
            duration = max_new_tokens / 86
            return str(output_path), f"✅ Generated successfully! (~{duration:.1f}s audio)"
            
        except Exception as e:
            error_msg = f"❌ Generation failed: {str(e)}"
            logger.error(error_msg)
            return None, error_msg


# Initialize model manager
model_manager = ModelManager()


# Custom CSS for modern web look
custom_css = """
/* Modern Web Theme */
.gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}

/* Header styling */
.header-container {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 12px;
    margin-bottom: 2rem;
    color: white;
    text-align: center;
}

.header-container h1 {
    margin: 0;
    font-size: 2.5rem;
    font-weight: 700;
}

.header-container p {
    margin: 0.5rem 0 0 0;
    opacity: 0.9;
}

/* Card styling */
.card {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    margin-bottom: 1rem;
}

/* Status badges */
.status-badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    font-size: 0.875rem;
    font-weight: 600;
}

.status-success {
    background: #10b981;
    color: white;
}

.status-warning {
    background: #f59e0b;
    color: white;
}

/* Button styling */
.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    border: none !important;
    color: white !important;
    font-weight: 600 !important;
    padding: 0.75rem 2rem !important;
    border-radius: 8px !important;
    transition: transform 0.2s !important;
}

.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4) !important;
}

/* Slider styling */
.slider-container {
    margin: 1rem 0;
}

/* Text input */
.text-input-lg {
    font-size: 1.1rem !important;
    padding: 1rem !important;
    border-radius: 8px !important;
    border: 2px solid #e5e7eb !important;
}

.text-input-lg:focus {
    border-color: #667eea !important;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
}

/* Settings panel */
.settings-panel {
    background: #f9fafb;
    border-radius: 12px;
    padding: 1.5rem;
    border: 1px solid #e5e7eb;
}

/* Audio player */
audio {
    width: 100%;
    border-radius: 8px;
}
"""


def generate_speech(
    text_input,
    audio_prompt,
    max_tokens,
    cfg_scale,
    temperature,
    top_p,
    cfg_filter_top_k,
    progress=gr.Progress()
):
    """Main generation function"""
    if not text_input or text_input.isspace():
        return None, "⚠️ Please enter some text"
    
    progress(0, desc="Starting generation...")
    
    # Generate speech
    audio_path, status = model_manager.generate(
        text_input=text_input,
        audio_prompt=audio_prompt,
        max_new_tokens=int(max_tokens),
        cfg_scale=cfg_scale,
        temperature=temperature,
        top_p=top_p,
        cfg_filter_top_k=int(cfg_filter_top_k),
        progress=progress
    )
    
    return audio_path, status


# Create Gradio Interface
with gr.Blocks(theme=gr.themes.Soft(), css=custom_css, title="Dia TTS - AI Voice Generator") as demo:
    
    # Header
    gr.HTML("""
        <div class="header-container">
            <h1>🎙️ Dia TTS - AI Voice Generator</h1>
            <p>Professional-grade text-to-speech powered by Dia 1.6B</p>
        </div>
    """)
    
    # System Status
    with gr.Row():
        with gr.Column(scale=1):
            gr.HTML(f"""
                <div class="card">
                    <h3 style="margin-top: 0;">💻 System Status</h3>
                    <p><strong>Device:</strong> <span class="status-badge {'status-success' if DEVICE == 'cuda' else 'status-warning'}">{DEVICE.upper()}</span></p>
                    <p><strong>GPU:</strong> {GPU_NAME}</p>
                </div>
            """)
    
    # Main Content
    with gr.Row():
        # Left Column - Input
        with gr.Column(scale=2):
            with gr.Group():
                gr.Markdown("### ✍️ Text Input")
                text_input = gr.Textbox(
                    label="Enter your text",
                    placeholder="You think the credits have rolled, then the sequel shows up at your door...",
                    lines=6,
                    elem_classes="text-input-lg"
                )
                
                gr.Markdown("💡 **Tip:** Use natural punctuation. Add `(sighs)`, `(laughs)`, or `(gasps)` for emotion.")
            
            with gr.Group():
                gr.Markdown("### 🎤 Reference Audio (Optional)")
                gr.Markdown("Upload a 5-15 second voice sample for cloning")
                audio_prompt = gr.Audio(
                    label="Voice Sample",
                    type="filepath",
                    sources=["upload", "microphone"]
                )
        
        # Right Column - Settings
        with gr.Column(scale=1):
            with gr.Group(elem_classes="settings-panel"):
                gr.Markdown("### ⚙️ Generation Settings")
                
                max_tokens_slider = gr.Slider(
                    minimum=256,
                    maximum=3072,
                    value=1024,
                    step=256,
                    label="📊 Max Tokens (≈12s)",
                    info="1 sec ≈ 86 tokens"
                )
                
                temperature_slider = gr.Slider(
                    minimum=0.5,
                    maximum=2.0,
                    value=1.2,
                    step=0.1,
                    label="🌡️ Temperature",
                    info="Lower = stable, Higher = creative"
                )
                
                cfg_scale_slider = gr.Slider(
                    minimum=1.0,
                    maximum=5.0,
                    value=3.0,
                    step=0.1,
                    label="🎯 CFG Scale",
                    info="Text adherence strength"
                )
                
                with gr.Accordion("Advanced Settings", open=False):
                    top_p_slider = gr.Slider(
                        minimum=0.1,
                        maximum=1.0,
                        value=0.9,
                        step=0.05,
                        label="Top P",
                        info="Nucleus sampling"
                    )
                    
                    cfg_filter_top_k_slider = gr.Slider(
                        minimum=1,
                        maximum=100,
                        value=32,
                        step=1,
                        label="Top K",
                        info="Filtering parameter"
                    )
            
            # Model Control
            with gr.Group():
                gr.Markdown("### 🔧 Model Control")
                model_status = gr.Textbox(
                    label="Status",
                    value="Ready to load",
                    interactive=False
                )
                with gr.Row():
                    load_btn = gr.Button("🚀 Load Model", variant="primary", size="sm")
                    unload_btn = gr.Button("❌ Unload", variant="stop", size="sm")
    
    # Generation Button
    with gr.Row():
        generate_btn = gr.Button(
            "🎤 Generate Speech",
            variant="primary",
            size="lg",
            elem_classes="btn-primary"
        )
    
    # Output Section
    with gr.Group():
        gr.Markdown("### 🎵 Generated Audio")
        with gr.Row():
            audio_output = gr.Audio(
                label="Result",
                type="filepath",
                show_download_button=True
            )
        generation_status = gr.Textbox(
            label="Status",
            value="Ready to generate",
            interactive=False
        )
    
    # Quick Tips
    with gr.Accordion("📚 Quick Guide", open=False):
        gr.Markdown("""
        ### How to Use
        
        **For Simple Speech:**
        1. Enter your text naturally
        2. Click "Generate Speech"
        3. Wait ~30-60 seconds
        
        **For Voice Cloning:**
        1. Upload a 10-15 second voice sample
        2. Enter your text
        3. Generate!
        
        **Emotion Tags:**
        - `(sighs)` - Resignation, tiredness
        - `(gasps)` - Shock, surprise
        - `(laughs)` - Joy, amusement
        - `(inhales)` - Anxiety, anticipation
        
        **Tips:**
        - Keep text under 150 words per generation
        - Use natural punctuation for pauses
        - Lower temperature (1.0-1.2) for natural speech
        - Higher tokens = longer audio (max 35s)
        """)
    
    # Event Handlers
    load_btn.click(
        fn=model_manager.load_model,
        outputs=[model_status]
    )
    
    unload_btn.click(
        fn=model_manager.unload_model,
        outputs=[model_status]
    )
    
    generate_btn.click(
        fn=generate_speech,
        inputs=[
            text_input,
            audio_prompt,
            max_tokens_slider,
            cfg_scale_slider,
            temperature_slider,
            top_p_slider,
            cfg_filter_top_k_slider
        ],
        outputs=[audio_output, generation_status]
    )
    
    # Auto-update token duration label
    def update_token_label(tokens):
        duration = tokens / 86
        return gr.Slider(label=f"📊 Max Tokens (≈{duration:.0f}s)")
    
    max_tokens_slider.change(
        fn=update_token_label,
        inputs=[max_tokens_slider],
        outputs=[max_tokens_slider]
    )
    
    # Auto-load model on startup
    demo.load(
        fn=model_manager.load_model,
        outputs=[model_status]
    )


if __name__ == "__main__":
    logger.info("Starting Dia TTS Modern UI...")
    logger.info(f"Device: {DEVICE}")
    logger.info(f"GPU: {GPU_NAME}")
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
