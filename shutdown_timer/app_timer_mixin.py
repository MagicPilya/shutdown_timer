"""Mixin: таймер, пресеты, валидация времени и обработка колеса."""

from __future__ import annotations

import time
from typing import Callable, Optional, Union, cast

import customtkinter as ctk
import tkinter as tk

from .shutdown import Action, cancel_shutdown, run_shutdown
from .strings import STATUS_ENTER_TIME, STATUS_TIME_LEFT, STATUS_TIMER_CANCELLED
from .theme import Theme
from .utils import format_time


class AppTimerMixin:
    def _on_app_mouse_motion(self, _event) -> None:
        focused = self.focus_get()
        if focused not in (self.entry_hours, self.entry_minutes):
            return
        # При любом движении мыши в окне снимаем фокус с поля ввода.
        self.focus_set()

    def _set_time_entries(self) -> None:
        self.entry_hours.delete(0, "end")
        self.entry_hours.insert(0, str(self._hours))
        self.entry_minutes.delete(0, "end")
        self.entry_minutes.insert(0, str(self._minutes).zfill(2))

    def _refresh_time_state(self) -> None:
        self._selected_preset = self._hours * 60 + self._minutes
        if self._selected_preset not in self.PRESET_MINUTES:
            self._selected_preset = None
        self._update_preset_styles()
        self._apply_time_validation()
        self._persist_config()

    def _on_hours_input_change(self, value: str) -> None:
        if value:
            parsed = min(int(value), 23)
            if parsed != int(value):
                self.entry_hours.delete(0, "end")
                self.entry_hours.insert(0, str(parsed))
            self._hours = parsed
        else:
            self._hours = 0
        self._refresh_time_state()

    def _on_minutes_input_change(self, value: str) -> None:
        if value:
            parsed = min(int(value), 59)
            if parsed != int(value):
                self.entry_minutes.delete(0, "end")
                self.entry_minutes.insert(0, str(parsed))
            self._minutes = parsed
        else:
            self._minutes = 0
        self._refresh_time_state()

    def _on_time_input_focus_out(self) -> None:
        self._update_picker_labels()

    def _on_spin_press(self, callback: Callable[[], None]) -> None:
        self._on_spin_release()
        callback()
        self._spin_callback = callback
        self._spin_delay_ms = float(self.SPIN_INITIAL_DELAY_MS)
        self._spin_job = self.after(int(self._spin_delay_ms), self._spin_step)

    def _on_spin_release(self, _event: Optional[tk.Event] = None) -> None:
        if self._spin_job:
            self.after_cancel(self._spin_job)
            self._spin_job = None
        self._spin_callback = None

    def _spin_step(self) -> None:
        self._spin_job = None
        if self._spin_callback is None:
            return
        self._spin_callback()
        self._spin_delay_ms = max(
            self.SPIN_MIN_DELAY_MS,
            self._spin_delay_ms * self.SPIN_ACCELERATION,
        )
        self._spin_job = self.after(int(self._spin_delay_ms), self._spin_step)

    def _on_preset_click(self, minutes: int) -> None:
        self._set_preset_minutes(minutes)
        self._selected_preset = minutes
        self._update_preset_styles()

    def _set_segment_style(
        self,
        buttons: dict[Union[int, str], ctk.CTkButton],
        selected_key: Union[int, str, None],
        t: Theme,
    ) -> None:
        for key, btn in buttons.items():
            if key == selected_key:
                btn.configure(
                    fg_color=t.accent,
                    text_color="white",
                    border_width=0,
                )
            else:
                btn.configure(
                    fg_color=t.surface,
                    text_color=t.text,
                    border_width=1,
                    border_color=t.border,
                )

    def _update_preset_styles(self) -> None:
        self._set_segment_style(self._preset_buttons, self._selected_preset, self._theme)

    def _inc_hours(self) -> None:
        self._hours = (self._hours + 1) % 24
        self._update_picker_labels()

    def _dec_hours(self) -> None:
        self._hours = (self._hours - 1) % 24
        self._update_picker_labels()

    def _inc_minutes(self) -> None:
        self._minutes = (self._minutes + 1) % 60
        self._update_picker_labels()

    def _dec_minutes(self) -> None:
        self._minutes = (self._minutes - 1) % 60
        self._update_picker_labels()

    def _update_picker_labels(self) -> None:
        self._set_time_entries()
        self._refresh_time_state()

    def _set_preset_minutes(self, minutes: int) -> None:
        self._hours = minutes // 60
        self._minutes = minutes % 60
        if self._hours > 23:
            self._hours, self._minutes = 23, 59
        self._update_picker_labels()

    def _is_time_valid(self) -> bool:
        return self._get_seconds() > 0

    def _apply_time_validation(self) -> None:
        t = self._theme
        self._time_valid = self._is_time_valid()
        color = t.text if self._time_valid else t.danger
        self.entry_hours.configure(text_color=color)
        self.entry_minutes.configure(text_color=color)
        self._time_picker.set_time_valid(self._time_valid)
        if self._remaining <= 0:
            self._set_start_button_enabled(self._time_valid)
            self.btn_start.configure(state="normal" if self._time_valid else "disabled")
        else:
            self.btn_start.configure(state="disabled")

    def _bind_wheel(self, widget, callback) -> None:
        widget.bind("<MouseWheel>", lambda e: callback(e))
        widget.bind("<Button-4>", lambda e: callback(self._fake_wheel_event(1)))
        widget.bind("<Button-5>", lambda e: callback(self._fake_wheel_event(-1)))

    def _fake_wheel_event(self, delta: int):
        class E:
            delta = delta

        return E()

    def _on_wheel_hours(self, event) -> None:
        if not self._wheel_step():
            return
        if getattr(event, "delta", 0) > 0:
            self._inc_hours()
        else:
            self._dec_hours()

    def _on_wheel_minutes(self, event) -> None:
        if not self._wheel_step():
            return
        if getattr(event, "delta", 0) > 0:
            self._inc_minutes()
        else:
            self._dec_minutes()

    def _wheel_step(self) -> bool:
        now = time.time() * 1000
        if now - self._wheel_last_ts < self.WHEEL_DEBOUNCE_MS:
            return False
        self._wheel_last_ts = now
        return True

    def _on_wheel_by_cursor(self, event) -> None:
        try:
            w = self.winfo_containing(event.x_root, event.y_root)
            while w:
                if w == self._col_hours:
                    self._on_wheel_hours(event)
                    return
                if w == self._col_minutes:
                    self._on_wheel_minutes(event)
                    return
                w = getattr(w, "master", None)
        except Exception:
            pass

    def _on_action_change(self, key: str) -> None:
        if self._remaining > 0:
            return
        self.action_var.set(key)
        self._update_action_styles()
        self._persist_config()

    def _update_action_styles(self) -> None:
        self._action_bar.set_selected(self.action_var.get() or "shutdown")

    def _get_seconds(self) -> int:
        return self._hours * 3600 + self._minutes * 60

    def _get_action(self) -> Action:
        key = self.action_var.get() or "shutdown"
        return cast(Action, key)

    def _start_timer(self) -> None:
        if self._remaining > 0:
            return
        sec = self._get_seconds()
        t = self._theme
        if sec <= 0:
            self.label_countdown.configure(text=STATUS_ENTER_TIME, text_color=t.danger)
            return
        action = self._get_action()
        run_shutdown(sec, action)
        self._active_action = action
        self._remaining = sec
        self.label_countdown.configure(
            text=STATUS_TIME_LEFT.format(time=format_time(sec)),
            text_color=t.success,
        )
        self._action_bar.set_enabled(False)
        self._set_start_button_enabled(False)
        self._set_cancel_button_enabled(True)
        self._play_feedback_sound()
        self._persist_config()
        self._update_tray_tooltip()
        self._update_tray_menu()
        self._tick()

    def _tick(self) -> None:
        if getattr(self, "_remaining", 0) <= 0:
            self._active_action = None
            self._action_bar.set_enabled(True)
            self._set_start_button_enabled(self._is_time_valid())
            self._set_cancel_button_enabled(False)
            self.label_countdown.configure(text="")
            self._update_tray_tooltip()
            self._update_tray_menu()
            self._play_feedback_sound()
            return
        self._remaining -= 1
        action = self._active_action or self._get_action()
        run_shutdown(self._remaining, action)
        self.label_countdown.configure(
            text=STATUS_TIME_LEFT.format(time=format_time(self._remaining)),
            text_color=self._theme.success,
        )
        self._update_tray_tooltip()
        self._job = self.after(1000, self._tick)

    def _cancel_timer(self) -> None:
        if self._remaining <= 0:
            return
        cancel_shutdown()
        self._active_action = None
        self._remaining = 0
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.label_countdown.configure(text=STATUS_TIMER_CANCELLED, text_color=self._theme.text_muted)
        self._action_bar.set_enabled(True)
        self._set_start_button_enabled(self._is_time_valid())
        self._set_cancel_button_enabled(False)
        self._play_feedback_sound()
        self._update_tray_tooltip()
        self._update_tray_menu()
