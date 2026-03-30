"""Mixin: трей, окна Settings/About, автозапуск и конфиг."""

from __future__ import annotations

import threading

import customtkinter as ctk

from . import tray
from .autostart import set_autostart
from .config import get_logs_dir, save_config
from .settings_dialog import AboutWindow, SettingsWindow
from .strings import APP_TRAY_TITLE, TRAY_HIDE, TRAY_SHOW
from .utils import format_time_short
from .version import __version__

try:
    import winsound
except ImportError:  # pragma: no cover
    winsound = None  # type: ignore[assignment]

if tray.TRAY_AVAILABLE:
    import pystray  # noqa: F401


class AppTrayMixin:
    def _hide_to_tray(self) -> None:
        if not tray.TRAY_AVAILABLE:
            self.iconify()
            return
        self.withdraw()
        self._window_withdrawn = True
        self._setup_tray()
        self.after(0, self._update_tray_menu)

    def _on_tray_toggle(self, icon=None) -> None:
        self.after(0, self._do_tray_toggle)

    def _do_tray_toggle(self) -> None:
        if self._window_withdrawn:
            self._show_from_tray()
        else:
            self.withdraw()
            self._window_withdrawn = True
            self._update_tray_menu()

    def _show_from_tray(self) -> None:
        self._window_withdrawn = False
        try:
            self.deiconify()
        except Exception:
            pass
        try:
            self.lift()
            self.focus_force()
        except Exception:
            pass
        self._update_tray_menu()

    def _on_tray_cancel(self, icon=None) -> None:
        self.after(0, self._cancel_timer)

    def _on_tray_settings(self, icon=None) -> None:
        self.after(0, self._open_settings_window)

    def _on_tray_about(self, icon=None) -> None:
        self.after(0, self._open_about_window)

    def _on_tray_autostart_toggle(self, icon=None) -> None:
        self.after(0, self._toggle_autostart)

    def _on_tray_quit(self, icon=None) -> None:
        self.after(0, self._do_tray_quit)

    def _do_tray_quit(self) -> None:
        if getattr(self, "_remaining", 0) > 0:
            return
        if self._tray_icon:
            self._tray_icon.stop()
        self.quit()
        self.destroy()

    def _update_tray_menu(self) -> None:
        if not self._tray_icon or not tray.TRAY_AVAILABLE:
            return
        show_hide = TRAY_HIDE if not self._window_withdrawn else TRAY_SHOW
        cancel_enabled = self._remaining > 0
        exit_enabled = self._remaining <= 0
        self._tray_icon.menu = tray.create_tray_menu(
            show_hide,
            self._autostart_enabled,
            cancel_enabled,
            exit_enabled,
            self._on_tray_toggle,
            self._on_tray_settings,
            self._on_tray_about,
            self._on_tray_autostart_toggle,
            self._on_tray_cancel,
            self._on_tray_quit,
        )

    def _setup_tray(self) -> None:
        if not tray.TRAY_AVAILABLE:
            self.after(0, self.deiconify)
            return
        if self._tray_icon is not None:
            return
        img = tray.create_tray_image()
        menu = tray.create_tray_menu(
            TRAY_SHOW,
            self._autostart_enabled,
            False,
            True,
            self._on_tray_toggle,
            self._on_tray_settings,
            self._on_tray_about,
            self._on_tray_autostart_toggle,
            self._on_tray_cancel,
            self._on_tray_quit,
        )
        self._tray_icon = pystray.Icon("shutdown_timer", img, APP_TRAY_TITLE, menu)
        thread = threading.Thread(target=tray.run_tray_icon, args=(self._tray_icon,), daemon=True)
        thread.start()

    def _update_tray_tooltip(self) -> None:
        if not self._tray_icon:
            return
        if self._remaining > 0:
            self._tray_icon.title = f"{APP_TRAY_TITLE} — {format_time_short(self._remaining)} left"
        else:
            self._tray_icon.title = APP_TRAY_TITLE

    def _open_settings_window(self) -> None:
        if self._settings_window and self._settings_window.winfo_exists():
            self._settings_window.lift()
            self._settings_window.focus_force()
            return
        self._settings_window = SettingsWindow(
            parent=self,
            initial_theme_mode=self._config.theme_mode,
            initial_sound_enabled=self._sound_enabled,
            initial_autostart_enabled=self._autostart_enabled,
            on_save=self._on_settings_save,
        )

    def _open_about_window(self) -> None:
        if self._about_window and self._about_window.winfo_exists():
            self._about_window.lift()
            self._about_window.focus_force()
            return
        self._about_window = AboutWindow(
            parent=self,
            version=__version__,
            repo_url=self.REPO_URL,
            logs_dir=get_logs_dir(),
        )

    def _on_settings_save(self, theme_mode: str, sound_enabled: bool, autostart_enabled: bool) -> None:
        if theme_mode in ("dark", "light", "system"):
            self._config.theme_mode = theme_mode
            ctk.set_appearance_mode(self._config.theme_mode)
        self._sound_enabled = sound_enabled
        if autostart_enabled != self._autostart_enabled:
            changed = set_autostart(autostart_enabled)
            if changed:
                self._autostart_enabled = autostart_enabled
                self._update_tray_menu()
        self._persist_config()

    def _toggle_autostart(self) -> None:
        next_value = not self._autostart_enabled
        if set_autostart(next_value):
            self._autostart_enabled = next_value
            self._persist_config()
            self._update_tray_menu()

    def _persist_config(self) -> None:
        self._config.hours = self._hours
        self._config.minutes = self._minutes
        self._config.action = self._get_action()
        self._config.sound_enabled = self._sound_enabled
        self._config.autostart_enabled = self._autostart_enabled
        save_config(self._config)

    def _play_feedback_sound(self) -> None:
        if not self._sound_enabled or winsound is None:
            return
        try:
            winsound.MessageBeep(winsound.MB_ICONINFORMATION)
        except Exception:
            pass
