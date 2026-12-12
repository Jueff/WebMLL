# Datei-Version: 1.00 (2026-12-12) - win_console.py
# ----------------------------------------------------------------------------------------------
# Name:           win_console.py
# Path:           win_console.py
# Version:        1.00
# Last Update:    2026-12-12
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-12  Neu (webmobaledlib 6.26): Start unter Windows ohne Konsolenfenster (pythonw.exe aus start_windows.bat). Ausgaben in
#                     webmobaledlib-console.log im Datenordner, Meldungen beim Start als Fenster (MessageBox), Konsolenfenster auf Wunsch
#                     (Einstellung ShowConsoleWindow), Unterprozesse weiter mit python.exe
# ----------------------------------------------------------------------------------------------
"""Start unter Windows ohne das schwarze Konsolenfenster.

start_windows.bat startet das Programm mit pythonw.exe (signiert wie python.exe, Smart App Control laesst es zu). Ohne Konsole:
- sind sys.stdout und sys.stderr None: Ausgaben gehen in die Datei webmobaledlib-console.log im Datenordner,
- zeigt message() Fehler beim Start (Port belegt, alte Instanz ...) als Fenster, damit sie nicht verloren gehen,
- bekommt das Programm mit der Einstellung ShowConsoleWindow (Programm Einstellungen) doch ein Konsolenfenster (AllocConsole),
- starten Unterprozesse (pip, Pico, ESP32 ...) weiter python.exe aus demselben Ordner: Sie bekommen dann wie bisher CREATE_NO_WINDOW.
Beenden: Knopf Beenden in der Oberflaeche (ein Klick auf das Desktop-Symbol oeffnet bei laufendem Programm nur den Browser).
Nur Standardbibliothek: wird vor allen anderen Modulen des Programms geladen.
"""
import json
import os
import sys
import time

SETTING = "ShowConsoleWindow"                       # Programm Einstellungen, Spezialeinstellungen (web_tabs.PARAM_ADDITIONS)
LOG_NAME = "webmobaledlib-console.log"
LOG_MAX = 5 * 1024 * 1024                          # groesser: alte Datei wird zu .1 (eine Sicherung)
SETTING_FILES = ("MobaLedTest_param.json", "MobaLedTest_config.json")
TITLE = "MobaLedLib Studio"

STATE = {"windowless": False, "starter": False, "console": False, "log": None}


def is_enabled(value) -> bool:
    """Wert eines Haken (wie web_tabs.is_enabled): 1, true, ja, an, ein"""
    return str(value if value is not None else "").strip().lower() in ("1", "true", "ja", "yes", "an", "ein", "on")


def console_wanted(folder: str) -> bool:
    """Einstellung ShowConsoleWindow aus den Einstellungsdateien im Datenordner (die Parameterdatei hat Vorrang, wie getConfigData)"""
    for name in SETTING_FILES:
        try:
            with open(os.path.join(folder, name), "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and SETTING in data:
            return is_enabled(data[SETTING])
    return False


def has_console() -> bool:
    """Hat der Prozess ein Konsolenfenster? (nur Windows; sonst immer True)"""
    if os.name != "nt":
        return True
    try:
        import ctypes
        return bool(ctypes.windll.kernel32.GetConsoleWindow())
    except Exception:                                   # noqa: BLE001
        return True


def open_log(folder: str):
    """Datei fuer die Ausgaben (Zeilenpuffer, UTF-8); zu gross: die alte wird zu .1"""
    path = os.path.join(folder, LOG_NAME)
    try:
        if os.path.getsize(path) > LOG_MAX:
            os.replace(path, path + ".1")
    except OSError:
        pass
    fh = open(path, "a", encoding="utf-8", errors="replace", buffering=1)
    fh.write(f"\n===== Start ohne Konsolenfenster {time.strftime('%Y-%m-%d %H:%M:%S')}, Prozess {os.getpid()} =====\n")
    return fh, path


def _alloc_console() -> bool:
    """Eigenes Konsolenfenster anlegen und die Ausgaben dorthin lenken (Einstellung ShowConsoleWindow)"""
    import ctypes
    kernel32 = ctypes.windll.kernel32
    if not kernel32.AllocConsole():
        return False
    kernel32.SetConsoleTitleW(TITLE)
    kernel32.SetConsoleOutputCP(65001)                  # UTF-8: Umlaute richtig
    out = open("CONOUT$", "w", encoding="utf-8", errors="replace", buffering=1)
    sys.stdout = sys.stderr = out
    try:
        sys.stdin = open("CONIN$", "r", encoding="utf-8", errors="replace")
    except OSError:
        pass
    print("MobaLedLib Studio laeuft. Dieses Fenster nicht schliessen. Beenden: Knopf \"Beenden\" in der Oberflaeche.\n"
          "Ohne dieses Fenster starten: Programm Einstellungen, Spezialeinstellungen, Haken \"Konsolenfenster anzeigen (Windows)\" entfernen.\n")
    return True


def child_python(executable: str) -> str:
    """pythonw.exe -> python.exe aus demselben Ordner (falls vorhanden) fuer Unterprozesse"""
    folder, name = os.path.split(executable)
    if name.lower() == "pythonw.exe":
        candidate = os.path.join(folder, "python.exe")
        if os.path.isfile(candidate):
            return candidate
    return executable


def setup(data_dir, argv=None) -> dict:
    """Beim Start aufrufen (vor dem Einrichten des Protokolls). data_dir: Funktion, die den Datenordner liefert.
    Tut nur etwas unter Windows ohne Konsolenfenster (pythonw.exe oder Neustart nach einem Update)."""
    argv = sys.argv if argv is None else argv
    if os.name != "nt" or has_console():
        return STATE
    STATE["windowless"] = True
    STATE["starter"] = "--open-if-running" in argv       # gestartet ueber start_windows.bat (Desktop-Symbol): Meldungen als Fenster
    try:
        folder = data_dir()
    except Exception:                                   # noqa: BLE001  der Start darf daran nie scheitern
        import tempfile
        folder = tempfile.gettempdir()
    try:
        if console_wanted(folder) and _alloc_console():
            STATE["console"] = True
            STATE["starter"] = False                     # Meldungen stehen im Konsolenfenster
    except Exception:                                   # noqa: BLE001
        pass
    if not STATE["console"] and (sys.stdout is None or sys.stderr is None):
        try:
            fh, STATE["log"] = open_log(folder)
        except OSError:
            fh = open(os.devnull, "w", encoding="utf-8")
        if sys.stdout is None:
            sys.stdout = fh
        if sys.stderr is None:
            sys.stderr = fh
    sys.executable = child_python(sys.executable)       # Unterprozesse wie bisher mit python.exe (ohne Fenster: CREATE_NO_WINDOW)
    return STATE


def message(text: str, error: bool = True) -> bool:
    """Meldung als Fenster zeigen, wenn das Programm ueber start_windows.bat ohne Konsolenfenster gestartet wurde. Rueckgabe: gezeigt"""
    if not STATE["starter"]:
        return False
    try:
        import ctypes
        flags = (0x10 if error else 0x30) | 0x10000 | 0x40000      # MB_ICONERROR oder MB_ICONWARNING, MB_SETFOREGROUND, MB_TOPMOST
        ctypes.windll.user32.MessageBoxW(None, str(text), TITLE, flags)
        return True
    except Exception:                                   # noqa: BLE001
        return False
