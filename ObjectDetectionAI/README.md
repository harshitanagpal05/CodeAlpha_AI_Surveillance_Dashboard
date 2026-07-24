# 🛡️ AI Surveillance Dashboard

A fully-featured, modular, and real-time AI Surveillance Dashboard built in Python. This application leverages **Ultralytics YOLOv8** for state-of-the-art object detection, **DeepSORT** for robust multi-object tracking, and a sleek, modern UI powered by **CustomTkinter**.

Designed for intelligent video processing, this dashboard allows users to monitor live camera feeds or analyze pre-recorded videos with high accuracy and speed.

---

## 🌟 Key Features

*   **Real-Time Object Detection**: Uses YOLOv8 to detect up to 80 COCO classes instantly (persons, vehicles, animals, etc.).
*   **Multi-Object Tracking (DeepSORT)**: Assigns persistent IDs to detected objects and draws trajectory trails, allowing you to track movement across frames. Includes a lightweight Centroid tracker fallback if DeepSORT is unavailable.
*   **Live Detection History Panel**: A stateful, real-time table logging every object's first/last seen times, class, confidence, and current status (Visible/Exited).
*   **Interactive UI**: Click on any object in the Detection History log to highlight it with a glowing bounding box in the live video feed.
*   **Modern Design**: Built with CustomTkinter for a premium, dark-themed, and responsive interface that prevents UI freezing through background thread processing.
*   **Analytics & Event Logging**: Visualizes FPS performance and class distribution using Matplotlib charts. Exports detection logs to CSV or JSON.
*   **Media Management**: Built-in video recorder (save clips as `.mp4`) and snapshot gallery (capture frames as `.png`).

---

## 📂 Project Architecture

The application has been completely refactored from a monolithic script into a clean, modular structure:

```text
ObjectDetectionAI/
├── app.py                      # Main entry point to launch the application
├── settings.py                 # Global configurations (themes, YOLO models, thresholds)
├── requirements.txt            # Python dependencies
├── detection/
│   └── detector.py             # YOLOv8 inference wrapper
├── tracking/
│   └── tracker.py              # DeepSORT & Centroid trackers
├── analytics/
│   └── stats_collector.py      # Gathers FPS and hardware metrics
├── events/
│   └── event_logger.py         # Manages stateful detection logs
├── recordings/
│   └── recorder.py             # Video recording utility
├── snapshots/
│   └── snapshot_manager.py     # Image capture and gallery logic
├── utils/
│   ├── camera.py               # Asynchronous video capture threading
│   ├── drawing.py              # OpenCV drawing overlays (bounding boxes, HUDs)
│   └── fps_counter.py          # FPS sliding window average
└── ui/
    ├── app_window.py           # Core application window & pipeline loop
    ├── components.py           # Reusable CustomTkinter UI widgets
    ├── live_feed_page.py       # Main video feed & detection history UI
    ├── analytics_page.py       # Matplotlib charts for hardware & detections
    ├── recordings_page.py      # Video file manager
    ├── snapshots_page.py       # Image gallery manager
    ├── settings_page.py        # System configuration page
    └── about_page.py           # App metadata and active model specs
```

---

## 🚀 Installation & Setup

### Prerequisites
*   Python 3.11 or higher
*   A webcam (for live feed) or video files (`.mp4`, `.avi`, etc.) for upload.

### 1. Clone the Repository
```bash
git clone https://github.com/harshitanagpal05/CodeAlpha_AI_Surveillance_Dashboard.git
cd "CodeAlpha_AI_Surveillance_Dashboard/object detection model/ObjectDetectionAI"
```

### 2. Create a Virtual Environment (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Note: If you run into issues with tkinter on Linux, ensure you install it via your package manager: `sudo apt install python3-tk`)*

---

## 💻 Usage

Run the dashboard using the main `app.py` script:

```bash
python app.py
```

### Using the Dashboard

1.  **Live Feed**: Navigate to the "Live Feed" tab. Click **Start Camera** to use your webcam, or **Upload Video** to process a saved file.
2.  **Detection History**: Watch the table at the bottom populate as objects enter the frame.
3.  **Highlighting**: Click any row in the Detection History table to illuminate that object in the video feed.
4.  **Settings**: Adjust Confidence and IoU thresholds dynamically from the sidebar or the dedicated Settings page. Switch between YOLO models on the fly!
5.  **Record & Capture**: Use the "Start Recording" or "Snapshot" buttons to save interesting events. View them later in the Recordings and Snapshots tabs.

---

## 🛠 Built With

*   [YOLOv8 by Ultralytics](https://github.com/ultralytics/ultralytics) - Object Detection Engine
*   [DeepSORT Realtime](https://github.com/levan92/deep_sort_realtime) - Object Tracking
*   [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern GUI framework
*   [OpenCV](https://opencv.org/) - Computer Vision & Video processing
*   [Matplotlib](https://matplotlib.org/) - Data visualization

---

## 📄 License

This project is open-source and available for educational and personal use.
