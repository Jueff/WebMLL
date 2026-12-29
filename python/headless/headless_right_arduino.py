# Datei-Version: 1.01 (2026-12-27) - headless_right_arduino.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_right_arduino.py
# Path:           headless/headless_right_arduino.py
# Version:        1.01
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-27  Der DCC Arduino meldet seine Variante für „Taste losgelassen“ (GEN_BUTTON_RELEASE_COM); passt sie nicht zur Einstellung, wird das Aktualisieren angeboten
#   1.00  2026-12-26  Neu: Firmware-Version des rechten Arduino (DCC, Selectrix, LNet) über die LichtMaschine abfragen und mit der ausgelieferten Hex-Datei vergleichen
# ----------------------------------------------------------------------------------------------
"""Firmware-Version des rechten Arduino (DCC, Selectrix, LNet).

Der rechte Arduino hängt mit seiner Sendeleitung an der Empfangsleitung der LichtMaschine (Nano), an der auch der PC sendet. Der PC löst die Meldung mit einem Break aus
(Leitung 50 ms auf low), der rechte Arduino antwortet mit '!DCC 1.62', '!SX  1.60' oder '!LN  1.30', und die LichtMaschine gibt die Zeile an den PC weiter.

Eine LichtMaschine mit älterer Firmware gibt die Zeile nicht weiter. Deshalb schickt query() zuerst eine Testzeile im selben Format: Kommt sie zurück, kann die LichtMaschine
weitergeben, und erst dann heißt eine fehlende Antwort, dass der rechte Arduino zu alt ist, ein anderes Programm hat oder fehlt.

Ohne Oberfläche und ohne proggen, damit alles ohne Hardware prüfbar ist."""
from __future__ import annotations

import logging
import re
import typing

from serial_transport import wait_for_line

logger = logging.getLogger(__name__)

TYPES = {"DCC": "DCC", "Selectrix": "SX", "LNet": "LN"}         # Blatt (Page_ID) -> Kennung in der Meldung
_VERSION_LINE = re.compile(r"!(DCC|SX|LN)([ OAN]) *(\d+\.\d\d)")        # nach der Kennung: Variante des DCC Arduino (GEN_BUTTON_RELEASE_COM)
RELEASE_MODES = {1: "O", 2: "A", 3: "N"}                        # Einstellung (M28.Get_Button_Release_Option) -> Zeichen in der Meldung
MODE_NAMES = {"O": "Aus", "A": "Automatisch", "N": "Immer"}     # Anzeige, zu übersetzen mit tr
PROBE = "!LED 1.00"                                             # gleiche Länge wie eine echte Meldung, aber keine gültige Kennung

VERSION, NO_ANSWER, LED_OLD = "version", "no_answer", "led_old"  # Ergebnis der Abfrage
OK, WRONG_TYPE, OUTDATED, WRONG_MODE = "ok", "wrong_type", "outdated", "wrong_mode"        # Bewertung einer erhaltenen Version

PROBE_TRIES, BREAK_TRIES = 2, 3
ANSWER_TIMEOUT = 0.4                                            # Sekunden, einschließlich Senden (die Testzeile braucht beim Nano etwa 0,1 s)


class Found(typing.NamedTuple):
    """Ergebnis der Abfrage. type, version und mode nur bei state VERSION; mode nur beim DCC Arduino, '' = nicht gemeldet."""
    state: str
    type: str = ""
    version: str = ""
    mode: str = ""

    @property
    def text(self) -> str:
        return (self.type + " " + self.version).strip()


def current(ctrl):
    """Abfrageergebnis der offenen Verbindung: Found, None = nicht verbunden oder nicht abgefragt"""
    return getattr(ctrl, "right_arduino", None) if ctrl is not None and ctrl.is_connection_open() else None


def page_of(type_) -> str:
    """Name des Blatts zu einer Kennung: 'SX' -> 'Selectrix'"""
    return next((page for page, t in TYPES.items() if t == type_), str(type_))


def parse_line(line):
    """'!DCC 1.62' -> Found, jede andere Zeile -> None"""
    m = _VERSION_LINE.fullmatch(str(line or "").strip())
    return Found(VERSION, m.group(1), m.group(3), m.group(2).strip()) if m else None


def query(ctrl) -> Found:
    """Rechten Arduino über die offene Verbindung zur LichtMaschine fragen. Wartet bis zu etwa 1,5 s, nicht im Thread der Oberfläche aufrufen."""
    lines = []
    ctrl.rx_listeners.append(lines.append)
    try:
        for _ in range(PROBE_TRIES):
            start = len(lines)
            ctrl.send_to_ARDUINO(PROBE + "\n")
            if wait_for_line(lines, lambda line: str(line).strip() == PROBE, ANSWER_TIMEOUT, start):
                break
        else:
            return Found(LED_OLD)
        for _ in range(BREAK_TRIES):
            start = len(lines)
            ctrl.send_break()
            found = wait_for_line(lines, parse_line, ANSWER_TIMEOUT, start)
            if found:
                return found
        return Found(NO_ANSWER)
    finally:
        ctrl.rx_listeners.remove(lines.append)


def hex_version(path):
    """Kennung und Version aus einer fertigen Hex-Datei (Text '!DCC 1.62' im Programm): Found oder None (Datei fehlt oder ohne Versionsmeldung)"""
    data = bytearray()
    try:
        with open(path, encoding="ascii") as f:
            for line in f:
                record = bytes.fromhex(line.strip()[1:])
                if len(record) > 4 and record[3] == 0:          # Datensatz; die Sätze liegen in der Reihenfolge der Adressen
                    data += record[4:4 + record[0]]
    except (OSError, ValueError):
        logger.info("Version in %s nicht lesbar", path, exc_info=True)
        return None
    m = re.search(_VERSION_LINE.pattern.encode() + rb"\n\0", bytes(data))
    return parse_line(m.group(0)[:-2].decode()) if m else None


def _number(version):
    return tuple(int(x) for x in version.split("."))


def rate(found: Found, expected: Found, mode: str = "") -> str:
    """Erhaltene Version mit der ausgelieferten vergleichen. Eine neuere als die ausgelieferte (selbst übersetzt) ist in Ordnung."""
    if found.type != expected.type:
        return WRONG_TYPE
    if _number(found.version) < _number(expected.version):
        return OUTDATED
    return WRONG_MODE if mode and found.mode != mode else OK        # mode: die eingestellte Variante, '' = Programm ohne Varianten
