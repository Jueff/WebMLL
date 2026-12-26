# Datei-Version: 1.05 (2026-12-26) - test_geraetetyp.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraetetyp.py
# Path:           test_geraetetyp.py
# Version:        1.05
# Last Update:    2026-12-26
# History of Change:
#   1.05  2026-12-26  Issue 328 (M08_ARDUINO 1.65): die Attrappe ersetzt die Plattform (headless_usb_detect.platform_for_port) statt M07.Classify_Port. Zeilen mit '# v1.05'
#   1.04  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.03  2026-12-23  Ein in der Geräteauswahl bestätigter Identitätswechsel sperrt die Typprüfung nicht noch einmal (M08 1.60, M07_COM_Port_New 1.36). Zeilen mit '# v1.03'
#   1.02  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.02)
#   1.01  2026-12-19  Blatt ESP32, gefunden Nano (CH340): nicht gesperrt (M08 1.56). Zeilen mit '# v1.01'
#   1.00  2026-12-18  Neu: Typpruefung vor dem Schreiben der Kopfdatei (M08 1.53 Check_Device_Type_For_Sheet): Blatttyp gegen das Geraet am eingetragenen Anschluss; ESP32 und ESP32-S3 gelten beide als ESP32. Zeilen mit '# v1.53'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_geraetetyp.py

Prueft Check_Device_Type_For_Sheet mit einer Attrappe der Anschlussliste und der Blatt-Zellen. Es wird kein Anschluss geoeffnet und nichts hochgeladen.
Nicht geprueft: echte Hardware, Oberflaeche (Meldungsfenster)."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # v1.02
#os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")  # v1.02 (entfallen)
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")  # v1.02
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def dev(device, chip, classify):
    """Anschluss mit dem Chip (UD.chip_for_port) und dem Ergebnis von M07.Classify_Port"""
    return SimpleNamespace(device=device, chip=chip, classify=classify)


class Fake:
    def __init__(self, answer=0):
        self.msgs = []
        self.answer = answer  # Antwort auf die Meldung (vbYes, vbNo, vbCancel)

    def MsgBox(self, text, *a, **k):
        self.msgs.append(text)
        return self.answer

    def MsgBoxLabelled(self, text, *a, **k):
        self.msgs.append(text)
        return self.answer


