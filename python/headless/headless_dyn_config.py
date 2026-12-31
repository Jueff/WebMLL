# Datei-Version: 1.23 (2026-12-30) - headless_dyn_config.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_dyn_config.py
# Path:           headless/headless_dyn_config.py
# Version:        1.23
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.23  2026-12-30  Zeitstempel der Startmeldung: apply_start_stamp merkt sich zu jeder Kopfdatei (ohne Zeitstempel) ihren Zeitstempel (startmeldung.json im Ordner dyn, die letzten 50) und setzt ihn auch in '// File creation'. Solange die Kopfdatei sonst gleich ist, bleibt sie byte-gleich, auch nach einem Blattwechsel. Aufruf in M06 beim Speichern jeder Kopfdatei. stable_blob_crc entfällt. Zeilen mit '# v1.23'
#   1.22  2026-12-30  Arduino15-Ordner aus headless_pio_cache.arduino15_dirs. Zeilen mit '# v1.22'
#   1.21  2026-12-28  Mainboard_LED mit Pin-Alias: die Tabelle .mllmb enthält zusätzlich die GPIOs aus MLL_MB_PINS (LED-Nummer 1, ohne Bedeutung), zu viele Einträge haben eine eigene Meldung. Zeilen mit '# v1.21'
#   1.20  2026-12-28  Issue 65, Schritt 4: LoginError, wenn der ESP32 das OTA-Passwort ablehnt. Zeilen mit '# v1.20'
#   1.19  2026-12-27  Konfigurationsdatei Format 11 (BLOB_VERSION), SIG_SALT mlldyn-7: LED2Var_Tab hat auf ESP32 und Pico 16 Bit für die Variable. Zeilen mit '# v1.19'
#   1.18  2026-12-27  Konstruktorargumente der Extensions (Abschnitt .MLLExtConfig, Tabelle Ext_Par_Tab) im Abschnitt Parameter, BLOB_VERSION 10, SIG_SALT mlldyn-6. Zeilen mit '# v1.18'
#   1.17  2026-12-27  Konfigurationsdatei Format 9 (BLOB_VERSION): Store_Values hat auf ESP32 und Pico 3 Byte je Eintrag (Issue 335). Zeilen mit '# v1.17'
#   1.16  2026-12-26  Issue 328: list_port_names nutzt die gemeinsame Anschlussliste (headless_ports). Zeilen mit '# v1.16'
#   1.15  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.14  2026-12-21  Neu stable_blob_crc: Pruefsumme der Konfigurationsdatei ohne Datum und Uhrzeit der Startmeldung (ohne die davon abhaengige Pruefsumme im Kopf). Die Startmeldung steht in der Datei und aendert sich jede Minute; ohne diese Funktion galt eine unveraenderte Konfiguration als geaendert (M42_Dyn_Config 1.21). Zeilen mit '# v1.14'
#   1.13  2026-12-19  Issue 239: Meldet das Geraet '~MLLERR MLLCFG not supported' (Firmware ohne schnelle Konfiguration), wird DynConfigNotSupported ausgeloest (Unterklasse von DynConfigError); M42 wiederholt dann nicht. Zeilen mit '# v1.13'
#   1.12  2026-12-14  send_blob: bleibt die Antwort auf einen DATA-Block aus, wird die ganze Uebertragung (BEGIN, alle DATA-Blöcke, END) bis zu zweimal von vorn wiederholt (SEND_ATTEMPTS); danach bleibt es bei 'Keine Antwort auf DATA n'. Fehler vom Geraet (~MLLERR) werden nicht wiederholt. Zeilen mit '# v1.12'
#   1.11  2026-12-13  Link öffnet und schließt über serial_transport (open_port, close_port): DTR und RTS vor open(), beim Schließen zuerst RTS, dann DTR (nie DTR=0 bei RTS=1). Zeilen mit '# v1.11'
#   1.10  2026-11-30  find_avr_tools: Kernordner von PlatformIO über headless_pio_cache.core_dir (Windows: C:\.platformio, wenn vorhanden). Zeilen mit '# v1.10'
#   1.09  2026-11-27  Mainboard LEDs (ESP32/Pico) in der Konfigurationsdatei: Abschnitt .mllmb (Pin, LED-Nummer, Eingang) wird im Parameter-Block gepackt, BLOB_VERSION 8; main() verweist auf die Tabelle, sonst entfernt der Linker den Abschnitt (Mainboard LEDs waren immer aus). Zeilen mit '# v1.09'
#   1.08  2026-11-27  normalize_header: die Namen der Eingangskanaele (INCH_xxx) werden auch aus den Zeilen zwischen //MLLDYN_BEGIN und //MLLDYN_END gelesen (dort stehen jetzt die Eingangskanal-Defines), sonst bliebe die Ersetzung durch die Nummer aus und eine Aenderung der Nummern ginge an der Signatur vorbei. Zeilen mit '# v1.08'
#   1.07  2026-11-27  SharedLink: die Konfiguration ueber die schon offene Verbindung (EFFECT Mode, derselbe Anschluss) uebertragen, ohne sie zu schliessen und neu zu oeffnen; Link.read ruft _fill. Zeilen mit '# v1.07'
#   1.06  2026-11-24  wait_for_port: Device-Pfad, Seriennummer und Location werden in einer Schleife ueber die Ports geprueft. Zeilen mit '# v1.06'
#   1.05  2026-11-24  wait_for_port: Pico gilt schon als gefunden, wenn die Seriennummer ODER die Location (jeweils, wenn uebergeben) passt. Zeilen mit '# v1.05'
#   1.04  2026-11-24  ~MLLERR wird auch ohne Leerzeichen und ohne Text erkannt (Fehler vom Geraet: unbekannter Fehler). Zeilen mit '# v1.04'
#   1.03  2026-11-23  Identify (Juergen Winkler): Konfigurationsdatei Format 7 (BLOB_VERSION, passend zu MLL_CFG_VERSION in MLLDynConfig.h): je Controller zusaetzlich der LED-Kanal
#                     (MLL_P_CONTROLLER_CONFIG mit vier Werten, LED-Kanal kleiner MAX_LED_CHANNELS); Fehlermeldung '~MLLERR <Grund>' des Geraets; TX/RX im Protokoll (Logger dyn_cfg);
#                     list_port_names liefert zusaetzlich pid, Seriennummer und Location; wait_for_port findet den Pico nach dem Neustart an Seriennummer und Location (ohne diese Angaben wie
#                     bisher den ersten Pico). Zeilen mit '# v1.03'
#   1.02  2026-11-22  Authentifizierter TCP-Transport fuer ESP32-Konfiguration; USB-Protokoll bleibt erhalten
#   1.01  2026-11-19  Konfigurationsdatei Format 5: neuer Abschnitt 'Parameter' mit LED-Anzahl (NUM_LEDS), LEDs je LED-Kanal, ControllerCount und Controller-Tabelle (je FastLED-Controller: Pin, erste LED, LED-Anzahl),
#                     LEDS_PER_CHANNEL und START_MSG. Diese Werte stehen nicht mehr in der Firmware:
#                     eine andere LED-Anzahl, andere LED-Gruppen, andere Pins oder ein anderer Starttext aendern die Firmware-Signatur nicht mehr (parse_params, pack_params; Zeilen mit '# v1.01'). Kopf 52 Bytes, SIG_SALT mlldyn-5
#                     Auch Start und Anzahl der Send-Inputs (ENABLE_SEND_INPUT) kommen aus den Parametern; TOTAL_SWITCHES_* und TOTAL_VARIABLES zaehlen in normalize_header nicht mehr zur Signatur

