"""Ряд кнопок-пресетов времени (30, 60, 90, 120 мин)."""
from typing import Callable

import customtkinter as ctk

from ..constants import PRESET_BTN_HEIGHT, PRESET_BTN_WIDTH
from ..theme import Theme
from .tooltip import Tooltip


class PresetBar(ctk.CTkFrame):
    """Сегментированный переключатель пресетов времени."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        theme: Theme,
        font_fn: Callable[[int, str], ctk.CTkFont],
        preset_minutes: tuple[int, ...],
        on_preset_click: Callable[[int], None],
    ) -> None:
        super().__init__(parent, fg_color="transparent")
        self._theme = theme
        self._font = font_fn
        self._preset_minutes = preset_minutes
        self._on_preset_click = on_preset_click
        self.buttons: dict[int, ctk.CTkButton] = {}
        self._tooltips: list[Tooltip] = []
        self._build()

    def _build(self) -> None:
        self.pack(pady=(0, 14))
        for mins in self._preset_minutes:
            btn = ctk.CTkButton(
                self,
                text=f"{mins} min",
                width=PRESET_BTN_WIDTH,
                height=PRESET_BTN_HEIGHT,
                font=self._font(12),
                fg_color=self._theme.surface,
                hover_color=self._theme.border,
                border_width=1,
                border_color=self._theme.border,
                corner_radius=999,
                command=lambda m=mins: self._on_preset_click(m),
            )
            btn.pack(side="left", padx=(0, 6))
            self.buttons[mins] = btn
            self._tooltips.append(Tooltip(btn, f"Выключить через {mins} минут"))
