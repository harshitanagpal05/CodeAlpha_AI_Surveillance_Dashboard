"""
analytics_page.py — Analytics & Performance Dashboard
=======================================================
Displays detection statistics, hardware usage, and historical charts.
"""

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

from ui.components import StatusCard


class AnalyticsPage(ctk.CTkFrame):
    def __init__(self, master, app_state: dict, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app_state = app_state
        self.stats = app_state["stats"]
        
        # Header
        lbl_title = ctk.CTkLabel(self, text="📊 Analytics & Performance", font=ctk.CTkFont(size=24, weight="bold"))
        lbl_title.pack(anchor="w", padx=20, pady=(20, 10))
        
        # Top row: Stats Cards
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=10, pady=10)
        
        self.card_fps = StatusCard(self.cards_frame, "Avg FPS", "0.0")
        self.card_fps.pack(side="left", fill="x", expand=True, padx=10)
        
        self.card_inf = StatusCard(self.cards_frame, "Avg Inference", "0.0 ms")
        self.card_inf.pack(side="left", fill="x", expand=True, padx=10)
        
        self.card_total = StatusCard(self.cards_frame, "Total Frames", "0")
        self.card_total.pack(side="left", fill="x", expand=True, padx=10)
        
        self.card_cpu = StatusCard(self.cards_frame, "CPU Usage", "0%")
        self.card_cpu.pack(side="left", fill="x", expand=True, padx=10)
        
        # Bottom area: Charts
        self.charts_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.charts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self._build_charts()
        
        # Start update loop
        self.update_interval_ms = 1000
        self.after(self.update_interval_ms, self._update_stats)

    def _build_charts(self):
        # Matplotlib Figure
        self.fig = Figure(figsize=(10, 4), dpi=100, facecolor="#141B2D")
        
        # Adjust text color for dark theme
        import matplotlib as mpl
        mpl.rcParams['text.color'] = '#E0E6ED'
        mpl.rcParams['axes.labelcolor'] = '#8A99AD'
        mpl.rcParams['xtick.color'] = '#8A99AD'
        mpl.rcParams['ytick.color'] = '#8A99AD'
        
        self.ax_fps = self.fig.add_subplot(121, facecolor="#1F2943")
        self.ax_fps.set_title("FPS History")
        
        self.ax_classes = self.fig.add_subplot(122, facecolor="#1F2943")
        self.ax_classes.set_title("Current Object Classes")
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.charts_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def _update_stats(self):
        summary = self.stats.get_summary()
        
        # Update cards
        self.card_fps.set_value(f"{summary['fps']:.1f}")
        self.card_inf.set_value(f"{summary['inference_ms']:.1f} ms")
        self.card_total.set_value(str(summary['total_frames']))
        self.card_cpu.set_value(f"{summary['cpu_percent']:.1f}%")
        
        # Update charts
        self.ax_fps.clear()
        self.ax_fps.set_title("FPS History")
        fps_hist = summary["fps_history"]
        if fps_hist:
            self.ax_fps.plot(fps_hist, color="#7C6FF7", linewidth=2)
            self.ax_fps.fill_between(range(len(fps_hist)), fps_hist, color="#7C6FF7", alpha=0.3)
        self.ax_fps.set_ylim(bottom=0)
        self.ax_fps.grid(True, linestyle="--", alpha=0.3)
            
        self.ax_classes.clear()
        self.ax_classes.set_title("Current Object Classes")
        classes = summary["class_counts"]
        if classes:
            names = list(classes.keys())
            counts = list(classes.values())
            # Simple bar chart
            bars = self.ax_classes.bar(names, counts, color="#00E676")
            self.ax_classes.tick_params(axis='x', rotation=45)
        else:
            self.ax_classes.text(0.5, 0.5, "No objects detected", ha='center', va='center', transform=self.ax_classes.transAxes)
            
        self.fig.tight_layout()
        self.canvas.draw()
        
        # Schedule next update
        if self.winfo_exists():
            self.after(self.update_interval_ms, self._update_stats)
