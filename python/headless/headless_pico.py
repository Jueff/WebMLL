# Datei-Version: 1.14 (2026-12-30) - headless_pico.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_pico.py
# Path:           headless/headless_pico.py
# Version:        1.14
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.14  2026-12-30  flash_uf2: Fehlt picotool oder erreicht es den Pico nicht (Windows ohne WinUSB-Treiber, Linux ohne udev-Regel), wird die Datei wie bis 1.09 auf das Laufwerk RPI-RP2 kopiert (copy_to_drive wieder da). Paketordner aus headless_pio. Zeilen mit '# v1.14'
#   1.13  2026-12-30  picotool_search_dirs nutzt headless_pio_cache.arduino15_dirs. Zeilen mit '# v1.13'
#   1.12  2026-12-29  picotool: fehlt das Arduino-Paket, wird das picotool von PlatformIO (Kernordner, Paket tool-picotool*) genommen. Zeilen mit '# v1.12'
#   1.11  2026-12-29  picotool: mehrere Arduino-Ordner werden durchsucht (LOCALAPPDATA, USERPROFILE), die Meldung nennt sie. Zeilen mit '# v1.11'
#   1.10  2026-12-29  Pico: flash_uf2 schreibt die UF2-Datei mit picotool (headless_process), das Kopieren auf das Laufwerk RPI-RP2 (copy_to_drive) entfällt. Zeilen mit '# v1.10'
#   1.09  2026-12-29  Issue 330: Der Grund für einen Fehler beim Öffnen kommt aus serial_transport.open_error_kind, bei fehlendem Recht nennt die Meldung die Gruppe. Zeilen mit '# v1.09'
#   1.08  2026-12-26  Issue 328: find_pico_serial_ports nutzt die gemeinsame Anschlussliste (headless_ports). Zeilen mit '# v1.08'
#   1.07  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.06  2026-12-15  Aufruf als Datei (python headless_pico.py boot): der Ordner python wird in sys.path aufgenommen, damit serial_transport gefunden wird (vorher schlug der Bootmodus-Schritt fehl). Fehlt ein Programmteil (ImportError), kommt eine allgemeine Meldung mit dem Namen des Moduls statt 'Pico meldet sich nicht im Bootmodus'; flash_uf2 und enter_boot_mode. Zeilen mit '# v1.06'
#   1.05  2026-12-14  _touch_1200 öffnet und schließt über serial_transport (open_port, close_port) wie die übrigen seriellen Zugriffe. Zeilen mit '# v1.05'
#   1.04  2026-11-30  Windows: usb_driver_state prueft, ob der Treiber WinUSB fuer den Pico im Bootmodus (RP2 Boot Interface 1) da ist; enter_boot_mode versetzt den Pico in den Bootmodus, wenn er nicht schon dort ist, und ist von der Befehlszeile aufrufbar (python headless_pico.py boot --port COM5), damit PlatformIO ohne Treiber mit upload_protocol = mbed hochladen kann. Zeilen mit '# v1.04'
#   1.00  2026-10-28  Neu: Pico-Firmware suchen, Pico im Bootmodus finden (Linux, macOS, Windows), UF2-Datei schreiben
#   1.01  2026-10-28  Einhaengen mit udisksctl nach einem Fehlschlag erst nach 30 Sekunden noch einmal versuchen
#   1.03  2026-11-26  scan_firmware liest das Feld platform der Beschreibung (je Version und je Gruppe) und sortiert die Gruppen nach Plattform, dann nach Name (ohne Plattform zuletzt). Zeilen mit '# v1.03'
#   1.02  2026-10-28  Windows: Fehler beim Oeffnen des Anschlusses mit 1200 Baud ist kein Fehler (der Pico startet neu), auf das Laufwerk warten; Laufwerke ohne Unterprozess; Firmware-Ordner mit anderer Schreibweise; has_firmware
# ----------------------------------------------------------------------------------------------

