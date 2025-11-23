"""Check MeloTTS API parameters"""
import inspect
from melo.api import TTS

# Check tts_to_file signature
print("=" * 60)
print("MeloTTS tts_to_file() method signature:")
print("=" * 60)
sig = inspect.signature(TTS.tts_to_file)
print(sig)
print()

# Get full method documentation
print("=" * 60)
print("Full documentation:")
print("=" * 60)
print(TTS.tts_to_file.__doc__)
print()

# Check what attributes/methods are available
print("=" * 60)
print("Available TTS methods:")
print("=" * 60)
methods = [m for m in dir(TTS) if not m.startswith('_') and callable(getattr(TTS, m))]
for method in methods:
    print(f"  - {method}")
