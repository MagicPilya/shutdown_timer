"""Цветовая схема приложения."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    """Цвета интерфейса."""

    # Общий фон окна
    bg: str = "#020617"  # тёмный, слегка синеватый

    # Карточки и элементы управления
    surface: str = "#111827"
    border: str = "#1f2937"

    # Акцентные цвета (основная кнопка, выделения)
    accent: str = "#6366f1"
    accent_hover: str = "#4f46e5"

    # Текст
    text: str = "#e5e7eb"
    text_muted: str = "#9ca3af"

    # Статусные цвета
    danger: str = "#ef4444"
    success: str = "#22c55e"

    # Кнопка Cancel (вторичная / обводка)
    cancel_bg: str = "#0b1220"
    cancel_hover: str = "#1f2937"


DEFAULT_THEME = Theme()
