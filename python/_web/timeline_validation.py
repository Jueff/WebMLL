# Datei-Version: 1.01 (2026-12-10) - timeline_validation.py
# Name: timeline_validation.py
# Path: _web/timeline_validation.py
# Version: 1.01
# Last Update: 2026-12-10
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01 2026-12-10 moosbewohner: Dauer 0 ms wie im Original zulassen.
#   1.00 2026-12-04 moosbewohner: Bereitgestellten Timeline-Editor v0.37 in WebMLL integriert.
"""Pure duration validation for the MobaLedLib Studio timeline."""  # v1.00
from dataclasses import dataclass  # v1.00
from typing import Callable, Sequence  # v1.00

@dataclass(frozen=True)  # v1.00
class TimeIssue:  # v1.00
    column: int  # zero-based  # v1.00
    message: str  # v1.00


def validate_times(raw: Sequence[str], used_steps: int, parser: Callable[[str], int | None]) -> list[TimeIssue]:  # v1.00
    """Validate the explicit time block; trailing blanks are cyclic repeats.

    The block extends to the last nonempty time field, including invalid text.
    A pattern with active steps requires at least one explicit duration.
    """
    last = max((i for i, value in enumerate(raw) if str(value or '').strip()), default=-1)  # v1.00
    if last < 0:  # v1.00
        return [TimeIssue(0, 'Bitte eine Dauer für den Ablauf eingeben.')] if used_steps else []  # v1.00
    issues = []  # v1.00
    for i in range(last + 1):  # v1.00
        text = str(raw[i] or '').strip()  # v1.00
        if not text:  # v1.00
            issues.append(TimeIssue(i, 'Zeit fehlt. Innerhalb des Zeitrhythmus müssen alle Felder ausgefüllt sein.'))  # v1.00
        else:  # v1.00
            parsed = parser(text)  # v1.00
#             if parsed is None or parsed <= 0:  # v1.01 (entfallen)
            if parsed is None or parsed < 0:  # v1.01
#                 issues.append(TimeIssue(i, 'Ungültige Dauer. Bitte eine positive Zeit in ms oder z. B. 1 Sec eingeben.'))  # v1.01 (entfallen)
                issues.append(TimeIssue(i, 'Ungültige Dauer. Bitte eine Zeit ab 0 ms eingeben.'))  # v1.01
    return issues  # v1.00
