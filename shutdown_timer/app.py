"""Главное окно Shutdown Timer."""

from __future__ import annotations

import logging
from typing import Callable, Optional

import customtkinter as ctk

from . import tray
from .app_timer_mixin import AppTimerMixin
from .app_tray_mixin import AppTrayMixin
from .app_window_mixin import AppWindowMixin
from .autostart import is_autostart_enabled, set_autostart
from .config import AppConfig, load_config
from .constants import WINDOW_HEIGHT, WINDOW_WIDTH
from .settings_dialog import AboutWindow, SettingsWindow
from .shutdown import Action
from .strings import ACTION_RESTART, ACTION_SHUTDOWN, APP_NAME
from .theme import DEFAULT_THEME, Theme
from .ui import build_main_view
from .utils import find_icon_path, get_dpi_scale

logger = logging.getLogger(__name__)


class ShutdownTimerApp(AppWindowMixin, AppTrayMixin, AppTimerMixin, ctk.CTk):
    """Главное окно приложения."""

    PRESET_MINUTES = (30, 60, 90, 120)
    ACTION_CHOICES = [(ACTION_SHUTDOWN, "shutdown"), (ACTION_RESTART, "restart")]
    WHEEL_DEBOUNCE_MS = 40
    SPIN_INITIAL_DELAY_MS = 420
    SPIN_MIN_DELAY_MS = 45
    SPIN_ACCELERATION = 0.3
    REPO_URL = "https://github.com/YOUR_USERNAME/shutdown-timer"

    def __init__(self, theme: Optional[Theme] = None):
        super().__init__()
        self._config: AppConfig = load_config()
        self._theme = theme or DEFAULT_THEME
        self.title(APP_NAME)
        self.resizable(False, False)

        scale = get_dpi_scale(self)
        win_w = int(round(WINDOW_WIDTH * scale))
        win_h = int(round(WINDOW_HEIGHT * scale))

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        margin = 40
        max_w = max(WINDOW_WIDTH, sw - margin)
        max_h = max(WINDOW_HEIGHT, sh - margin)
        win_w = min(max(win_w, WINDOW_WIDTH), max_w)
        win_h = min(max(win_h, WINDOW_HEIGHT), max_h)

        x = max((sw - win_w) // 2, 0)
        y = max((sh - win_h) // 2, 0)
        self.geometry(f"{win_w}x{win_h}+{x}+{y}")
        self.overrideredirect(True)

        self._job: Optional[str] = None
        self._remaining: int = 0
        self._hours: int = self._config.hours
        self._minutes: int = self._config.minutes
        self._selected_preset: Optional[int] = None
        self._preset_buttons: dict[int, ctk.CTkButton] = {}
        self._tray_icon = None
        self._wheel_last_ts: float = 0
        self._window_withdrawn: bool = False
        self._drag_offset_x: int = 0
        self._drag_offset_y: int = 0
        self._spin_job: Optional[str] = None
        self._spin_callback: Optional[Callable[[], None]] = None
        self._spin_delay_ms: float = 0
        self._time_valid: bool = True
        self._active_action: Optional[Action] = None
        self._settings_window: Optional[SettingsWindow] = None
        self._about_window: Optional[AboutWindow] = None
        self._sound_enabled: bool = self._config.sound_enabled

        self._autostart_enabled: bool = is_autostart_enabled()
        if self._config.autostart_enabled != self._autostart_enabled:
            if set_autostart(self._config.autostart_enabled):
                self._autostart_enabled = self._config.autostart_enabled

        self.configure(fg_color=self._theme.bg)
        ctk.set_appearance_mode(self._config.theme_mode)
        self._set_icon()
        self._build_ui()
        self.action_var.set(self._config.action)
        self._update_picker_labels()
        self._update_action_styles()
        self._apply_time_validation()
        self._persist_config()

        self.after(50, self._set_taskbar_and_alt_tab)
        self.protocol("WM_DELETE_WINDOW", self._hide_to_tray)
        if tray.TRAY_AVAILABLE:
            self.after(0, self._setup_tray)

    def _set_icon(self) -> None:
        path = find_icon_path()
        if not path:
            return
        try:
            self.iconbitmap(path)
        except Exception as e:
            logger.debug("Не удалось установить иконку окна: %s", e)

    def _font(self, size: int, weight: str = "normal") -> ctk.CTkFont:
        return ctk.CTkFont(family="Segoe UI", size=size, weight=weight)

    def _build_ui(self) -> None:
        refs = build_main_view(
            app=self,
            theme=self._theme,
            font_fn=self._font,
            preset_minutes=self.PRESET_MINUTES,
            action_choices=self.ACTION_CHOICES,
        )
        self._preset_buttons = refs.preset_buttons
        self.action_var = refs.action_var
        self._action_bar = refs.action_bar
        self._time_picker = refs.time_picker
        self._col_hours = refs.col_hours
        self._col_minutes = refs.col_minutes
        self.entry_hours = refs.entry_hours
        self.entry_minutes = refs.entry_minutes
        self.label_countdown = refs.label_countdown
        self.btn_start = refs.btn_start
        self.btn_cancel = refs.btn_cancel
        self._action_bar.set_enabled(True)
        self._set_start_button_enabled(True)
        self._set_cancel_button_enabled(False)

    def _set_start_button_enabled(self, enabled: bool) -> None:
        t = self._theme
        if enabled:
            self.btn_start.configure(
                state="normal",
                fg_color=t.cancel_bg,
                hover_color=t.cancel_hover,
                text_color=t.success,
                border_color=t.success,
            )
        else:
            self.btn_start.configure(
                state="disabled",
                fg_color=t.surface,
                hover_color=t.surface,
                text_color=t.text_muted,
                border_color=t.border,
            )

    def _set_cancel_button_enabled(self, enabled: bool) -> None:
        t = self._theme
        if enabled:
            self.btn_cancel.configure(
                fg_color=t.cancel_bg,
                hover_color=t.cancel_hover,
                text_color=t.danger,
                border_color=t.danger,
            )
        else:
            self.btn_cancel.configure(
                fg_color=t.surface,
                hover_color=t.surface,
                text_color=t.text_muted,
                border_color=t.border,
            )
