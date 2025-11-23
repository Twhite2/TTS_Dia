

## 🧠 WINDSURF PROMPT: “Install and Build a UI for OpenVoice (Local GPU Setup)”

---

### 🧩 **Step 1 — Environment Setup**

1. Create a new project folder:

   ```bash
   mkdir openvoice-ui
   cd openvoice-ui
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate    # on Windows
   source venv/bin/activate # on Linux/Mac
   ```

3. Install dependencies:

   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   pip install fastapi uvicorn gradio numpy pydub
   ```

4. Clone and install OpenVoice:

   ```bash
   git clone https://github.com/myshell-ai/OpenVoice.git
   cd OpenVoice
   pip install -r requirements.txt
   cd ..
   ```

5. Download pretrained checkpoints:

   * Go to: [https://github.com/myshell-ai/OpenVoice/releases](https://github.com/myshell-ai/OpenVoice/releases)
   * Download `checkpoint_v1.0.zip` or the latest
   * Unzip into:

     ```
     openvoice-ui/checkpoints/
     ```

---

### 🧱 **Step 2 — Folder Structure**

Your directory should look like this:

```
openvoice-ui/
├── venv/
├── checkpoints/
│   ├── base_speaker/
│   ├── config.json
│   └── model.pt
├── voices/
├── outputs/
├── app.py
├── requirements.txt
└── ui/
    └── main.py  (Gradio UI or React frontend)
```

---

### 🧠 **Step 3 — Backend (FastAPI + OpenVoice Integration)**

Tell Windsurf:

> Create a FastAPI backend (`app.py`) that loads the OpenVoice model from `checkpoints/`, exposes two routes:
>
> 1. `/clone-voice` — accepts a `.wav` file and stores it in `/voices`
> 2. `/synthesize` — takes JSON input `{ "text": "...", "voice_id": "..." }`, runs TTS using OpenVoice, saves output to `/outputs/`, and returns the file path
>
> Detect CUDA automatically using `torch.cuda.is_available()`.
> Wrap TTS inference inside a background thread to avoid blocking.
> Log progress and time taken for each synthesis request.

---

### 💻 **Step 4 — UI (Gradio or React)**

Tell Windsurf:

> Build a UI (preferably Gradio or React + FastAPI) that allows:
>
> * Upload of a voice sample
> * Text input for speech synthesis
> * Play and download of generated audio
> * Display GPU/CPU status
>
> Layout:
>
> ```
> +-------------------------------------------+
> | Voice Upload | [Upload File]              |
> +-------------------------------------------+
> | Enter text   | [Textbox for script]       |
> |              | [Generate Speech Button]   |
> +-------------------------------------------+
> | [Play audio] [Download button]            |
> +-------------------------------------------+
> ```
>
> Use a modern dark theme, large buttons, and show logs/progress.
> Save uploaded voices in `/voices` and generated outputs in `/outputs`.

---

### 🧪 **Step 5 — Run the App**

```bash
uvicorn app:app --reload --port 8000
```

If you’re using Gradio, just run:

```bash
python ui/main.py
```

Then open your browser at:

```
http://localhost:8000  (FastAPI)
or
http://127.0.0.1:7860  (Gradio)
```

---

### 🧠 **Step 6 — Optional Upgrades**

You can later ask Windsurf to add:

* Emotion sliders (happy, sad, neutral)
* Voice profile manager
* Background ambient reactions (laughs, sighs)
* Batch text import for YouTube scripts

