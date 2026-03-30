"""Точка входа приложения."""
import sys
import platform
import logging

if platform.system() != "Windows":
    print("This script is for Windows only.")
    sys.exit(1)

try:
    import customtkinter as ctk
except ImportError:
    print("Install: pip install customtkinter")
    sys.exit(1)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

from .config import get_logs_dir
from .strings import APP_NAME, MSG_ALREADY_RUNNING


def _setup_logging() -> None:
    logs_dir = get_logs_dir()
    log_path = logs_dir / "app.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.FileHandler(log_path, encoding="utf-8")],
    )


def _ensure_single_instance() -> bool:
    """Возвращает True, если можно запускаться (первый экземпляр). False — уже запущен."""
    import ctypes

    kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    ERROR_ALREADY_EXISTS = 183
    mutex_name = "Global\\ShutdownTimer_SingleInstance"

    handle = kernel32.CreateMutexW(None, True, mutex_name)
    if not handle:
        return True  # при ошибке создания не блокируем запуск
    if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        # Уже есть экземпляр — покажем предупреждение и не будем запускаться
        try:
            user32.MessageBoxW(
                None,
                MSG_ALREADY_RUNNING,
                APP_NAME,
                0x40,  # MB_ICONINFORMATION
            )
        except Exception:
            pass
        return False
    return True


def main() -> None:
    _setup_logging()
    if not _ensure_single_instance():
        # Уже запущен — тихо выходим (можно показать сообщение или вывести в консоль)
        sys.exit(0)
    from .app import ShutdownTimerApp
    app = ShutdownTimerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
