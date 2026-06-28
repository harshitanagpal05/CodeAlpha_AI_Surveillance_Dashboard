"""
settings_page.py — System Configuration
=========================================
Global configuration for UI themes, models, and thresholds.
"""

import customtkinter as ctk
import tkinter.messagebox as messagebox
from settings import AVAILABLE_MODELS


class SettingsPage(ctk.CTkFrame):
    def __init__(self, master, app_state: dict, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app_state = app_state
        self.detector = app_state["detector"]
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        lbl_title = ctk.CTkLabel(header, text="⚙️ System Settings", font=ctk.CTkFont(size=24, weight="bold"))
        lbl_title.pack(side="left")

        # Two-column layout
        self.split = ctk.CTkFrame(self, fg_color="transparent")
        self.split.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.col1 = ctk.CTkFrame(self.split, fg_color="transparent")
        self.col1.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.col2 = ctk.CTkFrame(self.split, fg_color="transparent")
        self.col2.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self._build_detection_settings()
        self._build_ui_settings()

    def _build_detection_settings(self):
        card = ctk.CTkFrame(self.col1)
        card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(card, text="Detection & Tracking", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=15)
        
        # Model Selector
        row1 = ctk.CTkFrame(card, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(row1, text="YOLO Model", font=ctk.CTkFont(weight="bold")).pack(side="left")
        
        self.model_var = ctk.StringVar(value=self.app_state["ui_vars"]["model_name"].get())
        model_menu = ctk.CTkOptionMenu(
            row1, variable=self.model_var,
            values=list(AVAILABLE_MODELS.keys()),
            command=self._on_model_changed
        )
        model_menu.pack(side="right")
        
        # Confidence
        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(row2, text="Confidence Threshold", font=ctk.CTkFont(weight="bold")).pack(side="left")
        
        self.lbl_conf = ctk.CTkLabel(row2, text=f"{self.app_state['ui_vars']['conf_thresh'].get()}%", text_color="#7C6FF7", font=ctk.CTkFont(weight="bold"))
        self.lbl_conf.pack(side="right")
        
        slider_conf = ctk.CTkSlider(
            card, from_=10, to=95, variable=self.app_state["ui_vars"]["conf_thresh"],
            command=self._on_conf_changed
        )
        slider_conf.pack(fill="x", padx=15, pady=(0, 15))
        
        # IoU
        row3 = ctk.CTkFrame(card, fg_color="transparent")
        row3.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(row3, text="IoU Threshold (NMS)", font=ctk.CTkFont(weight="bold")).pack(side="left")
        
        self.lbl_iou = ctk.CTkLabel(row3, text=f"{self.app_state['ui_vars']['iou_thresh'].get()}%", text_color="#7C6FF7", font=ctk.CTkFont(weight="bold"))
        self.lbl_iou.pack(side="right")
        
        slider_iou = ctk.CTkSlider(
            card, from_=10, to=95, variable=self.app_state["ui_vars"]["iou_thresh"],
            command=self._on_iou_changed
        )
        slider_iou.pack(fill="x", padx=15, pady=(0, 20))

    def _build_ui_settings(self):
        card = ctk.CTkFrame(self.col2)
        card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(card, text="Interface", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=15)
        
        # Theme
        row1 = ctk.CTkFrame(card, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(row1, text="Appearance Mode", font=ctk.CTkFont(weight="bold")).pack(side="left")
        
        theme_menu = ctk.CTkOptionMenu(
            row1, values=["System", "Dark", "Light"],
            command=self._change_appearance_mode_event
        )
        theme_menu.pack(side="right")
        theme_menu.set(ctk.get_appearance_mode())
        
        # UI Scale
        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(row2, text="UI Scaling", font=ctk.CTkFont(weight="bold")).pack(side="left")
        
        scale_menu = ctk.CTkOptionMenu(
            row2, values=["80%", "90%", "100%", "110%", "120%"],
            command=self._change_scaling_event
        )
        scale_menu.pack(side="right")
        scale_menu.set("100%")
        
        ctk.CTkLabel(card, text="Note: UI scaling requires app restart for perfect rendering.", font=ctk.CTkFont(size=11), text_color="gray50").pack(anchor="w", padx=15, pady=(0, 15))

    def _on_model_changed(self, choice: str):
        self.app_state["ui_vars"]["model_name"].set(choice)
        model_path = f"models/{AVAILABLE_MODELS[choice]}"
        try:
            self.detector.load_model(model_path)
            messagebox.showinfo("Model Switched", f"Successfully loaded {choice}")
        except Exception as e:
            messagebox.showerror("Model Error", f"Failed to load model:\n{e}")

    def _on_conf_changed(self, val: float):
        v = int(val)
        self.lbl_conf.configure(text=f"{v}%")
        self.detector.set_confidence(v / 100.0)

    def _on_iou_changed(self, val: float):
        v = int(val)
        self.lbl_iou.configure(text=f"{v}%")
        self.detector.set_iou(v / 100.0)

    def _change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

    def _change_scaling_event(self, new_scaling: str):
        new_scaling_float = int(new_scaling.replace("%", "")) / 100
        ctk.set_widget_scaling(new_scaling_float)
