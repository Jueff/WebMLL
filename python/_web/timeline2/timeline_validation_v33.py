# Datei-Version: 1.00 (2026-12-05) - timeline_validation_v33.py
# ----------------------------------------------------------------------------------------------
# Name:           timeline_validation_v33.py
# Path:           _web/timeline2/timeline_validation_v33.py
# Version:        1.00
# Last Update:    2026-12-05
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-05  Aus der neuen Implementierung des Timeline Editors (TimelineEditor_v37_komplett.zip) unveraendert uebernommen (Reiter Timeline Editor2)
# ----------------------------------------------------------------------------------------------
"""Pure duration validation for the MobaLedLib Studio timeline."""
from dataclasses import dataclass
from typing import Callable, Sequence

@dataclass(frozen=True)
class TimeIssue:
    column: int  # zero-based
    message: str


def validate_times(raw: Sequence[str], used_steps: int, parser: Callable[[str], int | None]) -> list[TimeIssue]:
    """Validate the explicit time block; trailing blanks are cyclic repeats.

    The block extends to the last nonempty time field, including invalid text.
    A pattern with active steps requires at least one explicit duration.
    """
    last = max((i for i, value in enumerate(raw) if str(value or '').strip()), default=-1)
    if last < 0:
        return [TimeIssue(0, 'Bitte eine Dauer für den Ablauf eingeben.')] if used_steps else []
    issues = []
    for i in range(last + 1):
        text = str(raw[i] or '').strip()
        if not text:
            issues.append(TimeIssue(i, 'Zeit fehlt. Innerhalb des Zeitrhythmus müssen alle Felder ausgefüllt sein.'))
        else:
            parsed = parser(text)
            if parsed is None or parsed <= 0:
                issues.append(TimeIssue(i, 'Ungültige Dauer. Bitte eine positive Zeit in ms oder z. B. 1 Sec eingeben.'))
    return issues
