# Datei-Version: 1.02 (2026-12-28) - test_other_device_connect.py
# ----------------------------------------------------------------------------------------------
# Name:           test_other_device_connect.py
# Path:           test_other_device_connect.py
# Version:        1.02
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.02'
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00  2026-12-17  Neu (Version 6.40, web_serial 1.45): Verbinden mit einem Anschluss, an dem die Geräteauswahl ein anderes MobaLedLib-Gerät erkannt hat (PICOSERVO),
#                     zeigt die eigene Meldung „Keine LichtMaschine an diesem Anschluss“; ein Pico ohne Antwort bekommt den Hinweis auf eine andere Firmware und BOOTSEL
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_other_device_connect.py

Prüft SerialMixin._connect im Zweig 'keine Startmeldung' mit nachgebildetem Öffnen (kein Anschluss wird geöffnet).
Nicht geprüft: echte Hardware (Pico mit PicoServo-Tiny), Oberfläche."""
import os
import sys
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from serial.tools import list_ports  # noqa: E402
from _web import web_serial as WS  # noqa: E402
import proggen.M07_COM_Port_New as M07New  # noqa: E402


def port(device, vid, pid, desc="USB Serial"):
    return SimpleNamespace(device=device, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number="", manufacturer="", product="", location="")


class FakeConn(WS.SerialMixin):
    """Nur das, was _connect im Fehlerzweig braucht; Öffnen und Handshake liefern 'read_error' mit 0 Byte."""
    def __init__(self):
        self.sheet_port_provider = None
        self.quiet = False
        self.chip_check = False
        self.msgs = []
        self._rx_info = (0, False)
        self.arduino = None
        self.ARDUINO_IP = False

    def _msg(self, text, title="", *args):
        self.msgs.append((title, text))
        return 0

    def _set_connect_status(self, *args, **kw):
        pass

    def _is_connected_to(self, port):
        return False

    def _open_and_handshake(self, port):
        return "read_error", None

    def _fail_connect(self):
        return False

    def is_connected(self):
        return False

    def getConfigData(self, key):
        return ""


class OtherDeviceConnectTests(unittest.TestCase):
    def setUp(self):
        self.saved_ports = list_ports.comports
        self.saved_other = dict(M07New.OTHER_TYPES)
        M07New.OTHER_TYPES.clear()

    def tearDown(self):
        list_ports.comports = self.saved_ports
        M07New.OTHER_TYPES.clear()
        M07New.OTHER_TYPES.update(self.saved_other)

    def test_picoservo_gets_own_message(self):
        list_ports.comports = lambda include_links=False: [port("/dev/ttyACM0", 0x2E8A, 0x000A, "Pico - Pico Serial")]
        M07New.OTHER_TYPES["/dev/ttyACM0"] = "PICOSERVO"
        c = FakeConn()
        self.assertFalse(c._connect("/dev/ttyACM0"))
        self.assertEqual(len(c.msgs), 1)
        title, text = c.msgs[0]
        self.assertIn("LichtMaschine", title)
        self.assertIn("PICOSERVO", text)
        self.assertIn("BOOTSEL", text)
        self.assertNotIn("RECEIVE_LED_COLOR_PER_RS232", text)

    def test_port_case_does_not_matter(self):
        M07New.OTHER_TYPES["com6"] = "PICOSERVO"
        self.assertEqual(WS.SerialMixin._other_device_type("COM6"), "PICOSERVO")
        self.assertEqual(WS.SerialMixin._other_device_type("COM7"), "")

    def test_pico_without_answer_gets_firmware_hint(self):
        list_ports.comports = lambda include_links=False: [port("/dev/ttyACM0", 0x2E8A, 0x000A, "Pico - Pico Serial")]
        c = FakeConn()
        self.assertFalse(c._connect("/dev/ttyACM0"))
        title, text = c.msgs[0]
        self.assertIn("RECEIVE_LED_COLOR_PER_RS232", text)                 # allgemeiner Text bleibt
        self.assertIn("PicoServo-Tiny", text)                              # plus Hinweis auf andere Firmware
        self.assertIn("BOOTSEL", text)

    def test_nano_without_answer_has_no_pico_hint(self):
        list_ports.comports = lambda include_links=False: [port("/dev/ttyUSB0", 0x1A86, 0x7523, "USB2.0-Serial")]
        c = FakeConn()
        self.assertFalse(c._connect("/dev/ttyUSB0"))
        title, text = c.msgs[0]
        self.assertIn("RECEIVE_LED_COLOR_PER_RS232", text)
        self.assertNotIn("BOOTSEL", text)

    def test_texts_in_language_file(self):
        import csv
        # with open(os.path.join(ROOT, "csv", "Web_Languages.csv"), encoding="utf-8-sig") as f:  # v1.02 (entfallen)
            # german = {r[0] for r in csv.reader(f, delimiter=";") if r}  # v1.02 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.02
        german = {r[0] for r in catalog_rows()}  # v1.02
        for t in ("Keine LichtMaschine an diesem Anschluss",
                  "Am Anschluss {port} ist ein anderes MobaLedLib-Gerät angeschlossen ({typ}), keine LichtMaschine. Auf ihm läuft eine eigene Firmware, zum Beispiel PicoServo-Tiny für Servos. Mit ihm kann sich das Studio nicht als LichtMaschine verbinden."):
            self.assertIn(t, german)


if __name__ == "__main__":
    unittest.main()
