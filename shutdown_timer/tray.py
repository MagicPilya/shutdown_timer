"""Иконка и меню в системном трее."""
from typing import Callable, Optional

from .strings import TRAY_ABOUT, TRAY_AUTOSTART, TRAY_CANCEL, TRAY_EXIT, TRAY_SETTINGS

# Опциональные зависимости — приложение работает и без них (сворачивание в минимизацию)
try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False


def create_tray_image(size: int = 64) -> "Image.Image":
    """Создать изображение иконки для трея (часы)."""
    if not TRAY_AVAILABLE:
        raise RuntimeError("pystray/Pillow not installed")
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4, 4, size - 4, size - 4], outline=(99, 102, 241), width=3)
    draw.line([32, 32, 32, 14], fill=(99, 102, 241), width=2)
    draw.line([32, 32, 46, 32], fill=(99, 102, 241), width=2)
    return img


def create_tray_menu(
    show_hide_label: str,
    autostart_enabled: bool,
    cancel_enabled: bool,
    exit_enabled: bool,
    on_show_hide: Callable[[], None],
    on_settings: Callable[[], None],
    on_about: Callable[[], None],
    on_autostart_toggle: Callable[[], None],
    on_cancel: Callable[[], None],
    on_quit: Callable[[], None],
) -> "pystray.Menu":
    """Собрать меню трея (без lambda в пунктах — стабильнее на Windows)."""
    if not TRAY_AVAILABLE:
        raise RuntimeError("pystray not installed")
    return pystray.Menu(
        pystray.MenuItem(show_hide_label, on_show_hide, default=True),
        pystray.MenuItem(TRAY_SETTINGS, on_settings),
        pystray.MenuItem(TRAY_ABOUT, on_about),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(TRAY_AUTOSTART, on_autostart_toggle, checked=lambda _: autostart_enabled),
        pystray.MenuItem(TRAY_CANCEL, on_cancel, enabled=cancel_enabled),
        pystray.MenuItem(TRAY_EXIT, on_quit, enabled=exit_enabled),
    )


def run_tray_icon(icon: "pystray.Icon") -> None:
    """Запустить иконку в текущем потоке (обычно вызывается из daemon-потока)."""
    if TRAY_AVAILABLE:
        icon.run()
