"""Вспомогательные функции форматирования и UI."""
import os
import sys
from typing import Any, Optional


def format_time(sec: int) -> str:
    """Человекочитаемый формат времени (например: 1 h 30 min 5 s)."""
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    if h:
        return f"{h} h {m} min {s} s"
    if m:
        return f"{m} min {s} s"
    return f"{s} s"


def format_time_short(sec: int) -> str:
    """Краткий формат для подсказки в трее (например: 1h 30m 5s)."""
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    if h:
        return f"{h}h {m}m {s}s"
    if m:
        return f"{m}m {s}s"
    return f"{s}s"


def find_icon_path() -> Optional[str]:
    """Путь к icon.ico (работает и из exe, и из исходников)."""
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base, "icon.ico")
    return path if os.path.isfile(path) else None


def get_dpi_scale(widget: Any) -> float:
    """Возвращает коэффициент масштабирования DPI (1.0 = 100%)."""
    try:
        dpi = float(widget.winfo_fpixels("1i"))
        if dpi > 0:
            return min(max(dpi / 96.0, 1.0), 2.5)
    except Exception:
        pass

    try:
        tk_scaling = float(widget.tk.call("tk", "scaling"))
        # Для Tk baseline 100% обычно равен 96/72 px на point.
        baseline = 96.0 / 72.0
        return min(max(tk_scaling / baseline, 1.0), 2.5)
    except Exception:
        return 1.0
