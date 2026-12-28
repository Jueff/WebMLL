# Datei-Version: 1.03 (2026-12-28) - test_ota_log_zeilen.py
# ----------------------------------------------------------------------------------------------
# Name:           test_ota_log_zeilen.py
# Path:           test_ota_log_zeilen.py
# Version:        1.03
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-28  Meldung nach gescheitertem OTA-Upload (Issue 65, Schritt 4). Zeilen mit '# v1.03'
#   1.02  2026-12-28  ESP32-Setup steht in proggen/M43_ESP32_OTA.py (Issue 65, Schritt 3). Zeilen mit '# v1.02'
#   1.01  2026-12-28  Die Ausgabe von espota kommt über report (Issue 65, Schritt 1)
#   1.00  2026-12-20  Neu (Version 6.51): Fehlerzeile von espota ('Error Uploading') und 'OTA-Upload fehlgeschlagen.' stehen in der Logdatei (M08_ARDUINO 1.58)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_ota_log_zeilen.py

Schickt die Ausgaben des OTA-Uploads (M43_ESP32_OTA, _upload_wlan) durch das echte Protokollfenster (WebLog, ohne Browser)
und prueft, welche Zeilen im Logger webmobaledlib.arduino ankommen."""
import logging
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
for _m in ("nicegui", "nicegui.ui", "nicegui.run"):
    sys.modules.setdefault(_m, MagicMock())

from _web import web_log  # noqa: E402
import proggen.M43_ESP32_OTA as M43  # noqa: E402  # v1.02

ESPOTA_FEHLER = ("16:03:23 [INFO]: Upload size: 971552\nSending invitation to 192.168.2.20\nAuthenticating...OK\n"
                 "16:03:24 [INFO]: Waiting for device...\nUploading" + "." * 550 + "\n16:04:07 [ERROR]: Error Uploading")
ESPOTA_OK = ("16:00:00 [INFO]: Upload size: 971552\nUploading" + "." * 950 + "\n16:00:00 [INFO]: Waiting for result...\n"
             "16:00:00 [INFO]: Result: OK\n16:00:00 [INFO]: Success")


class _Sammler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.zeilen = []

    def emit(self, record):
        self.zeilen.append(record.getMessage())


def _ausfuehren(result, output):
    log = web_log.WebLog(MagicMock())
    sammler = _Sammler()
    web_log.arduino_log.addHandler(sammler)
    old_level = web_log.arduino_log.level
    web_log.arduino_log.setLevel(logging.DEBUG)
    try:
        def upload(*args, report, **kwargs):                             # v1.01: wie headless_esp32_ota.upload, zeilenweise
            for part in output.splitlines(keepends=True):
                report(part)
            return result, output
        ota = MagicMock(upload=upload, NO_RESPONSE="No response from device", HOST_PORT=32323)
        with patch.object(M43, "headless_esp32_ota", ota), patch.object(M43, "_tr", lambda t, **kw: t.format(**kw) if kw else t):  # v1.02
            watch = M43.M08.Build_Watch(log.add_text_to_textwindow)  # v1.03
            with patch.object(M43.M08, "Show_Upload_Failed") as meldung:  # v1.03
                M43._upload_wlan(log, watch, "192.168.2.20", "", b"", None, "Firewall {port}")  # v1.02
            _ausfuehren.meldung = meldung.call_args  # v1.03
    finally:
        web_log.arduino_log.removeHandler(sammler)
        web_log.arduino_log.setLevel(old_level)
    return sammler.zeilen


class TestOtaLogZeilen(unittest.TestCase):
    def test_fehlerzeile_und_ergebnis_im_log(self):
        zeilen = _ausfuehren(1, ESPOTA_FEHLER)
        self.assertIn("16:04:07 [ERROR]: Error Uploading", zeilen)
        self.assertIn("OTA-Upload fehlgeschlagen.", zeilen)

    def test_meldung_eigene_zeile(self):
        zeilen = _ausfuehren(1, ESPOTA_FEHLER)
        self.assertIn("Firmware wird per WLAN übertragen …", zeilen)

    def test_erfolg_eigene_zeile(self):
        zeilen = _ausfuehren(0, ESPOTA_OK)
        self.assertIn("16:00:00 [INFO]: Success", zeilen)
        self.assertIn("OTA-Upload erfolgreich.", zeilen)

    def test_firewall_hinweis(self):
        zeilen = _ausfuehren(1, "16:00:00 [ERROR]: No response from device")
        self.assertIn("Firewall 32323", zeilen)
        self.assertEqual(_ausfuehren.meldung.kwargs, {"Wlan": True, "Hint": "Firewall 32323"})  # v1.03
        self.assertIn("OTA-Upload fehlgeschlagen.", zeilen)


if __name__ == "__main__":
    unittest.main()
