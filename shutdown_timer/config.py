"""Загрузка/сохранение пользовательских настроек в %APPDATA%."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from .shutdown import Action

ThemeMode = Literal["dark", "light", "system"]


@dataclass
class AppConfig:
    hours: int = 0
    minutes: int = 30
    action: Action = "shutdown"
    theme_mode: ThemeMode = "dark"
    sound_enabled: bool = True
    autostart_enabled: bool = False


def get_appdata_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        root = Path(appdata)
    else:
        root = Path.home() / "AppData" / "Roaming"
    path = root / "ShutdownTimer"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_config_path() -> Path:
    return get_appdata_dir() / "config.json"


def get_logs_dir() -> Path:
    path = get_appdata_dir() / "logs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_config() -> AppConfig:
    path = get_config_path()
    if not path.is_file():
        return AppConfig()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return AppConfig()
    cfg = AppConfig()
    cfg.hours = _clamp_int(raw.get("hours"), 0, 23, cfg.hours)
    cfg.minutes = _clamp_int(raw.get("minutes"), 0, 59, cfg.minutes)
    action = raw.get("action")
    if action in ("shutdown", "restart"):
        cfg.action = action
    mode = raw.get("theme_mode")
    if mode in ("dark", "light", "system"):
        cfg.theme_mode = mode
    cfg.sound_enabled = bool(raw.get("sound_enabled", cfg.sound_enabled))
    cfg.autostart_enabled = bool(raw.get("autostart_enabled", cfg.autostart_enabled))
    return cfg


def save_config(cfg: AppConfig) -> None:
    path = get_config_path()
    try:
        path.write_text(
            json.dumps(asdict(cfg), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError:
        # Конфиг не критичен для работы таймера.
        return


def _clamp_int(value: object, minimum: int, maximum: int, fallback: int) -> int:
    try:
        num = int(value)
    except Exception:
        return fallback
    return max(minimum, min(maximum, num))
