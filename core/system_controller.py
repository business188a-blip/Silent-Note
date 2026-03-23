"""
SystemController  (class diagram)
Attributes: workflowStatus, errorLog
Real-time streaming: fires ChunkWorker every 5 seconds during recording.
Full pipeline runs after stop for best accuracy.
"""

from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ui.main_window import UserInterface

from core.audio_input import AudioInputHandler
from core.audio_preprocessor import AudioPreprocessor
from ai.speech_recognizer import SpeechRecognizer
from ai.text_processor import TextProcessor
from ai.minutes_generator import MinutesGenerator
from storage.database import DataStorage


class SystemController:
    def __init__(self, ui: "UserInterface"):
        self.ui = ui
        self.workflowStatus: str  = "idle"
        self.errorLog: list       = []

        self.audio_input    = AudioInputHandler()
        self.preprocessor   = AudioPreprocessor()
        self.recognizer     = SpeechRecognizer()
        self.text_processor = TextProcessor()
        self.minutes_gen    = MinutesGenerator()
        self.db             = DataStorage()

        self._current_meeting_id = None
        self._worker             = None
        self._chunk_workers: list = []      # active chunk workers
        self._partial_transcript: str = ""  # accumulated real-time text

    # ── Start Recording ────────────────────────────────────────────────────
    def start_recording(self):
        self.workflowStatus       = "recording"
        self._partial_transcript  = ""
        self._chunk_workers       = []
        self._sync_language()
        # Pass chunk_callback for real-time streaming
        self.audio_input.start(chunk_callback=self._on_audio_chunk)

    def pause_recording(self):
        self.audio_input.pause()
        self.workflowStatus = "paused"

    def stop_recording(self, duration_sec: int = 0):
        audio_data = self.audio_input.stop()
        self.workflowStatus = "processing"
        title = "Meeting"
        try:
            t = self.ui._title_input.text().strip()
            if t:
                title = t
        except Exception:
            pass
        self._run_pipeline(
            audio_data,
            title        = title,
            duration_sec = duration_sec,
        )

    # ── Real-time chunk callback ───────────────────────────────────────────
    def _on_audio_chunk(self, chunk_bytes: bytes):
        """
        Called every 5 seconds with accumulated audio.
        Spawns a ChunkWorker to transcribe and update UI.
        REQ-1.1 + REQ-1.2
        """
        from core.workers import ChunkWorker
        worker = ChunkWorker(self, chunk_bytes)
        worker.chunk_ready.connect(self._on_chunk_transcribed)
        worker.start()
        self._chunk_workers.append(worker)
        # Clean up finished workers
        self._chunk_workers = [w for w in self._chunk_workers if w.isRunning()]

    def _on_chunk_transcribed(self, text: str, is_rtl: bool):
        """Receive real-time chunk text and forward to UI."""
        self._partial_transcript += " " + text
        self.ui.on_transcript_update(text, is_rtl)

    # ── Upload Audio File ──────────────────────────────────────────────────
    def upload_audio_file(self, file_path: str):
        self._sync_language()
        audio_data = self.audio_input.load_file(file_path)
        import os
        title        = os.path.splitext(os.path.basename(file_path))[0]
        duration_sec = len(audio_data) // 32000
        self._run_pipeline(audio_data, title=title, duration_sec=duration_sec)

    # ── Capture Snapshot ───────────────────────────────────────────────────
    def capture_snapshot(self):
        from core.snapshot import SnapshotCapture
        try:
            path = SnapshotCapture().capture()
            if self._current_meeting_id:
                self.db.save_snapshot(self._current_meeting_id, path)
            return path
        except Exception as e:
            self._log(e)
            self.ui.on_error(str(e))
            return None

    # ── Export Minutes ─────────────────────────────────────────────────────
    def export_minutes(self, meeting_id: int, fmt: str, output_path: str):
        from storage.export_manager import ExportManager
        try:
            minutes = self.db.get_meeting(meeting_id)
            if not minutes:
                self.ui.on_error("Meeting not found.")
                return
            ExportManager().export(minutes, fmt=fmt, output_path=output_path)
            self.ui.on_status_change(f"Exported: {output_path}")
        except Exception as e:
            self._log(e)
            self.ui.on_error(str(e))

    # ── Full pipeline ──────────────────────────────────────────────────────
    def _run_pipeline(self, audio_data: bytes,
                      title: str = "Meeting", duration_sec: int = 0):
        from core.workers import TranscribeWorker
        self._worker = TranscribeWorker(
            self, audio_data,
            title              = title,
            duration_sec       = duration_sec,
            partial_transcript = self._partial_transcript.strip(),
        )
        self._worker.transcript_ready.connect(self.ui.on_transcript_update)
        self._worker.summary_ready.connect(self.ui.on_summary_ready)
        self._worker.emotion_ready.connect(self.ui.on_emotion_ready)
        self._worker.status_update.connect(self.ui.on_status_change)
        self._worker.language_detected.connect(self.ui.on_language_detected)
        self._worker.error_occurred.connect(self._on_worker_error)
        self._worker.start()

    def _on_worker_error(self, msg: str):
        self.workflowStatus = "idle"
        self._log(msg)
        self.ui.on_error(msg)

    def _sync_language(self):
        try:
            lang = self.ui._lang_combo.currentText()
            self.recognizer.set_language(lang)
        except Exception:
            pass

    def _log(self, e):
        self.errorLog.append(str(e))