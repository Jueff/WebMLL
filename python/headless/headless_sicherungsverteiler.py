# Datei-Version: 1.05 (2026-12-27)
# Name: headless_sicherungsverteiler.py | Version: 1.05 | Author: Jürgen Winkler
# Path: headless/headless_sicherungsverteiler.py | Last Update: 2026-12-27
# Licence: LGPL V2.1
# History: 1.05 2026-12-27 Vorgabe beim Displaytyp ist Standard statt Pixelversatz.
#   1.04 2026-12-21 Bootloader-Auswahl entfaellt: der Bootloader des Nano wird immer automatisch erkannt (Geraeteauswahl, Vorgabe neu).
#   1.03 2026-12-21 Idle-Animation (IDLE_ANIMATION des Beispiels): ohne Namen des Netzteils (supply1) zeigt das Display unten links MobaLedLib und darunter die Farbleiste (Settings.h SV_IDLE_ANIMATION).
#   1.02 2026-12-21 Anzahl der LEDs entfaellt (V2.0 des Beispiels hat acht LEDs; die Displayplatine mit 16 LEDs gibt es dort nicht mehr).
#   1.01 2026-12-21 Firmware V2.0 des Beispiels: Adafruit-Bibliotheken statt Ucglib, Displaytyp (Standard oder mit Pixelversatz), Name Vorgabe 'MobaLedLib' bei leerem Namen, Farben als RGB565.
#   1.00 2026-12-21 Neu: Einstellungen des Sicherungsverteilers PRO (ACS712 mit Display, ATMEGA), Prüfung, Speichern und Erzeugung von Name.h, Colors.h und Settings.h.
"""Daten des Sicherungsverteilers PRO ohne Oberfläche (kein NiceGUI, kein Tk).

Die Firmware (sicherungsverteiler/firmware/src/main.cpp) stammt aus dem Beispiel ACS712-Display (MobaLedLib_Docu, Michael Todtenbier, Dominik).
Ihre Einstellungen stehen dort in drei Kopfdateien, die hier aus den Eingaben erzeugt werden:
  Name.h      die beiden Zeilen des Netzteil-Namens im Display (je höchstens 13 Zeichen)
  Colors.h    fünf LED-Farben (WS2812) und fünf Schriftfarben (Display) für grün/blau, gelb, rot und Kurzschluss
  Settings.h  Grenzen zwischen den Bereichen (A), Kurzschlussgrenze und Anzahl der LEDs (fest 8)
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

TEMPLATE_SRC = Path(__file__).resolve().parents[1] / 'sicherungsverteiler' / 'firmware' / 'src'
LIB_DEPS = ('fastled/FastLED@=3.9.13', 'adafruit/Adafruit GFX Library', 'adafruit/Adafruit ST7735 and ST7789 Library')   # FastLED wie beim Programm Generator (M08_ARDUINO); Adafruit für das ST7735-Display wie im Beispiel V2.0
SETTINGS_FILE = 'sicherungsverteiler_pro.json'
TEXT_LIMIT = 13
TYPE = 'SICHERUNGSVERTEILER'   # type in der Antwort auf ~MLLINFO (SV_Identity.h der Firmware)
PLATFORM = 'SVP'   # Eintrag in csv/Lichtmaschinen_prop.json (platforms): Name und Bild in der Geräteauswahl
# Displaytyp wie im Beispiel (SV_DISPLAY_TYPE): 1 = ST7735 standard, 2 = ST7735 mit 2 Pixel Versatz (viele Displays dieser Bauart)
DISPLAY_TYPES = {1: 'Standard (ST7735)', 2: 'mit Pixelversatz (ST7735)'}
DEFAULT_NAME2 = 'MobaLedLib'   # Anzeige unten links, wenn kein Gerätename angegeben ist
# Reihenfolge wie color0..color4 und typo0..typo4 der Firmware: grün bei 12 V (blau), grün bei 5 V, gelb, rot, Kurzschluss
COLOR_KEYS = ('c_low12', 'c_low5', 'c_mid', 'c_high', 'c_fuse')
COLOR_LABELS = ('Bis Grenze 1 bei 12 V', 'Bis Grenze 1 bei 5 V', 'Zwischen den Grenzen', 'Über Grenze 2', 'Kurzschluss')
COLOR_COMMENTS = ('bis Grenze 1 bei 12 V', 'bis Grenze 1 bei 5 V', 'zwischen den Grenzen', 'ueber Grenze 2', 'Kurzschluss')   # ASCII für die Kommentare der erzeugten Dateien
DEFAULTS = {
    'supply1': '', 'supply2': '',   # Zeile 1 und 2 ohne Vorgabe (leer)
    'display_type': 1,   # v6.86: Vorgabe Standard
    'rotate_keys': False,   # Display mit den Tasten hoch/runter um 180 Grad drehen
    'screensaver': False,   # Display nach einer Minute dunkel
    'current_a': 0.8, 'current_b': 1.2, 'currentfuse': -0.5,
    # LED-Farben (WS2812, bewusst schwach) und Schriftfarben des Displays, wie Colors.h des Beispiels
    'led': {'c_low12': '#000210', 'c_low5': '#000700', 'c_mid': '#070700', 'c_high': '#070000', 'c_fuse': '#FF0000'},
    'typo': {'c_low12': '#0078FF', 'c_low5': '#00FF00', 'c_mid': '#FFFF00', 'c_high': '#FF0000', 'c_fuse': '#FF0000'},
    'board': '',   # zuletzt benutzte Boardoption des Nano (leer: Auswahl der Geräteprüfung)
    'port': '',    # zuletzt gewählter Anschluss (Vorauswahl in der Geräteauswahl)
}
_COLOR_RE = re.compile(r'^#[0-9A-Fa-f]{6}$')


def defaults() -> dict:
    return json.loads(json.dumps(DEFAULTS))


def _color(value, name):
    text = str(value or '').strip()
    if not _COLOR_RE.match(text):
        raise ValueError(f'Die Farbe „{name}“ muss als #RRGGBB angegeben werden.')
    return text.upper()


def _number(value, name):
    try:
        number = float(str(value).replace(',', '.'))
    except (TypeError, ValueError):
        raise ValueError(f'„{name}“ muss eine Zahl sein.') from None
    if number != number or abs(number) > 99:
        raise ValueError(f'„{name}“ liegt außerhalb des gültigen Bereichs.')
    return round(number, 3)


def _text(value, name):
    text = str(value or '')
    if len(text) > TEXT_LIMIT:
        raise ValueError(f'„{name}“ ist zu lang ({len(text)} von höchstens {TEXT_LIMIT} Zeichen).')
    if any(not 32 <= ord(c) < 127 for c in text):
        raise ValueError(f'„{name}“ darf nur Zeichen ohne Umlaute und Sonderzeichen enthalten (Schrift des Displays: ASCII).')
    return text


def normalize(values) -> dict:
    """Eingaben prüfen und ergänzen (fehlende Werte aus den Vorgaben). ValueError mit deutschem Text bei einer ungültigen Eingabe."""
    base = defaults()
    values = values or {}
    result = {
        'supply1': _text(values.get('supply1', base['supply1']), 'Name Zeile 1'),
        'supply2': _text(values.get('supply2', base['supply2']), 'Name Zeile 2'),
        'display_type': _display_type(values.get('display_type', base['display_type'])),
        'rotate_keys': bool(values.get('rotate_keys', base['rotate_keys'])),
        'screensaver': bool(values.get('screensaver', base['screensaver'])),
        'current_a': _number(values.get('current_a', base['current_a']), 'Grenze 1'),
        'current_b': _number(values.get('current_b', base['current_b']), 'Grenze 2'),
        'currentfuse': _number(values.get('currentfuse', base['currentfuse']), 'Kurzschlussgrenze'),
        'board': str(values.get('board', '') or ''),
        'port': str(values.get('port', '') or ''),
    }
    if not 0 < result['current_a'] < result['current_b']:
        raise ValueError('Grenze 1 muss größer als 0 und kleiner als Grenze 2 sein.')
    if result['currentfuse'] >= 0:
        raise ValueError('Die Kurzschlussgrenze muss negativ sein (zum Beispiel -0.5).')
    for group in ('led', 'typo'):
        given = values.get(group) or {}
        result[group] = {key: _color(given.get(key, base[group][key]), f'{COLOR_LABELS[COLOR_KEYS.index(key)]} ({"LED" if group == "led" else "Schrift"})') for key in COLOR_KEYS}
    return result


def _display_type(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = 0
    if number not in DISPLAY_TYPES:
        raise ValueError('Der Displaytyp muss Standard oder mit Pixelversatz sein.')
    return number


def rgb565(color):
    """Farbe #RRGGBB als 16-Bit-Wert des ST7735 (RGB565), so wie ST77XX_* in der Bibliothek Adafruit ST7735"""
    r, g, b = _rgb(color)
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def _c_string(text):
    return '"' + str(text).replace('\\', '\\\\').replace('"', '\\"') + '"'


