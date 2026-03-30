"""Управление автозапуском через HKCU\\...\\Run."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

try:
    import winreg
except ImportError:  # pragma: no cover - только Windows
    winreg = None  # type: ignore[assignment]


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "ShutdownTimer"


def _build_launch_command() -> str:
    if getattr(sys, "frozen", False):
        return f"\"{Path(sys.executable)}\""
    script = Path(__file__).resolve().parents[1] / "run.py"
    python = Path(sys.executable)
    return f"\"{python}\" \"{script}\""


def set_autostart(enabled: bool) -> bool:
    if winreg is None:
        return False
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE)
        if enabled:
            winreg.SetValueEx(key, RUN_VALUE_NAME, 0, winreg.REG_SZ, _build_launch_command())
        else:
            try:
                winreg.DeleteValue(key, RUN_VALUE_NAME)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except OSError:
        return False


def is_autostart_enabled() -> bool:
    if winreg is None:
        return False
    value = get_autostart_command()
    return bool(value)


def get_autostart_command() -> Optional[str]:
    if winreg is None:
        return None
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(key, RUN_VALUE_NAME)
        winreg.CloseKey(key)
        return str(value)
    except OSError:
        return None
