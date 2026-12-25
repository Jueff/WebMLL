@echo off
REM Datei-Version: 1.00 (2026-11-27) - build_setup.cmd
REM Baut MobaLedLib_Studio_Setup.exe aus MobaLedLib_Studio.iss (Inno Setup 6 muss installiert sein).
setlocal EnableExtensions
cd /d "%~dp0"
set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
if not defined ISCC (
  echo Inno Setup 6 wurde nicht gefunden.
  echo Bitte von https://jrsoftware.org/isdl.php installieren ^(kostenlos^) und dieses Skript noch einmal starten.
  pause
  exit /b 1
)
echo Inno Setup: %ISCC%
REM Version 1.01: Programmversion aus der Zeile "# Version:" von webmobaledlib.py (eine Quelle fuer Programm und Installer)
set "APPVER="
for /f "usebackq delims=" %%V in (`powershell -NoProfile -Command "(Select-String -Path '..\..\webmobaledlib.py' -Pattern '^# Version:\s+(\S+)' | Select-Object -First 1).Matches.Groups[1].Value"`) do set "APPVER=%%V"
if not defined APPVER (
  echo FEHLER: Die Version steht nicht in ..\..\webmobaledlib.py ^(Zeile "# Version:"^).
  pause
  exit /b 1
)
echo Version: %APPVER%
echo Baue MobaLedLib_Studio_Setup_V%APPVER%.exe ... ^(dauert einige Minuten, das Programm ist gross^)
"%ISCC%" "/DMyAppVersion=%APPVER%" "MobaLedLib_Studio.iss"
if errorlevel 1 (
  echo FEHLER beim Bauen des Installers. Meldungen oben pruefen.
  pause
  exit /b 1
)
echo.
echo Fertig: %~dp0output\MobaLedLib_Studio_Setup_V%APPVER%.exe
pause
exit /b 0