"""Raspberry Pi Pico: Firmware-Dateien suchen, Pico im Bootmodus (Laufwerk RPI-RP2) finden und eine UF2-Datei darauf schreiben.

Portierung aus dem Excel-Programm 3.5.0-K (Select_Firmware_Form, Test_IsPicoInBootMode, uf2conv.py --serial ... --deploy):
- scan_firmware: liest die Dateien *.uf2 eines Ordners, gruppiert nach Firmware-Name, mit Versionen und Beschreibung (.desc, JSON, DE/EN/...).
- find_boot_drives: das Laufwerk des Pico im Bootmodus. Windows: Laufwerke mit dem Namen RPI-RP2. macOS: /Volumes. Linux: eingehaengte Laufwerke
  (/proc/mounts, /media/<Benutzer>, /run/media/<Benutzer>, /mnt), und ein noch nicht eingehaengtes wird mit udisksctl (ohne Root-Rechte) eingehaengt.
- flash_uf2: Laeuft der Pico noch (nicht im Bootmodus), wird er ueber den seriellen Anschluss mit 1200 Baud in den Bootmodus versetzt (wie uf2conv.py),
  dann wird die Datei auf das Laufwerk kopiert. Der Pico startet danach von selbst neu.
Ohne Browser und ohne Excel-Umgebung testbar (die Aufrufe des Systems sind austauschbar: HOOKS)."""
import functools
import glob
import json
import logging
import os
import platform
import re
import shutil  # v1.14
import subprocess
import time
import sys as _sys  # v1.06
# v1.06: Aufruf als Datei (python headless_pico.py boot): sys.path zeigt sonst nur auf den Ordner headless, dort liegt serial_transport nicht.
_PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # v1.06: Ordner python
if _PROJEKT not in _sys.path:  # v1.06
    _sys.path.insert(0, _PROJEKT)  # v1.06

logger = logging.getLogger(__name__)

LANG_IDS = ("DE", "EN", "NL", "FR", "IT", "ES", "DA")        # wie die Sprachnummern des Programms (0 Deutsch, 1 English ...)
BOOT_LABEL = "RPI-RP2"                                         # Name des Laufwerks des Pico im Bootmodus
BOOT_MARKER = "INFO_UF2.TXT"                                   # Diese Datei liegt im Laufwerk des Bootloaders (schliesst alte, leere Ordner aus)
HOOKS = {"system": platform.system, "sleep": time.sleep, "run": subprocess.run, "read_mounts": None, "list_ports": None, "touch": None, "clock": time.time, "win_drives": None}  # v1.02
_AUTOMOUNT_FAILED: dict = {}                                   # Geraet -> Zeitpunkt des letzten Fehlschlags (der Hinweis fragt oft nach: nicht jedes Mal neu versuchen)  # v1.01
RETRY_AUTOMOUNT_S = 30.0  # v1.01


def language_id(number) -> str:
    """Sprachnummer des Programms -> Kuerzel in den .desc-Dateien (DE, EN, ...); unbekannt: EN"""
    try:
        return LANG_IDS[int(number)]
    except (ValueError, TypeError, IndexError):
        return "EN"


# ---------------------------------------------------------------- Dateiname -> Name und Version (wie im Original)
def is_version_like(text: str) -> bool:
    has_digit = False
    for ch in text:
        if ch.isdigit() and ch.isascii():
            has_digit = True
        elif ch not in ".-_vV":
            return False
    return has_digit


def find_version_pattern(text: str) -> int:
    """Position (1-basiert) des letzten V/v, nach dem eine Versionsnummer wie 1.2.3 folgt, sonst 0 (FindVersionPattern des Originals)"""
    for i in range(len(text), 0, -1):
        if text[i - 1] in "Vv":
            part = text[i:]
            if not part or not part[0].isdigit():
                continue
            ok, has_digit, prev = True, False, ""
            for j, ch in enumerate(part, start=1):
                if ch.isdigit() and ch.isascii():
                    has_digit = True
                elif ch == ".":
                    if prev == "." or j == 1 or j == len(part):
                        ok = False
                        break
                else:
                    ok = False
                    break
                prev = ch
            if ok and has_digit:
                return i
    return 0


def extract_from_filename(filename: str) -> tuple:
    """(Name, Version, Anzeigename) aus einem Dateinamen wie Heartbeat-v1.2.uf2, Servo_v2.0.uf2 oder Heartbeat1.2.uf2 (ExtractFromFileName des Originals)"""
    name = filename[:-4] if filename.lower().endswith(".uf2") else filename
    if "-v" in name:
        parts = name.split("-v")
        if len(parts) >= 2:
            return parts[0], "-".join(parts[1:]), parts[0]
    if "_v" in name:
        parts = name.split("_v")
        if len(parts) >= 2:
            return parts[0], "_".join(parts[1:]), parts[0]
    pos = find_version_pattern(name)
    if pos > 0:
        return name[:pos - 1], name[pos:], name[:pos - 1]
    parts = name.split("-")
    if len(parts) == 1:
        parts = name.split("_")
    if len(parts) > 1 and is_version_like(parts[-1]):
        base = "-".join(parts[:-1])
        return base, parts[-1], base
    return name, "1.0", name