#   1.00  2026-11-19  Neu: Konfiguration getrennt von der Firmware (ESP32 und Pico): Konfigurationsdatei (mllcfg.bin) mit den AVR-Werkzeugen erzeugen, Firmware-Signatur berechnen,
#                     Konfiguration ueber die serielle Schnittstelle zum Geraet schicken (Protokoll ~MLLCFG, Gegenstueck: LEDs_AutoProg/MLLDynConfig.h)
#                     Die Konfigurationsdatei (Format 2) traegt die Signatur der Firmware (nur dazu passende Dateien werden geladen/angenommen) und die Startwerte der Eingangskanaele;
#                     Windows: Umlaute und Leerzeichen in Pfaden: die Werkzeuge bekommen 8.3-Kurznamen (short_path), Pfade der platformio.ini duerfen Leerzeichen enthalten
# ----------------------------------------------------------------------------------------------
"""Konfiguration getrennt von der Firmware.

Die erzeugte Kopfdatei LEDs_AutoProg.h enthaelt (im Modus MLL_DYNAMIC_CONFIG) die Datentabellen nur noch zwischen den Zeilen //MLLDYN_BEGIN und //MLLDYN_END
im Zweig CONFIG_ONLY. Die Firmware wird ohne diese Tabellen uebersetzt und liest sie beim Start aus der Datei /mllcfg.bin (LittleFS). Dieses Modul

* uebersetzt die Tabellen mit den AVR-Werkzeugen (wie der Simulator) und packt sie in die Konfigurationsdatei,
* berechnet eine Signatur ueber alles, was in die Firmware eingeht,
* spricht das Protokoll ~MLLCFG mit dem Geraet (Signatur abfragen, Konfiguration schicken).

Es braucht kein Programm der Oberflaeche und kann deshalb einzeln getestet werden.
"""
import glob
import hashlib
import json  # v1.23
import logging
import os
import re
import shutil
import struct
import subprocess
import time
import zlib

logger = logging.getLogger("webmobaledlib.arduino")

SIG_PLACEHOLDER = "@@MLLSIG@@"
MARK_BEGIN = "//MLLDYN_BEGIN"
MARK_END = "//MLLDYN_END"
# SIG_SALT = "mlldyn-5"                       # bei Aenderungen am Format der Konfigurationsdatei oder am Protokoll erhoehen  # v1.01  # v1.18 (entfallen)
SIG_SALT = "mlldyn-7"                       # bei Änderungen am Format der Konfigurationsdatei oder am Protokoll erhöhen  # v1.19
BLOB_MAGIC = b"MLLC"
# BLOB_VERSION = 9  # entspricht MLL_CFG_VERSION in MLLDynConfig.h  # v1.17 (9: Store_Values mit 16 Bit Kanal)  # v1.18 (entfallen)
BLOB_VERSION = 11  # v1.19: entspricht MLL_CFG_VERSION in MLLDynConfig.h (10: Konstruktorargumente der Extensions im Abschnitt Parameter, 11: LED2Var_Tab mit 16 Bit Variable)
MAX_MAINBOARD_LEDS = 8  # v1.09: entspricht MLL_MAX_MB in MLLDynConfig.h
MAX_EXT_PAR = 64  # v1.18: entspricht MLL_EXT_PAR_MAX in MLLDynConfig.h
MAINBOARD_TAB_LEN = 12  # v1.09: Abschnitt .mllmb: drei Eintraege zu 4 Bytes (Pin, LED-Nummer 0 = frei, Eingang u16)  # v1.21: danach je GPIO aus MLL_MB_PINS ein Eintrag
SIG_LEN = 16
BLOB_HEADER = struct.Struct("<4sBBH6II16s")  # Kennung, Version, reserviert, RAM, Laenge Config/Ext/Store/L2V/Startwerte/Parameter, CRC32 der Nutzdaten, Signatur der Firmware  # v1.01
MAX_LED_CHANNELS = 16                       # so viele LED-Kanaele kennt die Firmware (MLL_MAX_LED_CH in MLLDynConfig.h)  # v1.01
HEADER_FILE = "LEDs_AutoProg.h"  # v1.01
CHUNK_BYTES = 96                            # Daten je ~MLLCFG DATA Zeile (die Firmware nimmt bis 130)
SECTIONS = (".MLLLedConfig", ".MLLAddressConfig", ".MLLStoreConfig", ".MLLL2VConfig", ".MLLStartConfig")
RAM_SECTION = ".MLLRamSize"
EXT_SECTION = ".MLLExtConfig"  # v1.18: Tabelle Ext_Par_Tab (Konstruktorargumente der Extensions, je u16)
HASH_EXT = {".h", ".hpp", ".c", ".cc", ".cpp", ".ino", ".ini", ".json", ".properties", ".txt", ".s"}
HASH_SKIP_DIRS = {".git", ".pio", ".vs", "__pycache__", "examples", "extras", "docs", "firmware", "Configuration"}


class DynConfigError(Exception):
    pass


class LoginError(DynConfigError):  # v1.20
    """Der ESP32 hat die Anmeldung abgelehnt (anderes OTA-Passwort)"""


class DynConfigNoAnswer(DynConfigError):  # v1.12
    """Auf einen DATA-Block kam keine Antwort (die Übertragung darf von vorn wiederholt werden)."""  # v1.12


class DynConfigNotSupported(DynConfigError):  # v1.13
    """Die Firmware im Geraet kennt das Protokoll ~MLLCFG nicht (~MLLERR MLLCFG not supported). Endgueltig: ein neuer Versuch bringt dieselbe Antwort."""  # v1.13


NOT_SUPPORTED_TEXT = "MLLCFG not supported"  # v1.13: Antwort der Firmware ohne MLL_DYNAMIC_CONFIG (MLLAdminCommunication.h)


SEND_ATTEMPTS = 3  # v1.12: Versuche insgesamt für die Übertragung (1 + 2 Wiederholungen)
SEND_RETRY_PAUSE = 0.2  # v1.12: Pause in Sekunden vor einer Wiederholung


