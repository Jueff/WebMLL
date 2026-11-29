@echo off
REM Datei-Version: 1.00 (2026-11-29) - run_install.cmd
REM Startet install_windows.cmd fuer den Installer ohne eigenes Fenster. Die Ausgabe geht in die Protokolldatei (Argument 1),
REM der Exitcode in die Datei (Argument 2). Der Installer zeigt das Protokoll in seinem eigenen Fenster.
chcp 1252 >nul
REM Python schreibt sonst gepuffert: die Zeilen erscheinen erst am Ende im Protokoll
set "PYTHONUNBUFFERED=1"
call "%~dp0install_windows.cmd" /nopause /yes > "%~1" 2>&1
echo %ERRORLEVEL% > "%~2"
