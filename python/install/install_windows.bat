@echo off
REM Datei-Version: 1.19 (2026-12-26) - install_windows.bat
REM 1.19: Optionen /nopause (vom Setup-Programm: ohne Warten am Ende; Exitcode 0 = fertig, 2 = fertig, der Test meldet Probleme) und /yes (ohne Rueckfrage, Python per winget). Fehler von winget werden mit Fehlercode gemeldet. Vorhandene Python-Umgebung (venv_web) wird geprueft und bei Defekt neu angelegt
REM Datei-Version: 1.18 (2026-12-24) - install_windows.bat
REM 1.18: MLL_TK_ROOT entfaellt, das Programm braucht kein Tk mehr (Issue 241)
REM 1.17: Issue 237: bei Python 3.10 (kein Support mehr seit Oktober 2026) eine Warnung; die Installation laeuft weiter
REM 1.16: PlatformIO wird mit "python.exe -m platformio" geprueft und aufgerufen statt mit pio.exe: Smart App Control (Windows 11)
REM       blockt pio.exe, den unsignierten Starter von pip (WinError 4551). Das Programm legt dafuer penv\mll_bin\pio.cmd an (M08_ARDUINO 1.47).
REM 1.15: Als Administrator gestartet: am Ende bekommt der angemeldete Benutzer volle Rechte auf Programm-, Daten- und PlatformIO-Ordner
REM       (sonst stuerzte der Start ohne Administrator ab: Datenordner %APPDATA%\webMobaLedLib nicht beschreibbar)
REM 1.14: Pakete mit --upgrade und den getesteten Versionen aus constraints-web.txt (opentelemetry-api 1.46.0 brach FastAPI); ein erneuter Lauf repariert die Umgebung
REM 1.13: Symbol heisst MobaLedLib Studio; Symbole mit den frueheren Namen werden entfernt
REM 1.12: Anzeigename MobaLedLib Studio in den Meldungen (Name des Symbols unveraendert)
REM   1.11: git wird mit installiert (winget), PlatformIO braucht es fuer ESP32 und Pico; /nogit ueberspringt das
REM Installiert die Web-Oberflaeche von webMobaLedLib unter Windows: Python-Umgebung, Pakete, Programmsymbol und
REM eine Verknuepfung "webMobaLedLib" auf dem Desktop.
REM Aufruf: Doppelklick, oder mit Optionen:
REM   /ide       ARDUINO IDE 1.8.19 von arduino.cc laden und installieren (die IDE 2.x wird NICHT unterstuetzt), dazu /libs
REM   /libs      Bibliothek MobaLedLib (und FastLED in der geforderten Version) mit der ARDUINO IDE installieren
REM   /platformio PlatformIO (Ersatz fuer die ARDUINO IDE) in eine eigene Python-Umgebung %USERPROFILE%\.platformio\penv installieren (seit 1.10 der STANDARD, die Option bleibt gueltig)
REM   /nopio     PlatformIO NICHT installieren (zum Beispiel wer nur die ARDUINO IDE benutzt)
REM   /nogit     git NICHT installieren
REM   /nocheck   ohne den Test der Installation am Ende
REM   /nopause   ohne Warten am Ende, wenn alles gut ging (der Installer ruft so auf; bei Fehlern wird trotzdem gewartet)
setlocal EnableExtensions
set "NOCHECK=0"
set "NOPAUSE=0"
set "ASSUME_YES=0"
set "CHECKFAIL=0"
set "WITHIDE=0"
set "WITHLIBS=0"
set "WITHPIO=1"
set "WITHGIT=1"
set "FASTLED=3.9.12"
for %%A in (%*) do (
  if /i "%%A"=="/nocheck" set "NOCHECK=1"
  if /i "%%A"=="/nopause" set "NOPAUSE=1"
  if /i "%%A"=="/yes" set "ASSUME_YES=1"
  if /i "%%A"=="/libs" set "WITHLIBS=1"
  if /i "%%A"=="/platformio" set "WITHPIO=1"
  if /i "%%A"=="/nopio" set "WITHPIO=0"
  if /i "%%A"=="/nogit" set "WITHGIT=0"
  if /i "%%A"=="/ide" set "WITHIDE=1"
  if /i "%%A"=="/ide" set "WITHLIBS=1"
)
title MobaLedLib Studio - Installation
cd /d "%~dp0"
for %%I in ("%~dp0..") do set "APPDIR=%%~fI"
set "VENV=%APPDIR%\venv_web"

