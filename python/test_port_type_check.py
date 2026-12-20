# Datei-Version: 1.01 (2026-12-20) - test_port_type_check.py
# ----------------------------------------------------------------------------------------------
# Name:           test_port_type_check.py
# Path:           test_port_type_check.py
# Version:        1.01
# Last Update:    2026-12-20
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-20  Ein in der Geraeteauswahl bestaetigtes anderes Geraet (Anderes MobaLedLib Geraet verwenden?) loest den Dialog Board und USB Port erkennen nicht noch einmal aus (M07_COM_Port 1.27). Zeilen mit '# v1.01'
#   1.00  2026-12-11  Neu: Typpruefung des Anschlusses einmal je Blatt (M07_COM_Port 1.24, Check_Port_Type_Once) und Typ je Anschluss fuer alle Blaetter; der Start macht die Anschluesse nicht mehr negativ (M28 1.04)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_port_type_check.py

Startet die echte Arbeitsmappe ohne Oberflaeche (wie test_port_hint.py) und prueft mit den echten Funktionen aus proggen/M07_COM_Port.py:
- passt der Typ am eingetragenen Anschluss (COMn), geschieht nichts; sonst oeffnet sich der Dialog Board und USB Port erkennen
- die Pruefung gilt einmal je Blatt (danach keine Abfrage der Anschlussliste und kein Dialog mehr), bei Abbruch des Dialogs wird sie wiederholt
- der Typ eines Anschlusses wird nur einmal ermittelt: ein zweites Blatt mit demselben Anschluss fragt die Anschlussliste nicht noch einmal ab
- nicht vorhandene Anschluesse, WLAN, kein Anschluss und unbekannte Geraete werden nicht beanstandet
- der Start (Clear_COM_Port_Check_and_Set_Cursor_in_all_Sheets) laesst die Anschluesse im Blatt unveraendert
Die Anschlussliste des Rechners und der Dialog werden ersetzt. Nicht geprueft: echte Geraete, der Dialog selbst."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def port(device, kind):
    """Anschluss wie pyserial ihn liefert: Nano (CH340), ESP32 (CP210x), Pico (VID 2E8A) oder ein unbekanntes Geraet"""
    return {"Nano": SimpleNamespace(device=device, description="USB-SERIAL CH340 (%s)" % device, hwid="USB VID:PID=1A86:7523", vid=0x1A86),
            "ESP32": SimpleNamespace(device=device, description="Silicon Labs CP210x USB to UART Bridge (%s)" % device, hwid="USB VID:PID=10C4:EA60", vid=0x10C4),
            "Pico": SimpleNamespace(device=device, description="USB Serial Device (%s)" % device, hwid="USB VID:PID=2E8A:000A", vid=0x2E8A),
            "Unknown": SimpleNamespace(device=device, description="Irgendein Geraet (%s)" % device, hwid="USB VID:PID=1234:5678", vid=0x1234)}[kind]


class PortTypeCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import no_tk
        no_tk.install()
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.M02_Public as M02
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        cls.M02, cls.M07, cls.M07New, cls.M25, cls.M28 = M02, M07, M07New, M25, M28
        cls.sheets = [s for s in cls.wb.sheets if M28.Is_Data_Sheet(s)]

    def setUp(self):
        self.assertGreaterEqual(len(self.sheets), 2, "zwei Datenblaetter noetig")
        self.ws1, self.ws2 = self.sheets[0], self.sheets[1]
        self.saved = {}
        for ws in (self.ws1, self.ws2):
            ws.Activate()
            self.M25.Col_from_Sheet = ""
            self.M25.Make_sure_that_Col_Variables_match(ws)
            self.saved[ws.Name] = str(ws.Cells(self.M02.SH_VARS_ROW, self.M25.COMPort_COL).Value or "")
            if hasattr(ws, "_port_type_checked"):
                del ws._port_type_checked
        self.col = self.M25.COMPort_COL
        self.M07._PORT_TYPE_CACHE.clear()
        self.original_comports = self.M07.portlist.comports
        self.original_dialog = self.M07New.USB_Port_Dialog
        self.original_wanted = self.M07._Wanted_Port_Type
        self.queries = 0
        self.dialogs = []
        self.dialog_result = False
        self.M07New.USB_Port_Dialog = self._dialog
        self.M07._Wanted_Port_Type = lambda column: "Nano"              # beide Blaetter: Nano (unabhaengig vom Blatt der Vorlage)
        self.ws1.Activate()

    def tearDown(self):
        self.M07.portlist.comports = self.original_comports
        self.M07New.USB_Port_Dialog = self.original_dialog
        self.M07._Wanted_Port_Type = self.original_wanted
        self.M07._PORT_TYPE_CACHE.clear()
        for ws in (self.ws1, self.ws2):
            ws.CellDict[self.M02.SH_VARS_ROW, self.col] = self.saved[ws.Name]
            if hasattr(ws, "_port_type_checked"):
                del ws._port_type_checked

    def _dialog(self, column):
        self.dialogs.append(column)
        return self.dialog_result

    def attached(self, *ports):
        def comports(include_links=False):
            self.queries += 1
            return list(ports)
        self.M07.portlist.comports = comports

    def set_port(self, value, ws=None):
        (ws or self.ws1).CellDict[self.M02.SH_VARS_ROW, self.col] = value

    def check(self, ws=None):
        (ws or self.ws1).Activate()
        return self.M07.Check_USB_Port_with_Dialog(self.col)

    def test_matching_type_no_dialog(self):
        self.set_port("COM3")
        self.attached(port("COM3", "Nano"))
        self.assertTrue(self.check())
        self.assertEqual(self.dialogs, [])

    def test_other_type_opens_dialog(self):
        self.set_port("COM3")
        self.attached(port("COM3", "ESP32"))
        self.dialog_result = True
        self.assertTrue(self.check())
        self.assertEqual(self.dialogs, [self.col])

    def test_other_device_confirmed_in_the_device_dialog_is_not_asked_again(self):  # v1.01
        from headless import headless_firmware_identity as identity  # v1.01
        identity._CONFIRMED.clear()  # v1.01
        try:  # v1.01
            self.set_port("COM3")  # v1.01
            self.attached(port("COM3", "ESP32"))  # v1.01: anderes Geraet als das Blatt (Nano)
            identity.confirm_foreign("COM3", "LICHTMASCHINE", "ZUGZIELANZEIGER")  # v1.01: 'Ja, verwenden' in der Geraeteauswahl
            self.dialog_result = True  # v1.01
            self.assertTrue(self.check())  # v1.01
            self.assertEqual(self.dialogs, [])  # v1.01: kein zweiter Dialog
            self.assertTrue(self.check())  # v1.01: auch bei der naechsten Pruefung nicht
            self.assertEqual(self.dialogs, [])  # v1.01
            identity._CONFIRMED.clear()  # v1.01: ohne Bestaetigung fragt der Dialog wie bisher (anderes Blatt, gleicher Anschluss)
            self.set_port("COM3", self.ws2)  # v1.01
            self.assertTrue(self.check(self.ws2))  # v1.01
            self.assertEqual(self.dialogs, [self.col])  # v1.01
        finally:  # v1.01
            identity._CONFIRMED.clear()  # v1.01

    def test_checked_once_per_sheet(self):
        self.set_port("COM3")
        self.attached(port("COM3", "Nano"))
        self.assertTrue(self.check())
        self.assertEqual(self.queries, 1)
        self.attached(port("COM3", "ESP32"))                           # das Geraet wechselt: das Blatt gilt als geprueft, keine neue Abfrage
        self.queries = 0
        self.assertTrue(self.check())
        self.assertTrue(self.check())
        self.assertEqual(self.queries, 0)
        self.assertEqual(self.dialogs, [])

    def test_cancelled_dialog_checks_again(self):
        self.set_port("COM3")
        self.attached(port("COM3", "ESP32"))
        self.dialog_result = False                                      # Anwender bricht ab: das Hochladen unterbleibt
        self.assertFalse(self.check())
        self.assertFalse(self.check())
        self.assertEqual(self.dialogs, [self.col, self.col])           # beim naechsten Mal wird wieder gefragt
        self.dialog_result = True
        self.assertTrue(self.check())
        self.assertTrue(self.check())                                   # jetzt einmal erledigt
        self.assertEqual(self.dialogs, [self.col] * 3)

    def test_type_of_port_is_reused_by_other_sheet(self):
        self.set_port("COM3", self.ws1)
        self.set_port("COM3", self.ws2)
        self.attached(port("COM3", "Nano"))
        self.assertTrue(self.check(self.ws1))
        self.assertEqual(self.queries, 1)
        self.assertTrue(self.check(self.ws2))                           # anderes Blatt, gleicher Anschluss: Typ aus dem Zwischenspeicher
        self.assertEqual(self.queries, 1)
        self.assertEqual(self.dialogs, [])
        self.assertTrue(self.check(self.ws2))
        self.assertEqual(self.queries, 1)

    def test_cached_type_is_compared_with_the_sheet_type(self):
        self.set_port("COM3", self.ws1)
        self.set_port("COM3", self.ws2)
        self.attached(port("COM3", "Nano"))
        self.assertTrue(self.check(self.ws1))
        self.M07._Wanted_Port_Type = lambda column: "ESP32"            # das zweite Blatt erwartet am selben Anschluss einen ESP32
        self.dialog_result = True
        self.assertTrue(self.check(self.ws2))
        self.assertEqual(self.queries, 1)                              # ohne neue Abfrage erkannt
        self.assertEqual(self.dialogs, [self.col])

    def test_other_port_is_determined_separately(self):
        self.set_port("COM3", self.ws1)
        self.set_port("COM4", self.ws2)
        self.attached(port("COM3", "Nano"), port("COM4", "Pico"))
        self.assertTrue(self.check(self.ws1))
        self.dialog_result = True
        self.assertTrue(self.check(self.ws2))
        self.assertEqual(self.queries, 2)
        self.assertEqual(self.dialogs, [self.col])

    def test_port_missing_is_not_complained_and_not_remembered(self):
        self.set_port("COM3")
        self.attached(port("COM5", "Nano"))
        self.assertTrue(self.check())
        self.assertEqual(self.dialogs, [])
        self.attached(port("COM3", "ESP32"))                           # spaeter am Rechner, aber ein anderes Geraet: jetzt wird geprueft
        self.dialog_result = True
        self.assertTrue(self.check())
        self.assertEqual(self.dialogs, [self.col])

    def test_unknown_device_is_accepted_and_checked_once(self):
        self.set_port("COM3")
        self.attached(port("COM3", "Unknown"))
        self.assertTrue(self.check())
        self.assertTrue(self.check())
        self.assertEqual(self.queries, 1)
        self.assertEqual(self.dialogs, [])

    def test_no_usb_port_is_not_checked(self):
        for value in ("COM?", "NO DEVICE", "IP:192.168.1.5", "*COM?"):
            self.set_port(value)
            self.attached()
            self.M07._PORT_TYPE_CACHE.clear()
            self.M07.Check_Port_Type_Once(self.col)
            self.assertEqual(self.queries, 0, value)
            self.assertEqual(self.dialogs, [], value)

    def test_dialog_choice_is_remembered_for_the_sheet(self):
        self.set_port("COM?")                                           # kein Anschluss: Dialog wie bisher, danach gilt der gewaehlte Anschluss als geprueft
        self.attached(port("COM4", "Nano"))
        def dialog(column):
            self.dialogs.append(column)
            self.set_port("COM4")
            return True
        self.M07New.USB_Port_Dialog = dialog
        self.assertTrue(self.check())
        self.attached(port("COM4", "ESP32"))
        self.assertTrue(self.check())
        self.assertEqual(self.dialogs, [self.col])
        self.assertEqual(self.queries, 0)

    @unittest.skipUnless(os.name == "nt", "Zahl = COM<n> gilt nur unter Windows")
    def test_number_from_excel_is_com_port(self):
        self.set_port("3")
        self.attached(port("COM3", "ESP32"))
        self.dialog_result = True
        self.assertTrue(self.check())
        self.assertEqual(self.dialogs, [self.col])

    def test_start_does_not_change_ports(self):
        for ws, value in ((self.ws1, "COM3"), (self.ws2, "3")):
            self.set_port(value, ws)
        self.M28.Clear_COM_Port_Check_and_Set_Cursor_in_all_Sheets(False)
        self.assertEqual(str(self.ws1.Cells(self.M02.SH_VARS_ROW, self.col)).strip(), "COM3")
        self.assertEqual(str(self.ws2.Cells(self.M02.SH_VARS_ROW, self.col)).strip(), "3")


if __name__ == "__main__":
    unittest.main(verbosity=2)
