"""Сборка основного содержимого окна таймера."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import customtkinter as ctk

from ..constants import CARD_INNER_PADX, CARD_INNER_PADY, MAIN_BTN_HEIGHT, PAD
from ..strings import APP_NAME, APP_SUBTITLE
from ..theme import Theme
from .action_bar import ActionBar
from .preset_bar import PresetBar
from .time_picker import TimePicker
from .title_bar import TitleBar


@dataclass
class MainViewRefs:
    time_picker: TimePicker
    preset_buttons: dict[int, ctk.CTkButton]
    action_var: ctk.StringVar
    action_bar: ActionBar
    col_hours: ctk.CTkFrame
    col_minutes: ctk.CTkFrame
    entry_hours: ctk.CTkEntry
    entry_minutes: ctk.CTkEntry
    label_countdown: ctk.CTkLabel
    btn_start: ctk.CTkButton
    btn_cancel: ctk.CTkButton


def build_main_view(
    app: ctk.CTk,
    theme: Theme,
    font_fn: Callable[[int, str], ctk.CTkFont],
    preset_minutes: tuple[int, ...],
    action_choices: list[tuple[str, str]],
) -> MainViewRefs:
    TitleBar(app, theme, font_fn, app._hide_to_tray, app._start_move, app._on_move)

    content = ctk.CTkFrame(app, fg_color="transparent")
    content.pack(fill="both", expand=True)

    ctk.CTkLabel(content, text=APP_NAME, font=font_fn(20, "bold"), text_color=theme.text).pack(pady=(PAD, 2))
    ctk.CTkLabel(content, text=APP_SUBTITLE, font=font_fn(11), text_color=theme.text_muted).pack(pady=(0, 10))

    preset_bar = PresetBar(content, theme, font_fn, preset_minutes, app._on_preset_click)

    card = ctk.CTkFrame(
        content,
        fg_color=theme.surface,
        corner_radius=12,
        border_width=1,
        border_color=theme.border,
    )
    card.pack(padx=PAD, pady=(0, PAD))
    inner = ctk.CTkFrame(card, fg_color="transparent")
    inner.pack(padx=CARD_INNER_PADX, pady=CARD_INNER_PADY, fill="x")

    time_picker = TimePicker(
        inner,
        theme,
        font_fn,
        app._inc_hours,
        app._dec_hours,
        app._inc_minutes,
        app._dec_minutes,
        app._on_spin_press,
        app._on_spin_release,
        app._on_hours_input_change,
        app._on_minutes_input_change,
        app._on_time_input_focus_out,
    )
    time_picker.pack(fill="x", pady=(0, 14))
    app._bind_wheel(time_picker.col_hours, app._on_wheel_hours)
    app._bind_wheel(time_picker.col_minutes, app._on_wheel_minutes)
    app._bind_wheel(time_picker.entry_hours, app._on_wheel_hours)
    app._bind_wheel(time_picker.entry_minutes, app._on_wheel_minutes)
    app.bind("<MouseWheel>", app._on_wheel_by_cursor)
    app.bind("<Motion>", app._on_app_mouse_motion, add="+")

    action_var = ctk.StringVar(value="shutdown")
    action_bar = ActionBar(inner, theme, font_fn, action_choices, action_var, app._on_action_change)
    action_bar.pack(fill="x", anchor="w")

    label_countdown = ctk.CTkLabel(inner, text="", font=font_fn(12), text_color=theme.text_muted)
    label_countdown.pack(pady=(0, 8), anchor="w")

    ctk.CTkLabel(inner, text="Control", font=font_fn(11), text_color=theme.text_muted).pack(anchor="w")
    action_wrap = ctk.CTkFrame(
        inner,
        fg_color=theme.bg,
        corner_radius=12,
        border_width=1,
        border_color=theme.border,
    )
    action_wrap.pack(fill="x", pady=(2, 0))

    row = ctk.CTkFrame(action_wrap, fg_color="transparent")
    row.pack(fill="x", padx=8, pady=8)

    btn_start = ctk.CTkButton(
        row,
        text="Start",
        font=font_fn(13, "bold"),
        height=MAIN_BTN_HEIGHT,
        border_spacing=0,
        fg_color=theme.cancel_bg,
        hover_color=theme.cancel_hover,
        text_color=theme.success,
        border_width=1,
        border_color=theme.success,
        corner_radius=10,
        command=app._start_timer,
    )
    btn_start.pack(side="left", fill="x", expand=True, padx=(0, 4))

    btn_cancel = ctk.CTkButton(
        row,
        text="Cancel",
        font=font_fn(13, "bold"),
        height=MAIN_BTN_HEIGHT,
        border_spacing=0,
        fg_color=theme.cancel_bg,
        hover_color=theme.cancel_hover,
        text_color=theme.danger,
        border_width=1,
        border_color=theme.danger,
        corner_radius=10,
        command=app._cancel_timer,
    )
    btn_cancel.pack(side="left", fill="x", expand=True, padx=(4, 0))

    return MainViewRefs(
        time_picker=time_picker,
        preset_buttons=preset_bar.buttons,
        action_var=action_var,
        action_bar=action_bar,
        col_hours=time_picker.col_hours,
        col_minutes=time_picker.col_minutes,
        entry_hours=time_picker.entry_hours,
        entry_minutes=time_picker.entry_minutes,
        label_countdown=label_countdown,
        btn_start=btn_start,
        btn_cancel=btn_cancel,
    )
