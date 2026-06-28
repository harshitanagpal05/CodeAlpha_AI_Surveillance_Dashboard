"""
camera.py — Asynchronous Video Capture Wrapper
================================================
Spawns a background thread to continually read camera frames.
Prevents read blocking and handles fallback probe order (0 -> 1 -> 2).
"""

import logging
import threading
import time
from typing import Optional, Union

import cv2

logger = logging.getLogger(__name__)


class CameraReader:
    """
    Asynchronous thread-safe camera and video frame grabber.
    """

    def __init__(self, source: Union[int, str] = 0) -> None:
        self.source = source
        self.cap: Optional[cv2.VideoCapture] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None

        self.ret = False
        self.frame = None
        self.lock = threading.Lock()

    def start(self) -> bool:
        """Start the background frame extraction thread."""
        if self._running:
            return True

        # Fallback index probing for webcam source
        if isinstance(self.source, int):
            self.cap = None
            probing_indices = [self.source, 0, 1, 2]
            # Eliminate duplicates while keeping order
            probe_list = []
            for idx in probing_indices:
                if idx not in probe_list:
                    probe_list.append(idx)

            for idx in probe_list:
                logger.info("Probing webcam index: %d", idx)
                cap = cv2.VideoCapture(idx)
                if cap.isOpened():
                    self.cap = cap
                    self.source = idx
                    logger.info("Successfully opened webcam index: %d", idx)
                    break
                cap.release()
        else:
            # Video file mode
            logger.info("Opening video source file: %s", self.source)
            self.cap = cv2.VideoCapture(self.source)

        if self.cap is None or not self.cap.isOpened():
            logger.error("Failed to open capture device on source %s", str(self.source))
            return False

        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        return True

    def _capture_loop(self) -> None:
        """Loop that continuously reads frames from the device."""
        while self._running:
            if self.cap is None or not self.cap.isOpened():
                break

            ret, frame = self.cap.read()

            with self.lock:
                self.ret = ret
                if ret:
                    self.frame = frame
                else:
                    self.frame = None

            # Small sleep to yield execution thread (prevent CPU hogging)
            time.sleep(0.005)

    def read(self) -> tuple:
        """Thread-safe frame access interface."""
        with self.lock:
            # Return copy to prevent race conditions during annotation
            frame_copy = self.frame.copy() if self.frame is not None else None
            return self.ret, frame_copy

    def stop(self) -> None:
        """Safely release cap resource locks and terminate frame extraction loops."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

        if self.cap:
            self.cap.release()
            self.cap = None

        self.ret = False
        self.frame = None
        logger.info("Camera capture worker safely stopped.")

    def is_opened(self) -> bool:
        return self.cap is not None and self.cap.isOpened()

    def get_fps(self) -> float:
        """Return the video file's native FPS (0 for webcam)."""
        if self.cap and isinstance(self.source, str):
            return self.cap.get(cv2.CAP_PROP_FPS) or 25.0
        return 0.0

    def get_frame_count(self) -> int:
        """Return total frame count for video files (-1 for webcam)."""
        if self.cap and isinstance(self.source, str):
            return int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        return -1

    def get_resolution(self) -> tuple:
        """Return (width, height) of the capture source."""
        if self.cap:
            w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return w, h
        return 0, 0
