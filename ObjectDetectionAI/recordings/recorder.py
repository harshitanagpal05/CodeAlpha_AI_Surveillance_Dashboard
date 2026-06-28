"""
recorder.py — Video Recording Manager
=======================================
Handles saving processed video frames to disk as MP4 files.
"""

import os
import logging
from datetime import datetime
from typing import Optional, List, Dict

import cv2
from settings import OUTPUT_DIR

logger = logging.getLogger(__name__)


class VideoRecorder:
    """Manages video recording and lists saved recordings."""

    def __init__(self, fps: float = 25.0, codec: str = "mp4v") -> None:
        self.fps = fps
        self.codec = codec
        self._writer: Optional[cv2.VideoWriter] = None
        self._path: Optional[str] = None

    def start(self, width: int, height: int) -> str:
        """Start a new recording session."""
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._path = os.path.join(OUTPUT_DIR, f"rec_{stamp}.mp4")
        
        fourcc = cv2.VideoWriter_fourcc(*self.codec)
        self._writer = cv2.VideoWriter(self._path, fourcc, self.fps, (width, height))
        logger.info("Recording started: %s", self._path)
        return self._path

    def write(self, frame) -> None:
        """Write a frame to the current recording."""
        if self._writer and self._writer.isOpened():
            self._writer.write(frame)

    def stop(self) -> Optional[str]:
        """Stop recording and finalize the file."""
        if self._writer:
            self._writer.release()
            self._writer = None
            logger.info("Recording saved: %s", self._path)
            return self._path
        return None

    @property
    def is_recording(self) -> bool:
        return self._writer is not None and self._writer.isOpened()

    # --- File Management Helpers ---

    @staticmethod
    def list_recordings() -> List[Dict]:
        """List all video recordings in the output directory."""
        recordings = []
        if not os.path.exists(OUTPUT_DIR):
            return recordings

        for filename in os.listdir(OUTPUT_DIR):
            if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                filepath = os.path.join(OUTPUT_DIR, filename)
                stat = os.stat(filepath)
                
                size_mb = stat.st_size / (1024 * 1024)
                date_str = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                
                recordings.append({
                    "filename": filename,
                    "filepath": filepath,
                    "size_mb": size_mb,
                    "date": date_str,
                    "timestamp": stat.st_mtime
                })
        
        # Sort by newest first
        recordings.sort(key=lambda x: x["timestamp"], reverse=True)
        return recordings

    @staticmethod
    def delete_recording(filepath: str) -> bool:
        """Delete a recording file."""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info("Deleted recording: %s", filepath)
                return True
        except Exception as e:
            logger.error("Failed to delete recording %s: %s", filepath, e)
        return False