echo.
echo ============================================================
echo  MobaLedLib Studio - Installation der Web-Oberflaeche (Windows)
echo ============================================================
echo  Projektordner: %APPDIR%
echo.

if not exist "%APPDIR%\webmobaledlib.py" goto :kein_projekt

goto :suche_python

:kein_projekt
echo FEHLER: webmobaledlib.py nicht gefunden in %APPDIR%
echo Der Ordner "install" muss im Projektordner neben webmobaledlib.py liegen.
goto :fehler

:suche_python
REM --- 1. Python 3.10 oder neuer suchen
set "PY="
for %%C in ("py -3.13" "py -3.12" "py -3.11" "py -3.10" "py -3" "python") do (
  if not defined PY (
    %%~C -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>&1 && set "PY=%%~C"
  )
)
if defined PY goto :python_ok

REM Python-Ordner, die direkt nach einer frischen Installation noch nicht im Suchpfad dieses Fensters stehen
for %%V in (313 312 311 310) do (
  if not defined PY if exist "%LocalAppData%\Programs\Python\Python%%V\python.exe" set "PY="%LocalAppData%\Programs\Python\Python%%V\python.exe""
  if not defined PY if exist "%ProgramFiles%\Python%%V\python.exe" set "PY="%ProgramFiles%\Python%%V\python.exe""
)
if defined PY goto :python_ok
if defined PYTRIED goto :neustart

echo Python 3.10 oder neuer wurde nicht gefunden.
echo.
where winget >nul 2>&1
if errorlevel 1 goto :kein_winget
REM 1.19: /yes (vom Installer): ohne Rueckfrage installieren
if "%ASSUME_YES%"=="1" goto :winget_python
choice /c JN /m "Python 3.12 jetzt mit winget installieren"
if errorlevel 2 goto :kein_winget
:winget_python
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
set "WRC=%ERRORLEVEL%"
echo.
if "%WRC%"=="0" goto :python_gesucht
echo WARNUNG: winget meldet Fehlercode %WRC% bei der Installation von Python 3.12.
echo Es wird trotzdem nach Python gesucht (manchmal ist es installiert, obwohl eine Meldung kam) ...
:python_gesucht
echo Python wird gesucht und die Installation fortgesetzt ...
set "PYTRIED=1"
goto :suche_python

:neustart
REM Python ist nach der Installation nicht zu finden. Ein Neustart ist meist NICHT noetig: der Python-Launcher py.exe liegt in C:\Windows und wird gleich gefunden.
if not "%WRC%"=="0" goto :python_fehler
echo.
echo Python 3.12 wurde installiert, ist aber in diesem Fenster noch nicht zu finden.
echo Bitte install_windows.bat noch einmal starten. Hilft das nicht, den PC neu starten
echo und danach install_windows.bat erneut starten.
if not "%NOPAUSE%"=="1" pause
exit /b 1

:python_fehler
echo.
echo FEHLER: Python 3.12 konnte nicht installiert werden (winget-Fehlercode %WRC%).
echo Ursachen: kein Internet, Installation abgebrochen, Windows-Abfrage (UAC) abgelehnt oder winget fehlt.
echo Bitte Python 3.12 von https://www.python.org/downloads/windows/ installieren
echo (Haken "Add python.exe to PATH" und "py launcher" setzen), danach install_windows.bat erneut starten.
goto :fehler

:kein_winget
echo Bitte Python 3.12 von https://www.python.org/downloads/windows/ installieren
echo (beim Installieren den Haken "Add python.exe to PATH" setzen) und danach
echo install_windows.bat noch einmal starten.
goto :fehler

:python_ok
echo Gefunden: %PY%
%PY% --version
echo.
REM 1.17: Python 3.10 ohne Sicherheitsupdates: warnen, aber weiter installieren
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>&1
if not errorlevel 1 goto :python_aktuell
echo WARNUNG: Python 3.10 bekommt seit Oktober 2026 keine Sicherheitsupdates mehr.
echo Bitte nach Moeglichkeit Python 3.12 installieren und dieses Skript noch einmal starten.
echo Eine spaetere Version von MobaLedLib Studio wird mindestens Python 3.11 brauchen.
echo.
:python_aktuell

