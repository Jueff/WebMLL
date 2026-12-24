# Datei-Version: 1.00 (2026-12-24) - status_msg.py
# ----------------------------------------------------------------------------------------------
# Name:           status_msg.py
# Path:           _web/forms/status_msg.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Statusanzeige aus headless_proggen.py (HeadlessStatusForm) mit festen Methoden (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Statusanzeige langer Vorgänge (F00.StatusMsg_UserForm und D00.StatusMsg_UserForm): Die Texte stehen in der Statuszeile der Seite."""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class CStatusMsg_UserForm:
    def __init__(self, controller):
        self._c = controller
        self._main = ""                 # Haupttext ("Programmiere PICO ...")

    def ShowDialog(self, Label="", ActSheet=""):
        logger.info("Statusanzeige: %r", (Label, ActSheet))
        text = " ".join(f"{Label} {ActSheet}".split())
        if text:
            self._main = text
            self._c.set_statusmessage(text)

    def Set_Label(self, text=""):
        if text:
            self._c.set_statusmessage(str(text))

    def Set_ActSheet_Label(self, text=""):
        """Zum Beispiel die Laufzeit: wird an den Haupttext angehängt."""
        self._c.set_statusmessage(f"{self._main}  [{text}]" if self._main else str(text))

    def Add_Dot_to_ActSheet_Label(self):
        """Fortschrittspunkte gibt es in der Statuszeile nicht."""

    def Show(self):
        """Die Statuszeile ist immer sichtbar."""

    def Hide(self):
        self._main = ""

    def destroy(self):
        self.Hide()
