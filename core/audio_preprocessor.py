"""
AudioPreprocessor  (class diagram)
Attributes: noiseThreshold, normalizedAudio
Prepares raw PCM bytes for Whisper: float32 numpy array at 16kHz
"""

import numpy as np


class AudioPreprocessor:
    def __init__(self):
        self.noiseThreshold: float = 0.001
        self.normalizedAudio = None

    def process(self, audio_data: bytes) -> np.ndarray:
        audio = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
        audio /= 32768.0
        audio = self._gate_silence(audio)
        self.normalizedAudio = audio
        return audio

    def _gate_silence(self, audio: np.ndarray) -> np.ndarray:
        mask = np.abs(audio) > self.noiseThreshold
        audio[~mask] = 0.0
        return audio