"""Mixin: поведение окна (WinAPI стили, показ, перетаскивание)."""

from __future__ import annotations

import ctypes
import logging
import platform


logger = logging.getLogger(__name__)


class AppWindowMixin:
    def _set_taskbar_and_alt_tab(self) -> None:
        if platform.system() != "Windows":
            return
        try:
            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            if not hwnd:
                hwnd = self.winfo_id()
            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080

            ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ex_style &= ~WS_EX_TOOLWINDOW
            ex_style |= WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
            self.withdraw()
            self.after(10, self._after_taskbar_fix)
        except Exception as e:
            logger.debug("Ошибка настройки панели задач/Alt+Tab: %s", e)
            try:
                self.deiconify()
            except Exception as e2:
                logger.debug("deiconify после ошибки: %s", e2)

    def _after_taskbar_fix(self) -> None:
        if self._window_withdrawn:
            return
        try:
            self.deiconify()
            self._bring_to_front_initial()
        except Exception as e:
            logger.debug("Ошибка после taskbar fix: %s", e)

    def _bring_to_front_initial(self) -> None:
        try:
            self.deiconify()
        except Exception as e:
            logger.debug("deiconify при показе: %s", e)
        try:
            self.lift()
            self.focus_force()
            self.after(10, lambda: self.attributes("-topmost", True))
            self.after(200, lambda: self.attributes("-topmost", False))
        except Exception as e:
            logger.debug("lift/focus при показе: %s", e)

    def _start_move(self, event) -> None:
        self._drag_offset_x = event.x
        self._drag_offset_y = event.y

    def _on_move(self, event) -> None:
        x = self.winfo_pointerx() - self._drag_offset_x
        y = self.winfo_pointery() - self._drag_offset_y
        self.geometry(f"+{x}+{y}")
