"""
VoiceCommandListener
Optional feature from proposal — voice commands for hands-free control.
Runs in background thread, listens for trigger keywords.
No internet needed — uses local audio + keyword matching on Whisper output.
"""

import threading
import numpy as np
import pyaudio
from PyQt6.QtCore import QObject, pyqtSignal


# ── Command keywords ───────────────────────────────────────────────────────
COMMANDS = {
    # Start recording
    "start recording":   "start",
    "start":             "start",
    "record":            "start",
    "recording start":   "start",
    "شروع کریں":         "start",   # Urdu
    "record karo":       "start",
    "shuru karo":        "start",

    # Stop recording
    "stop recording":    "stop",
    "stop":              "stop",
    "finish":            "stop",
    "band karo":         "stop",
    "ختم کریں":          "stop",

    # Pause
    "pause":             "pause",
    "pause recording":   "pause",
    "ruko":              "pause",

    # Resume
    "resume":            "resume",
    "continue":          "resume",
    "jari rakho":        "resume",

    # Snapshot
    "take snapshot":     "snapshot",
    "snapshot":          "snapshot",
    "capture":           "snapshot",
    "tasveer lo":        "snapshot",
}

CHUNK    = 4096
FORMAT   = pyaudio.paInt16
CHANNELS = 1
RATE     = 16000


class VoiceCommandListener(QObject):
    """
    Background thread that listens for voice commands.
    Emits command_detected signal with command name.
    """
    command_detected = pyqtSignal(str)   # "start" | "stop" | "pause" | "resume" | "snapshot"
    status_changed   = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running   = False
        self._thread    = None
        self._pa        = pyaudio.PyAudio()
        self._model     = None
        self._last_cmd  = None   # debounce

    def _load_model(self):
        if self._model is None:
            import whisper
            self.status_changed.emit("Loading voice command model...")
            self._model = whisper.load_model("tiny")  # tiny = fastest for commands
            self.status_changed.emit("Voice commands ready")

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread  = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _listen_loop(self):
        try:
            self._load_model()
            stream = self._pa.open(
                format=FORMAT, channels=CHANNELS,
                rate=RATE, input=True,
                frames_per_buffer=CHUNK
            )
            self.status_changed.emit("Listening for voice commands...")

            frames = []
            silence_count = 0
            SILENCE_THRESHOLD = 0.01
            MAX_FRAMES = 30   # ~3 seconds of audio per check

            while self._running:
                data  = stream.read(CHUNK, exception_on_overflow=False)
                chunk = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0

                # Check if audio has content
                if np.abs(chunk).mean() > SILENCE_THRESHOLD:
                    frames.append(data)
                    silence_count = 0
                else:
                    silence_count += 1

                # Process when we have enough audio or silence after speech
                if len(frames) >= MAX_FRAMES or (frames and silence_count > 8):
                    if frames:
                        audio = np.frombuffer(b"".join(frames), dtype=np.int16).astype(np.float32)
                        audio /= 32768.0
                        self._process_audio(audio)
                    frames       = []
                    silence_count = 0

            stream.stop_stream()
            stream.close()

        except Exception as e:
            self.status_changed.emit(f"Voice command error: {e}")

    def _process_audio(self, audio: np.ndarray):
        try:
            import whisper
            result = self._model.transcribe(audio, fp16=False, language=None)
            text   = result["text"].strip().lower()

            if not text:
                return

            # Match against known commands
            for keyword, command in COMMANDS.items():
                if keyword in text:
                    # Debounce — don't repeat same command twice in a row
                    if command != self._last_cmd:
                        self._last_cmd = command
                        self.command_detected.emit(command)
                    return

            # Reset debounce if no command matched
            self._last_cmd = None

        except Exception:
            pass