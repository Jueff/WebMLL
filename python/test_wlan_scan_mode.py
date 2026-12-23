# Datei-Version: 1.00 (2026-12-21) - test_wlan_scan_mode.py
# ----------------------------------------------------------------------------------------------
# Name:           test_wlan_scan_mode.py
# Path:           test_wlan_scan_mode.py
# Version:        1.00
# Last Update:    2026-12-21
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-21  Neu: Der WLAN-Scan ueber USB setzt vor scanNetworks() den STA-Modus und trennt bei einem Fehler die Verbindung vor dem zweiten Versuch (ESP32WifiUsb.h 1.03)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_wlan_scan_mode.py

Prueft den Quelltext von LEDs_AutoProg/ESP32WifiUsb.h. Nicht geprueft: Build, echte Hardware (ESP32)."""
import os
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))


class WifiUsbScanMode(unittest.TestCase):
    def test_sta_modus_vor_dem_scan(self):
        with open(os.path.join(ROOT, "LEDs_AutoProg", "ESP32WifiUsb.h"), encoding="utf-8") as f:
            text = f.read()
        mode = text.find("WiFi.mode(WIFI_STA)")
        scan = text.find("WiFi.scanNetworks(")
        self.assertGreater(mode, 0)
        self.assertGreater(scan, 0)
        self.assertLess(mode, scan)
        self.assertIn("WiFi.getMode() & WIFI_MODE_STA", text)

    def test_disconnect_vor_zweitem_versuch(self):
        with open(os.path.join(ROOT, "LEDs_AutoProg", "ESP32WifiUsb.h"), encoding="utf-8") as f:
            text = f.read()
        scan = text.find("WiFi.scanNetworks(")
        retry = text.find("WiFi.scanNetworks(", scan + 1)
        disc = text.find("WiFi.disconnect();", scan)
        self.assertTrue(scan < disc < retry)


if __name__ == "__main__":
    unittest.main()
