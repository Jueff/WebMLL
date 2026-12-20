# Datei-Version: 1.00 (2026-12-21)
# Name: test_minimal_firmware_close.py | Version: 1.00 | Author: Jürgen Winkler
# Path: test_minimal_firmware_close.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-21 Neu: Das Fenster 'Minimale ESP32-Firmware über USB übertragen' schließt sich wie die anderen Abläufe (webmobaledlib 6.52, close_later_if_ok).
"""Aufruf: python -m unittest test_minimal_firmware_close

Die Oberfläche (NiceGUI) lässt sich hier nicht starten: geprüft wird im Quelltext von webmobaledlib.py, dass der Ablauf der minimalen ESP32-Firmware am Ende
close_later_if_ok aufruft (Fenster schließt sich nach Erfolg, Leiste wird grün oder rot), und mit dem echten WebLog, was dieser Aufruf bewirkt."""
import os  # v1.00
import unittest  # v1.00
from unittest.mock import Mock  # v1.00

HERE = os.path.dirname(os.path.abspath(__file__))  # v1.00


class MinimalFirmwareCloseTests(unittest.TestCase):  # v1.00
    def test_run_ends_with_close_later_if_ok(self):  # v1.00
        with open(os.path.join(HERE, "webmobaledlib.py"), encoding="utf-8") as f:  # v1.00
            src = f.read()  # v1.00
        block = src.split('minimal_state["done_id"] = ctrl.weblog.run_id', 1)[1].split("web_esp32_ota.minimal_firmware_handler", 1)[0]  # v1.00
        self.assertIn("ctrl.weblog.close_later_if_ok(on_error=True)", block)  # v1.00

    def test_close_later_if_ok_closes_after_success_and_colors_the_bar(self):  # v1.00
        from _web import web_log  # v1.00
        for result, closes in (("OK", True), ("Error", False)):  # v1.00
            log = web_log.WebLog(None)  # v1.00
            log.last_result = result  # v1.00
            log.close_later = Mock()  # v1.00
            log.finish_progress = Mock()  # v1.00
            log._close_delay_for = lambda name, fallback=None: None  # v1.00: Einstellung bei Fehler: nie schließen
            log.close_later_if_ok(on_error=True)  # v1.00
            log.finish_progress.assert_called_once_with(result == "OK")  # v1.00
            self.assertEqual(log.close_later.called, closes, result)  # v1.00


if __name__ == "__main__":  # v1.00
    unittest.main()  # v1.00
