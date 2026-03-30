"""Окна настроек и About."""

from __future__ import annotations

import os
import tkinter as tk
import webbrowser
from pathlib import Path
from typing import Callable

import customtkinter as ctk

from .config import ThemeMode


class SettingsWindow(ctk.CTkToplevel):
    def __init__(
        self,
        parent: ctk.CTk,
        initial_theme_mode: ThemeMode,
        initial_sound_enabled: bool,
        initial_autostart_enabled: bool,
        on_save: Callable[[ThemeMode, bool, bool], None],
    ) -> None:
        super().__init__(parent)
        self.title("Settings")
        self.geometry("360x230")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._on_save = on_save

        self._theme_var = ctk.StringVar(value=initial_theme_mode)
        self._sound_var = tk.BooleanVar(value=initial_sound_enabled)
        self._autostart_var = tk.BooleanVar(value=initial_autostart_enabled)

        root = ctk.CTkFrame(self, fg_color="transparent")
        root.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(root, text="Theme").pack(anchor="w")
        ctk.CTkOptionMenu(
            root,
            values=["dark", "light", "system"],
            variable=self._theme_var,
        ).pack(fill="x", pady=(4, 12))

        ctk.CTkCheckBox(
            root,
            text="Enable sound feedback",
            variable=self._sound_var,
            onvalue=True,
            offvalue=False,
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkCheckBox(
            root,
            text="Start with Windows",
            variable=self._autostart_var,
            onvalue=True,
            offvalue=False,
        ).pack(anchor="w", pady=(0, 16))

        actions = ctk.CTkFrame(root, fg_color="transparent")
        actions.pack(fill="x")
        ctk.CTkButton(actions, text="Cancel", command=self.destroy).pack(side="right")
        ctk.CTkButton(actions, text="Save", command=self._save).pack(side="right", padx=(0, 8))

        self.after(20, self._bring_front)

    def _bring_front(self) -> None:
        self.lift()
        self.focus_force()

    def _save(self) -> None:
        self._on_save(
            self._theme_var.get(),  # type: ignore[arg-type]
            bool(self._sound_var.get()),
            bool(self._autostart_var.get()),
        )
        self.destroy()


class AboutWindow(ctk.CTkToplevel):
    def __init__(
        self,
        parent: ctk.CTk,
        version: str,
        repo_url: str,
        logs_dir: Path,
    ) -> None:
        super().__init__(parent)
        self.title("About")
        self.geometry("420x220")
        self.resizable(False, False)
        self.transient(parent)

        root = ctk.CTkFrame(self, fg_color="transparent")
        root.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(root, text=f"Shutdown Timer v{version}", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(root, text=repo_url).pack(anchor="w", pady=(6, 10))

        ctk.CTkButton(
            root,
            text="Open repository",
            command=lambda: webbrowser.open(repo_url),
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(root, text=f"Logs: {logs_dir}").pack(anchor="w", pady=(0, 8))
        ctk.CTkButton(root, text="Open logs folder", command=lambda: _open_folder(logs_dir)).pack(anchor="w")

        ctk.CTkButton(root, text="Close", command=self.destroy).pack(anchor="e", pady=(18, 0))
        self.after(20, self._bring_front)

    def _bring_front(self) -> None:
        self.lift()
        self.focus_force()


def _open_folder(path: Path) -> None:
    try:
        os.startfile(str(path))  # type: ignore[attr-defined]
    except Exception:
        pass
