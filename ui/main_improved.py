"""
Dia TTS - Improved UI
Based on Koyeb tutorial architecture with modern chat interface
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
            self.processor = AutoProcessor.from_pretrained(self.model_id)
            self.model = DiaForConditionalGeneration.from_pretrained(
                self.model_id,
                torch_dtype=self.dtype,
                device_map=self.device
            )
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
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("Model unloaded and memory cleared")
            return "Model unloaded"
        except Exception as e:
            logger.error(f"Error unloading model: {e}")
            return f"Error: {e}"
            
    def is_loaded(self):
        """Check if model is loaded"""
        return self.model is not None
        
    def generate(
        self,
        text_input,
        audio_prompt=None,
        max_new_tokens=1024,
        cfg_scale=3.0,
        temperature=1.2,
        top_p=0.9,
        cfg_filter_top_k=32
    ):
        """Generate speech with Dia TTS"""
        if not self.is_loaded():
            return None, "❌ Model not loaded. Please load model first."
            
        try:
            # Format text for single speaker
            formatted_text = f"[S1] {text_input}" if not text_input.startswith("[S") else text_input
            
            logger.info(f"Generating: {formatted_text[:50]}...")
            
            # Prepare inputs
            processor_inputs = self.processor(
                text=[formatted_text],
                padding=True,
                return_tensors="pt"
            )
            processor_inputs = {k: v.to(self.device) for k, v in processor_inputs.items()}
            
            # Add audio prompt if provided
            if audio_prompt is not None:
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
            else:
                prompt_len = None
            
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
            
            # Decode and save
            if prompt_len:
                decoded = self.processor.batch_decode(outputs, audio_prompt_len=prompt_len)
            else:
                decoded = self.processor.batch_decode(outputs)
                
            # Save output
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = OUTPUTS_DIR / f"output_{timestamp}.wav"
            self.processor.save_audio(decoded, str(output_path))
            
            logger.info(f"✅ Audio saved to {output_path}")
            return str(output_path), f"✅ Generated successfully! (~{max_new_tokens/86:.1f}s audio)"
            
        except Exception as e:
            error_msg = f"❌ Generation failed: {str(e)}"
            logger.error(error_msg)
            return None, error_msg


# Initialize model manager
model_manager = ModelManager()


def get_system_info():
    """Get system status"""
    status = f"""
