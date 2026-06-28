"""
app_window.py — Main Application Window & Pipeline Thread
===========================================================
Hosts the sidebar navigation, page switching, and the background 
processing thread for video capture and inference.
"""

import threading
import queue
import time
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox

import cv2

from detection.detector import ObjectDetector
from tracking.tracker import ObjectTracker
from analytics.stats_collector import StatsCollector
from events.event_logger import EventLogger
from recordings.recorder import VideoRecorder
from snapshots.snapshot_manager import SnapshotManager
from utils.camera import CameraReader
from utils.fps_counter import FPSCounter
from utils.drawing import draw_detections, draw_hud_counters, draw_trajectories, draw_fps, draw_roi, filter_by_roi
from settings import AVAILABLE_MODELS, DEFAULT_MODEL

from ui.components import SidebarButton
from ui.live_feed_page import LiveFeedPage
from ui.analytics_page import AnalyticsPage
from ui.recordings_page import RecordingsPage
from ui.snapshots_page import SnapshotsPage
from ui.settings_page import SettingsPage
from ui.about_page import AboutPage


class AppWindow(ctk.CTk):
    """Main Application Window."""

    def __init__(self):
        super().__init__()

        self.title("AI Surveillance Dashboard")
        self.geometry("1360x850")
        self.minsize(1024, 768)

        # -------------------------------------------------------------
        # Core Engine Initialization
        # -------------------------------------------------------------
        self.detector = ObjectDetector(model_path=f"models/{AVAILABLE_MODELS[DEFAULT_MODEL]}", confidence=0.50)
        self.tracker = ObjectTracker()
        self.stats = StatsCollector()
        self.events = EventLogger()
        self.recorder = VideoRecorder()
        self.snapshot_mgr = SnapshotManager()
        
        self.camera: CameraReader = None
        self.fps_counter = FPSCounter()

        # Threading state
        self.is_running = False
        self.pipeline_thread = None
        self.frame_queue = queue.Queue(maxsize=2)
        
        # -------------------------------------------------------------
        # Shared Application State (passed to pages)
        # -------------------------------------------------------------
        self.app_state = {
            # Engines
            "detector": self.detector,
            "tracker": self.tracker,
            "stats": self.stats,
            "events": self.events,
            "recorder": self.recorder,
            "snapshot_mgr": self.snapshot_mgr,
            
            # State
            "is_running": False,
            "source_type": None,  # "camera" or "video"
            "camera_index": 0,
            "current_frame": None,
            
            # UI Variables
            "ui_vars": {
                "enable_detection": ctk.BooleanVar(value=True),
                "enable_tracking": ctk.BooleanVar(value=True),
                "show_labels": ctk.BooleanVar(value=True),
                "show_conf": ctk.BooleanVar(value=True),
                "show_fps": ctk.BooleanVar(value=True),
                "show_trails": ctk.BooleanVar(value=True),
                "save_rec": ctk.BooleanVar(value=False),
                "conf_thresh": ctk.IntVar(value=50),
                "iou_thresh": ctk.IntVar(value=45),
                "model_name": ctk.StringVar(value=DEFAULT_MODEL),
                "roi": None,
                "class_filters": set(),
                "selected_track_id": ctk.IntVar(value=-1),
            },
            
            # Callbacks
            "start_camera": self.start_camera,
            "start_video": self.start_video,
            "stop_pipeline": self.stop_pipeline,
            "on_frame_update": [], # List of callbacks to call with new frames
        }

        # -------------------------------------------------------------
        # Build UI Layout
        # -------------------------------------------------------------
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self._build_sidebar()
        
        # Main content area
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        
        self.current_page = None
        self.pages = {
            "Live Feed": LiveFeedPage,
            "Analytics": AnalyticsPage,
            "Recordings": RecordingsPage,
            "Snapshots": SnapshotsPage,
            "Settings": SettingsPage,
            "About": AboutPage,
        }
        
        # Start UI render loop
        self.after(33, self._ui_render_loop)
        
        # Start on Live Feed
        self.navigate("Live Feed")

    def _build_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)

        # Logo
        logo_lbl = ctk.CTkLabel(
            self.sidebar_frame, text="🛡️ AI Surveillance", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        logo_lbl.grid(row=0, column=0, padx=20, pady=(20, 30))

        # Nav Buttons
        nav_items = [
            ("📺", "Live Feed"),
            ("📊", "Analytics"),
            ("📼", "Recordings"),
            ("📸", "Snapshots"),
            ("⚙️", "Settings"),
            ("ℹ️", "About")
        ]
        
        self.nav_buttons = {}
        for i, (icon, name) in enumerate(nav_items, start=1):
            btn = SidebarButton(
                self.sidebar_frame, icon=icon, text=name,
                command=lambda n=name: self.navigate(n)
            )
            btn.grid(row=i, column=0, sticky="ew")
            self.nav_buttons[name] = btn

    def navigate(self, page_name: str):
        """Switch the main content page."""
        # Update button highlights
        for name, btn in self.nav_buttons.items():
            btn.set_active(name == page_name)
            
        # Destroy current page
        if self.current_page:
            self.current_page.destroy()
            
        # Create new page
        page_class = self.pages[page_name]
        self.current_page = page_class(self.content_frame, self.app_state)
        self.current_page.pack(fill="both", expand=True)

    # -------------------------------------------------------------
    # Pipeline Management
    # -------------------------------------------------------------
    def start_camera(self):
        self.stop_pipeline()
        self.app_state["source_type"] = "camera"
        self._start_pipeline(self.app_state["camera_index"])

    def start_video(self, path: str):
        self.stop_pipeline()
        self.app_state["source_type"] = "video"
        self._start_pipeline(path)

    def _start_pipeline(self, source):
        self.camera = CameraReader(source=source)
        if not self.camera.start() or not self.camera.is_opened():
            messagebox.showerror("Capture Error", f"Failed to open source: {source}")
            return
            
        self.tracker.reset()
        self.stats.reset()
        self.fps_counter.reset()
        
        self.is_running = True
        self.app_state["is_running"] = True
        
        self.pipeline_thread = threading.Thread(target=self._pipeline_loop, daemon=True)
        self.pipeline_thread.start()

    def stop_pipeline(self):
        self.is_running = False
        self.app_state["is_running"] = False
        
        if self.camera:
            self.camera.stop()
            self.camera = None
            
        if self.pipeline_thread and self.pipeline_thread.is_alive():
            self.pipeline_thread.join(timeout=2.0)
            
        if self.recorder.is_recording:
            self.recorder.stop()
            self.app_state["ui_vars"]["save_rec"].set(False)
            
        # Flush queue
        while not self.frame_queue.empty():
            try:
                self.frame_queue.get_nowait()
            except queue.Empty:
                break
                
        self.app_state["current_frame"] = None

    def _pipeline_loop(self):
        """Background thread for grabbing frames and running inference."""
        INFER_WIDTH = 640
        
        while self.is_running:
            if self.camera is None or not self.camera.is_opened():
                break
                
            ret, frame = self.camera.read()
            if not ret or frame is None:
                if self.app_state["source_type"] == "video":
                    self.after(0, self.stop_pipeline)
                else:
                    time.sleep(0.02)
                continue
                
            t0 = time.perf_counter()
            
            # Downscale for inference
            h0, w0 = frame.shape[:2]
            scale = min(1.0, INFER_WIDTH / w0)
            if scale < 1.0:
                small = cv2.resize(frame, (int(w0 * scale), int(h0 * scale)), interpolation=cv2.INTER_LINEAR)
            else:
                small = frame
                
            display_objs = []
            if self.app_state["ui_vars"]["enable_detection"].get():
                detections = self.detector.detect(small)
                
                # Scale boxes back
                if scale < 1.0:
                    inv = 1.0 / scale
                    for det in detections:
                        det.bbox = (det.bbox.astype(float) * inv).astype(int)
                        
                # Tracking
                if self.app_state["ui_vars"]["enable_tracking"].get():
                    display_objs = self.tracker.update(detections, frame)
                    
                    # Log events
                    for obj in display_objs:
                        if hasattr(obj, "track_id"):
                            self.events.log_detection(obj.class_name, obj.track_id, obj.confidence, tuple(obj.bbox), True)
                else:
                    display_objs = filter_by_roi(detections, None)
                    for obj in display_objs:
                        self.events.log_detection(obj.class_name, None, obj.confidence, tuple(obj.bbox), False)
                        
                # Update event logger with active IDs so it can mark vanished objects as Exited
                active_ids = {obj.track_id for obj in display_objs if hasattr(obj, "track_id")}
                self.events.update_active_ids(active_ids)
                        
            proc_ms = (time.perf_counter() - t0) * 1000
            fps = self.fps_counter.tick()
            
            self.stats.record_frame(display_objs, fps, proc_ms)
            
            # Draw Annotations
            out = frame.copy()
            
            # Get selected ID safely
            sel_id = self.app_state["ui_vars"]["selected_track_id"].get()
            if sel_id < 0: sel_id = None
            
            out = draw_detections(
                out, display_objs,
                show_labels=self.app_state["ui_vars"]["show_labels"].get(),
                show_confidence=self.app_state["ui_vars"]["show_conf"].get(),
                selected_track_id=sel_id
            )
            
            out = draw_hud_counters(out, display_objs)
            
            if self.app_state["ui_vars"]["show_trails"].get() and self.app_state["ui_vars"]["enable_tracking"].get():
                out = draw_trajectories(out, self.tracker.trajectories, display_objs)
                
            if self.app_state["ui_vars"]["show_fps"].get():
                out = draw_fps(out, fps)
                
            if self.recorder.is_recording:
                self.recorder.write(out)
                
            self.app_state["current_frame"] = out
            
            # Push to queue
            try:
                self.frame_queue.put_nowait({"frame": out, "fps": fps, "proc_ms": proc_ms, "objects": display_objs})
            except queue.Full:
                try:
                    self.frame_queue.get_nowait()
                    self.frame_queue.put_nowait({"frame": out, "fps": fps, "proc_ms": proc_ms, "objects": display_objs})
                except queue.Empty:
                    pass
                except queue.Full:
                    pass

    def _ui_render_loop(self):
        """Main thread loop to update UI with latest frames."""
        latest = None
        while True:
            try:
                latest = self.frame_queue.get_nowait()
            except queue.Empty:
                break
                
        if latest is not None or not self.is_running:
            # Notify registered callbacks (pages)
            for callback in self.app_state["on_frame_update"]:
                try:
                    callback(latest if latest else {})
                except Exception as e:
                    import logging
                    logging.getLogger(__name__).error(f"UI Callback error: {e}")
                    
        self.after(33, self._ui_render_loop)