REM --- 2. Python-Umgebung und Pakete
echo [1/4] Python-Umgebung anlegen: %VENV%
REM 1.19: vorhandene Umgebung pruefen. Zeigt sie auf ein Python, das es nicht mehr gibt (zum Beispiel nach einer Deinstallation), startet sie nicht: dann neu anlegen
if exist "%VENV%\Scripts\python.exe" (
  "%VENV%\Scripts\python.exe" -c "import sys" >nul 2>&1
  if errorlevel 1 (
    echo Die vorhandene Python-Umgebung startet nicht ^(Python fehlt vermutlich^): wird neu angelegt.
    rmdir /s /q "%VENV%"
  )
)
if not exist "%VENV%\Scripts\python.exe" (
  %PY% -m venv "%VENV%"
  if errorlevel 1 goto :fehler
)
echo [2/4] Pakete installieren (das dauert einige Minuten) ...
"%VENV%\Scripts\python.exe" -m pip install --upgrade pip
set "MLL_CONSTRAINTS="
if exist "%~dp0constraints-web.txt" set MLL_CONSTRAINTS=-c "%~dp0constraints-web.txt"
"%VENV%\Scripts\python.exe" -m pip install --upgrade --prefer-binary -r "%~dp0requirements-web.txt" %MLL_CONSTRAINTS%
if errorlevel 1 goto :fehler

REM --- 3. Programmsymbol
echo [3/4] Programmsymbol erzeugen
if not exist "%~dp0mobaledlib.ico" "%VENV%\Scripts\python.exe" "%~dp0make_icons.py" "%~dp0"

REM --- 4. Verknuepfung auf dem Desktop
echo [4/4] Verknuepfung auf dem Desktop anlegen
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); Remove-Item ($d+'\pyMobaLedLib - Web.lnk') -ErrorAction SilentlyContinue; Remove-Item ($d+'\webMobaLedLib.lnk') -ErrorAction SilentlyContinue; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($d+'\MobaLedLib Studio.lnk'); $s.TargetPath='%~dp0start_windows.bat'; $s.WorkingDirectory='%APPDIR%'; $s.IconLocation='%~dp0mobaledlib.ico'; $s.WindowStyle=7; $s.Description='MobaLedLib Studio (Web-Oberflaeche)'; $s.Save()"
if errorlevel 1 echo Die Verknuepfung konnte nicht angelegt werden. Starten Sie das Programm mit start_windows.bat.

REM --- ARDUINO IDE 1.8.19 (nur mit /ide)
if "%WITHIDE%"=="0" goto :ide_ende
set "IDE="
if exist "%ProgramFiles(x86)%\Arduino\arduino_debug.exe" set "IDE=1"
if not defined IDE if exist "%ProgramFiles%\Arduino\arduino_debug.exe" set "IDE=1"
if defined IDE goto :ide_vorhanden
echo.
echo ARDUINO IDE 1.8.19 herunterladen (etwa 130 MB) ...
set "IDEEXE=%TEMP%\arduino-1.8.19-windows.exe"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $ProgressPreference='SilentlyContinue'; Invoke-WebRequest -UseBasicParsing -Uri 'https://downloads.arduino.cc/arduino-1.8.19-windows.exe' -OutFile '%IDEEXE%'"
if errorlevel 1 goto :ide_fehler
echo Installation der ARDUINO IDE. Windows fragt jetzt nach der Erlaubnis (Benutzerkontensteuerung).
echo Treiber fuer den USB-Anschluss bitte zulassen. Das dauert etwa eine Minute ...
start /wait "" "%IDEEXE%" /S
del "%IDEEXE%" >nul 2>&1
goto :ide_ende

:ide_vorhanden
echo.
echo Die ARDUINO IDE ist schon installiert.
goto :ide_ende

:ide_fehler
echo.
echo Der Download der ARDUINO IDE ist fehlgeschlagen. Bitte von arduino.cc laden: Software, "Legacy IDE 1.8.x", Windows Installer.

