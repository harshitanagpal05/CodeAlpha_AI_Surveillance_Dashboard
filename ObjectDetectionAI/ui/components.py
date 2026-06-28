"""
components.py — Reusable UI Components
========================================
Reusable CustomTkinter widgets for the application.
"""

import customtkinter as ctk
from typing import Callable, Optional, Any


class StatusCard(ctk.CTkFrame):
    """A compact card displaying a title and a large value."""

    def __init__(self, master, title: str, initial_value: str = "0", **kwargs):
        super().__init__(master, **kwargs)
        
        self.lbl_title = ctk.CTkLabel(
            self, text=title, font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("gray60", "gray70")
        )
        self.lbl_title.pack(anchor="w", padx=10, pady=(10, 0))
        
        self.lbl_value = ctk.CTkLabel(
            self, text=initial_value, font=ctk.CTkFont(size=24, weight="bold")
        )
        self.lbl_value.pack(anchor="w", padx=10, pady=(0, 10))

    def set_value(self, value: str):
        self.lbl_value.configure(text=value)


class ToggleRow(ctk.CTkFrame):
    """A row containing a label and a switch/toggle."""

    def __init__(
        self, master, text: str, variable: ctk.BooleanVar,
        command: Optional[Callable] = None, **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.lbl = ctk.CTkLabel(
            self, text=text, font=ctk.CTkFont(size=12, weight="bold")
        )
        self.lbl.pack(side="left", padx=5)
        
        self.switch = ctk.CTkSwitch(
            self, text="", variable=variable, command=command, width=40
        )
        self.switch.pack(side="right", padx=5)


class SliderRow(ctk.CTkFrame):
    """A row containing a label, a slider, and a value display."""

    def __init__(
        self, master, text: str, variable: ctk.IntVar,
        from_: int = 0, to: int = 100, command: Optional[Callable] = None,
        value_format: str = "{v}", **kwargs
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.value_format = value_format
        
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=5)
        
        self.lbl = ctk.CTkLabel(
            top_frame, text=text, font=ctk.CTkFont(size=12, weight="bold")
        )
        self.lbl.pack(side="left")
        
        self.val_lbl = ctk.CTkLabel(
            top_frame, text=self._format_val(variable.get()),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#7C6FF7"  # Accent color
        )
        self.val_lbl.pack(side="right")
        
        self.slider = ctk.CTkSlider(
            self, from_=from_, to=to, variable=variable,
            command=self._on_change
        )
        self.slider.pack(fill="x", padx=5, pady=(5, 10))
        
        self._external_command = command

    def _format_val(self, val: float) -> str:
        return self.value_format.format(v=val)

    def _on_change(self, val: float):
        self.val_lbl.configure(text=self._format_val(val))
        if self._external_command:
            self._external_command(val)


class SidebarButton(ctk.CTkButton):
    """Navigation button for the left sidebar."""

    def __init__(self, master, icon: str, text: str, command: Callable, **kwargs):
        super().__init__(
            master,
            text=f"{icon}  {text}",
            command=command,
            corner_radius=0,
            height=40,
            border_spacing=10,
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            **kwargs
        )
        
    def set_active(self, active: bool):
        if active:
            self.configure(fg_color=("gray75", "gray25"))
        else:
            self.configure(fg_color="transparent")