def _rgb(color):
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def _number_text(value):
    return ('%.3f' % value).rstrip('0').rstrip('.') if value != int(value) else '%d.0' % value


def generated_files(values) -> dict:
    """Name.h, Colors.h und Settings.h zu den (geprüften) Einstellungen als {Dateiname: Text}"""
    s = normalize(values)
    idle = 0 if s['supply2'] else 1   # Zeile 2 leer: Idle-Animation (Zeile 1 oder MobaLedLib unten links, darunter die Farbleiste)
    colors = ['// Erzeugt von webMobaLedLib (Reiter Sicherungsverteiler PRO). Nicht von Hand aendern.']
    colors += [f'#define color{i} 0x{s["led"][key][1:]}  // LED: {COLOR_COMMENTS[i]}' for i, key in enumerate(COLOR_KEYS)]
    colors += [f'#define typo{i} 0x{rgb565(s["typo"][key]):04X}  // Schrift: {COLOR_COMMENTS[i]}' for i, key in enumerate(COLOR_KEYS)]
    return {
        'Name.h': '// Erzeugt von webMobaLedLib (Reiter Sicherungsverteiler PRO). Nicht von Hand aendern.\n'
                  f'#define supply1 {_c_string(s["supply1"])}\n#define supply2 {_c_string(s["supply2"])}\n',   # Zeile 2 leer lassen: Idle-Animation, die Firmware zeigt dann Zeile 1 oder MobaLedLib unten links
        'Colors.h': '\n'.join(colors) + '\n',
        'Settings.h': '// Erzeugt von webMobaLedLib (Reiter Sicherungsverteiler PRO). Nicht von Hand aendern.\n'
                      f'#define SV_DISPLAY_TYPE {s["display_type"]}\n#define SV_IDLE_ANIMATION {idle}\n#define SV_ROTATE_KEYS {int(s["rotate_keys"])}\n#define SV_SCREENSAVER {int(s["screensaver"])}\n#define current_a {_number_text(s["current_a"])}\n'
                      f'#define current_b {_number_text(s["current_b"])}\n#define currentfuse {_number_text(s["currentfuse"])}\n',
    }


