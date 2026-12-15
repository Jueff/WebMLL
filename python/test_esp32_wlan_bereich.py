# Datei-Version: 1.00 (2026-12-15) - test_esp32_wlan_bereich.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32_wlan_bereich.py
# Path:           test_esp32_wlan_bereich.py
# Version:        1.00
# Last Update:    2026-12-15
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-15  Neu (Issue 191): WLAN/OTA des ESP32 je Arbeitsbereich. Bereich A ohne WLAN, Kopie B mit WLAN/OTA:
#                     nach dem Wechsel zurueck ist in A WLAN/OTA weiter aus; Vorgabe wird dupliziert; Passwoerter bleiben global
# ----------------------------------------------------------------------------------------------
import json
import os
import tempfile
import unittest
from unittest import mock

import arbeitsbereich as AB
import userdata
from headless import headless_esp32_ota as OTA

PREFIX = "temp_workbook.table"


class Sheet:
    """Blatt ohne eigene WLAN-Einstellungen (wie nach dem Laden einer Arbeitsmappe, in der der Dialog nie gespeichert wurde)"""


class WlanAreaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "daten")
        os.makedirs(self.data)
        self.env = mock.patch.dict(os.environ, {"MLL_DATA_DIR": self.data})
        self.env.start()
        userdata._cache.clear()
        AB._current.update(name=None, dir=None)

    def tearDown(self):
        self.env.stop()
        userdata._cache.clear()
        AB._current.update(name=None, dir=None)
        self.tmp.cleanup()

    def switch(self, name):
        """Wechsel mit Neustart: neuer Bereich, Blaetter neu geladen"""
        AB.set_active(name)
        AB._current.update(name=None, dir=None)
        AB.start()

    def store(self):
        with open(os.path.join(self.data, "esp32-ota.json"), encoding="utf8") as fh:
            return json.load(fh)

    def test_issue_191_area_copy_keeps_wifi_off(self):
        AB.create("Test_Peter_ESP32", None, PREFIX)
        self.switch("Test_Peter_ESP32")
        self.assertFalse(OTA.load_settings(Sheet())["wifi"])
        AB.create("Test_Peter_ESP32_WLAN", "Test_Peter_ESP32", PREFIX)
        self.switch("Test_Peter_ESP32_WLAN")
        sheet = Sheet()
        values = OTA.load_settings(sheet)
        values.update(wifi=True, ota=True, password="geheim")
        OTA.save_settings(values, sheet)
        self.assertTrue(OTA.load_settings(Sheet())["ota"])          # Vorgabe im Bereich B: an
        self.switch("Test_Peter_ESP32")
        back = OTA.load_settings(Sheet())
        self.assertFalse(back["wifi"])
        self.assertFalse(back["ota"])
        self.assertNotIn("wifi", self.store())                       # nichts mehr global
        self.assertEqual(self.store()["passwords"], {"mobaledlib": "geheim"})

    def test_own_sheet_values_win(self):
        self.switch(AB.STANDARD)
        sheet = Sheet()
        sheet.esp32_wlan = {"wifi": True, "ota": False, "hostname": "anlage2", "address": ""}
        self.assertTrue(OTA.load_settings(sheet)["wifi"])
        self.assertEqual(OTA.load_settings(sheet)["hostname"], "anlage2")

    def test_defaults_are_copied_with_area(self):
        AB.create("A", None, PREFIX)
        self.switch("A")
        sheet = Sheet()
        values = OTA.load_settings(sheet)
        values.update(wifi=True, ota=False, hostname="esp-a")
        OTA.save_settings(values, sheet)
        self.assertIn(OTA.DEFAULTS_FILE, AB.area_files(AB.folder("A"), PREFIX))
        AB.create("B", "A", PREFIX)
        self.switch("B")
        copied = OTA.load_settings(Sheet())
        self.assertTrue(copied["wifi"])
        self.assertEqual(copied["hostname"], "esp-a")

    def test_standard_keeps_old_global_values(self):
        with open(os.path.join(self.data, "esp32-ota.json"), "w", encoding="utf8") as fh:
            json.dump({"wifi": True, "ota": True, "hostname": "alt", "passwords": {"alt": "pw"}}, fh)
        self.switch(AB.STANDARD)
        values = OTA.load_settings(Sheet())
        self.assertTrue(values["wifi"])
        self.assertEqual(values["password"], "pw")
        AB.create("Neu", None, PREFIX)
        self.switch("Neu")
        self.assertFalse(OTA.load_settings(Sheet())["wifi"])         # neue Bereiche erben die alten globalen Werte nicht


if __name__ == "__main__":
    unittest.main()