def get_base_name(filename: str) -> str:
    """Name ohne .uf2 und ohne den letzten Teil nach einem Unterstrich (GetBaseName des Originals)"""
    name = filename[:-4] if filename.lower().endswith(".uf2") else filename
    parts = name.split("_")
    return "_".join(parts[:-1]) if len(parts) > 1 else name


def compare_versions(a: str, b: str) -> int:
    """-1, 0, 1: Versionen wie 1.2.10 zahlenweise vergleichen (CompareVersions des Originals; Nicht-Zahlen zaehlen als 0, leer ist die kleinste)"""
    if a == "" and b == "":
        return 0
    if a == "":
        return -1
    if b == "":
        return 1
    pa, pb = a.split("."), b.split(".")
    for i in range(max(len(pa), len(pb))):
        def num(parts, k):
            try:
                return int(parts[k]) if k < len(parts) else 0
            except ValueError:
                return 0
        va, vb = num(pa, i), num(pb, i)
        if va != vb:
            return -1 if va < vb else 1
    return 0


# ---------------------------------------------------------------- Firmware-Ordner
def read_desc(path: str):
    """Beschreibung (.desc, JSON) oder None bei fehlender oder kaputter Datei"""
    try:
        with open(path, "rb") as fh:
            data = json.loads(fh.read().decode("utf-8-sig", errors="replace"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def desc_details(data, lang: str) -> tuple:
    """(Name, Kurztext, Langtext, Version) fuer die Sprache lang (DE, EN ...); fehlt der Kurztext, ist er leer (dann EN versuchen)"""
    if not isinstance(data, dict):
        return "", "", "", ""
    block = data.get(lang) if isinstance(data.get(lang), dict) else {}
    return str(data.get("name") or ""), str(block.get("short") or ""), str(block.get("detail") or ""), str(data.get("version") or "")


def resolve_firmware_dir(path: str) -> str:  # v1.02
    """Den Firmware-Ordner finden, auch wenn er anders geschrieben ist (Firmware statt firmware): Linux unterscheidet Gross- und Kleinschreibung, Windows nicht"""  # v1.02
    if not path:  # v1.02
        return path  # v1.02
    p = path.rstrip("/\\")  # v1.02
    if os.path.isdir(p):  # v1.02
        return path  # v1.02
    parent, name = os.path.split(p)  # v1.02
    try:  # v1.02
        for entry in sorted(os.listdir(parent or ".")):  # v1.02
            if entry.lower() == name.lower() and os.path.isdir(os.path.join(parent, entry)):  # v1.02
                return os.path.join(parent, entry)  # v1.02
    except OSError:  # v1.02
        pass  # v1.02
    return path  # v1.02


def has_firmware(folder: str) -> bool:  # v1.02
    """Liegt im Firmware-Ordner mindestens eine Datei *.uf2? (nur dann zeigen die Optionen den Knopf Firmware installieren)"""  # v1.02
    folder = resolve_firmware_dir(folder)  # v1.02
    try:  # v1.02
        return bool(folder) and os.path.isdir(folder) and any(f.lower().endswith(".uf2") and os.path.isfile(os.path.join(folder, f)) for f in os.listdir(folder))  # v1.02
    except OSError:  # v1.02
        return False  # v1.02


def scan_firmware(folder: str, lang: str = "DE") -> list:
    """Alle *.uf2 im Ordner, gruppiert nach Firmware-Name: [{"base", "versions": [{"version", "file", "short", "detail"}, ...]}, ...]. Gruppen nach Name sortiert,
    die Versionen absteigend (die hoechste zuerst). Leere Liste, wenn es den Ordner nicht gibt."""
    groups: dict = {}
    folder = resolve_firmware_dir(folder)  # v1.02
    if not folder or not os.path.isdir(folder):
        return []
    for fname in sorted(os.listdir(folder)):
        if not fname.lower().endswith(".uf2") or not os.path.isfile(os.path.join(folder, fname)):
            continue
        desc = os.path.join(folder, fname[:-4] + ".desc")
        has_desc = os.path.isfile(desc)
        name = short = detail = version = platform = ""  # v1.03
        if has_desc:
            data = read_desc(desc)
            platform = str(data.get("platform") or "").strip() if isinstance(data, dict) else ""  # v1.03
            name, short, detail, version = desc_details(data, lang)
            if short == "":
                name, short, detail, version = desc_details(data, "EN")
        if not has_desc or name == "":
            base, version, _display = extract_from_filename(fname)
            short = short or base
            detail = detail or f"Firmware {base} Version {version}"
        else:
            base = get_base_name(name)
        groups.setdefault(base, []).append({"version": version, "file": fname, "short": short, "detail": detail, "platform": platform})  # v1.03
    out = []
    for base in sorted(groups):
        versions = sorted(groups[base], key=functools.cmp_to_key(lambda x, y: compare_versions(y["version"], x["version"])))
        out.append({"base": base, "versions": versions, "platform": next((v["platform"] for v in versions if v["platform"]), "")})  # v1.03: Plattform der hoechsten Version mit Angabe
    out.sort(key=lambda g: (g["platform"] == "", g["platform"].lower(), g["base"].lower()))  # v1.03: nach Plattform gruppiert, ohne Angabe zuletzt
    return out


# ---------------------------------------------------------------- Pico im Bootmodus
def _decode_mount_path(text: str) -> str:
    return re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), text)       # /proc/mounts schreibt Leerzeichen als \040


