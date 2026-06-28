"""
snapshot_manager.py — Snapshot Capture & Management
=====================================================
Handles taking screenshots and managing saved images.
"""

import os
import shutil
import logging
from datetime import datetime
from typing import List, Dict

import cv2
import numpy as np
from PIL import Image

from settings import SCREENSHOT_DIR

logger = logging.getLogger(__name__)


class SnapshotManager:
    """Manages taking and organizing snapshot images."""

    @staticmethod
    def take_snapshot(frame: np.ndarray) -> str:
        """Save a frame as a timestamped PNG image."""
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        path = os.path.join(SCREENSHOT_DIR, f"cap_{stamp}.png")
        
        cv2.imwrite(path, frame)
        logger.info("Snapshot saved to: %s", path)
        return path

    @staticmethod
    def list_snapshots() -> List[Dict]:
        """List all snapshots in the screenshot directory."""
        snapshots = []
        if not os.path.exists(SCREENSHOT_DIR):
            return snapshots

        for filename in os.listdir(SCREENSHOT_DIR):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filepath = os.path.join(SCREENSHOT_DIR, filename)
                stat = os.stat(filepath)
                
                size_kb = stat.st_size / 1024
                date_str = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                
                snapshots.append({
                    "filename": filename,
                    "filepath": filepath,
                    "size_kb": size_kb,
                    "date": date_str,
                    "timestamp": stat.st_mtime
                })
        
        # Sort by newest first
        snapshots.sort(key=lambda x: x["timestamp"], reverse=True)
        return snapshots

    @staticmethod
    def delete_snapshot(filepath: str) -> bool:
        """Delete a snapshot file."""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info("Deleted snapshot: %s", filepath)
                return True
        except Exception as e:
            logger.error("Failed to delete snapshot %s: %s", filepath, e)
        return False

    @staticmethod
    def save_as(src_filepath: str, dest_filepath: str) -> bool:
        """Copy a snapshot to a new location."""
        try:
            if os.path.exists(src_filepath):
                shutil.copy2(src_filepath, dest_filepath)
                logger.info("Copied snapshot %s to %s", src_filepath, dest_filepath)
                return True
        except Exception as e:
            logger.error("Failed to copy snapshot %s to %s: %s", src_filepath, dest_filepath, e)
        return False

    @staticmethod
    def get_thumbnail(filepath: str, size: tuple = (200, 150)) -> Image.Image:
        """Load an image and return a thumbnail resized to the given dimensions."""
        try:
            img = Image.open(filepath)
            img.thumbnail(size)
            return img
        except Exception as e:
            logger.error("Failed to load thumbnail for %s: %s", filepath, e)
            # Return a blank placeholder image on error
            return Image.new('RGB', size, color=(40, 40, 40))
