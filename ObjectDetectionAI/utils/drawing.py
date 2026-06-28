"""
drawing.py — Computer Vision Overlay Drawing Utilities
========================================================
Provides bounding box, label, HUD counter, trajectory, FPS and ROI
drawing helpers for annotating video frames.
"""

import colorsys
import logging
from collections import deque
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# Dynamic Track ID Colour Generator
# ═══════════════════════════════════════════════════════════════
def get_track_color(track_id) -> Tuple[int, int, int]:
    """Generate a highly distinct BGR colour for a track ID."""
    try:
        val = int(track_id)
    except (ValueError, TypeError):
        val = abs(hash(str(track_id)))
    hue = (val * 137.5) % 360 / 360.0
    r, g, b = colorsys.hsv_to_rgb(hue, 0.9, 0.95)
    return (int(b * 255), int(g * 255), int(r * 255))


# ═══════════════════════════════════════════════════════════════
# Bounding Box & Label Drawing Helpers
# ═══════════════════════════════════════════════════════════════
def draw_surveillance_bbox(
    img: np.ndarray,
    pt1: Tuple[int, int],
    pt2: Tuple[int, int],
    color: Tuple[int, int, int],
    thickness: int = 1,
    corner_thickness: int = 3,
    corner_len: int = 12,
) -> None:
    """Draw a thin bounding box with thicker bracket corners."""
    x1, y1 = pt1
    x2, y2 = pt2

    # Coordinate ordering safety
    x1, x2 = min(x1, x2), max(x1, x2)
    y1, y2 = min(y1, y2), max(y1, y2)

    # Draw thin main bounding box
    cv2.rectangle(img, (x1, y1), (x2, y2), color, thickness)

    # Top-Left bracket
    cv2.line(img, (x1, y1), (x1 + corner_len, y1), color, corner_thickness)
    cv2.line(img, (x1, y1), (x1, y1 + corner_len), color, corner_thickness)

    # Top-Right bracket
    cv2.line(img, (x2, y1), (x2 - corner_len, y1), color, corner_thickness)
    cv2.line(img, (x2, y1), (x2, y1 + corner_len), color, corner_thickness)

    # Bottom-Left bracket
    cv2.line(img, (x1, y2), (x1 + corner_len, y2), color, corner_thickness)
    cv2.line(img, (x1, y2), (x1, y2 - corner_len), color, corner_thickness)

    # Bottom-Right bracket
    cv2.line(img, (x2, y2), (x2 - corner_len, y2), color, corner_thickness)
    cv2.line(img, (x2, y2), (x2, y2 - corner_len), color, corner_thickness)


def draw_semi_transparent_label(
    img: np.ndarray,
    text: str,
    pt: Tuple[int, int],
    bg_color: Tuple[int, int, int],
    fg_color: Tuple[int, int, int] = (255, 255, 255),
    font_scale: float = 0.45,
) -> None:
    """Draw a text label with a semi-transparent background overlay."""
    x, y = pt
    (tw, th), baseline = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1
    )

    bx1 = x
    by1 = y - th - baseline - 8
    bx2 = x + tw + 8
    by2 = y

    h, w = img.shape[:2]
    by1 = max(0, by1)
    by2 = max(th + baseline + 8, by2)
    bx2 = min(w, bx2)

    overlay = img.copy()
    cv2.rectangle(overlay, (bx1, by1), (bx2, by2), bg_color, cv2.FILLED)
    cv2.addWeighted(overlay, 0.65, img, 0.35, 0, img)

    cv2.putText(
        img, text, (bx1 + 4, by2 - baseline - 4),
        cv2.FONT_HERSHEY_SIMPLEX, font_scale, fg_color, 1, cv2.LINE_AA,
    )


def draw_detections(
    frame: np.ndarray,
    tracked_objects: list,
    show_labels: bool = True,
    show_confidence: bool = True,
    selected_track_id: Optional[int] = None,
) -> np.ndarray:
    """
    Annotate frames using bracket-corner bounding boxes and class-specific colours.
    Highlights the selected track ID if provided.
    """
    from settings import get_class_color

    for obj in tracked_objects:
        x1, y1, x2, y2 = obj.bbox
        h, w = frame.shape[:2]
        x1, y1 = max(0, int(x1)), max(0, int(y1))
        x2, y2 = min(w, int(x2)), min(h, int(y2))

        color = get_class_color(obj.class_name)
        
        # Highlighting logic
        is_selected = hasattr(obj, "track_id") and obj.track_id == selected_track_id
        
        if is_selected:
            # Draw a thick, bright white glowing box for the selected object
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 4)
            draw_surveillance_bbox(
                frame, (x1, y1), (x2, y2), (0, 215, 255),  # Gold accent
                thickness=2, corner_thickness=4, corner_len=16,
            )
        else:
            draw_surveillance_bbox(
                frame, (x1, y1), (x2, y2), color,
                thickness=1, corner_thickness=3, corner_len=12,
            )

        if show_labels:
            if hasattr(obj, "track_id"):
                label_parts = [f"{obj.class_name.capitalize()} #{obj.track_id}"]
            else:
                label_parts = [obj.class_name.capitalize()]

            if show_confidence:
                label_parts.append(f"{obj.confidence:.0%}")

            label_text = "  ".join(label_parts)
            draw_semi_transparent_label(frame, label_text, (x1, y1), color)

    return frame


