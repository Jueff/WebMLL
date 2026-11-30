# Datei-Version: 1.00 (2026-11-30) - test_firmware_dblclick_page.py
# ----------------------------------------------------------------------------------------------
# Name:           test_firmware_dblclick_page.py
# Path:           test_firmware_dblclick_page.py
# Version:        1.00
# Last Update:    2026-11-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-11-30  Neu: Testseite fuer den Dialog Firmware auswaehlen (web_form_firmware 1.07): Doppelklick auf einen Eintrag loest Installieren aus
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_firmware_dblclick_page.py [Port]   (Standard 8791)

Startet eine kleine NiceGUI-Seite mit dem ECHTEN Dialog web_form_firmware.firmware_async und Beispiel-Firmware. Im Browser http://localhost:8791 oeffnen,
auf 'Dialog oeffnen' klicken: Ein Klick markiert nur, ein Doppelklick auf einen Eintrag schliesst den Dialog und zeigt den gewaehlten Pfad in #result.
Abbrechen zeigt 'None'."""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)

from nicegui import context, ui  # noqa: E402

from _web import web_dialogs as wd  # noqa: E402
from _web import web_form_firmware as WFF  # noqa: E402


def make_groups():
    def ver(v, name):
        return {"version": v, "file": f"{name}_{v}.uf2", "short": f"Kurztext {name} {v}", "detail": f"Langtext {name} {v}"}
    return [
        {"base": "Alpha", "platform": "RP2040", "versions": [ver("1.2", "Alpha"), ver("1.1", "Alpha")]},
        {"base": "Beta", "platform": "RP2040", "versions": [ver("2.0", "Beta")]},
        {"base": "Gamma", "platform": "RP2350", "versions": [ver("3.0", "Gamma"), ver("2.9", "Gamma")]},
    ]


@ui.page("/")
def index():
    result = ui.label("-").props("id=result")

    async def open_dialog():
        wd._bridge["client"] = context.client
        answer = await WFF.firmware_async(make_groups(), "C:/fw")
        result.set_text(str(answer).replace("\\", "/"))
    ui.button("Dialog oeffnen", on_click=open_dialog).props("id=open")


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(port=int(sys.argv[1]) if len(sys.argv) > 1 else 8791, reload=False, show=False, title="Test Firmware Dialog")
