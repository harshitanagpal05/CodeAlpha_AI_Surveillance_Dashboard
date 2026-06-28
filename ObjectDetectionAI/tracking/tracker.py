"""
tracker.py — DeepSORT Object Tracking
=======================================
Integrates the *deep-sort-realtime* library for multi-object tracking.
Falls back to a lightweight centroid tracker if DeepSORT is unavailable.
"""

import logging
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from detection.detector import Detection

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Try importing DeepSORT
# ---------------------------------------------------------------------------
_DEEPSORT_AVAILABLE = False
try:
    from deep_sort_realtime.deepsort_tracker import DeepSort
    _DEEPSORT_AVAILABLE = True
    logger.info("DeepSORT loaded successfully.")
except ImportError:
    logger.warning(
        "deep-sort-realtime not found — falling back to centroid tracker. "
        "Install with: pip install deep-sort-realtime"
    )


# ---------------------------------------------------------------------------
# Tracked object container
# ---------------------------------------------------------------------------
@dataclass
class TrackedObject:
    """Represents a tracked object across frames."""
    track_id: int
    bbox: np.ndarray          # [x1, y1, x2, y2]
    class_name: str
    confidence: float
    center: Tuple[int, int]   # (cx, cy)


# ---------------------------------------------------------------------------
# DeepSORT Tracker (primary)
# ---------------------------------------------------------------------------
class DeepSORTTracker:
    """
    Multi-object tracker using the *deep-sort-realtime* library.
    """

    def __init__(
        self,
        max_age: int = 30,
        n_init: int = 3,
        max_cosine_distance: float = 0.3,
    ) -> None:
        if not _DEEPSORT_AVAILABLE:
            raise RuntimeError("deep-sort-realtime is not installed.")

        self.tracker = DeepSort(
            max_age=max_age,
            n_init=n_init,
            max_cosine_distance=max_cosine_distance,
        )

        self.trajectories: Dict[int, deque] = defaultdict(
            lambda: deque(maxlen=64)
        )

    def update(
        self,
        detections: List[Detection],
        frame: np.ndarray,
    ) -> List[TrackedObject]:
        """Feed new detections and return updated tracks."""
        if not detections:
            self.tracker.update_tracks([], frame=frame)
            return []

        raw_detections = []
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            w, h = x2 - x1, y2 - y1
            raw_detections.append(
                ([x1, y1, w, h], det.confidence, det.class_name)
            )

        tracks = self.tracker.update_tracks(raw_detections, frame=frame)

        tracked_objects: List[TrackedObject] = []
        for track in tracks:
            if not track.is_confirmed():
                continue

            track_id = track.track_id
            ltrb = track.to_ltrb()
            bbox = np.array(ltrb, dtype=int)
            cx = int((bbox[0] + bbox[2]) / 2)
            cy = int((bbox[1] + bbox[3]) / 2)

            det_class = track.det_class if track.det_class else "unknown"
            det_conf = track.det_conf if track.det_conf else 0.0

            self.trajectories[track_id].append((cx, cy))

            tracked_objects.append(
                TrackedObject(
                    track_id=track_id,
                    bbox=bbox,
                    class_name=det_class,
                    confidence=det_conf,
                    center=(cx, cy),
                )
            )

        return tracked_objects

    def get_trajectory(self, track_id: int) -> List[Tuple[int, int]]:
        return list(self.trajectories.get(track_id, []))

    def reset(self) -> None:
        self.tracker = DeepSort(
            max_age=30, n_init=3, max_cosine_distance=0.3
        )
        self.trajectories.clear()


