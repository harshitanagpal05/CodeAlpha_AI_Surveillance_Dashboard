# 🎯 AI Object Detection & Tracking

A production-quality, real-time object detection and tracking desktop application built with **Python**, **YOLOv8**, **DeepSORT**, and **Tkinter**.

![Python](https://img.shields.io/badge/Python-3.11+-3776ab?logo=python&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-00FFFF?logo=yolo)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-5C3EE8?logo=opencv)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

### Core
| Feature | Description |
|---------|-------------|
| 🎥 Real-time Detection | YOLOv8 Nano for fast, accurate object detection on 80 COCO classes |
| 🔄 Multi-Object Tracking | DeepSORT assigns persistent IDs across frames (`Person #4`, `Car #2`) |
| 🖥️ Modern GUI | Dark/Light themed Tkinter interface with live controls |
| 📊 Statistics Panel | FPS, frame count, processing time, object counters |
| 💾 Video Recording | Save annotated output to `outputs/` folder |
| 📸 Screenshots | One-click screenshot capture |

### Bonus
| Feature | Description |
|---------|-------------|
| 🛤️ Trajectory Trails | Visualise object movement paths |
| 👤 People Counter | Real-time person count |
| 🚗 Vehicle Counter | Real-time vehicle count |
| 🔲 Region of Interest | Draw an ROI on the video to filter detections |
| ➖ Line Crossing Counter | Count objects crossing a virtual line |
| 🏷️ Toggle Labels | Show/hide labels and confidence scores |
| 🌙 Dark/Light Mode | Switch between themes |
| ⛶ Fullscreen | Toggle fullscreen mode |

---

## 🏗️ Project Architecture

```
ObjectDetectionAI/
│
├── app.py              # Entry point — dependency check, logging, main loop
├── detector.py         # YOLOv8 detection engine
├── tracker.py          # DeepSORT tracker (+ centroid fallback)
├── gui.py              # Tkinter GUI — all controls, stats, rendering
├── utils.py            # Drawing, FPS counter, video I/O, ROI, line counter
│
├── requirements.txt    # Python dependencies
├── README.md           # This file
│
├── models/             # YOLOv8n.pt (auto-downloaded on first run)
├── assets/             # UI assets and images
├── outputs/            # Saved recordings and screenshots
└── videos/             # Input video files (place your .mp4 files here)
```

### Module Overview

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   app.py    │────▶│   gui.py     │────▶│  detector.py │
│  (entry)    │     │  (Tkinter)   │     │  (YOLOv8)    │
└─────────────┘     │              │     └──────────────┘
                    │              │────▶┌──────────────┐
                    │              │     │  tracker.py  │
                    │              │     │  (DeepSORT)  │
                    │              │     └──────────────┘
                    │              │────▶┌──────────────┐
                    │              │     │  utils.py    │
                    └──────────────┘     │  (helpers)   │
                                        └──────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+**
- **Webcam** (for live detection) or a video file

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-username/ObjectDetectionAI.git
cd ObjectDetectionAI

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

> **Note:** The YOLOv8n model (~6 MB) will be auto-downloaded into `models/` on first launch.

---

## 🎮 Usage

### Starting Detection

1. **Webcam:** Click `▶ Start Webcam` to begin live detection.
2. **Video File:** Click `📂 Upload Video` to select a `.mp4`, `.avi`, or `.mov` file.

### Controls

| Button | Action |
|--------|--------|
| ▶ Start Webcam | Begin live webcam detection |
| 📂 Upload Video | Open a video file for detection |
| ⏹ Stop Detection | Stop the current source |
| 💾 Save Output | Start/stop recording annotated video |
| 📸 Screenshot | Save the current frame as PNG |
| 🔄 Reset Tracker | Clear tracking IDs and counters |
| ❌ Exit | Close the application |

### Display Options

- **Confidence Slider** — adjust the detection threshold (10%–95%)
- **Show Labels** — toggle class names and track IDs
- **Show Confidence** — toggle confidence percentages
- **Show Trajectories** — toggle movement trails
- **Stats Overlay** — show stats directly on the video
- **Toggle Theme** — switch between dark and light mode
- **Fullscreen** — toggle fullscreen mode

### Region of Interest (ROI)

1. Click `🔲 Set ROI` in the control panel.
2. Click and drag on the video canvas to draw a rectangle.
3. Only objects inside the ROI will be displayed.
4. Click `Clear ROI` to remove it.

---

## 🔍 Detection Classes

The application detects all **80 COCO classes**, including:

| Category | Classes |
|----------|---------|
| **People** | person |
| **Vehicles** | bicycle, car, motorcycle, bus, train, truck, boat |
| **Animals** | bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe |
| **Indoor** | chair, couch, bed, dining table, toilet, tv, laptop, keyboard, cell phone |
| **Food** | banana, apple, sandwich, orange, pizza, donut, cake |
| **Accessories** | backpack, umbrella, handbag, tie, suitcase |
| **Sports** | frisbee, skis, snowboard, sports ball, kite, baseball bat |
| **Kitchen** | bottle, wine glass, cup, fork, knife, spoon, bowl |

---

## ⚡ Performance

| Metric | Value |
|--------|-------|
| Model | YOLOv8n (Nano) — ~6 MB |
| CPU FPS | 20–30+ FPS (depends on hardware) |
| GPU FPS | 60+ FPS (with CUDA) |
| Resolution | Adapts to source resolution |
| Threading | Dedicated capture thread for smooth UI |

### Performance Tips

- Use **YOLOv8n** (nano) for best CPU performance
- Increase the confidence threshold to reduce false positives
- Use ROI to limit the detection area
- Close other applications to free CPU resources
- For GPU acceleration, install PyTorch with CUDA support

---

## 🛠️ Configuration

### Confidence Threshold
Adjust via the slider in the GUI (10%–95%) or programmatically:
```python
detector.set_confidence(0.5)  # 50% threshold
```

### Model Swap
Replace `yolov8n.pt` with any other YOLOv8 variant:
```python
detector = ObjectDetector(model_path="models/yolov8s.pt")  # Small
detector = ObjectDetector(model_path="models/yolov8m.pt")  # Medium
```

---

## 🗺️ Future Improvements

- [ ] Object speed estimation (pixels/frame → km/h with calibration)
- [ ] Heatmap overlay for high-traffic areas
- [ ] Custom model training support (YOLO fine-tuning)
- [ ] Database logging (SQLite) for detection events
- [ ] Alert system (email/sound when specific objects are detected)
- [ ] Multi-camera support
- [ ] RTSP/RTMP stream input
- [ ] Export detection data as JSON/CSV
- [ ] Web dashboard with Flask/FastAPI

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) — state-of-the-art object detection
- [Deep SORT Realtime](https://github.com/levan92/deep_sort_realtime) — real-time multi-object tracking
- [OpenCV](https://opencv.org/) — computer vision library
- [COCO Dataset](https://cocodataset.org/) — object detection benchmark
