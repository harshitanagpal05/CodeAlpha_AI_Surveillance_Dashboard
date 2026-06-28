"""
app.py — Entry Point for the AI Surveillance Dashboard
======================================================
Initializes the CustomTkinter root window and starts the application.
"""

import logging
import sys
import customtkinter as ctk

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("AI_Surveillance")


def _check_dependencies() -> None:
    """Verify that all required packages are installed."""
    missing = []
    
    try: import cv2
    except ImportError: missing.append("opencv-python")
    
    try: import numpy
    except ImportError: missing.append("numpy")
    
    try: from ultralytics import YOLO
    except ImportError: missing.append("ultralytics")
    
    try: from PIL import Image
    except ImportError: missing.append("Pillow")
    
    try: import customtkinter
    except ImportError: missing.append("customtkinter")
    
    try: import matplotlib
    except ImportError: missing.append("matplotlib")
    
    try:
        from deep_sort_realtime.deepsort_tracker import DeepSort
    except ImportError:
        logger.warning("DeepSORT not found — falling back to centroid tracker.")
        
    if missing:
        logger.error(
            "Missing required packages: %s\nInstall with: pip install %s",
            ", ".join(missing), " ".join(missing)
        )
        sys.exit(1)
        
    logger.info("All core dependencies verified ✓")


def main() -> None:
    """Launch the application."""
    logger.info("=" * 60)
    logger.info("  AI Surveillance Dashboard starting...")
    logger.info("=" * 60)

    _check_dependencies()

    # Set initial CustomTkinter theme
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    # Import and instantiate the application window
    from ui.app_window import AppWindow

    app = AppWindow()
    
    logger.info("Application ready — entering main loop.")
    app.mainloop()
    logger.info("Application closed.")


if __name__ == "__main__":
    main()