def _is_boot_dir(path: str) -> bool:
    return os.path.isdir(path) and os.path.exists(os.path.join(path, BOOT_MARKER))


def _linux_mounts() -> list:
    """Eingehaengte Laufwerke mit dem Namen des Pico (aus /proc/mounts und den ueblichen Orten)"""
    found: list = []
    try:
        text = HOOKS["read_mounts"]() if HOOKS["read_mounts"] else open("/proc/mounts", encoding="utf-8", errors="replace").read()
    except OSError:
        text = ""
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            mount = _decode_mount_path(parts[1])
            if os.path.basename(mount.rstrip("/")) == BOOT_LABEL and _is_boot_dir(mount) and mount not in found:
                found.append(mount)
    user = os.environ.get("USER") or os.environ.get("LOGNAME") or ""
    patterns = ["/media/*/" + BOOT_LABEL, "/run/media/*/" + BOOT_LABEL, "/media/" + BOOT_LABEL, "/mnt/" + BOOT_LABEL, "/mnt/*/" + BOOT_LABEL]
    if user:
        patterns = [f"/media/{user}/{BOOT_LABEL}", f"/run/media/{user}/{BOOT_LABEL}"] + patterns
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            if _is_boot_dir(path) and path not in found:
                found.append(path)
    return found


