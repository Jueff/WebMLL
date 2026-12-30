# Datei-Version: 1.02 (2026-12-30) - headless_pio.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_pio.py
# Path:           headless/headless_pio.py
# Version:        1.02
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-30  Issue 538: Stände der Plattformen und der Bibliothek EspSoftwareSerial an einer Stelle. Zeilen mit '# v1.02'
#   1.01  2026-12-30  Issue 512: refresh_library_copy vergleicht die kopierte Bibliothek MobaLedLib mit allen Unterordnern (aus M08_ARDUINO.py 1.90), auch für das Projekt der WLAN-Firmware. Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Issue 65, Schritt 2): eine Stelle für pio, Umgebung, Arbeitsbereich, Build-Ordner und Werkzeuge. Zusammengelegt aus M08_ARDUINO.py 1.76
#                     (Find_PIO), headless_esp32_ota.py 1.28 (platformio_packages, Build-Ordner, esptool) und headless_zugziel.py 1.03 (pio_command, ota_tools)
# ----------------------------------------------------------------------------------------------
"""PlatformIO finden und aufrufen, gemeinsam für LichtMaschine und Zugzielanzeiger.

    find()                       Pfad von pio oder ''
    command(pio)                 pio als Anfang einer Befehlsliste
    environ(name)                Umgebung mit eigenem Arbeitsbereich (nur für Projekte neben der LichtMaschine)
    build_dir(project, env)      Ordner mit firmware.bin
    esptool(pio), espota()       Werkzeuge aus den Paketen von PlatformIO

Hier steht nur Python-Standardbibliothek, damit auch der Zugzielanzeiger das Modul ohne den Programm Generator benutzen kann.
"""
import filecmp  # v1.01
import os
import shutil
import sys
from pathlib import Path

from headless import headless_pio_cache

FRAMEWORK_ESP32 = "framework-arduinoespressif32"
# Geprüfte Stände (Issue 538). Nach dem Anheben test_firmware_build.py laufen lassen. Die Version von PlatformIO selbst steht in install/install_windows.bat und install/install_platformio.sh.  # v1.02
PLATFORM_AVR = "atmelavr@5.3.0"  # v1.02
PLATFORM_PICO = "https://github.com/maxgerhardt/platform-raspberrypi.git#b106a2793bfc7d17ad6914f17bc8c8e2ddafb723"      # Version 1.20.0, nennt auch das Framework arduino-pico mit festem Commit  # v1.02
SOFTWARESERIAL_LIB = "EspSoftwareSerial@8.2.0"  # v1.02
WORKSPACE_KEYS = ("PLATFORMIO_WORKSPACE_DIR", "PLATFORMIO_BUILD_DIR", "PLATFORMIO_LIBDEPS_DIR")


def _penvs():
    """Python-Umgebungen, in die PlatformIO sich installiert: im Benutzerordner, dann im Kernordner (Windows auch C:\\.platformio)"""
    home = os.environ.get("MLL_PIO_HOME", "")                             # Ordner aus install_platformio.sh und install_windows.bat
    folders = [home, os.path.join(os.path.expanduser("~"), ".platformio"), headless_pio_cache.core_dir()]
    return [os.path.join(folder, "penv") for folder in dict.fromkeys(folders) if folder]


def find(first=()):
    """Vollständiger Pfad von pio, '' wenn PlatformIO nicht installiert ist. Reihenfolge: die Ordner first, die Umgebungen von PlatformIO,
    unter Linux und macOS ~/.local/bin (pipx, pip --user), der Suchpfad."""
    windows = os.name == "nt"
    names = ("pio.exe", "platformio.exe") if windows else ("pio", "platformio")
    folders = [*first, *(os.path.join(penv, "Scripts" if windows else "bin") for penv in _penvs())]
    if not windows:
        folders.append(os.path.join(os.path.expanduser("~"), ".local", "bin"))
    for folder in folders:
        for name in names:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                return path
    return shutil.which("pio") or shutil.which("platformio") or ""


def python_of(pio):
    """Python, mit dem dieses pio läuft, oder None. Neben pio.cmd (Ordner mll_bin, M08_ARDUINO.PIO_SAC_Shim) liegt keines, dort gilt der Ordner Scripts daneben."""
    path = Path(pio)
    python = path.with_name("python.exe" if os.name == "nt" else "python")
    if not python.is_file() and path.parent.name == "mll_bin":
        python = path.parent.parent / "Scripts" / "python.exe"
    return python if python.is_file() else None


