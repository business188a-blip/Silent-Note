"""
SpeechRecognizer  (class diagram)
Attributes: acousticModel, languageModel
Library: Whisper (offline)
REQ-1.1: real-time transcription
NFR: under 3 seconds per sentence
Languages: English, Urdu (native script + Roman Urdu)
"""

import numpy as np
import whisper


# Whisper language codes
LANGUAGE_MAP = {
    "Auto Detect": None,
    "English":     "en",
    "Urdu":        "ur",
    "Punjabi":     "pa",
}


class SpeechRecognizer:
    def __init__(self, model_size: str = "small"):
        self.acousticModel: str  = model_size
        self.languageModel: str  = "multilingual"
        self._model              = None
        self._language: str      = None   # set by UI language combo

    def set_language(self, lang_display: str):
        """Called when user changes language in the combo box."""
        self._language = LANGUAGE_MAP.get(lang_display, None)

    def _load(self):
        if self._model is None:
            self._model = whisper.load_model(self.acousticModel)

    def transcribe(self, audio: np.ndarray, language: str = None) -> str:
        """
        Full transcription. Uses set_language() value unless overridden.
        For Urdu: Whisper returns native Urdu script automatically.
        """
        self._load()
        lang = language or self._language
        opts = {"fp16": False, "task": "transcribe"}
        if lang:
            opts["language"] = lang
        result = self._model.transcribe(audio, **opts)
        return result["text"].strip()

    def transcribe_to_english(self, audio: np.ndarray) -> str:
        """
        Translate any language to English using Whisper translation.
        Useful for generating English summaries from Urdu audio.
        """
        self._load()
        result = self._model.transcribe(audio, fp16=False, task="translate")
        return result["text"].strip()

    def transcribe_chunk(self, chunk: np.ndarray) -> str:
        """Real-time chunk transcription."""
        if len(chunk) < 1600:
            return ""
        self._load()
        opts = {"fp16": False}
        if self._language:
            opts["language"] = self._language
        result = self._model.transcribe(chunk, **opts)
        return result["text"].strip()

    def detect_language(self, audio: np.ndarray) -> str:
        """Detect spoken language. Returns Whisper language code."""
        self._load()
        audio_trim = whisper.pad_or_trim(audio)
        mel        = whisper.log_mel_spectrogram(audio_trim).to(self._model.device)
        _, probs   = self._model.detect_language(mel)
        detected   = max(probs, key=probs.get)
        return detected