def _linux_unmounted_device():
    """Geraet (zum Beispiel /dev/sda1) mit dem Namen RPI-RP2, das nicht eingehaengt ist, oder None"""
    try:
        res = HOOKS["run"](["lsblk", "-rno", "PATH,LABEL,MOUNTPOINT"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    for line in (res.stdout or "").splitlines():
        parts = line.split(" ")
        if len(parts) >= 2 and parts[1] == BOOT_LABEL and (len(parts) < 3 or not parts[2].strip()):
            return parts[0]
    return None


def _linux_automount(device: str):
    """Haengt das Geraet mit udisksctl ein (der angemeldete Benutzer braucht dafuer kein Root-Recht); liefert den Mountpunkt oder None"""
    try:
        res = HOOKS["run"](["udisksctl", "mount", "-b", device], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r" at (.+?)\.?\s*$", (res.stdout or "").strip())
    return m.group(1) if (res.returncode == 0 and m) else None


def _windows_drives() -> list:  # v1.02
    """[(Laufwerk, Name)] der austauschbaren und festen Laufwerke ohne Unterprozess (schnell genug fuer das Warten auf den Pico; keine Meldung 'Laufwerk nicht bereit')"""  # v1.02
    import ctypes  # v1.02
    k32 = ctypes.windll.kernel32  # v1.02
    out = []  # v1.02
    old = k32.SetErrorMode(1)                                          # SEM_FAILCRITICALERRORS  # v1.02
    try:  # v1.02
        mask = k32.GetLogicalDrives()  # v1.02
        for i in range(26):  # v1.02
            if not mask & (1 << i):  # v1.02
                continue  # v1.02
            root = chr(65 + i) + ":\\"  # v1.02
            if k32.GetDriveTypeW(root) not in (2, 3):                  # austauschbar, fest  # v1.02
                continue  # v1.02
            label = ctypes.create_unicode_buffer(261)  # v1.02
            if k32.GetVolumeInformationW(root, label, 261, None, None, None, None, 0):  # v1.02
                out.append((root, label.value))  # v1.02
    finally:  # v1.02
        k32.SetErrorMode(old)  # v1.02
    return out  # v1.02


def find_boot_drives(print_debug: bool = False, automount: bool = True) -> list:
    """Laufwerke von Pico im Bootmodus (BOOTSEL): Liste der Pfade. Unter Linux wird ein nicht eingehaengtes Laufwerk eingehaengt (automount)."""
    system = HOOKS["system"]()
    found: list = []
    if system == "Windows":
        try:  # v1.02
            for root, label in (HOOKS["win_drives"]() if HOOKS["win_drives"] else _windows_drives()):  # v1.02
                if str(label).upper() == BOOT_LABEL:  # v1.02
                    found.append(root)  # v1.02
        except Exception:                                              # noqa: BLE001  # v1.02
            logger.debug("Laufwerke nicht gelesen", exc_info=True)  # v1.02
    elif system == "Darwin":
        path = "/Volumes/" + BOOT_LABEL
        if _is_boot_dir(path):
            found.append(path)
    elif system == "Linux":
        found = _linux_mounts()
        if not found and automount:
            device = _linux_unmounted_device()
            if device and HOOKS["clock"]() - _AUTOMOUNT_FAILED.get(device, -1e9) >= RETRY_AUTOMOUNT_S:  # v1.01
                mount = _linux_automount(device)
                if not mount:  # v1.01
                    _AUTOMOUNT_FAILED[device] = HOOKS["clock"]()  # v1.01
                if mount and _is_boot_dir(mount):
                    found.append(mount)
                elif print_debug:
                    logger.info("Pico %s gefunden, aber nicht einhaengbar (udisksctl)", device)
    if print_debug:
        logger.info("Pico im Bootmodus: %s", found)
    return found


# ---------------------------------------------------------------- Pico mit laufendem Programm: serielle Anschluesse
def find_pico_serial_ports() -> list:
    """Serielle Anschluesse von Geraeten mit der Hersteller-Kennung des Raspberry Pi (0x2E8A), zum Beispiel /dev/ttyACM0"""
    try:
        # ports = HOOKS["list_ports"]() if HOOKS["list_ports"] else __import__("serial.tools.list_ports", fromlist=["comports"]).comports()  # v1.08 (entfallen)
        from headless import headless_ports as HP  # v1.08
        ports = (HOOKS["list_ports"] or HP.list_ports)()  # v1.08
    except Exception:                                                  # noqa: BLE001
        return []
    return [p.device for p in ports if getattr(p, "vid", None) == 0x2E8A]


def _touch_1200(port: str) -> None:
    """Anschluss mit 1200 Baud oeffnen und schliessen: der Pico (arduino-pico) startet dann im Bootmodus (wie uf2conv.py --serial)"""
    if HOOKS["touch"]:
        HOOKS["touch"](port)
        return
    import serial
    import serial_transport as transport  # v1.05
    s = transport.open_port(serial, port, True, baudrate=1200, timeout=None)  # v1.05: wie serial.Serial(port, 1200): DTR und RTS bleiben, nur Öffnen und Schließen
    transport.close_port(s, True)  # v1.05


def _raise_if_no_access(ex: BaseException, port) -> None:  # v1.09
    """Fehlt das Recht auf den Anschluss oder ist er belegt, hilft Warten nicht: Fehler melden"""
    import serial_transport as transport
    from headless import headless_ports
    kind = transport.open_error_kind(ex, port)
    if kind == "rights":
        raise RuntimeError(headless_ports.rights_text(port)) from ex
    if kind == "busy":
        raise RuntimeError("Der Anschluss " + str(port) + " ließ sich nicht öffnen: " + str(ex)) from ex


def _missing_module_error(ex: BaseException) -> RuntimeError:  # v1.06
    """Ein Programmteil fehlt (ImportError): das ist kein Weckruf des Pico, sondern ein unvollständiger Programmordner"""  # v1.06
    name = getattr(ex, "name", None) or "unbekannt"  # v1.06
    return RuntimeError("Ein Programmteil fehlt (Modul " + name + "), der Pico wurde nicht in den Bootmodus versetzt. Bitte das Programm vollständig installieren bzw. den Ordner python vollständig kopieren. Technische Meldung: " + str(ex))  # v1.06


def picotool_search_dirs() -> list:  # v1.11, v1.13: gemeinsame Ordnerliste (headless_pio_cache.arduino15_dirs)
    """Ordner, in denen der Arduino-Paketordner liegen kann (siehe headless_pio_cache.arduino15_dirs)"""  # v1.13
    from headless import headless_pio_cache as HC  # v1.13
    return HC.arduino15_dirs()  # v1.13


def platformio_packages_dir() -> str:  # v1.12
    """Paketordner von PlatformIO"""  # v1.12
    from headless import headless_pio  # v1.14
    return str(headless_pio.packages_dir())  # v1.14


def picotool_exe() -> str:  # v1.11
    """picotool aus dem Arduino-Paket rp2040, sonst aus den Paketen von PlatformIO; '' wenn es nicht da ist"""  # v1.12
    name = "picotool.exe" if platform.system() == "Windows" else "picotool"  # v1.11
    for arduino in picotool_search_dirs():  # v1.11
        base = os.path.join(arduino, "packages", "rp2040", "tools", "pqt-picotool")  # v1.11
        if os.path.isdir(base):  # v1.11
            for ver in sorted(os.listdir(base), reverse=True):  # v1.11
                path = os.path.join(base, ver, name)  # v1.11
                if os.path.isfile(path):  # v1.11
                    return path  # v1.11
    for path in sorted(glob.glob(os.path.join(glob.escape(platformio_packages_dir()), "tool-picotool*", name)), reverse=True):  # v1.12
        if os.path.isfile(path):  # v1.12
            return path  # v1.12
    return ""  # v1.11


def copy_to_drive(uf2_path: str, drive: str) -> str:  # v1.14 (wieder wie bis 1.09)
    """Kopiert die UF2-Datei auf das Laufwerk; der Pico startet nach dem Schreiben sofort neu und das Laufwerk verschwindet, das ist kein Fehler"""
    dest = os.path.join(drive, os.path.basename(uf2_path))
    try:
        with open(uf2_path, "rb") as src, open(dest, "wb") as dst:
            shutil.copyfileobj(src, dst)
            dst.flush()
            os.fsync(dst.fileno())
    except OSError:
        if os.path.exists(drive):
            raise                                                       # das Laufwerk gibt es noch: ein echter Fehler
    return dest


class PicotoolFailed(RuntimeError):  # v1.14
    """picotool fehlt oder hat den Pico nicht erreicht: der Weg über das Laufwerk ist noch möglich"""


def _load_with_picotool(uf2_path: str, say) -> None:  # v1.10  # v1.14: aus flash_uf2 herausgelöst
    """UF2-Datei mit picotool schreiben und den Pico starten. PicotoolFailed, wenn es nicht gelingt; RuntimeError nach Abbruch oder Zeitgrenze (dann nicht noch einmal versuchen)."""  # v1.14
    from headless import headless_process as HPR  # v1.10
    exe = picotool_exe()  # v1.10
    if exe == "":  # v1.10
        raise PicotoolFailed("picotool wurde nicht gefunden (Arduino-Erweiterung rp2040, tools/pqt-picotool, oder PlatformIO-Paket tool-picotool). Gesucht in: " + "; ".join(picotool_search_dirs() + [platformio_packages_dir()]))  # v1.12  # v1.14
    say("Firmware wird mit picotool geschrieben: " + os.path.basename(uf2_path))  # v1.10
    out = []  # v1.10
    try:  # v1.10
        code = HPR.run([exe, "load", "-x", uf2_path], out.append, timeout=120)  # v1.10
    except ValueError as ex:  # v1.10  Abbruch oder Zeitgrenze
        raise RuntimeError("picotool: " + str(ex)) from ex  # v1.10
    except OSError as ex:  # v1.10
        raise PicotoolFailed("picotool konnte nicht gestartet werden: " + str(ex)) from ex  # v1.10  # v1.14
    text = "".join(out)  # v1.10
    # picotool bricht nach dem Neustart des Pico oft mit picoboot::connection_error ab: gilt als gelungen, wenn geschrieben und geprueft wurde
    rebooted = "The device was rebooted to start the application" in text and "picoboot::connection_error" in text  # v1.10
    if code != 0 and not rebooted:  # v1.10
        lines = [l for l in text.splitlines() if l.strip() != ""]  # v1.10
        raise PicotoolFailed("picotool meldet: " + (lines[-1] if lines else "Fehler " + str(code)))  # v1.10  # v1.14


def flash_uf2(uf2_path: str, serial_port=None, wait_s: float = 20.0, log=None) -> str:  # v1.10
    """Schreibt die UF2-Datei auf einen Pico: mit picotool, sonst durch Kopieren auf das Laufwerk RPI-RP2 (v1.14: picotool braucht unter Windows den Treiber WinUSB und muss installiert sein).
    Ist keiner im Bootmodus, wird (serial_port oder der erste Pico-Anschluss) in den Bootmodus versetzt.
    Rueckgabe: '' nach picotool, sonst das benutzte Laufwerk. RuntimeError mit einer Meldung fuer den Anwender, wenn es nicht gelingt."""  # v1.10  # v1.14
    say = log or (lambda text: logger.info("%s", text))  # v1.10
    if not os.path.isfile(uf2_path):  # v1.10
        raise RuntimeError("Die Firmware-Datei gibt es nicht: " + str(uf2_path))  # v1.10
    drive = enter_boot_mode(serial_port=serial_port, wait_s=wait_s, log=say)  # v1.10  (tut nichts, wenn der Pico schon im Bootmodus ist)  # v1.14
    try:  # v1.14
        _load_with_picotool(uf2_path, say)  # v1.14
        return ""  # v1.10
    except PicotoolFailed as ex:  # v1.14
        if not drive or not os.path.isdir(drive):  # v1.14: ohne Laufwerk gibt es keinen zweiten Weg
            raise  # v1.14
        say(str(ex))  # v1.14
        say("Die Firmware wird stattdessen auf das Laufwerk kopiert: " + os.path.basename(uf2_path) + " -> " + str(drive))  # v1.14
        try:  # v1.14
            copy_to_drive(uf2_path, drive)  # v1.14
        except OSError as copy_error:  # v1.14: zum Beispiel sperrt eine Richtlinie das Schreiben auf USB-Laufwerke
            raise RuntimeError(str(ex) + " / Laufwerk " + str(drive) + ": " + str(copy_error)) from copy_error  # v1.14
        return drive  # v1.14


# ---------------------------------------------------------------- Windows: USB-Treiber (WinUSB) fuer den Pico im Bootmodus  # v1.04
# PlatformIO laedt mit picotool hoch. picotool braucht unter Windows den Treiber WinUSB fuer 'RP2 Boot (Interface 1)' (USB\\VID_2E8A&PID_0003&MI_01).
# Ohne ihn meldet das Hochladen: picotool was unable to connect. Mit upload_protocol = mbed kopiert PlatformIO die Datei auf das Laufwerk RPI-RP2, das braucht keinen Treiber.
PS_DRIVER = ("Get-PnpDevice -ErrorAction SilentlyContinue | Where-Object { $_.InstanceId -match '^USB\\\\VID_2E8A&PID_(0003|000F)&MI_01' } | "  # v1.04
             "ForEach-Object { $s = (Get-PnpDeviceProperty -InstanceId $_.InstanceId -KeyName 'DEVPKEY_Device_Service' -ErrorAction SilentlyContinue).Data; $_.InstanceId + '|' + $s }")  # v1.04


def parse_driver_state(text: str) -> str:  # v1.04
    """Ausgabe von PS_DRIVER (je Zeile 'Instanz|Dienst') -> 'ok' (WinUSB ist der Treiber von Interface 1), 'missing' (Interface 1 bekannt, aber anderer oder kein Treiber), 'unknown' (kein Eintrag)"""  # v1.04
    entries = [line.split("|", 1) for line in str(text or "").splitlines() if "MI_01" in line.upper()]  # v1.04
    if not entries:  # v1.04
        return "unknown"  # v1.04
    if any(len(e) > 1 and e[1].strip().lower() == "winusb" for e in entries):  # v1.04
        return "ok"  # v1.04
    return "missing"  # v1.04


def usb_driver_state() -> str:  # v1.04
    """Ist der Treiber fuer picotool da? Nur unter Windows gefragt, sonst 'ok'. 'unknown': Der Pico war noch nie im Bootmodus angeschlossen oder die Abfrage ging nicht."""  # v1.04
    if HOOKS["system"]() != "Windows":  # v1.04
        return "ok"  # v1.04
    try:  # v1.04
        res = HOOKS["run"](["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_DRIVER], capture_output=True, text=True, timeout=30,  # v1.04
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))  # v1.04
    except Exception:                                                  # noqa: BLE001  # v1.04
        return "unknown"  # v1.04
    return parse_driver_state(getattr(res, "stdout", "") or "")  # v1.04


def enter_boot_mode(serial_port=None, wait_s: float = 20.0, log=None) -> str:  # v1.04
    """Sorgt dafuer, dass ein Pico im Bootmodus ist (Laufwerk RPI-RP2). Ist keiner da, wird er (serial_port oder der erste Pico-Anschluss) ueber 1200 Baud in den Bootmodus versetzt und
    gewartet. Rueckgabe: das Laufwerk. RuntimeError mit einer Meldung fuer den Anwender, wenn es nicht gelingt."""  # v1.04
    say = log or (lambda text: logger.info("%s", text))  # v1.04
    drives = find_boot_drives()  # v1.04
    if drives:  # v1.04
        say("Pico ist schon im Bootmodus (Laufwerk " + str(drives[0]) + "), kein Neustart ueber den Anschluss noetig")  # v1.04
        return drives[0]  # v1.04
    ports = [serial_port] if serial_port else find_pico_serial_ports()  # v1.04
    if not ports:  # v1.04
        raise RuntimeError("Es wurde kein Raspberry Pi Pico gefunden. Bitte den Pico anschließen (oder mit gedrückter Taste BOOTSEL einstecken) und noch einmal versuchen.")  # v1.04
    say("Pico wird in den Bootmodus versetzt: " + str(ports[0]))  # v1.04
    touch_error = None  # v1.04
    try:  # v1.04
        _touch_1200(ports[0])  # v1.04
    except Exception as ex:                                            # noqa: BLE001  # v1.04
        if isinstance(ex, ImportError):  # v1.06
            raise _missing_module_error(ex) from ex  # v1.06
        _raise_if_no_access(ex, ports[0])  # v1.09
        touch_error = ex                                               # der Pico startet beim Oeffnen neu, das Geraet verschwindet (siehe flash_uf2)  # v1.04
        say("Anschluss " + str(ports[0]) + ": " + str(ex) + " (der Pico startet vermutlich gerade neu, es wird auf das Laufwerk gewartet)")  # v1.04
    waited = 0.0  # v1.04
    while not drives and waited < wait_s:  # v1.04
        HOOKS["sleep"](0.5)  # v1.04
        waited += 0.5  # v1.04
        drives = find_boot_drives(automount=True)  # v1.04
    if not drives:  # v1.04
        detail = (" (Der Anschluss " + str(ports[0]) + " ließ sich nicht öffnen: " + str(touch_error) + ")") if touch_error else ""  # v1.04
        raise RuntimeError("Der Pico meldet sich nicht im Bootmodus (Laufwerk RPI-RP2). Bitte den Pico mit gedrückter Taste BOOTSEL einstecken und noch einmal versuchen." + detail)  # v1.04
    return drives[0]  # v1.04


# ---------------------------------------------------------------- Aufruf von der Befehlszeile (Befehl des Hochladens unter Windows)  # v1.04
def main(argv=None) -> int:  # v1.04
    """python headless_pico.py boot [--port COM5]: versetzt den Pico in den Bootmodus, wenn er nicht schon dort ist (Rueckgabe 0 ok, 1 Fehler). Die Ausgabe ist UTF-8 (das Log-Fenster liest UTF-8)."""  # v1.04
    import argparse  # v1.04
    import sys  # v1.04
    try:  # v1.04
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # v1.04
    except Exception:                                                  # noqa: BLE001  # v1.04
        pass  # v1.04
    parser = argparse.ArgumentParser(prog="headless_pico")  # v1.04
    parser.add_argument("command", choices=["boot"])  # v1.04
    parser.add_argument("--port", default="")  # v1.04
    args = parser.parse_args(argv)  # v1.04
    try:  # v1.04
        drive = enter_boot_mode(serial_port=(args.port or None), log=lambda text: print(text, flush=True))  # v1.04
    except RuntimeError as ex:  # v1.04
        print("Fehler: " + str(ex), flush=True)  # v1.04
        return 1  # v1.04
    print("Der Pico ist im Bootmodus (Laufwerk " + str(drive) + ").", flush=True)  # v1.04
    return 0  # v1.04


if __name__ == "__main__":  # v1.04
    import sys as _sys  # v1.04
    _sys.exit(main())  # v1.04