# ═══════════════════════════════════════════════════════════════
# HUD Counter Overlay
# ═══════════════════════════════════════════════════════════════
def draw_hud_counters(frame: np.ndarray, tracked_objects: list) -> np.ndarray:
    """Draw a professional transparent HUD overlay card on the top-left corner."""
    persons = sum(1 for o in tracked_objects if o.class_name.lower() == "person")
    cars = sum(1 for o in tracked_objects if o.class_name.lower() == "car")
    dogs = sum(1 for o in tracked_objects if o.class_name.lower() == "dog")
    lights = sum(1 for o in tracked_objects if o.class_name.lower() == "traffic light")

    x1, y1 = 15, 15
    x2, y2 = 210, 125

    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (25, 20, 12), cv2.FILLED)
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (247, 142, 79), 1)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.45
    txt_color = (240, 243, 246)

    cv2.putText(frame, f"Persons: {persons}", (x1 + 12, y1 + 22), font, font_scale, txt_color, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Cars: {cars}", (x1 + 12, y1 + 44), font, font_scale, txt_color, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Dogs: {dogs}", (x1 + 12, y1 + 66), font, font_scale, txt_color, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Traffic Lights: {lights}", (x1 + 12, y1 + 88), font, font_scale, txt_color, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Total: {len(tracked_objects)}", (x1 + 12, y1 + 110), font, font_scale, (247, 142, 79), 1, cv2.LINE_AA)

    return frame


# ═══════════════════════════════════════════════════════════════
# Object Trails / Trajectories
# ═══════════════════════════════════════════════════════════════
def draw_trajectories(
    frame: np.ndarray,
    trajectories: Dict[int, deque],
    tracked_objects: list,
    thickness: int = 2,
) -> np.ndarray:
    """Draw trails with unique distinct colors per track ID."""
    active_ids = {obj.track_id for obj in tracked_objects if hasattr(obj, "track_id")}

    for track_id, points in trajectories.items():
        if track_id not in active_ids or len(points) < 2:
            continue

        color = get_track_color(track_id)
        pts = np.array(list(points), dtype=np.int32).reshape(-1, 1, 2)
        cv2.polylines(frame, [pts], isClosed=False, color=color, thickness=thickness, lineType=cv2.LINE_AA)

    return frame


def draw_fps(frame: np.ndarray, fps: float) -> np.ndarray:
    """Draw a smooth FPS indicator on the top-right corner."""
    text = f"FPS: {fps:.1f}"
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
    h, w = frame.shape[:2]
    x, y = w - tw - 20, 30

    overlay = frame.copy()
    cv2.rectangle(overlay, (x - 6, y - th - 6), (x + tw + 6, y + 6), (20, 15, 11), cv2.FILLED)
    cv2.rectangle(overlay, (x - 6, y - th - 6), (x + tw + 6, y + 6), (247, 142, 79), 1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (247, 142, 79), 1, cv2.LINE_AA)
    return frame


def draw_roi(
    frame: np.ndarray,
    roi: Optional[Tuple[int, int, int, int]],
    color: Tuple[int, int, int] = (255, 255, 0),
) -> np.ndarray:
    """Draw an active ROI rectangle on the frame."""
    if roi:
        x1, y1, x2, y2 = roi
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(
            frame, "ACTIVE ROI ZONE", (x1 + 6, y1 + 18),
            cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA,
        )
    return frame


def filter_by_roi(objects: list, roi: Optional[Tuple[int, int, int, int]]) -> list:
    """Filter tracked objects to those within the ROI region."""
    if roi is None:
        return objects
    rx1, ry1, rx2, ry2 = roi
    return [
        obj for obj in objects
        if hasattr(obj, "center") and rx1 <= obj.center[0] <= rx2 and ry1 <= obj.center[1] <= ry2
    ]
