"""
settings.py — Centralised Configuration & Visual Guidelines
=============================================================
Defines class colours, dashboard theme palettes, available models,
COCO class groups, and directory path constants.
"""

import os

# ═══════════════════════════════════════════════════════════════
# Class Specific BGR Colours (Surveillance Specifics)
# ═══════════════════════════════════════════════════════════════
CLASS_COLORS = {
    "person":        (0, 235, 255),    # Yellow BGR
    "car":           (0, 255, 0),      # Green BGR
    "bus":           (255, 255, 0),    # Cyan BGR
    "truck":         (0, 165, 255),    # Orange BGR
    "traffic light": (0, 0, 255),      # Red BGR
    "dog":           (240, 32, 160),   # Purple BGR
    "cat":           (255, 0, 0),      # Blue BGR
    "bicycle":       (144, 238, 144),  # Light Green BGR
    "motorcycle":    (203, 192, 255),  # Pink BGR
    "bottle":        (255, 191, 0),    # Deep Sky Blue BGR
    "chair":         (113, 179, 60),   # Medium Green BGR
    "laptop":        (180, 105, 255),  # Hot Pink BGR
    "cell phone":    (0, 215, 255),    # Gold BGR
    "book":          (42, 42, 128),    # Maroon BGR
}

DEFAULT_COLOR = (138, 146, 168)  # Grey


def get_class_color(class_name: str) -> tuple:
    """Return specific colour if registered, otherwise default BGR colour."""
    return CLASS_COLORS.get(class_name.lower(), DEFAULT_COLOR)


# ═══════════════════════════════════════════════════════════════
# Theme Palettes (Dark & Light modes for CustomTkinter)
# ═══════════════════════════════════════════════════════════════
DARK_THEME = {
    "bg_darkest":    "#0B0F19",
    "bg_dark":       "#141B2D",
    "bg_mid":        "#1F2943",
    "bg_card":       "#1E2A4A",
    "bg_hover":      "#2E3D68",
    "accent":        "#7C6FF7",
    "accent_light":  "#A095F2",
    "text":          "#E0E6ED",
    "text_secondary": "#8A99AD",
    "success":       "#00E676",
    "danger":        "#FF1744",
    "warning":       "#FFEA00",
    "border":        "#24335C",
}

LIGHT_THEME = {
    "bg_darkest":    "#F4F6F9",
    "bg_dark":       "#FFFFFF",
    "bg_mid":        "#EBF0F5",
    "bg_card":       "#E2E8F0",
    "bg_hover":      "#CBD5E1",
    "accent":        "#6c5ce7",
    "accent_light":  "#a29bfe",
    "text":          "#1E293B",
    "text_secondary": "#64748B",
    "success":       "#10B981",
    "danger":        "#EF4444",
    "warning":       "#F59E0B",
    "border":        "#E2E8F0",
}


# ═══════════════════════════════════════════════════════════════
# Available YOLO Models
# ═══════════════════════════════════════════════════════════════
AVAILABLE_MODELS = {
    "YOLOv8n (Nano)":   "yolov8n.pt",
    "YOLOv8s (Small)":  "yolov8s.pt",
    "YOLOv8m (Medium)": "yolov8m.pt",
}

DEFAULT_MODEL = "YOLOv8n (Nano)"


# ═══════════════════════════════════════════════════════════════
# COCO Class Groups (for settings page toggles)
# ═══════════════════════════════════════════════════════════════
COCO_CLASS_GROUPS = {
    "People":   ["person"],
    "Vehicles": ["bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat"],
    "Animals":  ["bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe"],
    "Objects":  [
        "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis",
        "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
        "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
        "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
        "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
        "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
        "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
        "refrigerator", "book", "clock", "vase", "scissors", "teddy bear",
        "hair drier", "toothbrush",
    ],
}

# Category sets for quick lookups
PEOPLE_CLASSES = {"person"}
VEHICLE_CLASSES = {"bicycle", "car", "motorcycle", "bus", "train", "truck", "boat"}


# ═══════════════════════════════════════════════════════════════
# Directory Paths
# ═══════════════════════════════════════════════════════════════
MODELS_DIR = "models"
OUTPUT_DIR = "outputs"
SCREENSHOT_DIR = "screenshots"
VIDEOS_DIR = "videos"

# Ensure directories exist
for _d in (MODELS_DIR, OUTPUT_DIR, SCREENSHOT_DIR, VIDEOS_DIR):
    os.makedirs(_d, exist_ok=True)


# ═══════════════════════════════════════════════════════════════
# Application Metadata
# ═══════════════════════════════════════════════════════════════
APP_NAME = "AI Surveillance Dashboard"
APP_VERSION = "2.0.0"
APP_DESCRIPTION = (
    "Intelligent real-time video processing platform with "
    "YOLO object detection and multi-object tracking."
)
