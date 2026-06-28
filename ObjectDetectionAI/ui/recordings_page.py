"""
recordings_page.py — Saved Video Recordings Manager
=====================================================
Lists, plays, and deletes saved .mp4 video files.
"""

import os
import subprocess
import platform
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

from settings import OUTPUT_DIR


class RecordingsPage(ctk.CTkFrame):
    def __init__(self, master, app_state: dict, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.recorder = app_state["recorder"]
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        lbl_title = ctk.CTkLabel(header, text="📼 Saved Recordings", font=ctk.CTkFont(size=24, weight="bold"))
        lbl_title.pack(side="left")
        
        btn_refresh = ctk.CTkButton(header, text="🔄 Refresh", width=100, command=self._refresh_list)
        btn_refresh.pack(side="right", padx=5)
        
        btn_open = ctk.CTkButton(header, text="📂 Open Folder", width=120, fg_color="transparent", border_width=1, command=self._open_folder)
        btn_open.pack(side="right", padx=5)
        
        # List Area
        list_frame = ctk.CTkFrame(self)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        style = ttk.Style()
        style.theme_use("default")
        
        columns = ("filename", "size", "date")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        self.tree.heading("filename", text="Filename")
        self.tree.heading("size", text="Size (MB)")
        self.tree.heading("date", text="Date Modified")
        
        self.tree.column("filename", width=300)
        self.tree.column("size", width=100)
        self.tree.column("date", width=200)
        
        self.tree.bind("<Double-1>", self._on_double_click)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Actions footer
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=10)
        
        btn_play = ctk.CTkButton(footer, text="▶ Play Selected", width=120, command=self._play_selected)
        btn_play.pack(side="left", padx=5)
        
        btn_delete = ctk.CTkButton(footer, text="🗑 Delete Selected", width=140, fg_color="#FF1744", hover_color="#D50000", command=self._delete_selected)
        btn_delete.pack(side="left", padx=5)
        
        self._recordings = []
        self._refresh_list()

    def _refresh_list(self):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self._recordings = self.recorder.list_recordings()
        
        for i, rec in enumerate(self._recordings):
            self.tree.insert("", "end", iid=str(i), values=(rec["filename"], f"{rec['size_mb']:.2f}", rec["date"]))

    def _get_selected_filepath(self):
        selection = self.tree.selection()
        if not selection:
            return None
        idx = int(selection[0])
        return self._recordings[idx]["filepath"]

    def _on_double_click(self, event):
        self._play_selected()

    def _play_selected(self):
        filepath = self._get_selected_filepath()
        if not filepath:
            messagebox.showwarning("No Selection", "Please select a recording to play.")
            return
            
        try:
            if platform.system() == 'Darwin':       # macOS
                subprocess.call(('open', filepath))
            elif platform.system() == 'Windows':    # Windows
                os.startfile(filepath)
            else:                                   # linux variants
                subprocess.call(('xdg-open', filepath))
        except Exception as e:
            messagebox.showerror("Playback Error", f"Failed to open video player:\n{e}")

    def _delete_selected(self):
        filepath = self._get_selected_filepath()
        if not filepath:
            messagebox.showwarning("No Selection", "Please select a recording to delete.")
            return
            
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete this recording?\n\n{os.path.basename(filepath)}"):
            if self.recorder.delete_recording(filepath):
                self._refresh_list()
            else:
                messagebox.showerror("Delete Failed", "Failed to delete the file.")

    def _open_folder(self):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        try:
            if platform.system() == 'Darwin':
                subprocess.call(('open', OUTPUT_DIR))
            elif platform.system() == 'Windows':
                os.startfile(OUTPUT_DIR)
            else:
                subprocess.call(('xdg-open', OUTPUT_DIR))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open folder:\n{e}")