def short_path(path):
    """Windows: Pfad im 8.3-Format (wie bisher beim Aufruf der Compiler: Umlaute und Leerzeichen in Ordnernamen machen den AVR-Compiler und PlatformIO Probleme).
    Gibt es keinen Kurznamen (8.3 abgeschaltet) oder ist es nicht Windows, kommt der Pfad unveraendert zurueck. Der Pfad muss existieren."""
    if os.name != "nt" or not path or not os.path.exists(path):
        return path
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetShortPathNameW(os.path.abspath(path), buf, len(buf))
        if 0 < n < len(buf):
            return buf.value
    except Exception:                                      # noqa: BLE001
        pass
    return path


def _tool_env(workdir):
    """Umgebung fuer die AVR-Werkzeuge: temporaere Dateien in einem Ordner ohne Umlaute und Leerzeichen (der Kurzname von workdir)"""
    env = dict(os.environ)
    tmp = short_path(workdir)
    env["TMP"] = env["TEMP"] = env["TMPDIR"] = tmp
    return env


# ----------------------------------------------------------------------------------------------
# AVR-Werkzeuge
# ----------------------------------------------------------------------------------------------
def _versions_desc(pattern):
    return sorted(glob.glob(pattern), reverse=True)


def find_avr_tools(extra_bin_dirs=(), extra_plat_dirs=()):
    """{'bin': Ordner mit avr-g++, 'plat': Ordner mit cores/arduino} oder None"""
    home = os.path.expanduser("~")
    import headless.headless_pio_cache as HC  # v1.10
    core = HC.core_dir(home=home)  # v1.10: derselbe Kernordner wie PlatformIO (Windows: C:\.platformio, wenn vorhanden)
    packages = os.path.join(core, "packages")
    arduino15 = HC.arduino15_dirs(home=home)  # v1.22: gemeinsame Ordnerliste
    bins = [os.environ.get("MLL_AVR_BIN", "")] + list(extra_bin_dirs) + [os.path.join(packages, "toolchain-atmelavr", "bin")]
    plats = [os.environ.get("MLL_AVR_PLATFORM", "")] + list(extra_plat_dirs) + [os.path.join(packages, "framework-arduino-avr")]
    for a in arduino15:
        bins += _versions_desc(os.path.join(a, "packages", "arduino", "tools", "avr-gcc", "*", "bin"))
        plats += _versions_desc(os.path.join(a, "packages", "arduino", "hardware", "avr", "*"))
    found = shutil.which("avr-g++")
    if found:
        bins.append(os.path.dirname(found))
    tool = next((d for d in bins if d and shutil.which("avr-g++", path=d)), None)
    plat = next((d for d in plats if d and os.path.isfile(os.path.join(d, "cores", "arduino", "Arduino.h"))), None)
    if tool is None or plat is None:
        return None
    return {"bin": tool, "plat": plat}


def install_avr_tools(pio_exe, timeout=900):
    """Die AVR-Pakete mit PlatformIO nachinstallieren (einmalig, einige 10 MB). True wenn danach alles da ist."""
    if not pio_exe:
        return False
    cmd = [pio_exe, "pkg", "install", "-g", "-t", "platformio/toolchain-atmelavr", "-t", "platformio/framework-arduino-avr"]
    logger.info("Konfiguration getrennt: AVR-Werkzeuge werden mit PlatformIO installiert: %s", " ".join(cmd))
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as e:
        logger.warning("Konfiguration getrennt: Installation der AVR-Werkzeuge fehlgeschlagen: %s", e)
        return False
    if res.returncode != 0:
        logger.warning("Konfiguration getrennt: Installation der AVR-Werkzeuge fehlgeschlagen: %s", (res.stdout + res.stderr).strip()[-400:])
        return False
    return find_avr_tools() is not None


def _run(cmd, cwd, env=None):
    try:
        return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        raise DynConfigError("%s: %s" % (os.path.basename(cmd[0]), e))


def parse_params(header_text):  # v1.01
    """Die Werte, die nicht in die Firmware gehen, aus der Kopfdatei (Zeilen im Block //MLLDYN_BEGIN ... //MLLDYN_END):
    NUM_LEDS, MLL_P_CHANNEL_LEDS (LEDs je LED-Kanal), MLL_P_CONTROLLER_COUNT, MLL_P_CONTROLLER_CONFIG (je FastLED-Controller: Pin, erste LED, LED-Anzahl), MLL_P_LEDS_PER_CHANNEL, MLL_P_START_MSG
    sowie MLL_P_START_SEND_INPUTS und MLL_P_TOTAL_SEND_INPUTS. Fehlende Werte: 0 / leer."""  # v1.01
    def number(name):  # v1.01
        m = re.search(r'^[ \t]*#[ \t]*define[ \t]+' + name + r'[ \t]+(\d+)\b', header_text, re.M)  # v1.01
        return int(m.group(1)) if m else 0  # v1.01

    def text(name):  # v1.01
        m = re.search(r'^[ \t]*#[ \t]*define[ \t]+' + name + r'[ \t]+"([^"\r\n]*)"', header_text, re.M)  # v1.01
        return m.group(1) if m else ""  # v1.01
    def numbers(name):  # v1.01
        m = re.search(r'^[ \t]*#[ \t]*define[ \t]+' + name + r'[ \t]+([0-9 ,\t]*)', header_text, re.M)  # v1.01
        return [int(x) for x in re.sub(r"\s", "", m.group(1)).split(",") if x] if m else []  # v1.01
    channels = numbers("MLL_P_CHANNEL_LEDS")  # v1.01
    flat = numbers("MLL_P_CONTROLLER_CONFIG")  # v1.01
    if len(flat) % 4:  # v1.03: 4 Werte pro Controller (Pin, LEDChannel, LEDOffset, LEDCount)
        raise DynConfigError("MLL_P_CONTROLLER_CONFIG: je Controller werden vier Werte erwartet (Pin, LED-Kanal, erste LED, LED-Anzahl)")  # v1.03
    controllers = [flat[i:i + 4] for i in range(0, len(flat), 4)]  # v1.03: Pin, LEDChannel, LEDOffset, LEDCount
    return {"num_leds": number("NUM_LEDS"), "channels": channels, "controller_count": number("MLL_P_CONTROLLER_COUNT"), "controllers": controllers,  # v1.01
            "leds_per_channel": text("MLL_P_LEDS_PER_CHANNEL"), "start_msg": text("MLL_P_START_MSG"),  # v1.01
            "start_send": number("MLL_P_START_SEND_INPUTS"), "total_send": number("MLL_P_TOTAL_SEND_INPUTS")}  # v1.01