:ide_ende
REM --- Bibliothek MobaLedLib (nur mit /libs)
if "%WITHLIBS%"=="0" goto :nolibs
set "IDE="
if exist "%ProgramFiles(x86)%\Arduino\arduino_debug.exe" set "IDE=%ProgramFiles(x86)%\Arduino\arduino_debug.exe"
if not defined IDE if exist "%ProgramFiles%\Arduino\arduino_debug.exe" set "IDE=%ProgramFiles%\Arduino\arduino_debug.exe"
if not defined IDE goto :noide
echo.
echo ARDUINO IDE gefunden: %IDE%
echo Bibliotheken installieren: FastLED %FASTLED% und danach MobaLedLib (dauert einige Minuten) ...
"%IDE%" --install-library "FastLED:%FASTLED%"
"%IDE%" --install-library "MobaLedLib"
goto :nolibs

:noide
echo.
echo Keine ARDUINO IDE gefunden. Bitte die IDE 1.8.19 installieren (arduino.cc, "Legacy IDE 1.8.x", Windows Installer)
echo und install_windows.bat /libs noch einmal starten (oder gleich install_windows.bat /ide), oder MobaLedLib in der IDE installieren.

:nolibs
REM --- git (Version 1.11): PlatformIO laedt fuer ESP32 und Raspberry Pi Pico Bibliotheken und Plattformen mit git aus GitHub
if "%WITHGIT%"=="0" goto :nogit
where git >nul 2>&1
if not errorlevel 1 goto :git_vorhanden
if exist "%ProgramFiles%\Git\cmd\git.exe" goto :git_vorhanden
if exist "%LocalAppData%\Programs\Git\cmd\git.exe" goto :git_vorhanden
echo.
echo git (Git for Windows) wird installiert, PlatformIO braucht es fuer ESP32 und Pico ...
where winget >nul 2>&1
if errorlevel 1 goto :git_manuell
winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto :git_manuell
echo git ist installiert.
goto :nogit
:git_manuell
echo HINWEIS: git konnte nicht automatisch installiert werden. Bitte von https://git-scm.com/download/win installieren
echo (alle Vorgaben des Installationsprogramms uebernehmen). Das Programm bietet git beim ersten Uebersetzen fuer ESP32 oder Pico auch selbst an.
goto :nogit
:git_vorhanden
echo git ist schon installiert.
:nogit
REM --- PlatformIO (Standard, ausser mit /nopio): eigene Python-Umgebung wie beim Installer von platformio.org
if "%WITHPIO%"=="0" goto :nopio
set "PIOHOME=%USERPROFILE%\.platformio"
if defined MLL_PIO_HOME set "PIOHOME=%MLL_PIO_HOME%"
echo.
echo PlatformIO (Ersatz fuer die ARDUINO IDE)
REM v1.16 (entfallen): if exist "%PIOHOME%\penv\Scripts\pio.exe" goto :pio_vorhanden
if not exist "%PIOHOME%\penv\Scripts\python.exe" goto :pio_neu
"%PIOHOME%\penv\Scripts\python.exe" -m platformio --version >nul 2>&1
if not errorlevel 1 goto :pio_vorhanden
:pio_neu
echo Umgebung: %PIOHOME%\penv
if exist "%PIOHOME%\penv\Scripts\python.exe" goto :pio_pip
%PY% -m venv "%PIOHOME%\penv"
if errorlevel 1 goto :pio_fehler
:pio_pip
echo PlatformIO installieren (das dauert einige Minuten) ...
if not defined MLL_PIO_PIP_ARGS "%PIOHOME%\penv\Scripts\python.exe" -m pip install --upgrade pip
"%PIOHOME%\penv\Scripts\python.exe" -m pip install --prefer-binary %MLL_PIO_PIP_ARGS% platformio
if errorlevel 1 goto :pio_fehler
REM v1.16 (entfallen): if not exist "%PIOHOME%\penv\Scripts\pio.exe" goto :pio_fehler
REM v1.16 (entfallen): echo PlatformIO ist installiert: %PIOHOME%\penv\Scripts\pio.exe
REM v1.16 (entfallen): "%PIOHOME%\penv\Scripts\pio.exe" --version
"%PIOHOME%\penv\Scripts\python.exe" -m platformio --version
if errorlevel 1 goto :pio_fehler
echo PlatformIO ist installiert: %PIOHOME%\penv
echo PlatformIO ist die Entwicklungsumgebung des Programms (umschaltbar: Optionen, Optionen und spezielle Funktionen, Entwicklungsumgebung).
echo Das erste Hochladen laedt die Compiler und Bibliotheken nach (Internet noetig): etwa 5 Minuten beim Nano, etwa 10 Minuten beim Pico. Danach geht es schnell.
echo Raspberry Pi Pico: einmalig den USB-Treiber WinUSB mit Zadig installieren (Anleitung, Kapitel 2.16).
goto :nopio

