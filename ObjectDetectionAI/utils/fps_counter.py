"""
fps_counter.py — Frame Rate Averaging Utility
===============================================
Maintains a sliding window of frame timestamps to compute smooth FPS values.
"""

import time
from collections import deque


class FPSCounter:
    """Sliding-window FPS counter."""

    def __init__(self, window: int = 30) -> None:
        self._timestamps: deque = deque(maxlen=window)
        self._last_time: float = time.perf_counter()

    def tick(self) -> float:
        """Record a frame tick and return the current average FPS."""
        now = time.perf_counter()
        self._timestamps.append(now - self._last_time)
        self._last_time = now
        if not self._timestamps:
            return 0.0
        avg = sum(self._timestamps) / len(self._timestamps)
        return 1.0 / avg if avg > 0 else 0.0

    def reset(self) -> None:
        """Clear timing history."""
        self._timestamps.clear()
        self._last_time = time.perf_counter()