def pack_params(params):  # v1.01
    """Abschnitt 'Parameter': u16 LED-Anzahl, u16 Start der Send-Inputs, u16 Anzahl der Send-Inputs, u8 Zahl der LED-Kanaele N, N mal u16 LEDs je Kanal,
    u8 ControllerCount, ControllerCount mal (u8 Pin, u16 erste LED, u16 LED-Anzahl), LEDS_PER_CHANNEL (0-terminiert), START_MSG (0-terminiert)"""  # v1.01
    channels = list(params.get("channels") or [])  # v1.01
    controllers = [list(c) for c in (params.get("controllers") or [])]  # v1.01
    num_leds = int(params.get("num_leds") or 0)  # v1.01
    controller_count = int(params.get("controller_count") or len(controllers))  # v1.01
    start_send, total_send = int(params.get("start_send") or 0), int(params.get("total_send") or 0)  # v1.01
    if len(channels) > MAX_LED_CHANNELS or any(not 0 <= v <= 0xFFFF for v in channels + [num_leds, start_send, total_send]):  # v1.01
        raise DynConfigError("Parameter der Konfiguration sind ungueltig (LED-Anzahl %s, %d LED-Kanaele)" % (num_leds, len(channels)))  # v1.01
    if controller_count != len(controllers) or controller_count > MAX_LED_CHANNELS:  # v1.01
        raise DynConfigError("Parameter der Konfiguration sind ungueltig (ControllerCount %d, %d Eintraege in MLL_P_CONTROLLER_CONFIG)" % (controller_count, len(controllers)))  # v1.01
    led_total = max(num_leds, sum(channels))  # v1.01
    for pin, led_channel, offset, count in controllers:  # v1.03: 4 Werte
        if not 0 <= pin <= 0xFF or not 0 <= led_channel < MAX_LED_CHANNELS or not 0 <= offset <= 0xFFFF or not 0 <= count <= 0xFFFF or offset + count > led_total:  # v1.03
            raise DynConfigError("Parameter der Konfiguration sind ungueltig (Controller Pin %s, LED-Kanal %s, erste LED %s, LED-Anzahl %s, LEDs gesamt %d)" % (pin, led_channel, offset, count, led_total))  # v1.03
    out = struct.pack("<HHHB", num_leds, start_send, total_send, len(channels)) + b"".join(struct.pack("<H", c) for c in channels)  # v1.01
    out += struct.pack("<B", controller_count) + b"".join(struct.pack("<BBHH", pin, led_channel, offset, count) for pin, led_channel, offset, count in controllers)  # v1.03: 4 Werte pro Controller
    # v1.09: Mainboard LEDs (ESP32/Pico): u8 Anzahl, je Eintrag u8 Pin (255 = Status LED des ESP32 auf LED Kanal 7), u8 LED-Nummer (1..3), u16 Eingang
    mainboard = [tuple(m) for m in (params.get("mainboard") or [])]  # v1.09
    if len(mainboard) > MAX_MAINBOARD_LEDS:  # v1.21
        raise DynConfigError("Zu viele Mainboard LEDs: %d (höchstens %d)" % (len(mainboard), MAX_MAINBOARD_LEDS))  # v1.21
    if any(not (0 <= pin <= 0xFF and 1 <= nr <= 3 and 0 <= inp <= 0xFFFF) for pin, nr, inp in mainboard):  # v1.09
        raise DynConfigError("Mainboard LEDs der Konfiguration sind ungueltig (%d Eintraege)" % len(mainboard))  # v1.09
    out += struct.pack("<B", len(mainboard)) + b"".join(struct.pack("<BBH", pin, nr, inp) for pin, nr, inp in mainboard)  # v1.09
    # v1.18: Konstruktorargumente der Extensions: u16 Anzahl, je Argument u16
    ext_par = params.get("ext_par") or []  # v1.18
    if len(ext_par) > MAX_EXT_PAR or any(not 0 <= v <= 0xFFFF for v in ext_par):  # v1.18
        raise DynConfigError("Konstruktorargumente der Extensions sind ungültig (%d Werte)" % len(ext_par))  # v1.18
    out += struct.pack("<%dH" % (len(ext_par) + 1), len(ext_par), *ext_par)  # v1.18
    for key in ("leds_per_channel", "start_msg"):  # v1.01
        out += str(params.get(key) or "").encode("utf-8") + b"\0"  # v1.01
    return out  # v1.01


