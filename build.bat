@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Installing dependencies...
pip install -r requirements.txt -q
pip install pyinstaller -q

echo.
echo Building EXE...
echo Close ShutdownTimer.exe if it is running.
set ICON=
if exist "icon.ico" set ICON=--icon=icon.ico --add-data "icon.ico;."
pyinstaller --onefile --windowed --name "ShutdownTimer" %ICON% --clean run.py

if %ERRORLEVEL% equ 0 (
    echo.
    echo Done: dist\ShutdownTimer.exe
    explorer dist
) else (
    echo Build failed.
    pause
)
