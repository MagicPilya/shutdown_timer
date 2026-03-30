"""Таймер выключения ПК — GUI на CustomTkinter."""

from .main import main
from .app import ShutdownTimerApp
from .theme import Theme, DEFAULT_THEME
from .version import __version__

__all__ = ["main", "ShutdownTimerApp", "Theme", "DEFAULT_THEME", "__version__"]