def build_blob(sketch_dir, lib_src, tools, workdir, sig):
    """Die Tabellen aus LEDs_AutoProg.h (CONFIG_ONLY) mit dem AVR-Compiler uebersetzen und als Konfigurationsdatei (bytes) liefern. sig: Signatur der Firmware, zu der die Datei gehoert.
    Die Dateien ESP32 und Pico verwenden 16 Bit fuer LED-Nummern und Eingangskanaele (IntDefs.h): dieselben Schalter werden hier gesetzt.
    Alle Pfade gehen als Kurznamen (Windows) an die Werkzeuge: Umlaute und Leerzeichen sind dann kein Problem."""
    if len(sig) != SIG_LEN:
        raise DynConfigError("Signatur hat die falsche Laenge")
    os.makedirs(workdir, exist_ok=True)
    cpp = os.path.join(workdir, "MLLDynConfig.cpp")
    src = ["#define CONFIG_ONLY", "", "#include <Arduino.h>"]
    if os.path.isfile(os.path.join(sketch_dir, "MP3.h")):
        src.append('#include "MP3.h"')
    # v1.09: Mainboard LEDs (ESP32/Pico) als Tabelle im Abschnitt .mllmb: der Compiler setzt Mainboard_LEDn (Eingangskanal) und die Pins um
    src += ['#include "LEDs_AutoProg.h"', "", "#ifndef MLL_P_MB_PIN1", "#define MLL_P_MB_PIN1 255", "#endif", "#ifndef MLL_P_MB_PIN2", "#define MLL_P_MB_PIN2 255", "#endif",
            "#ifndef MLL_P_MB_PIN3", "#define MLL_P_MB_PIN3 255", "#endif",
            # '__attribute__((used, section(".mllmb"))) const uint8_t MLL_MB_TAB[%d] = {' % MAINBOARD_TAB_LEN,  # v1.21 (entfallen)
            "#define MLL_MB_ENTRY(Pin, Input) Pin, 1, (uint8_t)(Input), (uint8_t)((uint16_t)(Input) >> 8),",  # v1.21
            '__attribute__((used, section(".mllmb"))) const uint8_t MLL_MB_TAB[] = {',  # v1.21
            "#if defined(Mainboard_LED1)", "  MLL_P_MB_PIN1, 1, (uint8_t)(Mainboard_LED1), (uint8_t)((uint16_t)(Mainboard_LED1) >> 8),", "#else", "  0, 0, 0, 0,", "#endif",
            "#if defined(Mainboard_LED2)", "  MLL_P_MB_PIN2, 2, (uint8_t)(Mainboard_LED2), (uint8_t)((uint16_t)(Mainboard_LED2) >> 8),", "#else", "  0, 0, 0, 0,", "#endif",
            "#if defined(Mainboard_LED3)", "  MLL_P_MB_PIN3, 3, (uint8_t)(Mainboard_LED3), (uint8_t)((uint16_t)(Mainboard_LED3) >> 8),", "#else", "  0, 0, 0, 0,", "#endif",
            "#if defined(MLL_MB_PINS)", "  MLL_MB_PINS(MLL_MB_ENTRY)", "#endif",  # v1.21
            "};", "", "int main()", "{",
            "  int r = (int)&Config[0] + (int)&MLL_ConfigRamSize;",
            "  r += (int)&MLL_MB_TAB[0];",  # v1.09: ohne Verweis entfernt der Linker den Abschnitt .mllmb (--gc-sections)
            "#if defined(USE_EXT_ADDR)", "  r += (int)&Ext_Addr[0];", "#endif",
            "#if defined(USE_LED_TO_VAR)", "  r += (int)&LED2Var_Tab[0];", "#endif",
            "#if defined(MLL_HAS_STORE_VALUES)", "  r += (int)&Store_Values[0];", "#endif",
            "#if defined(MLL_HAS_START_VALUES)", "  r += (int)&Start_Values_Tab[0];", "#endif",
            "#if defined(MLL_HAS_EXT_PAR)", "  r += (int)&Ext_Par_Tab[0];", "#endif",  # v1.18
            "  return r;", "}", ""]
    with open(cpp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(src))
    tb, plat = short_path(tools["bin"]), short_path(tools["plat"])
    exe = lambda n: shutil.which(n, path=tb) or os.path.join(tb, n)
    obj, elf = os.path.join(workdir, "MLLDynConfig.o"), os.path.join(workdir, "MLLDynConfig.elf")
    for f in (obj, elf):
        if os.path.isfile(f):
            os.remove(f)
    env = _tool_env(workdir)
    sw, sk, sl = short_path(workdir), short_path(sketch_dir), short_path(lib_src)
    cc = [exe("avr-g++"), "-c", "-g", "-Os", "-Wall", "-std=gnu++11", "-fpermissive", "-fno-exceptions", "-ffunction-sections", "-fdata-sections", "-fno-threadsafe-statics",
          "-Wno-error=narrowing", "-flto", "-mmcu=atmega328p", "-DF_CPU=16000000L", "-DARDUINO=10813", "-DARDUINO_AVR_NANO", "-DARDUINO_ARCH_AVR", "-DLONG_LED_ADDR", "-DLONG_INP_ADDR",
          "-I" + os.path.join(plat, "cores", "arduino"), "-I" + os.path.join(plat, "variants", "eightanaloginputs"), "-I" + sl, "-I" + sk,
          os.path.join(sw, "MLLDynConfig.cpp"), "-o", os.path.join(sw, "MLLDynConfig.o")]
    res = _run(cc, sw, env)
    if res.returncode != 0 or not os.path.isfile(obj):
        raise DynConfigError("Uebersetzen der Konfiguration:\n" + "\n".join((res.stdout + res.stderr).strip().splitlines()[-12:]))
    res = _run([exe("avr-gcc"), "-Wall", "-Os", "-g", "-flto", "-fuse-linker-plugin", "-Wl,--gc-sections", "-mmcu=atmega328p", "-o", os.path.join(sw, "MLLDynConfig.elf"), os.path.join(sw, "MLLDynConfig.o"), "-lm"], sw, env)
    if res.returncode != 0 or not os.path.isfile(elf):
        raise DynConfigError("Binden der Konfiguration:\n" + "\n".join((res.stdout + res.stderr).strip().splitlines()[-12:]))

    def section(name, required):
        out = os.path.join(workdir, name.strip(".") + ".bin")
        if os.path.isfile(out):
            os.remove(out)
        r = _run([exe("avr-objcopy"), "-O", "binary", "-j", name, os.path.join(sw, "MLLDynConfig.elf"), os.path.join(sw, name.strip(".") + ".bin")], sw, env)
        if r.returncode != 0 or not os.path.isfile(out):
            if required:
                raise DynConfigError("Abschnitt %s fehlt: %s" % (name, (r.stdout + r.stderr).strip()[-200:]))
            return b""
        with open(out, "rb") as fh:
            return fh.read()

    config = section(SECTIONS[0], True)
    ext = section(SECTIONS[1], False)
    store = section(SECTIONS[2], False)
    l2v = section(SECTIONS[3], False)
    start = section(SECTIONS[4], False)
    mb_raw = section(".mllmb", False)  # v1.09
    # if mb_raw and len(mb_raw) != MAINBOARD_TAB_LEN:  # v1.09  # v1.21 (entfallen)
    if mb_raw and (len(mb_raw) < MAINBOARD_TAB_LEN or len(mb_raw) % 4):  # v1.21
        raise DynConfigError("Abschnitt .mllmb hat die falsche Laenge (%d Bytes)" % len(mb_raw))  # v1.09
    mainboard = [(mb_raw[i], mb_raw[i + 1], mb_raw[i + 2] | mb_raw[i + 3] << 8) for i in range(0, len(mb_raw), 4) if mb_raw[i + 1]]  # v1.09: LED-Nummer 0 = nicht benutzt
    ram = section(RAM_SECTION, True)
    if len(ram) < 2:
        raise DynConfigError("Abschnitt %s ist leer" % RAM_SECTION)
    ram_size = struct.unpack("<H", ram[:2])[0]
    with open(os.path.join(sketch_dir, HEADER_FILE), "r", encoding="utf-8", errors="replace") as fh:  # v1.01
        params_dict = parse_params(fh.read())  # v1.01
    params_dict["mainboard"] = mainboard  # v1.09
    ext_raw = section(EXT_SECTION, False)  # v1.18
    params_dict["ext_par"] = [v for v, in struct.iter_unpack("<H", ext_raw)]  # v1.18: Anzahl prüft pack_params
    params = pack_params(params_dict)  # v1.01
    return pack_blob(config, ext, store, l2v, start, ram_size, sig, params)  # v1.01


def pack_blob(config, ext, store, l2v, start, ram_size, sig, params=b""):  # v1.01
    payload = config + ext + store + l2v + start + params  # v1.01
    head = BLOB_HEADER.pack(BLOB_MAGIC, BLOB_VERSION, 0, ram_size, len(config), len(ext), len(store), len(l2v), len(start), len(params), zlib.crc32(payload) & 0xFFFFFFFF, sig.encode("ascii"))  # v1.01
    return head + payload


def blob_crc(blob):
    return zlib.crc32(blob) & 0xFFFFFFFF


START_STAMP_RE = re.compile(rb'(LEDs_AutoProg Ver 3: [^"\r\n]*? )\d{2}\.\d{2}\.\d{2} \d{2}:\d{2}')  # v1.23: Startmeldung mit TT.MM.JJ hh:mm
FILE_CREATION_RE = re.compile(rb'^// File creation:[^\r\n]*', re.M)  # v1.23
STAMPS_KEPT = 50  # v1.23