:pio_vorhanden
REM v1.16 (entfallen): echo PlatformIO ist schon installiert: %PIOHOME%\penv\Scripts\pio.exe
REM v1.16 (entfallen): "%PIOHOME%\penv\Scripts\pio.exe" --version
echo PlatformIO ist schon installiert: %PIOHOME%\penv
"%PIOHOME%\penv\Scripts\python.exe" -m platformio --version
goto :nopio

:pio_fehler
echo FEHLER beim Installieren von PlatformIO (siehe oben). Ursachen: kein Internet oder Python zu alt oder zu neu fuer ein Paket.
echo Nachholen: install_windows.bat /platformio

:nopio
REM --- Test der Installation
if "%NOCHECK%"=="1" goto :fertig
echo.
echo Test der Installation (dauert etwa eine Minute) ...
set "MLL_HEADLESS=1"
"%VENV%\Scripts\python.exe" "%APPDIR%\pi_check.py"
if errorlevel 1 (
  echo Der Test meldet Probleme, siehe die Meldungen oben.
  set "CHECKFAIL=1"
)
if not "%CHECKFAIL%"=="1" echo Test abgeschlossen: Kein Fehler gefunden.

:fertig
REM 1.15: Lief die Installation als Administrator, gehoeren die angelegten Ordner eventuell nicht dem Benutzer. Rechte fuer den Benutzer setzen.
net session >nul 2>&1
if errorlevel 1 goto :rechte_ok
echo.
echo Die Installation lief als Administrator. Der Benutzer %USERNAME% bekommt volle Rechte auf die Ordner des Programms ...
icacls "%APPDIR%" /grant "%USERDOMAIN%\%USERNAME%:(OI)(CI)F" /T /C /Q >nul 2>&1
if exist "%APPDATA%\webMobaLedLib" icacls "%APPDATA%\webMobaLedLib" /grant "%USERDOMAIN%\%USERNAME%:(OI)(CI)F" /T /C /Q >nul 2>&1
if exist "%USERPROFILE%\.platformio" icacls "%USERPROFILE%\.platformio" /grant "%USERDOMAIN%\%USERNAME%:(OI)(CI)F" /T /C /Q >nul 2>&1
echo Bitte MobaLedLib Studio NICHT als Administrator starten, sondern normal ueber das Desktop-Symbol.
:rechte_ok
echo.
echo ============================================================
echo  Fertig. Starten: Desktop-Symbol "MobaLedLib Studio"
echo  oder  %~dp0start_windows.bat
echo.
echo  Hinweis: Das Kompilieren und Hochladen laeuft mit PlatformIO (wurde mit
echo  installiert). Die ARDUINO IDE 1.8.19 (NICHT die IDE 2.x) ist nur noch
echo  optional: install_windows.bat /ide  (siehe ANLEITUNG_Installation, Kapitel 2.2 und 3).
echo ============================================================
REM /nopause (vom Installer aufgerufen): ohne Warten beenden. Exitcode 0 = fertig, 2 = fertig, aber der Test meldet Probleme.
if "%NOPAUSE%"=="1" (
  if "%CHECKFAIL%"=="1" exit /b 2
  exit /b 0
)
pause
if "%CHECKFAIL%"=="1" exit /b 2
exit /b 0

:fehler
echo.
echo Die Installation wurde nicht abgeschlossen.
if not "%NOPAUSE%"=="1" pause
exit /b 1
