"""
SnapshotCapture
Use Case: Capture Snapshot
Libraries: OpenCV, PIL
Hardware: Webcam (optional per proposal 4.2)
"""

import os
import time
import cv2
from PIL import Image

SNAPSHOTS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "snapshots")


class SnapshotCapture:
    def __init__(self):
        os.makedirs(SNAPSHOTS_DIR, exist_ok=True)

    def capture(self) -> str:
        """Capture frame from webcam. Returns saved file path."""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Webcam not available.")
        ret, frame = cap.read()
        cap.release()
        if not ret:
            raise RuntimeError("Failed to capture frame.")
        path = os.path.join(SNAPSHOTS_DIR, f"snap_{int(time.time())}.png")
        cv2.imwrite(path, frame)
        return path

    def from_file(self, file_path: str) -> str:
        """Use an uploaded image as a snapshot instead of webcam."""
        img  = Image.open(file_path)
        path = os.path.join(SNAPSHOTS_DIR, f"snap_{int(time.time())}.png")
        img.save(path)
        return path

    def load(self, path: str) -> Image.Image:
        return Image.open(path)
