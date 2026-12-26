# Datei-Version: 1.02 (2026-12-25) - test_verbindungstyp_s3.py
# ----------------------------------------------------------------------------------------------
# Name:           test_verbindungstyp_s3.py
# Path:           test_verbindungstyp_s3.py
# Version:        1.02
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-25  Version 6.75 (Issue 234): connect_device_label und translate_connect_status aus _web/web_logic.py. Zeile mit '# v1.02'
#   1.00  2026-12-16  Neu: Statusanzeige 'Verbunden mit Pro-S3/COMx' bei einem ESP32-S3 (webmobaledlib 6.37)
#   1.01  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.01)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_verbindungstyp_s3.py

Prueft den Typ in der Verbindungsmeldung: an einem ESP32-S3 'Pro-S3/COMx', an einem ESP32 'Pro/COMx', ohne Einstellung
ESP32S3Support immer 'Pro'. Die Chip-Erkennung (headless_usb_detect.chip_for_device) wird nachgebildet."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # v1.01
#os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")  # v1.01 (entfallen)
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")  # v1.01
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import proggen.M02_Public as M02  # noqa: E402
import proggen.M02a_Public as M02a  # noqa: E402
import headless.headless_usb_detect as UD  # noqa: E402
from _web import web_logic as W  # noqa: E402  # v1.02


class VerbindungstypS3(unittest.TestCase):

    def setUp(self):
        self.ctrl = SimpleNamespace(ARDUINO_current_portname="COM25", connectstatus_text="")
        patcher = mock.patch.object(M02a, "Get_BoardTyp", return_value=M02.HT_ESP32)  # Blatt: LichtMaschine Pro
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_esp32s3_zeigt_pro_s3(self):
        with mock.patch.object(UD, "chip_for_device", return_value="ESP32S3"):
            label = W.connect_device_label(self.ctrl, True, "COM25")
        self.assertEqual(label, "Pro-S3/COM25")
        self.assertEqual(W.translate_connect_status("Verbunden COM25 - EFFECT Mode", label),
                         "Verbunden mit Pro-S3/COM25 - EFFECT Mode")

    def test_esp32s3_usb_steckers_zeigt_pro_s3(self):
        with mock.patch.object(UD, "chip_for_device", return_value="ESP32S3_USB"):
            self.assertEqual(W.connect_device_label(self.ctrl, True, "COM25"), "Pro-S3/COM25")

    def test_esp32_bleibt_pro(self):
        with mock.patch.object(UD, "chip_for_device", return_value="ESP32"):
            self.assertEqual(W.connect_device_label(self.ctrl, True, "COM25"), "Pro/COM25")

    def test_unbekannter_chip_bleibt_pro(self):
        with mock.patch.object(UD, "chip_for_device", return_value=""):
            self.assertEqual(W.connect_device_label(self.ctrl, True, "COM25"), "Pro/COM25")

    def test_nicht_verbunden_mit_s3_am_blatt(self):
        with mock.patch.object(UD, "chip_for_device", return_value="ESP32S3"):
            label = W.connect_device_label(self.ctrl, False, "COM25")
        self.assertEqual(label, "Pro-S3/COM25")
        self.assertEqual(W.translate_connect_status("Nicht verbunden", label), "Nicht verbunden - Pro-S3/COM25")

    def test_ohne_anschluss_kein_s3_test(self):
        with mock.patch.object(UD, "chip_for_device", side_effect=AssertionError("nicht aufrufen")):
            self.assertEqual(W.connect_device_label(self.ctrl, False, ""), "Pro")


class AnzeigenameZumChip(unittest.TestCase):
    """UD.display_name: der Chip bestimmt den Namen, unbekannt -> fallback."""

    def test_namen(self):
        self.assertEqual(UD.display_name("ESP32S3"), "Pro-S3")
        self.assertEqual(UD.display_name("ESP32S3_USB"), "Pro-S3")
        self.assertEqual(UD.display_name("ESP32"), "Pro")
        self.assertEqual(UD.display_name("esp32s3"), "Pro-S3")  # Gross-/Kleinschreibung egal

    def test_unbekannt_nimmt_fallback(self):
        self.assertEqual(UD.display_name(""), "")
        self.assertEqual(UD.display_name("", "Pro"), "Pro")
        self.assertEqual(UD.display_name("XYZ", "Pico"), "Pico")


if __name__ == "__main__":
    unittest.main()