def command(pio):
    """Anfang der Befehlsliste. pio: Pfad oder schon eine Liste. pio.cmd wird umgangen: Eine Stapeldatei verfälscht Umlaute in den Argumenten."""
    if isinstance(pio, (list, tuple)) and pio:
        return [str(part) for part in pio]
    if not pio:
        raise ValueError("PlatformIO wurde nicht gefunden.")
    if str(pio).lower().endswith(".cmd"):
        python = python_of(pio)
        if python is not None:
            return [str(python), "-m", "platformio"]
    return [str(pio)]


def environ(name, base=None):
    """Umgebung für ein Projekt neben der LichtMaschine. Hat der Anwender einen Arbeitsbereich für alle Projekte eingestellt (PLATFORMIO_WORKSPACE_DIR,
    zum Beispiel wegen Umlauten im Benutzernamen), bekommt das Projekt darin einen eigenen Unterordner. Sonst löschen sich die Projekte gegenseitig die Bibliotheken,
    denn beide nennen ihre Umgebung esp32. Ohne diese Einstellung ändert sich nichts: jedes Projekt hat seinen Ordner .pio."""
    env = dict(os.environ if base is None else base)
    for key in WORKSPACE_KEYS:
        if env.get(key):
            env[key] = os.path.join(env[key], name)
    return env


def build_dir(project, environment, options=None, env=None):
    """Ordner der übersetzten Dateien. options: Abschnitt [platformio] der platformio.ini, env: Umgebung des Aufrufs"""
    options = options or {}
    env = os.environ if env is None else env
    project = Path(project)
    workspace = Path(options.get("workspace_dir") or env.get("PLATFORMIO_WORKSPACE_DIR") or project / ".pio").expanduser()
    build = Path(options.get("build_dir") or env.get("PLATFORMIO_BUILD_DIR") or workspace / "build").expanduser()
    if not build.is_absolute():
        build = project / build
    return build / environment


def packages_dir():
    """Ordner der Pakete (Compiler, Werkzeuge, Frameworks)"""
    value = os.environ.get("PLATFORMIO_PACKAGES_DIR", "").strip()
    return Path(value).expanduser() if value else Path(headless_pio_cache.core_dir()) / "packages"


def esptool(pio, packages=None):
    """Aufruf von esptool als Befehlsliste"""
    script = (packages or packages_dir()) / "tool-esptoolpy/esptool.py"
    if not script.is_file():
        raise ValueError("esptool.py fehlt im PlatformIO-ESP32-Paket.")
    return [str(python_of(pio) or sys.executable), str(script)]


def espota(packages=None):
    """Aufruf von espota (Upload über WLAN) als Befehlsliste. espota braucht nur die Standardbibliothek, jedes Python genügt."""
    script = (packages or packages_dir()) / FRAMEWORK_ESP32 / "tools/espota.py"
    if not script.is_file():
        raise ValueError("espota.py fehlt im PlatformIO-ESP32-Framework.")
    return [sys.executable, str(script)]


def refresh_library_copy(project):  # v1.01
    """Bei file:// kopiert PlatformIO die Bibliothek MobaLedLib nach .pio/libdeps/<env>/ und benutzt die Kopie weiter, solange die Version gleich bleibt.
    Eine Kopie, deren Ordner src (mit Unterordnern) von der Bibliothek abweicht, wird gelöscht, PlatformIO legt sie neu an. Verknüpfungen bleiben."""  # v1.01
    project = Path(project)  # v1.01
    source, libdeps = project / "libraries" / "MobaLedLib" / "src", project / ".pio" / "libdeps"  # v1.01
    removed = []  # v1.01
    if not source.is_dir() or not libdeps.is_dir():  # v1.01
        return removed  # v1.01
    files = [path.relative_to(source) for path in source.rglob("*") if path.is_file()]  # v1.01
    for copy in libdeps.glob("*/MobaLedLib*"):  # v1.01
        if copy.is_symlink() or not copy.is_dir():  # v1.01
            continue  # v1.01
        if all((copy / "src" / name).is_file() and filecmp.cmp(source / name, copy / "src" / name, shallow=False) for name in files):  # v1.01
            continue  # v1.01
        shutil.rmtree(copy, ignore_errors=True)  # v1.01
        removed.append(str(copy))  # v1.01
    return removed  # v1.01