### 🖥️ System Status
- **Device:** {DEVICE.upper()}
- **GPU:** {GPU_NAME}
- **Model:** {'✅ Loaded' if model_manager.is_loaded() else '❌ Not Loaded'}
- **Ready:** {'Yes' if model_manager.is_loaded() else 'No - Load model first'}
"""
    return status


def generate_speech(
    text_input,
    audio_prompt,
    max_tokens,
    cfg_scale,
    temperature,
    top_p,
    cfg_filter_top_k,
    speed_factor,
    chat_history
):
    """Main generation function with chat interface"""
    if not text_input or text_input.isspace():
        return chat_history, None, "❌ Please enter some text"
        
    # Add user message to chat
    chat_history.append(["You", text_input])
    
    # Generate speech
    audio_path, status = model_manager.generate(
        text_input=text_input,
        audio_prompt=audio_prompt,
        max_new_tokens=int(max_tokens),
        cfg_scale=cfg_scale,
        temperature=temperature,
        top_p=top_p,
        cfg_filter_top_k=int(cfg_filter_top_k)
    )
    
    # Add AI response to chat
    speaker_tag = "🎙️ Speaker 1"
    chat_history.append([speaker_tag, text_input])
    
    return chat_history, audio_path, status


# Create Gradio Interface
with gr.Blocks(
    theme=gr.themes.Soft(primary_hue="blue"),
    title="AI Text-to-Speech Generator",
    css="""
    .chat-container {height: 400px; overflow-y: auto;}
    .settings-panel {background: #f8f9fa; padding: 20px; border-radius: 8px;}
    """
) as demo:
    
    gr.Markdown(
        """
        # 🎙️ AI Text-to-Speech Generator
        **Transform your text to speech with Dia 1.6B model**
        """
    )
    
    # System status
    status_box = gr.Markdown(get_system_info())
    
    with gr.Row():
        # Left side - Chat Interface
        with gr.Column(scale=2):
            gr.Markdown("### Chat Interface")
            gr.Markdown("Type messages for different speakers to generate conversation")
            
            # Chat display
            chat_display = gr.Chatbot(
                label="Conversation",
                height=400,
                value=[]
            )
            
            # Speaker selection and text input
            with gr.Row():
                speaker_dropdown = gr.Dropdown(
                    choices=["Speaker 1", "Speaker 2"],
                    value="Speaker 1",
                    label="Speaker",
                    scale=1
                )
                
                text_input = gr.Textbox(
                    label="Type your message...",
                    placeholder="I could really use a French coffee right now.",
                    lines=1,
                    scale=4
                )
                
            # Reference audio (optional)
            gr.Markdown("### Reference Audio (optional)")
            gr.Markdown("Upload a 5-15 second audio sample for voice cloning")
            
            audio_prompt = gr.Audio(
                label="Upload or record voice sample",
                type="filepath",
                sources=["upload", "microphone"]
            )
            
            # Sound effects examples (optional enhancement)
            with gr.Accordion("💬 Sound Effects & Examples", open=False):
                gr.Markdown("""
                **Available sound effects:**
                - Hiking Chat: (sighs), (gasps), (laughs)
                - Coffee Chat: (clears throat), (chuckle)
                - Empty Chat: (inhales), (exhales)
                
                **Example:** `[S1] Oh! I found this charming French café around the corner. So authentic! (laughs)`
                """)
        
        # Right side - Generation Settings
        with gr.Column(scale=1):
            gr.Markdown("### Generation Settings")
            gr.Markdown("Adjust parameters to control the generated speech")
            
            with gr.Group():
                max_tokens_slider = gr.Slider(
                    minimum=256,
                    maximum=3072,
                    value=1024,
                    step=256,
                    label="Max New Tokens (1024)",
                    info="~1 second ≈ 86 tokens. 1024 tokens ≈ 12 seconds"
                )
                
                cfg_scale_slider = gr.Slider(
                    minimum=1.0,
                    maximum=5.0,
                    value=3.0,
                    step=0.1,
                    label="CFG Scale (3)",
                    info="Higher = more adherence to text"
                )
                
                temperature_slider = gr.Slider(
                    minimum=0.1,
                    maximum=2.0,
                    value=1.2,
                    step=0.1,
                    label="Temperature (1.2)",
                    info="Lower = more stable, higher = more variation"
                )
                
                top_p_slider = gr.Slider(
                    minimum=0.1,
                    maximum=1.0,
                    value=0.9,
                    step=0.05,
                    label="Top P (0.9)",
                    info="Nucleus sampling threshold"
                )
                
                cfg_filter_top_k_slider = gr.Slider(
                    minimum=1,
                    maximum=100,
                    value=32,
                    step=1,
                    label="CFG Filter Top K (32)",
                    info="Top K filtering for generation"
                )
                
                speed_factor_slider = gr.Slider(
                    minimum=0.5,
                    maximum=2.0,
                    value=0.9,
                    step=0.1,
                    label="Speed Factor (0.9)",
                    info="Playback speed multiplier"
                )
            
            # Model controls
            gr.Markdown("### Model Control")
            with gr.Row():
                load_btn = gr.Button("🔄 Load Model", variant="primary")
                unload_btn = gr.Button("❌ Unload Model")
            
            model_status = gr.Textbox(label="Model Status", value="Not loaded", interactive=False)
    
    # Output section
    gr.Markdown("### 🎵 Generated Audio")
    with gr.Row():
        audio_output = gr.Audio(label="Output", type="filepath")
        generation_status = gr.Textbox(label="Status", value="Ready", interactive=False)
    
    # Generate button
    generate_btn = gr.Button("🎤 Generate Speech", variant="primary", size="lg")
    
    # Event handlers
    load_btn.click(
        fn=model_manager.load_model,
        outputs=[model_status]
    ).then(
        fn=get_system_info,
        outputs=[status_box]
    )
    
    unload_btn.click(
        fn=model_manager.unload_model,
        outputs=[model_status]
    ).then(
        fn=get_system_info,
        outputs=[status_box]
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
            cfg_filter_top_k_slider,
            speed_factor_slider,
            chat_display
        ],
        outputs=[chat_display, audio_output, generation_status]
    )
    
    # Auto-load model on startup
    demo.load(
        fn=model_manager.load_model,
        outputs=[model_status]
    ).then(
        fn=get_system_info,
        outputs=[status_box]
    )


if __name__ == "__main__":
    logger.info("Starting Dia TTS UI...")
    logger.info(f"Device: {DEVICE}")
    logger.info(f"GPU: {GPU_NAME}")
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
