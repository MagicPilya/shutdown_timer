"""Виджеты главного окна: заголовок, выбор времени, пресеты, действие."""

from .title_bar import TitleBar
from .time_picker import TimePicker
from .preset_bar import PresetBar
from .action_bar import ActionBar
from .main_view import MainViewRefs, build_main_view

__all__ = ["TitleBar", "TimePicker", "PresetBar", "ActionBar", "MainViewRefs", "build_main_view"]
