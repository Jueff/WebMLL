# Datei-Version: 1.01 (2026-12-27) - test_wlan_scan_mode.py
# ----------------------------------------------------------------------------------------------
# Name:           test_wlan_scan_mode.py
# Path:           test_wlan_scan_mode.py
# Version:        1.01
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-27  Test: nach dem Scan verbindet sich der ESP32 wieder (WiFi.reconnect() nur nach einem Trennen, ESP32WifiUsb.h 1.04). Zeilen mit '# v1.01'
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

    def test_wiederverbinden_nach_dem_scan(self):  # v1.01
        with open(os.path.join(ROOT, "LEDs_AutoProg", "ESP32WifiUsb.h"), encoding="utf-8") as f:  # v1.01
            text = f.read()  # v1.01
        retry = text.find("WiFi.scanNetworks(", text.find("WiFi.scanNetworks(") + 1)  # v1.01
        delete = text.find("WiFi.scanDelete();", retry)  # v1.01
        reconnect = text.find("if (disconnected) WiFi.reconnect();", delete)  # v1.01
        self.assertTrue(retry < delete < reconnect)  # v1.01: nur wenn der Scan getrennt hat, nach dem zweiten Scan
        self.assertEqual(text.count("WiFi.reconnect();"), 1)  # v1.01


if __name__ == "__main__":
    unittest.main()