def apply_start_stamp(raw, stamp_file):  # v1.23
    """Kopfdatei (Bytes) mit dem Zeitstempel der Startmeldung, den die Konfiguration schon hatte.

    Der Zeitstempel steht in der Konfigurationsdatei. Ohne diese Funktion waere jede Minute eine neue Konfiguration.
    stamp_file merkt sich zu den letzten STAMPS_KEPT Kopfdateien die Pruefsumme ohne Zeitstempel und den dazu gehoerenden Zeitstempel (mehrere Blaetter im Wechsel).
    Ist die Kopfdatei bekannt, bleibt ihr Zeitstempel; sonst gilt der neue (Zeit des Erzeugens) und wird gemerkt. Laesst sich stamp_file nicht schreiben, gilt der neue."""
    m = START_STAMP_RE.search(raw)
    if not m:
        return raw
    body = FILE_CREATION_RE.sub(b"", START_STAMP_RE.sub(rb"\g<1>@", raw))
    key = hashlib.sha256(body).hexdigest()
    stamp = raw[m.end(1):m.end()]
    try:
        with open(stamp_file, "r", encoding="utf-8") as fh:
            known = json.load(fh)
        known = {str(k): str(v) for k, v in known.items() if re.fullmatch(r"\d{2}\.\d{2}\.\d{2} \d{2}:\d{2}", str(v))}
    except (OSError, ValueError, AttributeError):                          # fehlt oder unlesbar: neu anfangen, es geht nur ein Zeitstempel verloren
        known = {}
    if key in known:
        stamp = known.pop(key).encode("ascii")
    known[key] = stamp.decode("ascii")                                     # zuletzt benutzt steht hinten
    try:
        from headless.headless_safe_file import write_json
        os.makedirs(os.path.dirname(stamp_file), exist_ok=True)
        write_json(stamp_file, dict(list(known.items())[-STAMPS_KEPT:]))
    except OSError:                                                        # die Kopfdatei selbst ist in Ordnung: das Hochladen geht weiter
        logging.getLogger(__name__).warning("Zeitstempel der Startmeldung nicht gemerkt: %s", stamp_file, exc_info=True)
    raw = START_STAMP_RE.sub(lambda mm: mm.group(1) + stamp, raw)
    return FILE_CREATION_RE.sub(lambda mm: b"// File creation: " + stamp, raw)  # v1.23: auch der Kommentar mit der Erzeugungszeit bleibt gleich


# ----------------------------------------------------------------------------------------------
# Signatur
# ----------------------------------------------------------------------------------------------
def normalize_header(text):
    """LEDs_AutoProg.h ohne alles, was die Firmware nicht beeinflusst: Datentabellen (zwischen den Marken), Zeitstempel, Signatur, Kommentare und die Namen der Eingangskanaele
    (INCH_xxx wird durch die Nummer ersetzt)."""
    lines, skip = [], False
    inch = {}  # v1.08
    for line in text.splitlines():
        s = line.strip()
        m_inch = re.match(r"\s*#\s*define\s+(INCH_\w+)\s+(\d+)\b", line)  # v1.08: auch in den Zeilen zwischen den Marken (dort stehen sie im Modus MLL_DYNAMIC_CONFIG)
        if m_inch:  # v1.08
            inch[m_inch.group(1)] = m_inch.group(2)  # v1.08
        if s == MARK_BEGIN:
            skip = True
            continue
        if s == MARK_END:
            skip = False
            continue
        if skip or s.startswith("// File creation:") or s.startswith("#define START_MSG") or "MLL_FIRMWARE_SIG" in s:
            continue
        if re.match(r"#\s*define\s+(TOTAL_SWITCHES_[A-D]|TOTAL_VARIABLES)\b", s):  # v1.01: nur Information in der Kopfdatei, kein Programm benutzt diese Werte
            continue  # v1.01
        lines.append(line)
    # inch = {}  # v1.08 (oben gefuellt)
    rest = []
    for line in lines:
        m = re.match(r"\s*#\s*define\s+(INCH_\w+)\s+(\d+)\b", line)
        if not m:  # v1.08
            rest.append(line)
    out = []
    for line in rest:
        if inch:
            line = re.sub(r"\bINCH_\w+\b", lambda m: inch.get(m.group(0), m.group(0)), line)
        if '"' not in line:
            line = re.sub(r"//.*$", "", line)
            line = re.sub(r"/\*.*?\*/", "", line)
        line = line.strip()
        if line:
            out.append(line)
    return "\n".join(out)


_file_digest_cache = {}


def _file_digest(path):
    try:
        st = os.stat(path)
    except OSError:
        return ""
    key = (path, st.st_mtime_ns, st.st_size)
    d = _file_digest_cache.get(key)
    if d is None:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        d = _file_digest_cache[key] = h.hexdigest()
    return d


def _walk_files(root, exclude=()):
    skip = {os.path.normcase(os.path.abspath(p)) for p in exclude}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in HASH_SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            if os.path.splitext(name)[1].lower() in HASH_EXT and os.path.normcase(os.path.abspath(full)) not in skip:
                yield full


def ini_library_dirs(ini_text, project_dir):
    """Ordner, die die platformio.ini mit symlink:// oder file:// einbindet (MobaLedLib und die Erweiterungen)"""
    dirs = []
    for m in re.finditer(r"(?:symlink|file)://([^\r\n]+)", ini_text):
        p = m.group(1).strip().strip('"').rstrip(",")             # Leerzeichen im Pfad sind erlaubt: bis zum Zeilenende
        cand = [p, re.sub(r"@[^/\\]*$", "", p)]
        for c in cand:
            try:
                full = c if os.path.isabs(c) else os.path.normpath(os.path.join(project_dir, c))
                if os.path.isdir(full):
                    dirs.append(full)
                    break
            except (OSError, ValueError):                            # z.B. Zeichen, die in einem Pfad nicht vorkommen duerfen
                continue
    return dirs


def compute_signature(header_text, sketch_dir, header_path, project_dir, ini_path, env):
    """Kurze Kennung (16 Hex-Zeichen) ueber alles, was in die Firmware eingeht"""
    h = hashlib.sha256()
    h.update((SIG_SALT + "\0" + env + "\0").encode("utf-8"))
    h.update(normalize_header(header_text).encode("utf-8"))
    ini_text = ""
    if os.path.isfile(ini_path):
        with open(ini_path, "r", encoding="utf-8", errors="replace") as fh:
            ini_text = fh.read()
    ini_text = "\n".join(l for l in ini_text.splitlines() if not l.startswith("; Created by"))
    h.update(b"\0ini\0" + ini_text.encode("utf-8"))
    roots = [sketch_dir, os.path.join(project_dir, "libraries", "MobaLedLib")] + ini_library_dirs(ini_text, project_dir)
    seen = set()
    for root in roots:
        real = os.path.realpath(root)
        if real in seen or not os.path.isdir(root):
            continue
        seen.add(real)
        for f in _walk_files(root, exclude=(header_path,)):
            h.update(("\0" + os.path.relpath(f, root).replace("\\", "/") + "\0" + _file_digest(f)).encode("utf-8"))
    return h.hexdigest()[:16]


