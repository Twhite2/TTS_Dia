"""
Setup script to download all required NLTK data
Run this if you get NLTK resource errors
"""

import nltk

print("Downloading NLTK data packages...")
print("=" * 50)

# Required packages for MeloTTS and text processing
packages = [
    'punkt',
    'punkt_tab',
    'averaged_perceptron_tagger',
    'averaged_perceptron_tagger_eng',
    'cmudict',
    'maxent_ne_chunker',
    'words',
    'stopwords',
    'wordnet',
]

for package in packages:
    try:
        print(f"Downloading {package}...")
        nltk.download(package, quiet=False)
    except Exception as e:
        print(f"  Warning: Could not download {package}: {e}")

print("=" * 50)
print("✅ NLTK setup complete!")
print("You can now use the voice synthesis features.")
