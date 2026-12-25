# Datei-Version: 1.02 (2026-12-24) - headless_startup.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_startup.py
# Path:           headless/headless_startup.py
# Version:        1.02
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-10-20  Neu: Fragen und Meldungen, die beim Start des Programms gestellt werden (kein Browser verbunden), werden beim ersten Verbinden gezeigt; die Pruefung der ARDUINO Bibliotheken wird bis dahin zurueckgestellt
#   1.01  2026-10-27  PlatformIO: die zurueckgestellte Pruefung der ARDUINO Bibliotheken und Boards beim ersten Browser entfaellt
#   1.02  2026-12-24  Version 6.66 (Issue 241, Schritt D): Beschreibung angepasst (record_message kommt aus web_dialogs)
# ----------------------------------------------------------------------------------------------
"""Fragen und Meldungen beim Start des Programms.

Beim Start der Excel-Schicht (DieseArbeitsmappe.Workbook_Open) fragt das Programm zum Beispiel, ob fehlende ARDUINO Bibliotheken installiert werden sollen. Zu diesem
Zeitpunkt ist noch kein Browser verbunden: Die Antwort war dann "Nein", und die Frage stand nur im Protokoll. Der Anwender sah nichts ausser "Fehler 1 beim
Ausfuehren des Update Programms" im Protokoll (Raspberry Pi, erster Start). Jetzt gilt:

- Die Pruefung der Bibliotheken und Boards (M37.Install_Missing_Libraries_and_Board) wird waehrend des Starts nicht ausgefuehrt, sondern vorgemerkt (take_pending) und
  laeuft, sobald ein Browser verbunden ist. Dann erscheint die Frage dort.
- Meldungen ohne Antwort aus dem Start (Hinweise, Warnungen, Fehler, automatisch mit "Nein" beantwortete Fragen) werden gesammelt (record_message, aufgerufen von
  web_dialogs) und beim ersten Verbinden in einem Dialog gezeigt (take_messages).
"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

STATE = {"starting": False}
PENDING: list = []             # (Beschreibung, Funktion): beim ersten Verbinden eines Browsers auszufuehren
MESSAGES: list = []            # (Art, Titel, Text): beim ersten Verbinden eines Browsers zu zeigen
MAX_MESSAGES = 20


def begin() -> None:
    STATE["starting"] = True


def end() -> None:
    STATE["starting"] = False


def is_starting() -> bool:
    return STATE["starting"]


def install() -> None:
    """Die Pruefung der Bibliotheken beim Start zurueckstellen (die Knoepfe der Seite Bibliotheken rufen dieselbe Funktion auf, dann laeuft sie sofort)"""
    import proggen.M37_Inst_Libraries as M37
    original = M37.Install_Missing_Libraries_and_Board

    def deferred(*args, **kwargs):
        try:  # v1.01
            import proggen.M28_Diverse as M28  # v1.01
            if M28.Is_PlatformIO():  # v1.01
                logger.info("Pruefung der ARDUINO Bibliotheken und Boards entfaellt: PlatformIO ist die Entwicklungsumgebung")  # v1.01
                return None  # v1.01
        except Exception:                                    # noqa: BLE001  # v1.01
            logger.debug("Entwicklungsumgebung nicht bestimmbar", exc_info=True)  # v1.01
        if STATE["starting"]:
            PENDING.append(("Bibliotheken und Boards pruefen", original))
            logger.info("Pruefung der ARDUINO Bibliotheken und Boards zurueckgestellt, bis ein Browser verbunden ist")
            return None
        return original(*args, **kwargs)
    deferred.__name__ = "Install_Missing_Libraries_and_Board"
    M37.Install_Missing_Libraries_and_Board = deferred


def record_message(kind: str, title, message) -> None:
    """Meldung vom Start merken (nur waehrend des Starts, aufgerufen von web_dialogs)"""
    if STATE["starting"] and len(MESSAGES) < MAX_MESSAGES:
        MESSAGES.append((kind, str(title or ""), str(message or "")))


def take_pending() -> list:
    result = PENDING[:]
    PENDING.clear()
    return result


def take_messages() -> list:
    result = MESSAGES[:]
    MESSAGES.clear()
    return result


def message_text(messages: list) -> str:
    """Text fuer den Dialog beim ersten Verbinden"""
    lines = []
    for kind, title, text in messages:
        question = kind.startswith("ask")
        head = f"{title}: " if title else ""
        lines.append(f"{head}{text.strip()}" + ("\n(Diese Frage konnte beim Start nicht gestellt werden und wurde mit Nein beantwortet.)" if question else ""))
    return "\n\n".join(lines)
