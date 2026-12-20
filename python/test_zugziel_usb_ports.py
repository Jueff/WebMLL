# Datei-Version: 1.00 (2026-12-21)
# Name: test_zugziel_usb_ports.py | Version: 1.00 | Author: Jürgen Winkler
# Path: test_zugziel_usb_ports.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-21 Neu: Anschlussliste des Zugzielanzeigers: nur ESP32 wählbar, Art je Anschluss (ESP32, ESP32S3, Nano, Pico, unknown), Prüfung vor dem Hochladen (Testdaten, ohne Gerät).
import unittest  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import patch  # v1.00
from headless import headless_zugziel as data  # v1.00


def port(device, description, vid=None, pid=None):  # v1.00
    return SimpleNamespace(device=device, description=description, vid=vid, pid=pid,  # v1.00
                           manufacturer='', product='', hwid='')  # v1.00


class UsbPortsTests(unittest.TestCase):  # v1.00
    def test_only_esp32_ports_are_offered(self):  # v1.00
        ports = [port('COM3', 'Silicon Labs CP210x USB to UART Bridge (COM3)', 0x10C4, 0xEA60),  # v1.00 ESP32
                 port('COM16', 'USB-SERIAL CH340 (COM16)', 0x1A86, 0x7523),  # v1.00 Nano-Typ, kein ESP32
                 port('COM25', 'USB-Enhanced-SERIAL CH343 (COM25)', 0x1A86, 0x55D3),  # v1.00 ESP32-S3 (UART)
                 port('COM8', 'USB Serial Device (COM8)', 0x303A, 0x1001),  # v1.00 ESP32-S3 (natives USB)
                 port('COM6', 'Intel(R) Active Management Technology - SOL (COM6)'),  # v1.00 kein USB-Gerät
                 port('COM7', 'Serielles USB-Gerät (COM7)', 0x1234, 0x5678)]  # v1.00 unbekannt
        with patch('serial.tools.list_ports.comports', return_value=ports):  # v1.00
            self.assertEqual(list(data.usb_ports()), ['COM3'])  # v1.00

    def test_rows_have_a_kind_and_other_hardware_is_marked(self):  # v1.00
        ports = [port('COM3', 'Silicon Labs CP210x USB to UART Bridge (COM3)', 0x10C4, 0xEA60),  # v1.00 ESP32
                 port('COM16', 'USB-SERIAL CH340 (COM16)', 0x1A86, 0x7523),  # v1.00 Nano-Typ: andere Hardware
                 port('COM5', 'USB Serial Device (COM5)', 0x2E8A, 0x000A),  # v1.00 Pico: andere Hardware
                 port('COM25', 'USB-Enhanced-SERIAL CH343 (COM25)', 0x1A86, 0x55D3),  # v1.00 ESP32-S3
                 port('COM8', 'USB Serial Device (COM8)', 0x303A, 0x1001),  # v1.00 ESP32-S3 (natives USB)
                 port('COM7', 'Serielles USB-Gerät (COM7)', 0x1234, 0x5678),  # v1.00 schwache Regel: gilt wie bei der LichtMaschine als Nano
                 port('COM9', 'Mystery Device (COM9)', 0x1234, 0x0001)]  # v1.00 unbekannt
        with patch('serial.tools.list_ports.comports', return_value=ports):  # v1.00
            rows = {device: kind for device, _description, kind in data.usb_port_rows()}  # v1.00
            self.assertEqual(rows, {'COM3': 'ESP32', 'COM16': 'Nano', 'COM5': 'Pico', 'COM25': 'ESP32S3', 'COM8': 'ESP32S3', 'COM7': 'Nano', 'COM9': 'unknown'})  # v1.00
            self.assertEqual(list(data.usb_ports()), ['COM3'])  # v1.00: unverändert nur der klassische ESP32
            self.assertEqual(sorted(data.usb_ports(selectable=True)), ['COM3', 'COM9'])  # v1.00: Prüfung vor dem Hochladen: auch der gewählte unbekannte Anschluss

    def test_no_esp32_gives_empty_list(self):  # v1.00
        with patch('serial.tools.list_ports.comports', return_value=[port('COM16', 'USB-SERIAL CH340', 0x1A86, 0x7523)]):  # v1.00
            self.assertEqual(data.usb_ports(), {})  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
