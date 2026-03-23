"""
AudioInputHandler  (class diagram)
Attributes: audioSource, audioData
Libraries: PyAudio
Real-time streaming: fires chunk_callback every CHUNK_SECONDS seconds
"""

import wave
import threading
import pyaudio

CHUNK         = 1024
FORMAT        = pyaudio.paInt16
CHANNELS      = 1
RATE          = 16000       # Whisper expects 16kHz
CHUNK_SECONDS = 5           # fire chunk callback every 5 seconds
FRAMES_PER_CHUNK = int(RATE / CHUNK * CHUNK_SECONDS)


class AudioInputHandler:
    def __init__(self):
        self.audioSource: str   = "microphone"
        self.audioData: bytes   = b""
        self._pa                = pyaudio.PyAudio()
        self._stream            = None
        self._frames: list      = []
        self._recording         = False
        self._paused            = False
        self._chunk_callback    = None   # called with raw bytes every N seconds
        self._thread            = None

    # ── Microphone ─────────────────────────────────────────────────────────
    def start(self, callback=None, chunk_callback=None):
        """
        callback:       called with every raw audio frame (legacy)
        chunk_callback: called with accumulated bytes every CHUNK_SECONDS
        """
        self.audioSource      = "microphone"
        self._chunk_callback  = chunk_callback
        self._frames          = []
        self._recording       = True
        self._paused          = False
        self._stream = self._pa.open(
            format=FORMAT, channels=CHANNELS,
            rate=RATE, input=True,
            frames_per_buffer=CHUNK
        )
        self._thread = threading.Thread(target=self._record_loop, daemon=True)
        self._thread.start()

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def stop(self) -> bytes:
        self._recording = False
        if self._thread:
            self._thread.join(timeout=3)
        if self._stream:
            self._stream.stop_stream()
            self._stream.close()
        self.audioData = b"".join(self._frames)
        return self.audioData

    def _record_loop(self):
        chunk_frames = []
        while self._recording:
            if self._paused:
                continue
            data = self._stream.read(CHUNK, exception_on_overflow=False)
            self._frames.append(data)
            chunk_frames.append(data)

            # Fire chunk callback every CHUNK_SECONDS
            if self._chunk_callback and len(chunk_frames) >= FRAMES_PER_CHUNK:
                chunk_bytes = b"".join(chunk_frames)
                # Run in separate thread so recording doesn't block
                t = threading.Thread(
                    target=self._chunk_callback,
                    args=(chunk_bytes,),
                    daemon=True
                )
                t.start()
                chunk_frames = []

    # ── File upload ────────────────────────────────────────────────────────
    def load_file(self, file_path: str) -> bytes:
        self.audioSource = "file"
        with open(file_path, "rb") as f:
            self.audioData = f.read()
        return self.audioData

    def save_wav(self, output_path: str):
        with wave.open(output_path, "wb") as wf:
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(self._pa.get_sample_size(FORMAT))
            wf.setframerate(RATE)
            wf.writeframes(self.audioData)