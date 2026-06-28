"""
stats_collector.py — Centralized Statistics Engine
====================================================
Aggregates detection statistics, FPS history, and hardware metrics.
"""

import time
import threading
from collections import deque
from typing import Dict, List

try:
    import psutil
    _PSUTIL_AVAILABLE = True
except ImportError:
    _PSUTIL_AVAILABLE = False


class StatsCollector:
    """Thread-safe statistics aggregator."""

    def __init__(self, history_size: int = 100):
        self._lock = threading.Lock()
        
        self.history_size = history_size
        self.fps_history = deque(maxlen=history_size)
        self.inference_ms_history = deque(maxlen=history_size)
        
        self.total_detections_history = deque(maxlen=history_size)
        self.class_counts = {}
        
        self.start_time = time.time()
        self.total_frames_processed = 0

    def record_frame(self, detections: list, fps: float, inference_ms: float) -> None:
        """Record statistics for a single processed frame."""
        with self._lock:
            self.total_frames_processed += 1
            self.fps_history.append(fps)
            self.inference_ms_history.append(inference_ms)
            self.total_detections_history.append(len(detections))
            
            # Update class counts
            current_counts = {}
            for obj in detections:
                cname = obj.class_name.capitalize()
                current_counts[cname] = current_counts.get(cname, 0) + 1
                
            self.class_counts = current_counts

    def get_summary(self) -> dict:
        """Return a snapshot of current statistics."""
        with self._lock:
            avg_fps = sum(self.fps_history) / len(self.fps_history) if self.fps_history else 0.0
            avg_inference = sum(self.inference_ms_history) / len(self.inference_ms_history) if self.inference_ms_history else 0.0
            current_detections = self.total_detections_history[-1] if self.total_detections_history else 0
            
            cpu_usage = 0.0
            mem_usage = 0.0
            if _PSUTIL_AVAILABLE:
                cpu_usage = psutil.cpu_percent()
                mem = psutil.virtual_memory()
                mem_usage = mem.percent
                
            uptime = time.time() - self.start_time
            
            return {
                "fps": avg_fps,
                "fps_history": list(self.fps_history),
                "inference_ms": avg_inference,
                "inference_history": list(self.inference_ms_history),
                "current_detections": current_detections,
                "class_counts": self.class_counts.copy(),
                "total_frames": self.total_frames_processed,
                "uptime_seconds": uptime,
                "cpu_percent": cpu_usage,
                "mem_percent": mem_usage,
            }

    def reset(self) -> None:
        """Clear all histories and counters."""
        with self._lock:
            self.fps_history.clear()
            self.inference_ms_history.clear()
            self.total_detections_history.clear()
            self.class_counts.clear()
            self.total_frames_processed = 0
            self.start_time = time.time()
