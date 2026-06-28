"""
event_logger.py — Detection Event Logging
===========================================
Maintains a stateful, timestamped log of unique object detections.
"""

import csv
import json
import threading
from datetime import datetime
from typing import Dict, List, Optional


class DetectionEvent:
    def __init__(self, class_name: str, track_id: Optional[int], confidence: float, bbox: tuple):
        now = datetime.now()
        self.first_seen = now
        self.last_seen = now
        self.class_name = class_name
        self.track_id = track_id
        self.confidence = confidence  # Store highest confidence
        self.bbox = bbox              # Store latest bbox
        self.status = "Visible"

    def update(self, confidence: float, bbox: tuple):
        self.last_seen = datetime.now()
        self.bbox = bbox
        if confidence > self.confidence:
            self.confidence = confidence

    def mark_exited(self):
        self.status = "Exited"

    def to_dict(self) -> dict:
        return {
            "first_seen": self.first_seen.strftime("%H:%M:%S"),
            "last_seen": self.last_seen.strftime("%H:%M:%S"),
            "class": self.class_name,
            "track_id": self.track_id if self.track_id is not None else "N/A",
            "confidence": f"{self.confidence:.2f}",
            "status": self.status,
            "bbox": str(self.bbox)
        }


class EventLogger:
    """Thread-safe logger for stateful detection events."""

    def __init__(self, max_history: int = 2000):
        self._lock = threading.Lock()
        
        # State tracking
        self.active_tracks: Dict[int, DetectionEvent] = {}
        self.history: List[DetectionEvent] = []
        self.max_history = max_history
        
        self.total_detections = 0
        self.class_counts: Dict[str, int] = {}

    def log_detection(self, class_name: str, track_id: Optional[int], confidence: float, bbox: tuple, is_tracking: bool):
        """
        Log or update a detection. If it's a new ID, it registers as a new event.
        """
        with self._lock:
            # If not tracking, we just treat it as a fleeting history event
            if not is_tracking or track_id is None:
                event = DetectionEvent(class_name, None, confidence, bbox)
                event.mark_exited()
                self._add_to_history(event)
                return

            if track_id in self.active_tracks:
                # Update existing
                self.active_tracks[track_id].update(confidence, bbox)
            else:
                # New detection
                event = DetectionEvent(class_name, track_id, confidence, bbox)
                self.active_tracks[track_id] = event
                self.total_detections += 1
                
                cname = class_name.capitalize()
                self.class_counts[cname] = self.class_counts.get(cname, 0) + 1
                
                self._add_to_history(event)

    def update_active_ids(self, current_active_ids: set):
        """Mark tracks that are no longer in the active frame as Exited."""
        with self._lock:
            missing_ids = [tid for tid in self.active_tracks.keys() if tid not in current_active_ids]
            
            for tid in missing_ids:
                event = self.active_tracks.pop(tid)
                event.mark_exited()

    def _add_to_history(self, event: DetectionEvent):
        # We append the actual reference so updates reflect in the history list
        self.history.append(event)
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get_class_counts(self) -> dict:
        with self._lock:
            return self.class_counts.copy()

    def get_total_detections(self) -> int:
        with self._lock:
            return self.total_detections

    def search(self, query: str = "", class_filter: str = "All") -> List[dict]:
        """Search events by class or ID, returning newest first."""
        with self._lock:
            results = []
            query = query.lower()
            
            for e in reversed(self.history):
                if class_filter != "All" and e.class_name.lower() != class_filter.lower():
                    continue
                    
                d = e.to_dict()
                if query:
                    if query not in d["class"].lower() and query not in str(d["track_id"]) and query not in d["status"].lower():
                        continue
                        
                results.append(d)
                
            return results

    def clear(self) -> None:
        """Clear the event log and counters."""
        with self._lock:
            self.history.clear()
            self.active_tracks.clear()
            self.total_detections = 0
            self.class_counts.clear()

    def export_csv(self, filepath: str) -> bool:
        """Export all events to a CSV file."""
        with self._lock:
            if not self.history:
                return False
            try:
                with open(filepath, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=["first_seen", "last_seen", "class", "track_id", "confidence", "status", "bbox"])
                    writer.writeheader()
                    for e in self.history:
                        writer.writerow(e.to_dict())
                return True
            except Exception as e:
                return False

    def export_json(self, filepath: str) -> bool:
        """Export all events to a JSON file."""
        with self._lock:
            if not self.history:
                return False
            try:
                with open(filepath, 'w') as f:
                    json.dump([e.to_dict() for e in self.history], f, indent=4)
                return True
            except Exception as e:
                return False
