"""Переключатель действия: Shutdown / Restart."""
from typing import Callable

import customtkinter as ctk

from ..constants import ACTION_BTN_HEIGHT
from ..theme import Theme


class ActionBar(ctk.CTkFrame):
    """Кастомный pill-переключатель Shutdown / Restart."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        theme: Theme,
        font_fn: Callable[[int, str], ctk.CTkFont],
        action_choices: list[tuple[str, str]],
        action_var: ctk.StringVar,
        on_action_change: Callable[[str], None],
    ) -> None:
        super().__init__(parent, fg_color="transparent")
        self._theme = theme
        self._font = font_fn
        self._action_choices = action_choices
        self._action_var = action_var
        self._on_action_change = on_action_change
        self._styles = {
            "shutdown": {
                "selected": self._theme.accent,
                "selected_hover": self._theme.accent_hover,
            },
            "restart": {
                "selected": "#16a34a",
                "selected_hover": "#15803d",
            },
        }
        self._labels = {key: label for label, key in self._action_choices}
        self._buttons: dict[str, ctk.CTkButton] = {}
        self._keys = [key for _, key in self._action_choices]
        self._enabled = True
        self._wrap: ctk.CTkFrame
        self._switch: ctk.CTkFrame
        self._row: ctk.CTkFrame
        self._thumb: ctk.CTkFrame
        self._active_dot: ctk.CTkFrame
        self._build()

    def _build(self) -> None:
        ctk.CTkLabel(
            self,
            text="Action",
            font=self._font(11),
            text_color=self._theme.text_muted,
        ).pack(anchor="w")

        self._wrap = ctk.CTkFrame(
            self,
            fg_color=self._theme.bg,
            corner_radius=12,
            border_width=1,
            border_color=self._theme.border,
        )
        self._wrap.pack(fill="x", pady=(2, 12))

        switch_height = max(ACTION_BTN_HEIGHT - 4, 30)
        self._switch = ctk.CTkFrame(
            self._wrap,
            fg_color=self._theme.cancel_bg,
            corner_radius=11,
            border_width=1,
            border_color=self._theme.border,
            height=switch_height + 8,
        )
        self._switch.pack(fill="x", padx=8, pady=8)
        self._switch.pack_propagate(False)

        self._row = ctk.CTkFrame(self._switch, fg_color="transparent")
        self._row.pack(fill="both", expand=True, padx=4, pady=4)
        self._row.grid_rowconfigure(0, weight=1)

        self._thumb = ctk.CTkFrame(
            self._row,
            fg_color=self._theme.accent,
            corner_radius=9,
            border_width=2,
            border_color="#ffffff",
            width=100,
            height=switch_height,
        )
        self._thumb.place(x=0, y=0)
        self._active_dot = ctk.CTkFrame(
            self._row,
            fg_color="#ffffff",
            corner_radius=4,
            border_width=0,
            width=8,
            height=8,
        )
        self._active_dot.place(x=10, y=max((switch_height - 8) // 2, 0))

        for idx, (label, key) in enumerate(self._action_choices):
            self._row.grid_columnconfigure(idx, weight=1)
            btn = ctk.CTkButton(
                self._row,
                text=label,
                font=self._font(11, "normal"),
                height=switch_height,
                corner_radius=9,
                fg_color="transparent",
                hover=False,
                border_width=0,
                text_color=self._theme.text_muted,
                command=lambda k=key: self._on_action_change(k),
            )
            btn.grid(row=0, column=idx, sticky="nsew", padx=0)
            self._buttons[key] = btn

        self._row.bind("<Configure>", lambda _event: self._sync_visuals())
        self.after(0, self._sync_visuals)

    def set_selected(self, key: str) -> None:
        if key not in self._keys:
            key = self._keys[0]
        self._action_var.set(key)
        self._sync_visuals()

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        state = "normal" if enabled else "disabled"
        for btn in self._buttons.values():
            btn.configure(state=state)
        self._sync_visuals()

    def _sync_visuals(self) -> None:
        if not self._keys:
            return
        key = self._action_var.get() or self._keys[0]
        if key not in self._keys:
            key = self._keys[0]

        total_w = self._row.winfo_width()
        if total_w <= 0:
            return

        count = len(self._keys)
        gap = 0
        slot_w = max((total_w - (gap * (count - 1))) / count, 1)
        idx = self._keys.index(key)
        overlap = 6
        thumb_w = slot_w + overlap * 2
        x = idx * (slot_w + gap) - overlap
        x = max(0, min(x, total_w - thumb_w))

        style = self._styles.get(key, self._styles["shutdown"])
        border_color = style["selected_hover"] if self._enabled else self._theme.border
        self._wrap.configure(border_color=border_color)
        self._switch.configure(border_color=border_color)
        self._thumb.configure(
            fg_color=style["selected"] if self._enabled else self._theme.surface,
            border_color=style["selected_hover"] if self._enabled else self._theme.border,
            width=round(thumb_w),
        )
        self._thumb.place_configure(x=round(x), y=0)
        dot_size = 8
        dot_x = round(x) + 10
        dot_y = max((int(self._thumb.cget("height")) - dot_size) // 2, 0)
        self._active_dot.configure(
            fg_color="#ffffff" if self._enabled else self._theme.text_muted,
            corner_radius=dot_size // 2,
            width=dot_size,
            height=dot_size,
        )
        self._active_dot.place_configure(x=dot_x, y=dot_y)

        for btn_key, btn in self._buttons.items():
            active = btn_key == key
            label = self._labels.get(btn_key, btn_key)
            btn.configure(
                text=("  " + label.upper()) if active else label,
                font=self._font(12, "bold") if active else self._font(11, "normal"),
                text_color=(
                    "white"
                    if (active and self._enabled)
                    else (self._theme.text if active else self._theme.text_muted)
                ),
            )
