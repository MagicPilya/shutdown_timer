"""Вызов Windows shutdown / restart и отмена."""
import subprocess
from typing import Literal

Action = Literal["shutdown", "restart"]

_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def run_shutdown(seconds: int, action: Action = "shutdown") -> None:
    """Запланировать выключение или перезагрузку через seconds секунд."""
    if action == "shutdown":
        subprocess.run(
            ["shutdown", "/s", "/t", str(seconds)],
            check=False,
            creationflags=_CREATE_NO_WINDOW,
        )
    elif action == "restart":
        subprocess.run(
            ["shutdown", "/r", "/t", str(seconds)],
            check=False,
            creationflags=_CREATE_NO_WINDOW,
        )


def cancel_shutdown() -> None:
    """Отменить запланированное выключение/перезагрузку."""
    subprocess.run(
        ["shutdown", "/a"],
        check=False,
        creationflags=_CREATE_NO_WINDOW,
    )
