"""
about_page.py — System Information
====================================
Displays app metadata, versions, and active model info.
"""

import customtkinter as ctk
import platform

from settings import APP_NAME, APP_VERSION, APP_DESCRIPTION


class AboutPage(ctk.CTkFrame):
    def __init__(self, master, app_state: dict, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.detector = app_state["detector"]
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        lbl_title = ctk.CTkLabel(header, text="ℹ️ About System", font=ctk.CTkFont(size=24, weight="bold"))
        lbl_title.pack(side="left")

        content = ctk.CTkFrame(self)
        content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Logo & App Info
        ctk.CTkLabel(content, text="🛡️", font=ctk.CTkFont(size=72)).pack(pady=(30, 10))
        ctk.CTkLabel(content, text=APP_NAME, font=ctk.CTkFont(size=28, weight="bold")).pack()
        ctk.CTkLabel(content, text=f"Version {APP_VERSION}", font=ctk.CTkFont(size=14), text_color="#7C6FF7").pack(pady=(5, 20))
        
        ctk.CTkLabel(content, text=APP_DESCRIPTION, font=ctk.CTkFont(size=14), text_color="gray60", justify="center", wraplength=600).pack(pady=(0, 30))
        
        # Columns
        cols_frame = ctk.CTkFrame(content, fg_color="transparent")
        cols_frame.pack(fill="x", padx=50)
        
        # Left Col: Environment
        col_env = ctk.CTkFrame(cols_frame, fg_color="transparent")
        col_env.pack(side="left", fill="both", expand=True)
        
        ctk.CTkLabel(col_env, text="Environment", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(0, 10))
        
        import cv2
        try:
            import ultralytics
            yolo_ver = ultralytics.__version__
        except:
            yolo_ver = "Unknown"
            
        try:
            import torch
            torch_ver = torch.__version__
        except:
            torch_ver = "Unknown"
            
        env_data = [
            ("OS", f"{platform.system()} {platform.release()}"),
            ("Python", platform.python_version()),
            ("CustomTkinter", ctk.__version__),
            ("OpenCV", cv2.__version__),
            ("Ultralytics YOLO", yolo_ver),
            ("PyTorch", torch_ver),
        ]
        
        for k, v in env_data:
            row = ctk.CTkFrame(col_env, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=k, font=ctk.CTkFont(weight="bold"), text_color="gray60").pack(side="left")
            ctk.CTkLabel(row, text=v).pack(side="right")
            
        # Right Col: Active Model
        col_mod = ctk.CTkFrame(cols_frame, fg_color="transparent")
        col_mod.pack(side="right", fill="both", expand=True, padx=(40, 0))
        
        ctk.CTkLabel(col_mod, text="Active Model", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(0, 10))
        
        mod_info = self.detector.get_model_info()
        mod_data = [
            ("Model Name", mod_info["name"]),
            ("Parameters", f"{mod_info['parameters']:,}" if isinstance(mod_info['parameters'], int) else mod_info['parameters']),
            ("Hardware Device", str(mod_info["device"]).upper()),
        ]
        
        for k, v in mod_data:
            row = ctk.CTkFrame(col_mod, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=k, font=ctk.CTkFont(weight="bold"), text_color="gray60").pack(side="left")
            ctk.CTkLabel(row, text=v).pack(side="right")
