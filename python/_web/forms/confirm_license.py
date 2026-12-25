# Datei-Version: 1.00 (2026-12-24) - confirm_license.py
# ----------------------------------------------------------------------------------------------
# Name:           confirm_license.py
# Path:           _web/forms/confirm_license.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""LNet Lizenzbestimmungen, Rückfrage vor dem Hochladen des LNet Programms (F00.UserForm_ConfirmLicense). ShowForm liefert True nach der Bestätigung."""
from __future__ import annotations

import base64
import logging
import os

from _web import web_dialogs as wd

logger = logging.getLogger(__name__)

PROGRAM_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LICENSE_URL = "https://www.digitrax.com/support/loconet/home/"
LICENSE_IMAGE = "LocoNetLicense.png"


def image_uri() -> str:
    """Bild der Lizenzbestimmungen (Ordner images im Programmordner) als data-URI, leer wenn es fehlt"""
    path = os.path.join(PROGRAM_DIR, "images", LICENSE_IMAGE)
    try:
        with open(path, "rb") as fh:
            return "data:image/png;base64," + base64.b64encode(fh.read()).decode("ascii")
    except OSError:
        logger.warning("Lizenzbild %s nicht gefunden", path)
        return ""


def build_dialog(ui, o):
    """Dialog der LNet Lizenzbestimmungen (UserForm_ConfirmLicense): Text, Link, Bild, Bestaetigung; OK erst nach der Bestaetigung.
    Rueckgabe: (Dialog, Kontrollfeld, OK-Knopf, Abbrechen-Knopf)"""
    with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[620px] max-w-[96vw]"):
        ui.label(o.title).classes("text-h6")
        wd.pre_line(ui.label(o.label_txt))
        ui.link(LICENSE_URL, LICENSE_URL, new_tab=True)
        uri = image_uri()
        if uri:
            ui.image(uri).classes("w-full")
        box = ui.checkbox(o.checkbox_txt)
        with ui.row().classes("justify-end w-full"):
            cancel = ui.button(o.button1_txt, on_click=lambda: dlg.submit(False)).props("flat").classes("mll-cancel")
            ok = ui.button(o.button2_txt, on_click=lambda: dlg.submit(True)).classes("mll-default")
            ok.set_enabled(False)
        box.on_value_change(lambda e: ok.set_enabled(bool(e.value)))
    return dlg, box, ok, cancel


async def _dialog_async(o):
    from nicegui import ui
    with wd._bridge["client"]:
        dlg, _, _, _ = build_dialog(ui, o)
        res = await dlg
        wd.safe_delete(dlg)
    return res


class CUserForm_ConfirmLicense:
    title = "LNet Lizenzbestimmungen"
    label_txt = ("Die Verwendung des LNet Protokoll basiert auf der 'LocoNet Personal Edition' und ist vom Lizenzinhaber Digitrax ausschließlich für die private, nicht-kommerzielle Nutzung erlaubt. Die Lizenzbestimmungen sind hier nachzulesen:")
    checkbox_txt = "Ich bestätige die Einhaltung dieser Lizenzbestimmungen"
    button1_txt = "Abbrechen"
    button2_txt = "OK"

    def __init__(self):
        self.UserForm_Res = ""

    def ShowForm(self):
        res = wd.call_in_loop(_dialog_async, self, default=False)
        self.UserForm_Res = "ok" if res else ""
        return bool(res)
