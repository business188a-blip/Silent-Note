# SilentNote – Setup Guide

## Prerequisites
- Python 3.10 installed
- VS Code installed
- Internet connection (at least once for downloads)

---

## Step 1 – Open project in VS Code
Open the `silentnote` folder in VS Code.
Open terminal: Ctrl + `

---

## Step 2 – Create virtual environment
```
py -3.10 -m venv venv
```

---

## Step 3 – Activate virtual environment
```
venv\Scripts\activate
```
You should see `(venv)` appear in your terminal.

---

## Step 4 – Download PyTorch manually
Open this URL in your browser and download the file (~180MB):
```
https://download.pytorch.org/whl/cpu/torch-2.2.2%2Bcpu-cp310-cp310-win_amd64.whl
```
Save the downloaded file into your `silentnote` project folder.

---

## Step 5 – Install PyTorch from the downloaded file
```
pip install torch-2.2.2+cpu-cp310-cp310-win_amd64.whl
```

---

## Step 6 – Install all other dependencies
```
pip install -r requirements.txt
```

---

## Step 7 – Download spaCy English model
```
python -m spacy download en_core_web_sm
```

---

## Step 8 – Pre-download Whisper model (base)
```
python -c "import whisper; whisper.load_model('base')"
```
This downloads ~140MB once and caches it for offline use.

---

## Step 9 – Verify everything works
```
python check_env.py
```
All items should show a checkmark.

---

## Step 10 – Run the app
```
python main.py
```

---

## Troubleshooting

**PyAudio fails to install:**
Download the wheel directly from:
https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
Get: PyAudio-0.2.14-cp310-cp310-win_amd64.whl
Then: pip install PyAudio-0.2.14-cp310-cp310-win_amd64.whl

**spaCy model not found:**
Run: python -m spacy download en_core_web_sm

**Whisper model slow on first run:**
Normal — it downloads once and caches. Subsequent runs are instant.

**App window doesn't open:**
Make sure venv is activated: venv\Scripts\activate