class CheckDeviceType(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import proggen.M08_ARDUINO as M08
        cls.M08 = M08

    def run_check(self, board, port, devices, buildopt="", answer=0):
        """board: 'Nano', 'ESP32' oder 'Pico' im Blatt; devices: Liste der angeschlossenen Anschluesse; answer: Antwort auf die Meldung"""
        M08 = self.M08
        boardtyp = {"Nano": "AM328", "ESP32": "ESP32", "Pico": "PICO"}[board]
        cells = {"port": port, "buildopt": buildopt}
        fake = Fake(answer)
        self.force_dialog = mock.Mock(return_value=False)  # Suchdialog: Anwender bricht ab
        list_ = [SimpleNamespace(device=d.device) for d in devices]
        by_name = {d.device: d for d in devices}

        def cell(row, col):
            value = cells["port"] if col == 1 else cells["buildopt"]  # Spalte 1: Anschluss, Spalte 2: Build-Optionen
            return SimpleNamespace(Value=value)

        def chip_for_port(cp, base_dir=None):
            return by_name[cp.device].chip

        def platform_for_port(cp, weak=False, rules=None, base_dir=None):  # v1.05
            return {"Nano": "AM328", "ESP32": "ESP32", "Pico": "PICO"}.get(by_name[cp.device].classify, "")  # v1.05

        with mock.patch.object(M08.M25, "COMPort_COL", 1), \
             mock.patch.object(M08.M25, "BUILDOP_COL", 2), \
             mock.patch.object(M08.M02a, "Get_BoardTyp", return_value=boardtyp), \
             mock.patch.object(M08.P01, "Cells", side_effect=cell), \
             mock.patch.object(M08.P01, "MsgBox", side_effect=fake.MsgBox), \
             mock.patch.object(M08.M07.portlist, "comports", return_value=list_), \
             mock.patch("headless.headless_usb_detect.chip_for_port", side_effect=chip_for_port), \
             mock.patch("headless.headless_usb_detect.apply_verified", side_effect=lambda d, c: c), \
             mock.patch("headless.headless_usb_detect.platform_for_port", side_effect=platform_for_port), \
             mock.patch("headless.headless_ports.other_device", side_effect=lambda d: "PICOSERVO" if by_name[d].classify == "Servo" else ""), \
             mock.patch.object(M08.F00, "port_check_format", side_effect=lambda p: p), \
             mock.patch.object(M08.M09, "Get_Language_Str", side_effect=lambda s, *a, **k: s), \
             mock.patch.object(M08.P01, "MsgBoxLabelled", side_effect=fake.MsgBoxLabelled, create=True), \
             mock.patch("proggen.M07_COM_Port_New.USB_Port_Dialog", self.force_dialog):  # ohne Arbeitsmappe: der deutsche Text
            result = M08.Check_Device_Type_For_Sheet()
        return result, fake.msgs

    def test_esp32_sheet_with_esp32_device_ok(self):
        ok, msgs = self.run_check("ESP32", "COM4", [dev("COM4", "ESP32", "ESP32")])
        self.assertTrue(ok)
        self.assertEqual(msgs, [])

    def test_esp32_sheet_with_s3_device_ok(self):
        ok, msgs = self.run_check("ESP32", "COM4", [dev("COM4", "ESP32S3", "ESP32")])
        self.assertTrue(ok)
        self.assertEqual(msgs, [])

    def test_esp32_sheet_with_s3_usb_device_ok(self):
        ok, msgs = self.run_check("ESP32", "COM4", [dev("COM4", "ESP32S3_USB", "ESP32")])
        self.assertTrue(ok)

    def test_pico_sheet_with_esp32_device_blocked(self):
        ok, msgs = self.run_check("Pico", "COM4", [dev("COM4", "ESP32", "ESP32")])
        self.assertFalse(ok)
        self.assertEqual(len(msgs), 1)
        self.assertIn("COM4", msgs[0])
        self.assertIn("Pico", msgs[0])

    def test_esp32_sheet_with_pico_device_blocked(self):
        ok, msgs = self.run_check("ESP32", "COM5", [dev("COM5", "", "Pico")])
        self.assertFalse(ok)
        self.assertIn("Pico", msgs[0])

    def test_nano_sheet_with_nano_device_ok(self):
        ok, msgs = self.run_check("Nano", "COM3", [dev("COM3", "", "Nano")])
        self.assertTrue(ok)

    def test_nano_sheet_with_esp32_device_blocked(self):
        ok, msgs = self.run_check("Nano", "COM4", [dev("COM4", "ESP32", "ESP32")])
        self.assertFalse(ok)
        self.assertIn("ESP32", msgs[0])

    def test_esp32_sheet_with_ch340_device_not_blocked(self):  # v1.01 (6.45): CH340 gibt es auch auf ESP32-Platinen
        ok, msgs = self.run_check("ESP32", "COM6", [dev("COM6", "", "Nano")])
        self.assertTrue(ok)
        self.assertEqual(msgs, [])

    def test_port_missing_shows_old_message_and_cancel_blocks(self):
        ok, msgs = self.run_check("ESP32", "COM25", [dev("COM4", "ESP32", "ESP32")], answer=self.M08.vbCancel)
        self.assertFalse(ok)
        self.assertIn("Es ist kein ESP32 an COM Port COM25 angeschlossen", msgs[0])
        self.assertIn("Suchen", msgs[0])

    def test_port_missing_weiter_continues_with_sheet_type(self):
        ok, msgs = self.run_check("ESP32", "COM25", [dev("COM4", "ESP32", "ESP32")], answer=self.M08.vbNo)
        self.assertTrue(ok)

    def test_port_missing_suchen_opens_port_dialog_and_blocks_on_cancel(self):
        ok, msgs = self.run_check("ESP32", "COM25", [dev("COM4", "ESP32", "ESP32")], answer=self.M08.vbYes)
        self.assertFalse(ok)
        self.force_dialog.assert_called_once()

    def test_wlan_is_not_checked(self):
        ok, msgs = self.run_check("ESP32", "COM25", [], buildopt="--board esp32:esp32:esp32 WLAN=Yes")
        self.assertTrue(ok)

    def test_empty_port_is_not_checked(self):
        ok, msgs = self.run_check("ESP32", "", [])
        self.assertTrue(ok)

    def test_confirmed_other_device_is_not_blocked_again(self):  # v1.03: der Identitaetswechsel wurde in der Geraeteauswahl bestaetigt
        import proggen.M07_COM_Port_New as M07New
        self.addCleanup(M07New.Set_Foreign_Confirmed, "COM29", False)
        ok, msgs = self.run_check("Nano", "COM29", [dev("COM29", "", "Servo")])
        self.assertFalse(ok)                                                          # ohne Bestaetigung gesperrt
        self.assertEqual(len(msgs), 1)
        with mock.patch.object(M07New.M02a, "Get_BoardTyp", return_value="AM328"):  # v1.03
            M07New.Set_Foreign_Confirmed("com29", True)                                   # Gross-/Kleinschreibung egal
        ok, msgs = self.run_check("Nano", "COM29", [dev("COM29", "", "Servo")])
        self.assertTrue(ok)
        self.assertEqual(msgs, [])
        M07New.Set_Foreign_Confirmed("COM29", False)                                  # eine neue Wahl ohne Bestaetigung hebt es auf
        ok, msgs = self.run_check("Nano", "COM29", [dev("COM29", "", "Servo")])
        self.assertFalse(ok)

    def test_confirmation_ends_with_another_board(self):  # v1.03: nach dem Umstellen des Blatts gilt die Bestaetigung nicht mehr
        import proggen.M07_COM_Port_New as M07New
        self.addCleanup(M07New.Set_Foreign_Confirmed, "COM29", False)
        with mock.patch.object(M07New.M02a, "Get_BoardTyp", return_value="PICO"):
            M07New.Set_Foreign_Confirmed("COM29", True)
            self.assertTrue(M07New.Is_Foreign_Confirmed("COM29"))
        with mock.patch.object(M07New.M02a, "Get_BoardTyp", return_value="ESP32"):
            self.assertFalse(M07New.Is_Foreign_Confirmed("COM29"))

    def test_confirmation_does_not_help_without_a_device(self):  # v1.03
        import proggen.M07_COM_Port_New as M07New
        with mock.patch.object(M07New.M02a, "Get_BoardTyp", return_value="AM328"):  # v1.03
            M07New.Set_Foreign_Confirmed("COM29", True)
        self.addCleanup(M07New.Set_Foreign_Confirmed, "COM29", False)
        ok, msgs = self.run_check("Nano", "COM29", [], answer=2)                      # kein Geraet am Anschluss: die Meldung mit Suchen / Weiter / Abbrechen bleibt
        self.assertEqual(len(msgs), 1)


if __name__ == "__main__":
    unittest.main()