# ----------------------------------------------------------------------------------------------
# Serielle Schnittstelle
# ----------------------------------------------------------------------------------------------
PICO_VID = 0x2E8A


class Link:
    """Zeilenweise Verbindung zum Geraet. Nur Zeilen mit ~MLLCFG werden ausgewertet, alles andere (Meldungen des Programms) wird ignoriert."""

    def __init__(self, port, baud=115200, dtr=False):
        import serial                                     # erst hier: pyserial wird nur zum Senden gebraucht
        import logging  # v1.03
        self.log = logging.getLogger("dyn_cfg.link")  # v1.03
        from serial_transport import open_port  # v1.11
        self._dtr = bool(dtr)  # v1.11: ESP32: aus, sonst startet das Geraet neu; Pico: ein, sonst sendet der USB-Anschluss nichts
        self.ser = open_port(serial, port, self._dtr, rts_on=False, baudrate=baud, timeout=0.1, write_timeout=3)  # v1.11: Eigenschaften vor open() setzen
        self.buf = b""

    def close(self):
        from serial_transport import close_port  # v1.11
        try:
            close_port(self.ser, getattr(self, '_dtr', True))  # v1.11: ESP32: zuerst RTS, dann DTR aus, dann schließen; Pico und Netzwerk unverändert
        except Exception:                                  # noqa: BLE001
            pass

    def send(self, text):
        self.log.debug("TX: %s", text)  # v1.03
        self.ser.write((text + "\n").encode("ascii"))
        self.ser.flush()

    def clear(self):
        self.buf = b""
        try:
            self.ser.reset_input_buffer()
        except Exception:                                  # noqa: BLE001
            pass

    def read(self, prefix, timeout):
        """Naechste Zeile '~MLLCFG <prefix>...' (ohne ~MLLCFG) oder None. Eine Fehlermeldung (ERR/~MLLERR) loest DynConfigError aus."""
        end = time.time() + timeout
        while True:
            while b"\n" in self.buf:
                raw, self.buf = self.buf.split(b"\n", 1)
                line = raw.decode("ascii", errors="replace").strip()
                # Prüfe auf ~MLLERR (Fehler vom Gerät, neues einheitliches Protokoll)  # v1.03
                p_err = line.find("~MLLERR")  # v1.03
                if p_err >= 0:  # v1.03
                    err_msg = line[p_err + 7:].strip() or "unbekannter Fehler"  # v1.03, v1.04: auch ohne Text nach ~MLLERR
                    self.log.error("ERR: %s", err_msg)  # v1.03
                    if NOT_SUPPORTED_TEXT.lower() in err_msg.lower():  # v1.13
                        raise DynConfigNotSupported("Fehler vom Geraet: " + err_msg)  # v1.13
                    raise DynConfigError("Fehler vom Geraet: " + err_msg)  # v1.03
                p = line.find("~MLLCFG ")
                if p < 0:
                    self.log.info("IGN: %s", line)  # Ungueltige/ignorierte Zeilen mitloggen  # v1.03
                    continue
                msg = line[p + 8:]
                self.log.debug("RX: %s", msg)  # v1.03
                if msg.startswith("ERR"):
                    raise DynConfigError("Fehler vom Geraet: " + msg)
                if msg.startswith(prefix):
                    return msg
            if time.time() >= end:
                return None
            self._fill(end)  # v1.07

    def _fill(self, end):  # v1.07
        try:
            self.buf += self.ser.read(max(1, self.ser.in_waiting))
        except Exception as e:                             # noqa: BLE001
            raise DynConfigError("Schnittstelle: %s" % e)


class SharedLink(Link):  # v1.07
    """Wie Link, aber ueber die schon offene Verbindung des Controllers (zum Beispiel EFFECT Mode am selben Anschluss): die Verbindung wird weder geschlossen noch neu geoeffnet.
    Gesendet wird direkt auf die offene Schnittstelle, die Antworten (~MLLCFG, ~MLLERR) liefert der Empfangsthread des Controllers ueber ctrl.cfg_lines (sie erscheinen nicht im Serial Monitor)."""

    def __init__(self, ctrl):
        import logging
        import queue as _queue
        self.log = logging.getLogger("dyn_cfg.link")
        self.ctrl = ctrl
        self.ser = ctrl.arduino
        self.buf = b""
        self.lines = _queue.Queue()
        ctrl.cfg_lines = self.lines

    def close(self):                                       # die Verbindung bleibt offen
        if getattr(self.ctrl, "cfg_lines", None) is self.lines:
            self.ctrl.cfg_lines = None

    def clear(self):
        self.buf = b""
        try:
            while True:
                self.lines.get_nowait()
        except Exception:                                  # noqa: BLE001
            pass

    def _fill(self, end):
        import queue as _queue
        if self.ctrl.arduino is not self.ser or not getattr(self.ser, "is_open", True):
            raise DynConfigError("Schnittstelle: Verbindung geschlossen")
        try:
            text = self.lines.get(timeout=max(0.01, min(0.1, end - time.time())))
        except _queue.Empty:
            return
        self.buf += text.encode("ascii", errors="replace")
        if not self.buf.endswith(bytes([10])):
            self.buf += bytes([10])


class TcpLink(Link):  # v1.02
    """ESP32-Geraetekanal: derselbe HMAC-Handshake wie beim Verbinden."""  # v1.02
    def __init__(self, host, password, timeout=5.0):  # v1.02
        import hmac  # v1.02
        import logging  # v1.03
        from _web.web_serial import TcpPort  # v1.02
        self.log = logging.getLogger("dyn_cfg.link")  # v1.03
        self.ser = TcpPort(host, 2323, timeout=timeout)  # v1.02
        self.buf = b""  # v1.02
        try:  # v1.02
            nonce = self.ser.read_until(timeout=timeout).strip()  # v1.02
            if len(nonce) != 32 or any(c not in b"0123456789abcdef" for c in nonce):  # v1.02
                raise DynConfigError("Keine gueltige ESP32-Anmeldeanfrage")  # v1.02
            self.ser.write(hmac.digest(password.encode("utf-8"), nonce, "sha256").hex().encode("ascii") + b"\n")  # v1.02
            try:  # v1.20: bei falschem Passwort schliesst der ESP32 die Verbindung, je nach System kommt das als leere Antwort oder als Fehler
                answer = self.ser.read_until(timeout=timeout).strip()  # v1.20
            except ConnectionError as error:  # v1.20
                raise LoginError("ESP32-Anmeldung fehlgeschlagen") from error  # v1.20
            # if self.ser.read_until(timeout=timeout).strip() != b"OK":  # v1.02  # v1.20 (entfallen)
            if answer != b"OK":  # v1.20
                raise LoginError("ESP32-Anmeldung fehlgeschlagen") if not answer else DynConfigError("ESP32-Anmeldung fehlgeschlagen")  # v1.20
            self.ser.sock.settimeout(0.1)  # v1.02
        except BaseException:  # v1.02
            self.close()  # v1.02
            raise  # v1.02