def choose_bootloader(detected, stored, boards, default='new'):
    """Board-Option (Bootloader) des Nano für den Build bestimmen. Reihenfolge: 1. von der Geräteauswahl erkannter Bootloader (detected: Board-Option oder ''),
    2. der zuletzt am selben Anschluss benutzte (stored), 3. die neue Version. boards ordnet 'old', 'new' und 'full' den Board-Optionen zu (M02.BOARD_NANO_*).
    Rückgabe: (Board-Option, Quelle) mit Quelle 'detected', 'stored' oder 'default'."""
    if detected and detected in boards.values():
        return detected, 'detected'
    if stored and stored in boards.values():
        return stored, 'stored'
    return boards[default], 'default'


def settings_path() -> str:
    import userdata
    return userdata.path(SETTINGS_FILE)


def load(path=None) -> dict:
    """Gespeicherte Einstellungen; fehlt die Datei oder ist sie beschädigt, die Vorgaben"""
    try:
        with open(path or settings_path(), encoding='utf-8') as handle:
            return normalize(json.load(handle))
    except (OSError, ValueError):
        return defaults()


def save(values, path=None) -> dict:
    """Prüfen und speichern; Rückgabe: die geprüften Einstellungen"""
    checked = normalize(values)
    target = path or settings_path()
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    with open(target, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(checked, handle, ensure_ascii=False, indent=1)
    return checked
