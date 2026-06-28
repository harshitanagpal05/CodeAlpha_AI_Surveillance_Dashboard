"""
detector.py — YOLOv8 Object Detection Engine
==============================================
Wraps the Ultralytics YOLOv8 model for real-time object detection.
Supports all 80 COCO classes with configurable confidence thresholds.
"""

import os
import logging
from dataclasses import dataclass
from typing import List, Optional

import numpy as np

try:
    from ultralytics import YOLO
except ImportError:
    raise ImportError(
        "Ultralytics is required. Install with: pip install ultralytics"
    )

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# COCO class names (80 classes)
# ---------------------------------------------------------------------------
COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train",
    "truck", "boat", "traffic light", "fire hydrant", "stop sign",
    "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep",
    "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
    "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard",
    "sports ball", "kite", "baseball bat", "baseball glove", "skateboard",
    "surfboard", "tennis racket", "bottle", "wine glass", "cup", "fork",
    "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "couch", "potted plant", "bed", "dining table", "toilet", "tv",
    "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave",
    "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase",
    "scissors", "teddy bear", "hair drier", "toothbrush",
]

# Category groups for counters
PEOPLE_CLASSES = {"person"}
VEHICLE_CLASSES = {"bicycle", "car", "motorcycle", "bus", "train", "truck", "boat"}


# ---------------------------------------------------------------------------
# Detection data container
# ---------------------------------------------------------------------------
@dataclass
class Detection:
    """Single detection result."""
    bbox: np.ndarray          # [x1, y1, x2, y2] in pixels
    class_id: int             # COCO class index
    class_name: str           # Human-readable name
    confidence: float         # 0.0 – 1.0


# ---------------------------------------------------------------------------
# Object Detector
# ---------------------------------------------------------------------------
class ObjectDetector:
    """
    YOLOv8-based object detector.

    Parameters
    ----------
    model_path : str
        Path to a YOLOv8 weights file.  If the file does not exist the
        Ultralytics library will auto-download it.
    confidence : float
        Minimum confidence threshold (0.0–1.0).
    device : str
        Inference device — ``"cpu"``, ``"cuda"``, ``"mps"``, or ``"auto"``.
    """

    def __init__(
        self,
        model_path: str = "models/yolov8n.pt",
        confidence: float = 0.45,
        device: str = "auto",
    ) -> None:
        self.confidence = confidence
        self.iou = 0.45
        self.device = device
        self._model_path = model_path

        # Ensure the models directory exists
        model_dir = os.path.dirname(model_path)
        if model_dir:
            os.makedirs(model_dir, exist_ok=True)

        logger.info("Loading YOLO model from '%s' …", model_path)
        self.model = YOLO(model_path)
        logger.info("Model loaded successfully.")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Run detection on a single BGR frame.

        Parameters
        ----------
        frame : np.ndarray
            BGR image (H × W × 3).

        Returns
        -------
        List[Detection]
            Detected objects that exceed the confidence threshold.
        """
        results = self.model.predict(
            source=frame,
            conf=self.confidence,
            iou=self.iou,
            device=self._resolve_device(),
            verbose=False,
        )

        detections: List[Detection] = []

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                xyxy = box.xyxy[0].cpu().numpy().astype(int)
                conf = float(box.conf[0].cpu().numpy())
                cls_id = int(box.cls[0].cpu().numpy())

                cls_name = (
                    COCO_CLASSES[cls_id]
                    if cls_id < len(COCO_CLASSES)
                    else f"class_{cls_id}"
                )

                detections.append(
                    Detection(
                        bbox=xyxy,
                        class_id=cls_id,
                        class_name=cls_name,
                        confidence=conf,
                    )
                )

        return detections

    def set_confidence(self, value: float) -> None:
        """Update the confidence threshold (clamped to 0.0–1.0)."""
        self.confidence = max(0.0, min(1.0, value))
        logger.debug("Confidence threshold set to %.2f", self.confidence)

    def set_iou(self, value: float) -> None:
        """Update the IOU threshold (clamped to 0.0–1.0)."""
        self.iou = max(0.0, min(1.0, value))
        logger.debug("IOU threshold set to %.2f", self.iou)

    def load_model(self, model_path: str) -> None:
        """Dynamically switch to a different YOLO model at runtime."""
        model_dir = os.path.dirname(model_path)
        if model_dir:
            os.makedirs(model_dir, exist_ok=True)

        logger.info("Switching YOLO model to '%s' …", model_path)
        self.model = YOLO(model_path)
        self._model_path = model_path
        logger.info("Model switch completed.")

    def get_model_info(self) -> dict:
        """Return metadata about the currently loaded model."""
        info = {
            "path": self._model_path,
            "name": os.path.basename(self._model_path),
            "confidence": self.confidence,
            "iou": self.iou,
            "device": self._resolve_device(),
        }
        try:
            info["parameters"] = sum(p.numel() for p in self.model.model.parameters())
        except Exception:
            info["parameters"] = "N/A"
        return info

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _resolve_device(self) -> str:
        """Pick the best available device when set to 'auto'."""
        if self.device != "auto":
            return self.device

        try:
            import torch
            if torch.cuda.is_available():
                return "cuda"
            if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                return "mps"
        except ImportError:
            pass

        return "cpu"
