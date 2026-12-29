# Datei-Version: 1.02 (2026-12-27) - dcc_buttons.py
# ----------------------------------------------------------------------------------------------
# Name:           dcc_buttons.py
# Path:           _web/main/dcc_buttons.py
# Version:        1.02
# Last Update:    2026-12-27
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-27  Taste losgelassen selbst erzeugen (GEN_BUTTON_RELEASE_COM) in den Hardware Optionen wählbar, Vorgabe GEN_AUTOMATIC (Get_Button_Release_Option)
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.73, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Testtasten (DCCSend).

Maus runter: Befehl "@Adresse Richtung 01" an den Arduino (M32.DCCSend). Maus hoch: bei Tasten (S...) "00" als Ende
des Tastendrucks. Im Original wartet DCCSend dafuer mit GetAsyncKeyState auf das Loslassen der Maus am Rechner;
im Web kennt nur der Browser den Mausstatus, deshalb meldet er hoch/runter getrennt.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import logging
import time

from nicegui import ui
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class DccButtons:
    """Testtasten der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.tb_lock = asyncio.Lock()
        self.tb_state: dict = {}

    def tb_shape(self, ws, row, k):
        shapes = [s for (r, c), lst in sorted(self.page.collect_test_buttons(ws).items()) if r == row for s in lst]
        return shapes[k] if 0 <= k < len(shapes) else None

    def tb_press(self, ws, shape):
        import proggen.M32_DCC as M32
        import ExcelAPI.XLA_Application as X02
        ws.Activate()
        X02.ActiveCell()
        X02.Application.caller = ws.shapelist.index(shape) + 1      # wie ein Klick auf das Shape im Tk-Canvas
        M32.DCCSend()

    def tb_release(self, name):
        import proggen.M02_Public as M02
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import proggen.M32_DCC as M32
        import ExcelAPI.XLA_Application as X02
        if not name.startswith("S"):  # v6.28: Loslassen auch an den Simulator (nur Taster 'S')
            return
        M25.Make_sure_that_Col_Variables_match()  # v6.28
        addr = int(X02.val(name[1:5]) - X02.val(M28.Get_String_Config_Var("DCC_Offset")))  # v6.28
        import proggen.M39_Simulator as M39sim  # v6.28
        M39sim.ReleaseTestButton(addr)  # v6.28: Simulator benachrichtigen
        if M28.Get_Button_Release_Option() <= 0:  # v6.28
            return  # v6.28
        direction = int(X02.val(name[6:8]))
        com = X02.Cells(M02.SH_VARS_ROW, M25.COMPort_COL)
        M32.send_command_to_ARDUINO("@" + (str(addr) + "   ")[:4] + " " + (str(direction) + " ")[:2] + " 00" + chr(10),
                                    comport=com)

    async def on_testbutton(self, e):
        a = e.args or {}
        logger.info("Testtaste: %s", a)
        ws_, phase = self.page.state["ws"], a.get("phase")
        if phase == "down" and self.tb_lock.locked():  # v3.24: ein Vorgang laeuft noch (zum Beispiel das Verbinden): weitere Klicks nicht aufstauen (sonst kam fuer jeden Klick spaeter derselbe Fehlerdialog)
            ui.notify(tr("Es läuft noch ein Vorgang – bitte warten."), type="warning")  # v3.24
            return  # v3.24
        async with self.tb_lock:
            try:
                if phase == "down":
                    if self.page.state["busy"]:
                        return
                    shape = self.tb_shape(ws_, int(a.get("row", -1)), int(a.get("k", -1)))
                    if shape is None:
                        return
                    self.tb_state["name"] = str(shape.Name)
                    t_tb = time.perf_counter()  # v1.49
                    await self.page.run_in_worker(lambda: self.tb_press(ws_, shape))
                    t_tb2 = time.perf_counter()  # v1.49
                    self.page.table.show(ws_)                       # Umschalter aendern Name, Farbe und Text  # v1.01
                    try:  # v2.61
                        self.page.graphics.refresh_graph(ws_, True)    # auch in der Grafik (Kette und Anlage): die Farbe und der Text der Testtaste aendern sich, die Version der Tabelle nicht  # v2.61  # v6.71
                    except Exception:               # noqa: BLE001  die Grafik darf die Testtaste nie stoeren  # v2.61
                        logger.exception("Grafik nach der Testtaste nicht aktualisiert")  # v2.61
                    if self.page.timing_debug:  # v1.49
                        logger.info("TIMING: Testtaste: Arduino-Befehl %d ms, Aktualisierung der Tabelle %d ms", (t_tb2 - t_tb) * 1000, (time.perf_counter() - t_tb2) * 1000)  # v1.49
                elif phase == "up":
                    name = self.tb_state.pop("name", None)
                    if name:
                        await self.page.run_in_worker(lambda: self.tb_release(name))
            except Exception as ex:                 # noqa: BLE001
                logger.exception("Testtaste fehlgeschlagen")
                ui.notify(tr('Testtaste: {ex}', ex=ex), type="negative")  # v2.16
