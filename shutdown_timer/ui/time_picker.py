"""Блок выбора часов и минут: ввод, кнопки +/−, колёсико мыши."""
from typing import Callable, Optional

import customtkinter as ctk
import tkinter as tk

from ..constants import SPIN_BTN_HEIGHT, SPIN_BTN_WIDTH
from ..theme import Theme


class TimePicker(ctk.CTkFrame):
    """Выбор часов и минут с клавиатурным вводом, кнопками +/− и колесом."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        theme: Theme,
        font_fn: Callable[[int, str], ctk.CTkFont],
        inc_hours: Callable[[], None],
        dec_hours: Callable[[], None],
        inc_minutes: Callable[[], None],
        dec_minutes: Callable[[], None],
        on_spin_press: Callable[[Callable[[], None]], None],
        on_spin_release: Callable[[], None],
        on_hours_input: Callable[[str], None],
        on_minutes_input: Callable[[str], None],
        on_input_focus_out: Callable[[], None],
    ) -> None:
        super().__init__(parent, fg_color="transparent")
        self._theme = theme
        self._font = font_fn
        self._inc_hours = inc_hours
        self._dec_hours = dec_hours
        self._inc_minutes = inc_minutes
        self._dec_minutes = dec_minutes
        self._on_spin_press = on_spin_press
        self._on_spin_release = on_spin_release
        self._on_hours_input = on_hours_input
        self._on_minutes_input = on_minutes_input
        self._on_input_focus_out = on_input_focus_out
        self.col_hours: ctk.CTkFrame
        self.col_minutes: ctk.CTkFrame
        self.entry_hours: ctk.CTkEntry
        self.entry_minutes: ctk.CTkEntry
        self._entry_shells: dict[ctk.CTkEntry, ctk.CTkFrame] = {}
        self._shell_entries: dict[ctk.CTkFrame, ctk.CTkEntry] = {}
        self._entry_bg_colors: dict[ctk.CTkEntry, str] = {}
        self._entry_border_jobs: dict[ctk.CTkEntry, str] = {}
        self._focused_entry: Optional[ctk.CTkEntry] = None
        self._hovered_entry: Optional[ctk.CTkEntry] = None
        self._typing_entry: Optional[ctk.CTkEntry] = None
        self._typing_reset_job: Optional[str] = None
        self._time_valid: bool = True
        self._validate_numeric_cmd = (self.register(self._validate_numeric_input), "%P", "%d")
        self._build()

    def _build(self) -> None:
        row_time = ctk.CTkFrame(self, fg_color="transparent")
        row_time.pack(fill="x", pady=(0, 14))

        self.col_hours = ctk.CTkFrame(row_time, fg_color="transparent")
        self.col_hours.pack(side="left", expand=True)
        ctk.CTkLabel(
            self.col_hours,
            text="HOURS",
            font=self._font(11),
            text_color=self._theme.text_muted,
        ).pack(pady=(0, 4))
        self.entry_hours = self._create_time_entry(
            self.col_hours,
            value="0",
            on_change=self._on_hours_input,
        )
        self._add_spin_buttons(
            self.col_hours,
            self._inc_hours,
            self._dec_hours,
        )

        self.col_minutes = ctk.CTkFrame(row_time, fg_color="transparent")
        self.col_minutes.pack(side="left", expand=True)
        ctk.CTkLabel(
            self.col_minutes,
            text="MINUTES",
            font=self._font(11),
            text_color=self._theme.text_muted,
        ).pack(pady=(0, 4))
        self.entry_minutes = self._create_time_entry(
            self.col_minutes,
            value="30",
            on_change=self._on_minutes_input,
        )
        self._add_spin_buttons(
            self.col_minutes,
            self._inc_minutes,
            self._dec_minutes,
        )
        ctk.CTkLabel(
            self,
            text="Use mouse wheel, arrows, or number keys",
            font=self._font(10),
            text_color=self._theme.text_muted,
        ).pack()
        self._apply_entry_styles()

    def _create_time_entry(
        self,
        parent: ctk.CTkFrame,
        value: str,
        on_change: Callable[[str], None],
    ) -> ctk.CTkEntry:
        shell = ctk.CTkFrame(
            parent,
            width=108,
            height=74,
            corner_radius=18,
            fg_color=self._theme.bg,
            border_width=1,
            border_color=self._theme.border,
        )
        shell.pack(pady=2)
        shell.pack_propagate(False)

        entry = ctk.CTkEntry(
            shell,
            width=96,
            justify="center",
            font=self._font(42, "bold"),
            fg_color="transparent",
            border_width=0,
            text_color=self._theme.text,
            insertwidth=0,
            insertborderwidth=0,
            validate="key",
            validatecommand=self._validate_numeric_cmd,
        )
        entry.pack(expand=True)
        entry.insert(0, value)
        self._disable_caret(entry, self._theme.bg)
        entry.bind("<Button-1>", lambda _event: self._on_entry_click(entry), add="+")
        entry.bind("<KeyRelease>", lambda _event: self._on_entry_key_release(entry, on_change), add="+")
        entry.bind("<Left>", lambda _event: "break")
        entry.bind("<Right>", lambda _event: "break")
        entry.bind("<Home>", lambda _event: "break")
        entry.bind("<End>", lambda _event: "break")
        entry.bind("<FocusIn>", lambda _event: self._on_entry_focus(entry), add="+")
        entry.bind("<FocusOut>", lambda _event: self._on_entry_blur(), add="+")
        entry.bind("<Enter>", lambda _event: self._on_entry_hover(entry), add="+")
        entry.bind("<Leave>", lambda _event: self._schedule_hover_sync(), add="+")
        shell.bind("<Enter>", lambda _event: self._on_entry_hover(entry), add="+")
        shell.bind("<Leave>", lambda _event: self._schedule_hover_sync(), add="+")
        self._entry_shells[entry] = shell
        self._shell_entries[shell] = entry
        self._entry_bg_colors[entry] = self._theme.bg
        return entry

    def _validate_numeric_input(self, proposed: str, action: str) -> bool:
        if action == "0":
            return True
        return len(proposed) <= 2 and proposed.isdigit()

    def set_time_valid(self, valid: bool) -> None:
        self._time_valid = valid
        self._apply_entry_styles()

    def _on_entry_focus(self, entry: ctk.CTkEntry) -> None:
        self._focused_entry = entry
        self._apply_entry_styles()
        self.after_idle(lambda: self._keep_cursor_at_end(entry))

    def _on_entry_click(self, entry: ctk.CTkEntry) -> None:
        try:
            entry.focus_set()
        except Exception:
            pass
        self.after_idle(lambda: self._keep_cursor_at_end(entry))

    def _on_entry_key_release(self, entry: ctk.CTkEntry, on_change: Callable[[str], None]) -> None:
        self._mark_entry_typing(entry)
        on_change(entry.get())
        self.after_idle(lambda: self._keep_cursor_at_end(entry))

    def _on_entry_blur(self) -> None:
        self.after(10, self._sync_focus_and_style)
        self._on_input_focus_out()

    def _sync_focus_and_style(self) -> None:
        focused = self.focus_get()
        if focused in self._entry_shells:
            self._focused_entry = focused
        else:
            self._focused_entry = None
        self._apply_entry_styles()

    def _on_entry_hover(self, entry: ctk.CTkEntry) -> None:
        self._hovered_entry = entry
        self._apply_entry_styles()

    def _schedule_hover_sync(self) -> None:
        self.after(10, self._sync_hover_from_pointer)

    def _sync_hover_from_pointer(self) -> None:
        widget = self.winfo_containing(self.winfo_pointerx(), self.winfo_pointery())
        hovered_entry: Optional[ctk.CTkEntry] = None
        while widget is not None:
            if widget in self._entry_shells:
                hovered_entry = widget
                break
            if widget in self._shell_entries:
                hovered_entry = self._shell_entries[widget]
                break
            widget = getattr(widget, "master", None)
        self._hovered_entry = hovered_entry
        self._apply_entry_styles()

    def _apply_entry_styles(self) -> None:
        normal_border = self._theme.border
        accent_border = self._theme.accent
        hover_border = self._theme.accent_hover
        typing_border = self._theme.accent
        error_border = self._theme.danger

        for entry, shell in self._entry_shells.items():
            if not self._time_valid:
                border = error_border
                bg = "#16090b"
            elif entry == self._typing_entry:
                border = typing_border
                bg = "#111c43"
            elif entry == self._focused_entry:
                border = accent_border
                bg = "#0a1027"
            elif entry == self._hovered_entry:
                border = hover_border
                bg = "#070d1f"
            else:
                border = normal_border
                bg = self._theme.bg
            self._animate_shell_style(entry, shell, target_border=border, target_bg=bg)

    def _animate_shell_style(
        self,
        entry: ctk.CTkEntry,
        shell: ctk.CTkFrame,
        target_border: str,
        target_bg: str,
    ) -> None:
        if job := self._entry_border_jobs.get(entry):
            self.after_cancel(job)

        start_border = shell.cget("border_color")
        if not isinstance(start_border, str):
            start_border = self._theme.border
        start_bg = self._entry_bg_colors.get(entry, self._theme.bg)

        steps = 6
        interval_ms = 18
        step_idx = 0

        def animate_step() -> None:
            nonlocal step_idx
            ratio = step_idx / steps
            border_color = self._mix_hex(start_border, target_border, ratio)
            bg_color = self._mix_hex(start_bg, target_bg, ratio)
            shell.configure(border_color=border_color, fg_color=bg_color)
            self._disable_caret(entry, bg_color)
            self._entry_bg_colors[entry] = bg_color

            if step_idx >= steps:
                self._entry_border_jobs.pop(entry, None)
                return

            step_idx += 1
            self._entry_border_jobs[entry] = self.after(interval_ms, animate_step)

        animate_step()

    def _mix_hex(self, from_color: str, to_color: str, ratio: float) -> str:
        fr, fg, fb = self._hex_to_rgb(from_color)
        tr, tg, tb = self._hex_to_rgb(to_color)
        rr = int(fr + (tr - fr) * ratio)
        rg = int(fg + (tg - fg) * ratio)
        rb = int(fb + (tb - fb) * ratio)
        return f"#{rr:02x}{rg:02x}{rb:02x}"

    def _hex_to_rgb(self, value: str) -> tuple[int, int, int]:
        color = value.lstrip("#")
        if len(color) != 6:
            return (31, 41, 55)
        return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)

    def _disable_caret(self, entry: ctk.CTkEntry, bg_color: str) -> None:
        """Принудительно скрываем каретку даже в активном фокусе."""
        try:
            inner = entry._entry  # type: ignore[attr-defined]
            inner.configure(
                insertwidth=0,
                insertontime=0,
                insertofftime=0,
                insertbackground=bg_color,
            )
        except Exception:
            pass

    def _keep_cursor_at_end(self, entry: ctk.CTkEntry) -> None:
        try:
            entry.icursor("end")
            entry.select_clear()
        except Exception:
            pass

    def _mark_entry_typing(self, entry: ctk.CTkEntry) -> None:
        self._typing_entry = entry
        self._apply_entry_styles()
        if self._typing_reset_job:
            self.after_cancel(self._typing_reset_job)
        self._typing_reset_job = self.after(420, self._clear_typing_highlight)

    def _clear_typing_highlight(self) -> None:
        self._typing_reset_job = None
        self._typing_entry = None
        self._apply_entry_styles()

    def _add_spin_buttons(
        self,
        parent: ctk.CTkFrame,
        inc: Callable[[], None],
        dec: Callable[[], None],
    ) -> None:
        btn_style = dict(
            width=SPIN_BTN_WIDTH,
            height=SPIN_BTN_HEIGHT,
            font=self._font(16, "bold"),
            fg_color=self._theme.border,
            hover_color=self._theme.accent,
            corner_radius=999,
        )
        btn_inc = ctk.CTkButton(parent, text="+", **btn_style)
        btn_inc.pack(pady=(4, 2))
        btn_dec = ctk.CTkButton(parent, text="−", **btn_style)
        btn_dec.pack(pady=2)

        def on_inc_press(_event: tk.Event) -> None:
            self._on_spin_press(inc)

        def on_dec_press(_event: tk.Event) -> None:
            self._on_spin_press(dec)

        def on_release(_event: tk.Event) -> None:
            self._on_spin_release()

        btn_inc.bind("<Button-1>", on_inc_press)
        btn_inc.bind("<ButtonRelease-1>", on_release)
        btn_inc.bind("<Leave>", on_release)
        btn_dec.bind("<Button-1>", on_dec_press)
        btn_dec.bind("<ButtonRelease-1>", on_release)
        btn_dec.bind("<Leave>", on_release)
