"""
workers.py
QThread workers — keeps Whisper/NLP off the UI thread.
Supports real-time chunk transcription + full pipeline.
"""

import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal


LANG_DISPLAY = {
    "en": "English", "ur": "Urdu", "pa": "Punjabi",
    "ar": "Arabic",  "hi": "Hindi", "fr": "French",
}

RTL_LANGS = {"ur", "ar", "fa", "he"}


# ── Real-time chunk worker ─────────────────────────────────────────────────
class ChunkWorker(QThread):
    """
    Transcribes a single audio chunk in real-time.
    Spawned every N seconds while recording.
    REQ-1.1: capture and convert to text in real-time
    REQ-1.2: update transcript continuously during recording
    """
    chunk_ready    = pyqtSignal(str, bool)   # text, is_rtl
    error_occurred = pyqtSignal(str)

    def __init__(self, controller, chunk: bytes):
        super().__init__()
        self.controller = controller
        self.chunk      = chunk

    def run(self):
        try:
            clean = self.controller.preprocessor.process(self.chunk)
            if len(clean) < 3200:   # skip chunks under 0.2s
                return

            lang   = self.controller.recognizer._language
            is_rtl = lang in RTL_LANGS if lang else False

            text = self.controller.recognizer.transcribe_chunk(clean)
            if text.strip():
                self.chunk_ready.emit(text.strip(), is_rtl)
                self.controller.db.autosave_transcript(text.strip())
        except Exception as e:
            self.error_occurred.emit(str(e))


# ── Full pipeline worker ───────────────────────────────────────────────────
class TranscribeWorker(QThread):
    """
    Runs full transcription + summarization after recording stops.
    Uses accumulated audio for best accuracy.
    """
    transcript_ready  = pyqtSignal(str, bool)
    summary_ready     = pyqtSignal(str, list)
    emotion_ready     = pyqtSignal(object)
    status_update     = pyqtSignal(str)
    language_detected = pyqtSignal(str)
    error_occurred    = pyqtSignal(str)

    def __init__(self, controller, audio_data: bytes,
                 title: str = "Meeting", duration_sec: int = 0,
                 partial_transcript: str = ""):
        super().__init__()
        self.controller         = controller
        self.audio_data         = audio_data
        self.title              = title
        self.duration_sec       = duration_sec
        self.partial_transcript = partial_transcript   # from real-time chunks

    def run(self):
        try:
            self.status_update.emit("Preprocessing audio...")
            clean = self.controller.preprocessor.process(self.audio_data)

            # Language detection
            detected_lang = self.controller.recognizer._language
            if not detected_lang:
                self.status_update.emit("Detecting language...")
                detected_lang = self.controller.recognizer.detect_language(clean)
                self.controller.recognizer._language = detected_lang

            is_rtl    = detected_lang in RTL_LANGS
            lang_name = LANG_DISPLAY.get(detected_lang, detected_lang.upper())
            self.language_detected.emit(lang_name)

            # Full transcription for best accuracy
            self.status_update.emit(f"Finalising transcript ({lang_name})...")
            transcript = self.controller.recognizer.transcribe(clean)

            # If full transcript is too short, fall back to partial
            if len(transcript.split()) < 3 and self.partial_transcript:
                transcript = self.partial_transcript

            self.transcript_ready.emit(transcript, is_rtl)

            # Summarization
            self.status_update.emit("Analysing transcript...")
            summary, actions = self.controller.text_processor.process(transcript)

            # Emotion detection
            self.status_update.emit("Detecting emotional tone...")
            from ai.analyzer import Analyzer
            emotion_result = Analyzer().detect_emotions(transcript)
            self.emotion_ready.emit(emotion_result)

            # Save minutes
            self.status_update.emit("Generating minutes...")
            minutes = self.controller.minutes_gen.generate(
                transcript   = transcript,
                summary      = summary,
                action_items = actions,
                title        = self.title,
                duration_sec = self.duration_sec,
                language     = detected_lang or "en",
                emotion_data = {
                    "dominant":     emotion_result.dominant,
                    "scores":       emotion_result.scores,
                    "overall_tone": emotion_result.overall_tone,
                    "confidence":   emotion_result.confidence,
                },
            )

            meeting_id = self.controller.db.save_meeting(minutes)
            self.controller._current_meeting_id = meeting_id
            self.controller.db.clear_autosave()
            self.controller.recognizer._language = None

            self.summary_ready.emit(summary, actions)
            self.status_update.emit("Done")

        except Exception as e:
            self.error_occurred.emit(str(e))