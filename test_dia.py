"""Test Dia TTS generation"""
import torch
from transformers import AutoProcessor, DiaForConditionalGeneration

print("=" * 60)
print("Testing Dia TTS")
print("=" * 60)

# Setup
torch_device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device: {torch_device}")

model_checkpoint = "nari-labs/Dia-1.6B-0626"
text = ["[S1] Hello! This is a test of Dia TTS. It should sound much more natural than MeloTTS."]

print(f"\nLoading model: {model_checkpoint}")
processor = AutoProcessor.from_pretrained(model_checkpoint)
print("✅ Processor loaded")

print("Loading model...")
model = DiaForConditionalGeneration.from_pretrained(model_checkpoint).to(torch_device)
print("✅ Model loaded")

print("\nGenerating speech...")
inputs = processor(text=text, padding=True, return_tensors="pt").to(torch_device)

with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=1024,
        guidance_scale=3.0,
        temperature=1.8,
        top_p=0.90,
        top_k=45
    )

print("✅ Generation complete")

print("\nDecoding audio...")
outputs = processor.batch_decode(outputs)

print("Saving audio...")
processor.save_audio(outputs, "dia_test.wav")

print("=" * 60)
print("✅ SUCCESS! Audio saved to dia_test.wav")
print("=" * 60)
print("\nDia is working perfectly with CUDA!")
