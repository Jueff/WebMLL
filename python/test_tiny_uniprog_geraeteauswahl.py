# Datei-Version: 1.00 (2026-12-26) - test_tiny_uniprog_geraeteauswahl.py
# ----------------------------------------------------------------------------------------------
# Name:           test_tiny_uniprog_geraeteauswahl.py
# Path:           test_tiny_uniprog_geraeteauswahl.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu (Issue 283): Der Anschluss des Tiny-UniProg (COMPrtT_COL) wird mit der generischen Geräteauswahl (SelectDevice, key TinyUniProg) gewählt
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_tiny_uniprog_geraeteauswahl.py

Ruft Show_USB_Port_Dialog und USB_Port_Dialog für den Tiny-UniProg auf. Der Dialog wird mit einem echten NiceGUI-Client (ohne Browser) aufgebaut und über seine Knöpfe bedient.
Die Anschlussliste des Rechners wird ersetzt, es wird kein Anschluss geöffnet. Nicht geprüft: Hardware, Browser."""
import asyncio
import os
import sys
import threading
import time
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")


def port(device, vid, pid, desc):
    return SimpleNamespace(device=device, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number="", manufacturer="", product="",
                           name=device, location="", interface=None)


PORTS = [port("COM3", 0x2341, 0x0043, "Arduino Uno (COM3)"),
         port("COM4", 0x10C4, 0xEA60, "Silicon Labs CP210x USB to UART Bridge (COM4)"),  # ESP32
         port("COM5", 0x2E8A, 0x000A, "USB Serial Device (COM5)"),                       # Pico
         port("COM9", 0x1A86, 0x7523, "USB-SERIAL CH340 (COM9)")]                        # Uno-Nachbau oder Nano


class TinyUniProgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        from headless.headless_pattgen import HeadlessPatternGeneratorPage
        cls.workbook = HeadlessProgGeneratorPage(ctrl).workbook
        cls.pattern = HeadlessPatternGeneratorPage(ctrl).workbook                         # die Spalte COMPrtT_COL (32) gibt es nur in den Blättern des Pattern Configurators
        import ExcelAPI.XLA_Application as P01
        import proggen.F00_mainbuttons as F00
        import proggen.M02_Public as M02
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M25_Columns as M25
        import pattgen.M65_Special_Modules as M65
        cls.M65 = M65
        from _web import web_dialogs
        cls.P01, cls.F00, cls.M02, cls.M07, cls.M07New, cls.M25, cls.wd = P01, F00, M02, M07, M07New, M25, web_dialogs
        cls.form = F00.Select_COM_Port_UserForm
        cls.loop = asyncio.new_event_loop()
        from nicegui import core
        core.loop = cls.loop                                                             # für die asynchronen Knöpfe (OK)
        cls.thread = threading.Thread(target=cls.loop.run_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.loop.call_soon_threadsafe(cls.loop.stop)
        cls.thread.join(5)

    def setUp(self):
        N = self.M07New
        for p in (mock.patch.object(self.M07.portlist, "comports", lambda include_links=False: list(PORTS)),
                  mock.patch.object(self.form, "_info_refresh", lambda *a, **k: None),    # keine Abfrage über die Anschlüsse
                  mock.patch.object(self.M07, "Detect_Bootloader_Enabled", lambda: False),
                  mock.patch.object(N, "_Ident_Post", lambda *a, **k: None),
                  mock.patch.object(N, "_Ident_Send_Cmd", lambda *a, **k: None),
                  mock.patch.object(self.P01.Application, "OnTime", lambda *a, **k: None)):   # kein Blinken
            p.start()
            self.addCleanup(p.stop)
        self.pattern.Activate()
        self.sheet = self.pattern.Sheets("Main")
        self.sheet.Select()
        self.set_cell("COM3")

    def set_cell(self, value):
        self.M07.ComPortPage().CellDict[self.M02.SH_VARS_ROW, self.M25.COMPrtT_COL] = value

    def cell(self):
        return str(self.M07.ComPortPage().Cells(self.M02.SH_VARS_ROW, self.M25.COMPrtT_COL))

    def run_dialog(self, func, action):
        """func im Arbeits-Thread aufrufen (wie der Programm Generator), action(client) im Event-Loop bedient den offenen Dialog. Rückgabe: Ergebnis von func"""
        from nicegui import ui
        from nicegui.client import Client
        from nicegui.page import page

        async def make():
            return Client(page("/tiny_uniprog"))
        client = asyncio.run_coroutine_threadsafe(make(), self.loop).result(10)
        result = {}

        def work():
            try:
                result["value"] = func()
            except BaseException as error:                                                # noqa: BLE001
                result["error"] = error

        async def act():
            action(client, ui)
        with mock.patch.dict(self.wd._bridge, {"loop": self.loop, "client": client}):
            worker = threading.Thread(target=work, daemon=True)
            worker.start()
            end = time.time() + 15
            while worker.is_alive() and time.time() < end and not any(isinstance(e, ui.button) and e.text for e in list(client.elements.values())):
                time.sleep(0.02)
            if worker.is_alive():
                asyncio.run_coroutine_threadsafe(act(), self.loop).result(10)
            worker.join(15)
        self.assertFalse(worker.is_alive(), "Der Dialog wurde nicht geschlossen")
        if "error" in result:
            raise result["error"]
        return result["value"]

    @staticmethod
    def fire(element, kind="click"):
        for listener in list(element._event_listeners.values()):
            if listener.type == kind:
                element._handle_event({"listener_id": listener.id, "args": {}})

    def press(self, client, ui, text):
        self.fire(next(e for e in client.elements.values() if isinstance(e, ui.button) and e.text.strip().lower() == text.lower()))

    @staticmethod
    def labels(client, ui):
        return [e.text for e in client.elements.values() if isinstance(e, ui.label)]

    def choose(self, client, ui, dev):
        self.fire(next(e for e in client.elements.values() if isinstance(e, ui.label) and e.text == dev).parent_slot.parent)

    def show(self, action, stored="COM3"):
        self.set_cell(stored)
        return self.run_dialog(lambda: self.M07New.Show_USB_Port_Dialog(self.M25.COMPrtT_COL, 0), action)

    def test_real_dialog_lists_only_atmega_devices_in_the_group_of_the_programmer(self):
        seen = {}

        def action(client, ui):
            seen["labels"] = self.labels(client, ui)
            seen["images"] = [str(e.source) for e in client.elements.values() if isinstance(e, ui.image)]
            seen["rows"] = [(r["dev"], r["typ"]) for r in self.form._rows]
            self.press(client, ui, "OK")
        self.assertEqual(self.show(action), (True, "COM3"))
        self.assertEqual(seen["rows"], [("COM3", "TinyUniProg"), ("COM9", "TinyUniProg")])     # weder ESP32 noch Pico
        self.assertIn("Tiny-UniProg", seen["labels"])                                        # Überschrift der Gruppe
        self.assertTrue(any("Arduino Uno als ISP" in t for t in seen["labels"]))             # Text des Dialogs
        self.assertIn("/mll_images/Tiny_image.png", seen["images"])
        self.assertIsNone(self.form._spec)                                                  # die nächste Auswahl gehört wieder zum Blatt

    def test_click_on_another_row_returns_its_port_and_stores_it(self):
        def action(client, ui):
            self.choose(client, ui, "COM9")
            self.press(client, ui, "OK")
        with mock.patch.object(type(self.sheet), "Redraw_table", lambda *a, **k: None):
            self.assertTrue(self.run_dialog(lambda: self.M07New.USB_Port_Dialog(self.M25.COMPrtT_COL), action))
        self.assertEqual(self.cell(), "COM9")

    def test_cancel_keeps_the_stored_port(self):
        def action(client, ui):
            self.choose(client, ui, "COM9")
            self.press(client, ui, "Abbruch")
        self.assertFalse(self.run_dialog(lambda: self.M07New.USB_Port_Dialog(self.M25.COMPrtT_COL), action))
        self.assertEqual(self.cell(), "COM3")

    def test_call_chain_of_the_pattern_configurator(self):                                # Get_COMPortStr: der Aufruf vor dem Programmieren des ATTiny
        self.set_cell("")
        with mock.patch.object(type(self.sheet), "Redraw_table", lambda *a, **k: None):
            port_ = self.run_dialog(lambda: str(self.M65.Get_COMPortStr(self.M65.M01.COMPrtT_COL)), lambda client, ui: self.press(client, ui, "OK"))
        self.assertEqual((port_, self.cell()), ("COM3", "COM3"))

    def test_empty_and_hint_values_open_the_dialog(self):
        for stored in ("", " ", "COM?", "-3", -3):
            with self.subTest(stored=stored):
                ok, dev = self.show(lambda client, ui: self.press(client, ui, "OK"), stored)
                self.assertEqual((ok, dev), (True, "COM3"))

    def test_lichtmaschine_on_a_nano_needs_a_confirmation(self):
        from _web import web_device_rules as DS, web_startpage as SP
        spec = DS.build_spec("TinyUniProg", SP.load_devices(ROOT))
        self.assertEqual((spec.hardware, spec.group, spec.is_lichtmaschine, spec.name), ("AM328", "TinyUniProg", False, "Tiny-UniProg"))
        r = DS.evaluate_port(spec, {"dev": "COM9", "usb_group": "Classic", "sets": {"am328", "uno"}, "info": {"kind": "nano", "type": "LICHTMASCHINE"}}, False)
        self.assertEqual((r["typ"], r["sel"], r["confirm"]), ("Servo", True, True))

    def test_programmer_is_no_lichtmaschine(self):
        from _web import web_startpage as SP
        self.assertNotIn("TinyUniProg", [m["key"] for m in SP.load_machines(ROOT)])           # keine Kachel, keine Auswahl in den Hardware Optionen

    def test_other_columns_still_use_the_dialog_of_the_sheet(self):
        self.workbook.Activate()
        with mock.patch.object(self.form, "SelectDevice") as select, \
                mock.patch.object(self.M07New, "Select_Arduino_w_Blinking_LEDs_Dialog", return_value=(3, "COM3")) as dialog:
            self.assertEqual(self.M07New.Show_USB_Port_Dialog(self.M25.COMPort_COL, 0), (True, "COM3"))
        select.assert_not_called()
        dialog.assert_called_once()


if __name__ == "__main__":
    unittest.main()