# ---------------------------------------------------------------------------
# Centroid Tracker (fallback)
# ---------------------------------------------------------------------------
class CentroidTracker:
    """
    Lightweight fallback tracker using centroid distance matching.
    Used when deep-sort-realtime is not installed.
    """

    def __init__(self, max_disappeared: int = 30, max_distance: float = 80.0):
        self._next_id = 0
        self._objects: Dict[int, Tuple[np.ndarray, str, float, np.ndarray]] = {}
        self._disappeared: Dict[int, int] = {}
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance
        self.trajectories: Dict[int, deque] = defaultdict(
            lambda: deque(maxlen=64)
        )

    def _register(self, centroid: np.ndarray, class_name: str, confidence: float, bbox: np.ndarray):
        obj_id = self._next_id
        self._objects[obj_id] = (centroid, class_name, confidence, bbox)
        self._disappeared[obj_id] = 0
        self._next_id += 1
        return obj_id

    def _deregister(self, obj_id: int):
        del self._objects[obj_id]
        del self._disappeared[obj_id]

    def update(
        self,
        detections: List[Detection],
        frame: np.ndarray,
    ) -> List[TrackedObject]:
        """Match detections to existing tracks using centroid distance."""
        if not detections:
            for obj_id in list(self._disappeared.keys()):
                self._disappeared[obj_id] += 1
                if self._disappeared[obj_id] > self.max_disappeared:
                    self._deregister(obj_id)
            return []

        input_centroids = []
        input_meta = []
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            input_centroids.append(np.array([cx, cy]))
            input_meta.append((det.class_name, det.confidence, det.bbox))

        if not self._objects:
            for i, centroid in enumerate(input_centroids):
                cls_name, conf, bbox = input_meta[i]
                self._register(centroid, cls_name, conf, bbox)
        else:
            obj_ids = list(self._objects.keys())
            obj_centroids = [self._objects[oid][0] for oid in obj_ids]

            D = np.zeros((len(obj_centroids), len(input_centroids)))
            for i, oc in enumerate(obj_centroids):
                for j, ic in enumerate(input_centroids):
                    D[i, j] = np.linalg.norm(oc - ic)

            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]

            used_rows = set()
            used_cols = set()

            for row, col in zip(rows, cols):
                if row in used_rows or col in used_cols:
                    continue
                if D[row, col] > self.max_distance:
                    continue

                obj_id = obj_ids[row]
                cls_name, conf, bbox = input_meta[col]
                self._objects[obj_id] = (input_centroids[col], cls_name, conf, bbox)
                self._disappeared[obj_id] = 0
                used_rows.add(row)
                used_cols.add(col)

            for row in range(len(obj_centroids)):
                if row not in used_rows:
                    obj_id = obj_ids[row]
                    self._disappeared[obj_id] += 1
                    if self._disappeared[obj_id] > self.max_disappeared:
                        self._deregister(obj_id)

            for col in range(len(input_centroids)):
                if col not in used_cols:
                    cls_name, conf, bbox = input_meta[col]
                    self._register(input_centroids[col], cls_name, conf, bbox)

        tracked: List[TrackedObject] = []
        for obj_id, (centroid, cls_name, conf, bbox) in self._objects.items():
            cx, cy = int(centroid[0]), int(centroid[1])
            self.trajectories[obj_id].append((cx, cy))
            tracked.append(
                TrackedObject(
                    track_id=obj_id,
                    bbox=bbox.astype(int) if isinstance(bbox, np.ndarray) else np.array(bbox, dtype=int),
                    class_name=cls_name,
                    confidence=conf,
                    center=(cx, cy),
                )
            )

        return tracked

    def get_trajectory(self, track_id: int) -> List[Tuple[int, int]]:
        return list(self.trajectories.get(track_id, []))

    def reset(self) -> None:
        self._next_id = 0
        self._objects.clear()
        self._disappeared.clear()
        self.trajectories.clear()


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------
class ObjectTracker:
    """
    Unified tracker interface. Allows switching between DeepSORT and
    the simple centroid tracker.
    """

    def __init__(self) -> None:
        self.deepsort_tracker = None
        if _DEEPSORT_AVAILABLE:
            try:
                self.deepsort_tracker = DeepSORTTracker()
                logger.info("DeepSORT tracker initialized.")
            except Exception as e:
                logger.error("Failed to initialize DeepSORT: %s. Using Centroid fallback.", e)

        self.centroid_tracker = CentroidTracker()

        if self.deepsort_tracker is not None:
            self._active_tracker = self.deepsort_tracker
            self._type = "deepsort"
        else:
            self._active_tracker = self.centroid_tracker
            self._type = "centroid"

    @property
    def trajectories(self) -> Dict[int, deque]:
        return self._active_tracker.trajectories

    def update(
        self,
        detections: List[Detection],
        frame: np.ndarray,
    ) -> List[TrackedObject]:
        return self._active_tracker.update(detections, frame)

    def get_trajectory(self, track_id: int) -> List[Tuple[int, int]]:
        return self._active_tracker.get_trajectory(track_id)

    def reset(self) -> None:
        if self.deepsort_tracker is not None:
            self.deepsort_tracker.reset()
        self.centroid_tracker.reset()

    def set_tracker_type(self, type_str: str) -> bool:
        """Switch tracker backend on-the-fly."""
        if type_str == "deepsort":
            if self.deepsort_tracker is not None:
                self._active_tracker = self.deepsort_tracker
                self._type = "deepsort"
                logger.info("Switched to DeepSORT tracker.")
                return True
            else:
                logger.warning("DeepSORT is not available.")
                return False
        elif type_str == "centroid":
            self._active_tracker = self.centroid_tracker
            self._type = "centroid"
            logger.info("Switched to Centroid tracker.")
            return True
        return False

    def get_tracker_type(self) -> str:
        return self._type
