"""
live_feed_page.py — Main Live Video & Detection Page
======================================================
Contains the video canvas, top toolbar, detection controls sidebar,
and a live Detection History table.
"""

import cv2
import queue
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, Any, Optional

import customtkinter as ctk
from PIL import Image

from ui.components import ToggleRow, SliderRow
from settings import AVAILABLE_MODELS


class LiveFeedPage(ctk.CTkFrame):
    """The main view displaying live video, controls, and detection history."""

    def __init__(self, master, app_state: Dict[str, Any], **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app_state = app_state
        
        # Pull references to shared objects
        self.detector = app_state["detector"]
        self.tracker = app_state["tracker"]
        self.recorder = app_state["recorder"]
        self.snapshot_mgr = app_state["snapshot_mgr"]
        self.events = app_state["events"]
        
        # Build Layout
        self._build_toolbar()
        
        # Upper Split: Video Area (Left) and Sidebar (Right)
        self.upper_split = ctk.CTkFrame(self, fg_color="transparent")
        self.upper_split.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        
        self._build_sidebar()
        self._build_video_area()
        
        # Lower Split: Detection History
        self._build_history_panel()
        
        # Register for frame updates
        self.app_state["on_frame_update"].append(self._on_frame)

    def destroy(self):
        # Unregister from updates before destroying
        if self._on_frame in self.app_state["on_frame_update"]:
            self.app_state["on_frame_update"].remove(self._on_frame)
        super().destroy()

    def _build_toolbar(self):
        toolbar = ctk.CTkFrame(self, height=50)
        toolbar.pack(fill="x", padx=10, pady=(10, 0))
        
        # Controls
        btn_start = ctk.CTkButton(
            toolbar, text="▶ Start Camera", width=120,
            command=self.app_state["start_camera"]
        )
        btn_start.pack(side="left", padx=5, pady=10)
        
        btn_stop = ctk.CTkButton(
            toolbar, text="⏹ Stop", width=80, fg_color="#FF1744", hover_color="#D50000",
            command=self.app_state["stop_pipeline"]
        )
        btn_stop.pack(side="left", padx=5, pady=10)
        
        btn_upload = ctk.CTkButton(
            toolbar, text="📂 Upload Video", width=120, fg_color="transparent",
            border_width=1, command=self._upload_video
        )
        btn_upload.pack(side="left", padx=5, pady=10)
        
        btn_snap = ctk.CTkButton(
            toolbar, text="📸 Snapshot", width=100, fg_color="transparent",
            border_width=1, command=self._take_snapshot
        )
        btn_snap.pack(side="left", padx=5, pady=10)
        
        # Camera Selector
        lbl_cam = ctk.CTkLabel(toolbar, text="Camera:", font=ctk.CTkFont(weight="bold"))
        lbl_cam.pack(side="left", padx=(20, 5))
        
        self.cam_var = ctk.StringVar(value="0")
        cam_menu = ctk.CTkOptionMenu(
            toolbar, variable=self.cam_var,
            values=["0", "1", "2"], width=80,
            command=self._on_cam_changed
        )
        cam_menu.pack(side="left", pady=10)

        # Status
        self.lbl_status = ctk.CTkLabel(toolbar, text="● Disconnected", text_color="gray50", font=ctk.CTkFont(weight="bold"))
        self.lbl_status.pack(side="right", padx=15)

    def _build_video_area(self):
        video_container = ctk.CTkFrame(self.upper_split)
        video_container.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.video_canvas = ctk.CTkCanvas(video_container, bg="black", highlightthickness=0)
        self.video_canvas.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Bind click to deselect
        self.video_canvas.bind("<Button-1>", lambda e: self.app_state["ui_vars"]["selected_track_id"].set(-1))
        
        # Standby text
        self.standby_text = self.video_canvas.create_text(
            100, 100, text="🛡️ SURVEILLANCE STANDBY", fill="#8A99AD",
            font=("Helvetica", 16, "bold"), anchor="center"
        )
        self.video_canvas.bind("<Configure>", self._center_standby)
        self.photo = None

    def _center_standby(self, event):
        self.video_canvas.coords(self.standby_text, event.width / 2, event.height / 2)

    def _build_sidebar(self):
        sidebar = ctk.CTkScrollableFrame(self.upper_split, width=280)
        sidebar.pack(side="right", fill="y")
        
        ctk.CTkLabel(sidebar, text="Detection Controls", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(5, 15))
        
        # Toggles
        ToggleRow(sidebar, "Enable Detection", self.app_state["ui_vars"]["enable_detection"]).pack(fill="x", pady=5)
        ToggleRow(sidebar, "Enable Tracking", self.app_state["ui_vars"]["enable_tracking"]).pack(fill="x", pady=5)
        ToggleRow(sidebar, "Show Labels", self.app_state["ui_vars"]["show_labels"]).pack(fill="x", pady=5)
        ToggleRow(sidebar, "Show Confidence", self.app_state["ui_vars"]["show_conf"]).pack(fill="x", pady=5)
        ToggleRow(sidebar, "Show FPS", self.app_state["ui_vars"]["show_fps"]).pack(fill="x", pady=5)
        ToggleRow(sidebar, "Show Trails", self.app_state["ui_vars"]["show_trails"]).pack(fill="x", pady=5)
        
        ToggleRow(
            sidebar, "Save Recording", self.app_state["ui_vars"]["save_rec"],
            command=self._toggle_recording
        ).pack(fill="x", pady=(5, 15))
        
        # Model Selector
        ctk.CTkLabel(sidebar, text="YOLO Model", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=5)
        self.model_var = ctk.StringVar(value=self.app_state["ui_vars"]["model_name"].get())
        model_menu = ctk.CTkOptionMenu(
            sidebar, variable=self.model_var,
            values=list(AVAILABLE_MODELS.keys()),
            command=self._on_model_changed
        )
        model_menu.pack(fill="x", padx=5, pady=(0, 15))
        
        # Sliders
        SliderRow(
            sidebar, "Confidence", self.app_state["ui_vars"]["conf_thresh"],
            from_=10, to=95, command=self._on_conf_changed, value_format="{v:.0f}%"
        ).pack(fill="x", pady=5)
        
        SliderRow(
            sidebar, "IoU Threshold", self.app_state["ui_vars"]["iou_thresh"],
            from_=10, to=95, command=self._on_iou_changed, value_format="{v:.0f}%"
        ).pack(fill="x", pady=5)
        
        # Quick Actions
        ctk.CTkFrame(sidebar, height=2, fg_color="gray50").pack(fill="x", pady=15, padx=10)
        
        self.btn_rec = ctk.CTkButton(
            sidebar, text="● Start Recording",
            command=self._toggle_recording_manual
        )
        self.btn_rec.pack(fill="x", padx=10, pady=5)
        
        # Small stats summary at bottom
        self.lbl_fps_stat = ctk.CTkLabel(sidebar, text="FPS: --", font=ctk.CTkFont(size=11))
        self.lbl_fps_stat.pack(pady=(15, 0))

    def _build_history_panel(self):
        panel = ctk.CTkFrame(self, height=220)
        panel.pack(fill="x", padx=10, pady=10)
        panel.pack_propagate(False) # Keep height fixed
        
        # History Toolbar
        hist_toolbar = ctk.CTkFrame(panel, fg_color="transparent")
        hist_toolbar.pack(fill="x", padx=10, pady=5)
        
        lbl_hist = ctk.CTkLabel(hist_toolbar, text="Detection History", font=ctk.CTkFont(weight="bold"))
        lbl_hist.pack(side="left")
        
        self.lbl_counters = ctk.CTkLabel(hist_toolbar, text="Total: 0", font=ctk.CTkFont(size=12), text_color="#7C6FF7")
        self.lbl_counters.pack(side="left", padx=20)
        
        # Search & Filters
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self._refresh_history())
        ctk.CTkEntry(hist_toolbar, placeholder_text="Search...", textvariable=self.search_var, width=150, height=28).pack(side="left", padx=5)
        
        self.class_filter_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(
            hist_toolbar, variable=self.class_filter_var,
            values=["All", "Person", "Car", "Bicycle", "Motorcycle", "Dog", "Cat", "Bottle"],
            command=lambda _: self._refresh_history(),
            width=100, height=28
        ).pack(side="left", padx=5)
        
        # Actions
        ctk.CTkButton(hist_toolbar, text="Clear", width=60, height=28, fg_color="#FF1744", hover_color="#D50000", command=self._clear_history).pack(side="right", padx=5)
        
        btn_export = ctk.CTkOptionMenu(
            hist_toolbar, values=["Export CSV", "Export JSON"], width=110, height=28,
            command=self._export_history, button_color="#1F6AA5", fg_color="#1F6AA5"
        )
        btn_export.pack(side="right", padx=5)
        btn_export.set("Export...")
        
        # Treeview (Table)
        table_frame = ctk.CTkFrame(panel, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#141B2D", foreground="#E0E6ED", fieldbackground="#141B2D", borderwidth=0, rowheight=25)
        style.map('Treeview', background=[('selected', '#2E3D68')])
        style.configure("Treeview.Heading", background="#1F2943", foreground="#E0E6ED", font=('Helvetica', 10, 'bold'))
        
        columns = ("first_seen", "last_seen", "class", "track_id", "confidence", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree.heading("first_seen", text="First Seen")
        self.tree.heading("last_seen", text="Last Seen")
        self.tree.heading("class", text="Class")
        self.tree.heading("track_id", text="Track ID")
        self.tree.heading("confidence", text="Confidence")
        self.tree.heading("status", text="Status")
        
        self.tree.column("first_seen", width=100)
        self.tree.column("last_seen", width=100)
        self.tree.column("class", width=120)
        self.tree.column("track_id", width=80)
        self.tree.column("confidence", width=80)
        self.tree.column("status", width=80)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self._on_history_select)

    # --- Actions & Callbacks ---
    def _upload_video(self):
        path = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv"), ("All Files", "*.*")]
        )
        if path:
            self.app_state["start_video"](path)

    def _take_snapshot(self):
        frame = self.app_state["current_frame"]
        if frame is not None:
            self.snapshot_mgr.take_snapshot(frame)
        else:
            messagebox.showwarning("Snapshot Failed", "No active video stream.")

    def _on_cam_changed(self, choice: str):
        self.app_state["camera_index"] = int(choice)
        if self.app_state["is_running"] and self.app_state["source_type"] == "camera":
            self.app_state["start_camera"]()

    def _on_model_changed(self, choice: str):
        self.app_state["ui_vars"]["model_name"].set(choice)
        model_path = f"models/{AVAILABLE_MODELS[choice]}"
        try:
            self.detector.load_model(model_path)
            messagebox.showinfo("Model Switched", f"Successfully loaded {choice}")
        except Exception as e:
            messagebox.showerror("Model Error", f"Failed to load model:\n{e}")

    def _on_conf_changed(self, val: float):
        self.detector.set_confidence(val / 100.0)

    def _on_iou_changed(self, val: float):
        self.detector.set_iou(val / 100.0)

    def _toggle_recording(self):
        if self.app_state["ui_vars"]["save_rec"].get():
            self._start_recording()
        else:
            self._stop_recording()

    def _toggle_recording_manual(self):
        if self.recorder.is_recording:
            self.app_state["ui_vars"]["save_rec"].set(False)
            self._stop_recording()
        else:
            self.app_state["ui_vars"]["save_rec"].set(True)
            self._start_recording()

    def _start_recording(self):
        frame = self.app_state["current_frame"]
        if frame is not None:
            h, w = frame.shape[:2]
            self.recorder.start(w, h)
            self.btn_rec.configure(text="⏹ Stop Recording", fg_color="#FF1744", hover_color="#D50000")
        else:
            self.app_state["ui_vars"]["save_rec"].set(False)
            messagebox.showwarning("Recording Failed", "No active video stream to record.")

    def _stop_recording(self):
        if self.recorder.is_recording:
            path = self.recorder.stop()
            self.btn_rec.configure(text="● Start Recording", fg_color=["#3B8ED0", "#1F6AA5"])
            if path:
                messagebox.showinfo("Recording Saved", f"Saved to:\n{path}")

    # --- History Handling ---
    def _refresh_history(self):
        query = self.search_var.get()
        filter_cls = self.class_filter_var.get()
        
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Get and filter events
        events = self.events.search(query, filter_cls)
        
        for e in events:
            # Color coding for status
            tags = ()
            if e["status"] == "Visible": tags = ("visible",)
            elif e["status"] == "Exited": tags = ("exited",)
            
            self.tree.insert("", "end", values=(
                e["first_seen"], e["last_seen"], e["class"].capitalize(), 
                e["track_id"], f"{float(e['confidence']):.0%}", e["status"]
            ), tags=tags)
            
        self.tree.tag_configure("visible", foreground="#00E676")
        self.tree.tag_configure("exited", foreground="#8A99AD")

    def _update_counters(self):
        counts = self.events.get_class_counts()
        total = self.events.get_total_detections()
        
        parts = []
        for cls_name, count in counts.items():
            parts.append(f"{cls_name}: {count}")
            
        if not parts:
            text = f"Total: {total}"
        else:
            text = f"{' | '.join(parts)}  |  Total: {total}"
            
        self.lbl_counters.configure(text=text)

    def _clear_history(self):
        if messagebox.askyesno("Clear", "Clear all detection history?"):
            self.events.clear()
            self._refresh_history()
            self._update_counters()

    def _export_history(self, format_choice: str):
        if format_choice == "Export CSV":
            path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="history.csv")
            if path and self.events.export_csv(path):
                messagebox.showinfo("Export", f"CSV saved to {path}")
        elif format_choice == "Export JSON":
            path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")], initialfile="history.json")
            if path and self.events.export_json(path):
                messagebox.showinfo("Export", f"JSON saved to {path}")

    def _on_history_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            vals = item["values"]
            if len(vals) > 3:
                track_id_str = vals[3]
                try:
                    self.app_state["ui_vars"]["selected_track_id"].set(int(track_id_str))
                except ValueError:
                    self.app_state["ui_vars"]["selected_track_id"].set(-1)

    # --- Render Loop ---
    def _on_frame(self, frame_data: dict):
        is_running = self.app_state["is_running"]
        if is_running:
            self.lbl_status.configure(text="● Connected", text_color="#00E676")
            self.video_canvas.itemconfigure(self.standby_text, state="hidden")
        else:
            self.lbl_status.configure(text="● Disconnected", text_color="gray50")
            self.video_canvas.itemconfigure(self.standby_text, state="normal")
            self.video_canvas.delete("video")
            return

        frame = frame_data.get("frame")
        if frame is not None:
            try:
                cw = self.video_canvas.winfo_width()
                ch = self.video_canvas.winfo_height()
                if cw > 20 and ch > 20:
                    fh, fw = frame.shape[:2]
                    sc = min(cw / fw, ch / fh)
                    nw, nh = int(fw * sc), int(fh * sc)
                    
                    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
                    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                    pil = Image.fromarray(rgb)
                    
                    import customtkinter as ctk
                    from PIL import ImageTk
                    self.photo = ImageTk.PhotoImage(image=pil)
                    
                    self.video_canvas.delete("video")
                    xo = (cw - nw) // 2
                    yo = (ch - nh) // 2
                    self.video_canvas.create_image(xo, yo, image=self.photo, anchor="nw", tags="video")
            except Exception:
                pass

        # Update stats & history (throttled visually to avoid UI lag, but we update the tree periodically)
        self.lbl_fps_stat.configure(text=f"FPS: {frame_data.get('fps', 0):.1f}")
        
        # Simple throttle for the treeview refresh to avoid massive UI overhead (refresh ~1 time a sec)
        if getattr(self, "_last_refresh", 0) + 1.0 < time.time():
            self._refresh_history()
            self._update_counters()
            self._last_refresh = time.time()