def parse_info(msg):
    """'INFO proto=1 sig=... cfg=... valid=1 free=...' -> dict"""
    d = {}
    for tok in msg.split()[1:]:
        if "=" in tok:
            k, v = tok.split("=", 1)
            d[k] = v
    return d


def query_info(link, timeout=8.0):
    """INFO abfragen; nach dem Oeffnen kann das Geraet noch starten (ESP32 etwa 2 s), deshalb wird die Frage jede Sekunde wiederholt. None wenn keine Antwort kommt."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            link.send("~MLLCFG INFO")
        except Exception as e:                             # noqa: BLE001
            raise DynConfigError("Schnittstelle: %s" % e)
        msg = link.read("INFO", 1.0)
        if msg:
            return parse_info(msg)
    return None


def send_blob(link, blob, progress=None, attempts=None):  # v1.12
    """Konfiguration übertragen. Bleibt die Antwort auf einen DATA-Block aus (zum Beispiel beim ersten Schreiben ins frisch angelegte Dateisystem), wird die ganze Übertragung wiederholt."""  # v1.12
    log = logging.getLogger("dyn_cfg")  # v1.12
    total = SEND_ATTEMPTS if attempts is None else max(1, int(attempts))  # v1.12
    for attempt in range(1, total + 1):  # v1.12
        try:  # v1.12
            return _send_blob_once(link, blob, progress)  # v1.12
        except DynConfigNoAnswer as e:  # v1.12
            if attempt >= total:  # v1.12
                raise  # v1.12
            log.warning("Konfiguration: %s, Versuch %d von %d, die Übertragung beginnt von vorn", e, attempt, total)  # v1.12
            time.sleep(SEND_RETRY_PAUSE)  # v1.12


def _send_blob_once(link, blob, progress=None):  # v1.12
    import logging  # v1.03
    log = logging.getLogger("dyn_cfg")  # v1.03

    link.clear()
    cmd = "~MLLCFG BEGIN %d %08x" % (len(blob), blob_crc(blob))  # v1.03
    log.info("TX: %s", cmd)  # v1.03
    link.send(cmd)  # v1.03
    msg = link.read("READY", 5.0)  # v1.03
    log.info("RX: %s", msg)  # v1.03
    if msg is None:  # v1.03
        raise DynConfigError("Keine Antwort auf BEGIN")
    pos = 0
    try:
        while pos < len(blob):
            chunk = blob[pos:pos + CHUNK_BYTES]
            cmd = "~MLLCFG DATA %d %s" % (pos, chunk.hex())  # v1.03
            log.debug("TX: %s", cmd)  # v1.03
            link.send(cmd)  # v1.03
            msg = link.read("ACK", 5.0)
            log.debug("RX: %s", msg)  # v1.03
            if msg is None:
                # raise DynConfigError("Keine Antwort auf DATA %d" % pos)  # v1.12 (entfallen)
                raise DynConfigNoAnswer("Keine Antwort auf DATA %d" % pos)  # v1.12
            if int(msg.split()[1]) != pos + len(chunk):
                raise DynConfigError("Falsche Bestaetigung: " + msg)
            pos += len(chunk)
            if progress:
                progress(pos, len(blob))
        cmd = "~MLLCFG END"  # v1.03
        log.info("TX: %s", cmd)  # v1.03
        link.send(cmd)  # v1.03
        msg = link.read("OK", 10.0)  # v1.03
        log.info("RX: %s", msg)  # v1.03
        if msg is None:  # v1.03
            raise DynConfigError("Keine Antwort auf END")
    except DynConfigError:
        try:
            log.info("TX: ~MLLCFG ABORT")  # v1.03
            link.send("~MLLCFG ABORT")
        except Exception:                                  # noqa: BLE001
            pass
        raise


def list_port_names():
    """Liefert Liste von (device, vid, pid, serial_number, location) für alle seriellen Anschlüsse."""
    # try:  # v1.16 (entfallen)
        # import serial.tools.list_ports as lp  # v1.16 (entfallen)
        # return [(p.device, p.vid, p.pid, p.serial_number, p.location) for p in lp.comports()]  # v1.03  # v1.16 (entfallen)
    # except Exception:                                      # noqa: BLE001  # v1.16 (entfallen)
        # return []  # v1.16 (entfallen)
    from headless import headless_ports as HP  # v1.16
    return [(p.device, p.vid, p.pid, p.serial_number, p.location) for p in HP.list_ports()]  # v1.16


def wait_for_port(port, pico, timeout=5.0, expected_serial=None, expected_location=None):
    """Nach dem Flashen (Pico: der USB-Anschluss verschwindet und kommt wieder, oft mit anderem Namen) den Anschluss suchen. None wenn er nicht erscheint.
    Wenn expected_serial und expected_location angegeben sind, wird nach Neustart der Pico anhand dieser Werte identifiziert (auch bei geaenderter COM-Port-Nummer)."""
    import logging
    import time
    log = logging.getLogger("dyn_cfg")
    log.info("Warte auf Pico am Port %s, expected_serial=%s, expected_location=%s (Timeout %.1f s)", port, expected_serial, expected_location, timeout)

    end = time.time() + timeout
    while time.time() < end:
        ports = list_port_names()
        # Exakter Device-Pfad, Seriennummer und Location in einer Schleife pruefen  # v1.06
        for d, vid, pid, serial, location in ports:  # v1.06
            if d == port:  # v1.06: exakter Device-Pfad
                log.info("Pico nach Neustart am selben Port gefunden: %s", port)
                return port
            if pico and vid == PICO_VID:  # v1.06
                if expected_serial is not None and serial == expected_serial:  # v1.06
                    log.info("Pico nach Neustart an neuem Port gefunden (Seriennummer): %s (war %s)", d, port)  # v1.06
                    return d  # v1.06
                if expected_location is not None and location == expected_location:  # v1.06
                    log.info("Pico nach Neustart an neuem Port gefunden (Location): %s (war %s)", d, port)  # v1.06
                    return d  # v1.06
        # Werte angegeben aber nicht gefunden -> weiter warten (kein Fallback)  # v1.06
        time.sleep(0.5)

    # show log that no expected port was found (with expected values), but still return None
    log.warning("Pico nach Neustart nicht gefunden (Timeout %.1f s), expected_serial=%s, expected_location=%s", timeout, expected_serial, expected_location)
    # now log all the pico ports, serials and locations currently available
    for d, vid, pid, serial, location in ports:
        if vid == PICO_VID:
            log.info("Pico port: %s, serial: %s, location: %s", d, serial, location)
    return None
