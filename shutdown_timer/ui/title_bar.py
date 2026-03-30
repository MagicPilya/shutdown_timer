"""Кастомный заголовок окна: иконка, текст, кнопка закрытия, перетаскивание."""
import os
from typing import Callable

import customtkinter as ctk
import tkinter as tk

from ..constants import TITLE_BAR_HEIGHT
from ..strings import APP_NAME
from ..theme import Theme
from ..utils import find_icon_path

try:
    from PIL import Image
    from PIL.ImageTk import PhotoImage as PILPhotoImage
    _PIL_AVAILABLE = True
except ImportError:
    _PIL_AVAILABLE = False


class TitleBar(ctk.CTkFrame):
    """Заголовок окна без системной рамки: иконка, название, кнопка закрытия."""

    def __init__(
        self,
        parent: ctk.CTk,
        theme: Theme,
        font_fn: Callable[[int, str], ctk.CTkFont],
        on_close: Callable[[], None],
        start_move: Callable[[tk.Event], None],
        on_move: Callable[[tk.Event], None],
    ) -> None:
        super().__init__(parent, fg_color=theme.surface, height=TITLE_BAR_HEIGHT, corner_radius=0)
        self._theme = theme
        self._font = font_fn
        self._on_close = on_close
        self._start_move = start_move
        self._on_move = on_move
        self._title_icon_photo = None
        self._build()

    def _build(self) -> None:
        self.pack(fill="x", side="top")
        self.bind("<Button-1>", self._start_move)
        self.bind("<B1-Motion>", self._on_move)

        icon_path = find_icon_path()
        if _PIL_AVAILABLE and icon_path and os.path.isfile(icon_path):
            try:
                img = Image.open(icon_path)
                img = img.convert("RGBA")
                img = img.resize((18, 18), Image.Resampling.LANCZOS)
                self._title_icon_photo = PILPhotoImage(img)
            except Exception:
                pass

        if self._title_icon_photo:
            title_icon = ctk.CTkLabel(
                self,
                image=self._title_icon_photo,
                text="",
                fg_color="transparent",
            )
        else:
            title_icon = ctk.CTkLabel(
                self,
                text="⏻",
                font=self._font(15, "bold"),
                text_color=self._theme.accent,
            )
        title_icon.pack(side="left", padx=(10, 4))
        title_icon.bind("<Button-1>", self._start_move)
        title_icon.bind("<B1-Motion>", self._on_move)

        title_bar_label = ctk.CTkLabel(
            self,
            text=APP_NAME,
            font=self._font(13, "bold"),
            text_color=self._theme.text_muted,
            anchor="w",
        )
        title_bar_label.pack(side="left")
        title_bar_label.bind("<Button-1>", self._start_move)
        title_bar_label.bind("<B1-Motion>", self._on_move)

        close_container = ctk.CTkFrame(self, fg_color=self._theme.surface, width=32, height=24)
        close_container.pack(side="right", padx=6, pady=4)
        close_container.pack_propagate(False)

        close_canvas = tk.Canvas(
            close_container,
            width=20,
            height=20,
            bg=self._theme.surface,
            highlightthickness=0,
            bd=0,
        )
        close_canvas.pack(expand=True)

        line_color = self._theme.text_muted
        line1 = close_canvas.create_line(5, 5, 15, 15, fill=line_color, width=2)
        line2 = close_canvas.create_line(5, 15, 15, 5, fill=line_color, width=2)

        def _on_close_enter(_event: tk.Event) -> None:
            close_container.configure(fg_color=self._theme.danger)
            close_canvas.configure(bg=self._theme.danger)
            close_canvas.itemconfigure(line1, fill="white")
            close_canvas.itemconfigure(line2, fill="white")

        def _on_close_leave(_event: tk.Event) -> None:
            close_container.configure(fg_color=self._theme.surface)
            close_canvas.configure(bg=self._theme.surface)
            close_canvas.itemconfigure(line1, fill=self._theme.text_muted)
            close_canvas.itemconfigure(line2, fill=self._theme.text_muted)

        close_canvas.bind("<Enter>", _on_close_enter)
        close_canvas.bind("<Leave>", _on_close_leave)
        close_canvas.bind("<Button-1>", lambda e: self._on_close())
