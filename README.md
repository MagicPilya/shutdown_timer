# Shutdown Timer

Windows desktop app to schedule shutdown or restart after a set delay. Minimal UI, system tray, stays in sync with Windows `shutdown` command.

![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python)

## Features

- **Time picker** — hours and minutes with ▲/▼ and mouse wheel (one step per notch)
- **Presets** — 30, 60, 90, 120 minutes
- **Preset tooltips** — hover shows e.g. `Выключить через 30 минут`
- **Action** — shutdown or restart
- **Start / Cancel** — in the window and in the tray menu
- **System tray** — closing the window minimizes to tray; tray tooltip shows remaining time
- **Settings/About** — separate windows (theme, sound, autostart, version, repo, logs path)
- **Persistence** — remembers last hours/minutes/action and settings in `%APPDATA%\ShutdownTimer\config.json`
- **Autostart** — toggle from Settings or tray menu (HKCU Run key)
- **Sync** — every second the app re-sends the remaining time to Windows

**Windows only** (uses `shutdown.exe`).

---

## Quick start (run from source)

**Requirements:** Python 3.8+, Windows 10/11

```bash
git clone https://github.com/YOUR_USERNAME/shutdown-timer.git
cd shutdown-timer
pip install -r requirements.txt
python run.py
```

Or: `python -m shutdown_timer`.

That’s it. If `pystray` and `Pillow` are missing, closing the window will only minimize to the taskbar (no tray icon).

---

## Build EXE (no Python needed on target PC)

**One command:**

```bash
build.bat
```

This installs dependencies and PyInstaller (if needed), then builds **dist\ShutdownTimer.exe**. Copy that file to any Windows PC and run it.

**Note:** Close ShutdownTimer.exe before building, or you may get “Permission denied” when overwriting the exe.

Manual build:

```bash
pip install -r requirements.txt pyinstaller
pyinstaller --onefile --windowed --name ShutdownTimer run.py
```

If the exe crashes with a customtkinter error:

```bash
pyinstaller --onefile --windowed --name ShutdownTimer --collect-all customtkinter run.py
```

Optional: if you have **icon.ico** in the folder, `build.bat` will use it for the exe icon.

---

## Installer (Inno Setup)

To get a setup wizard and shortcuts:

1. Build the exe (see above) so **dist\ShutdownTimer.exe** exists.
2. Install [Inno Setup](https://jrsoftware.org/isinfo.php).
3. Open **install.iss** in Inno Setup and compile (Build → Compile).
4. The installer is created in **installer_output/**.

---

## Project layout

```
shutdown_timer/
├── run.py              # Точка входа для exe и запуска
├── shutdown_timer.py   # Минимальный совместимый лаунчер (1 строка)
├── shutdown_timer/     # Пакет приложения
│   ├── __init__.py
│   ├── __main__.py     # python -m shutdown_timer
│   ├── main.py         # Инициализация, main()
│   ├── app.py          # Главное окно (ShutdownTimerApp)
│   ├── app_timer_mixin.py  # Таймер/валидация/обработчики времени
│   ├── app_tray_mixin.py   # Трей, Settings/About, автозапуск
│   ├── app_window_mixin.py # WinAPI поведение окна и перетаскивание
│   ├── ui/main_view.py     # Сборка основного UI-экрана
│   ├── config.py       # Конфиг в %APPDATA%\ShutdownTimer\config.json
│   ├── autostart.py    # Автозапуск (HKCU\...\Run)
│   ├── settings_dialog.py # Окна Settings / About
│   ├── strings.py      # Тексты интерфейса
│   ├── theme.py        # Цветовая схема
│   ├── shutdown.py     # shutdown / restart / cancel (Windows API)
│   ├── tray.py         # Иконка и меню в трее
│   └── utils.py        # Форматирование времени, путь к иконке
├── requirements.txt
├── build.bat
├── install.iss
├── README.md
└── .gitignore
```

---

## Dependencies

- **customtkinter** — GUI
- **pystray** — tray icon and menu
- **Pillow** — tray icon image

Install everything (run + build in one go):

```bash
pip install -r requirements.txt pyinstaller
```

Then either run `python run.py`, `python -m shutdown_timer`, or `build.bat`.

---

## Permissions note (shutdown.exe)

- App uses Windows `shutdown.exe` command.
- With installer setting `PrivilegesRequired=lowest`, regular user rights are enough for standard usage.
- If your organization blocks `shutdown` by policy, or app is installed in protected paths with extra restrictions, you may need elevated rights (run app/installer as admin).

---

## License

Use as you like. A link to the repo is appreciated but not required.
