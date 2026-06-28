"""
snapshots_page.py — Snapshot Image Gallery
============================================
Displays a thumbnail grid of saved screenshots.
"""

import os
import platform
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import ImageTk

from settings import SCREENSHOT_DIR


class SnapshotsPage(ctk.CTkFrame):
    def __init__(self, master, app_state: dict, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.snapshot_mgr = app_state["snapshot_mgr"]
        self.thumbnails = [] # Keep refs to prevent GC
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        lbl_title = ctk.CTkLabel(header, text="📸 Snapshot Gallery", font=ctk.CTkFont(size=24, weight="bold"))
        lbl_title.pack(side="left")
        
        btn_refresh = ctk.CTkButton(header, text="🔄 Refresh", width=100, command=self._refresh_gallery)
        btn_refresh.pack(side="right", padx=5)
        
        btn_open = ctk.CTkButton(header, text="📂 Open Folder", width=120, fg_color="transparent", border_width=1, command=self._open_folder)
        btn_open.pack(side="right", padx=5)
        
        # Scrollable Gallery Area
        self.gallery_frame = ctk.CTkScrollableFrame(self)
        self.gallery_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self._refresh_gallery()

    def _refresh_gallery(self):
        # Clear existing
        for widget in self.gallery_frame.winfo_children():
            widget.destroy()
        self.thumbnails.clear()
            
        snapshots = self.snapshot_mgr.list_snapshots()
        
        if not snapshots:
            ctk.CTkLabel(self.gallery_frame, text="No snapshots found.", text_color="gray50").pack(pady=50)
            return
            
        # Create grid (3 columns)
        cols = 3
        row = 0
        col = 0
        
        for snap in snapshots:
            card = ctk.CTkFrame(self.gallery_frame)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            # Load thumbnail
            img = self.snapshot_mgr.get_thumbnail(snap["filepath"], (250, 180))
            photo = ImageTk.PhotoImage(img)
            self.thumbnails.append(photo) # Keep ref
            
            img_lbl = tk.Label(card, image=photo, bg="#1E2A4A", cursor="hand2")
            img_lbl.pack(padx=5, pady=5)
            
            # Bind click to preview
            img_lbl.bind("<Button-1>", lambda e, path=snap["filepath"]: self._preview_image(path))
            
            # Info and actions
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(fill="x", padx=5, pady=(0, 5))
            
            name = snap["filename"]
            if len(name) > 20: name = name[:17] + "..."
            ctk.CTkLabel(info_frame, text=name, font=ctk.CTkFont(size=10)).pack(side="left")
            
            btn_del = ctk.CTkButton(
                info_frame, text="🗑", width=30, height=20, 
                fg_color="#FF1744", hover_color="#D50000",
                command=lambda p=snap["filepath"]: self._delete_snapshot(p)
            )
            btn_del.pack(side="right", padx=(5, 0))
            
            btn_save = ctk.CTkButton(
                info_frame, text="💾", width=30, height=20,
                command=lambda p=snap["filepath"]: self._save_as(p)
            )
            btn_save.pack(side="right")
            
            col += 1
            if col >= cols:
                col = 0
                row += 1

    def _preview_image(self, filepath: str):
        try:
            if platform.system() == 'Darwin':
                subprocess.call(('open', filepath))
            elif platform.system() == 'Windows':
                os.startfile(filepath)
            else:
                subprocess.call(('xdg-open', filepath))
        except Exception as e:
            messagebox.showerror("Preview Error", f"Failed to open image:\n{e}")

    def _delete_snapshot(self, filepath: str):
        if messagebox.askyesno("Confirm Delete", f"Delete this snapshot?"):
            if self.snapshot_mgr.delete_snapshot(filepath):
                self._refresh_gallery()
            else:
                messagebox.showerror("Delete Failed", "Failed to delete snapshot.")

    def _save_as(self, filepath: str):
        dest = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg")],
            initialfile=os.path.basename(filepath)
        )
        if dest:
            if self.snapshot_mgr.save_as(filepath, dest):
                messagebox.showinfo("Saved", f"Snapshot saved to:\n{dest}")
            else:
                messagebox.showerror("Save Failed", "Failed to save snapshot.")

    def _open_folder(self):
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        try:
            if platform.system() == 'Darwin':
                subprocess.call(('open', SCREENSHOT_DIR))
            elif platform.system() == 'Windows':
                os.startfile(SCREENSHOT_DIR)
            else:
                subprocess.call(('xdg-open', SCREENSHOT_DIR))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open folder:\n{e}")
