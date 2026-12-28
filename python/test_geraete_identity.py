# Datei-Version: 1.06 (2026-12-28) - test_geraete_identity.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraete_identity.py
# Path:           test_geraete_identity.py
# Version:        1.06
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.06  2026-12-28  transports (7.01, Issue 65, Schritt 6)
#   1.05  2026-12-27  devices enthält den rechten Arduino (DCC, Issue 282). Zeilen mit '# v1.05'
#   1.04  2026-12-27  Issue 356: Temp-Ordner ueber headless_tempdir.new_folder, er wird beim Beenden geloescht
#   1.03  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.02  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.01  2026-12-22  devices enthält den Sicherungsverteiler PRO (SVP). Zeilen mit '# v1.01'
#   1.00  2026-12-21  Neu: devices mit type und identity (Lichtmaschinen_prop.json 1.18), andere MobaLedLib Geräte als devices statt platforms, Kennung aus ~MLLINFO -> Gerät und Hardware
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_geraete_identity.py
Prüft: type und identity der devices, load_machines nur LichtMaschinen, Kennung aus ~MLLINFO -> Gerät und Hardware, Namen und Bilder der anderen Geräte,
unveränderte USB-Erkennung der LichtMaschinen, Auswahl anderer MobaLedLib Geräte nach der Hardware des gesuchten Geräts (Dialog der Geräteauswahl).
Nicht geprüft: echte Hardware."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"  # kein Browser, eigener Datenordner (wie test_pico_device_dialog)
sys.path.insert(0, ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
os.chdir(ROOT)

OTHERS = {"MLL512V1": ("soundservo", "PICO"), "MLLS88GWV1": ("s88gateway", "PICO"), "ZZA": ("zugzielanzeiger", "ESP32"), "SVP": ("sicherungsverteiler", "AM328"), "COMM": ("kommunikationsarduino", "AM328")}  # v1.01  # v1.05


def _data():
    with open(os.path.join(ROOT, "csv", "Lichtmaschinen_prop.json"), encoding="utf-8") as fh:
        return json.load(fh)


class DeviceListTests(unittest.TestCase):
    def test_every_device_has_type_and_identity(self):
        for d in _data()["devices"]:
            self.assertTrue(d.get("type"), d["key"])
            self.assertTrue(d.get("identity"), d["key"])

    def test_lichtmaschinen_have_identity_lichtmaschine(self):
        lm = [d for d in _data()["devices"] if d["type"] == "lichtmaschine"]
        self.assertEqual({d["key"] for d in lm}, {"Classic", "Mini", "Pro", "PicoZero", "MoLLi", "Uno"})
        self.assertEqual({d["identity"] for d in lm}, {"LICHTMASCHINE"})

    def test_other_devices_keep_their_name_as_identity(self):
        by_key = {d["key"]: d for d in _data()["devices"]}
        for key, (typ, hw) in OTHERS.items():
            self.assertEqual((by_key[key]["type"], by_key[key]["identity"].split()[0], by_key[key]["platform"]), (typ, key, hw), key)  # der rechte Arduino hat weitere Namen (type je Protokoll)

    def test_platforms_are_only_hardware(self):
        self.assertEqual([p["platform"] for p in _data()["platforms"]], ["AM328", "Uno", "ESP32", "PICO"])

    def test_load_machines_has_only_lichtmaschinen(self):
        from _web import web_startpage as SP
        self.assertEqual([m["key"] for m in SP.load_machines(ROOT)], ["Classic", "Mini", "Pro", "PicoZero", "MoLLi", "Uno"])
        self.assertEqual({d["key"] for d in SP.load_devices(ROOT)}, {"Classic", "Mini", "Pro", "PicoZero", "MoLLi", "Uno", *OTHERS})

    def test_other_devices_are_not_in_menu_and_not_detected_by_usb(self):
        from _web.forms import options as WO
        keys = {k for _g, items in WO.device_groups(ROOT) for k, _n, _m in items}
        self.assertFalse(keys & set(OTHERS))
        from headless import headless_usb_detect as UD
        class P:                                                               # ESP32-Anschluss (CP210x)
            vid, pid, description, hwid, manufacturer, product, serial_number, device = 0x10C4, 0xEA60, "CP210x USB to UART Bridge", "USB VID:PID=10C4:EA60", "", "", "", "COM9"
        self.assertEqual(UD.devices_for_port(P()), ["Pro"])


class IdentityTests(unittest.TestCase):
    def setUp(self):
        from _web import web_startpage as SP
        self.SP = SP

    def test_identity_from_type_or_platform(self):
        self.assertEqual(self.SP.device_for_identity("LICHTMASCHINE", "ESP32", base_dir=ROOT)["type"], "lichtmaschine")
        self.assertEqual(self.SP.device_for_identity("ZUGZIELANZEIGER", "zza", base_dir=ROOT)["key"], "ZZA")
        self.assertEqual(self.SP.device_for_identity("ZUGZIELANZEIGER", "ZZA", base_dir=ROOT)["key"], "ZZA")
        self.assertIsNone(self.SP.device_for_identity("GIBTESNICHT", "", base_dir=ROOT))
        self.assertIsNone(self.SP.device_for_identity("", None, base_dir=ROOT))

    def test_hardware_of_reply(self):
        h = lambda t, p: self.SP.hardware_platform_of(t, p, ROOT)
        self.assertEqual(h("LICHTMASCHINE", "ESP32"), "ESP32")
        self.assertEqual(h("LICHTMASCHINE", "ESP32S3"), "ESP32")
        self.assertEqual(h("LICHTMASCHINE", "PICO"), "PICO")
        self.assertEqual(h("PICOSERVO", "MLL512V1"), "PICO")
        self.assertEqual(h("S88GATEWAY", "MLLS88GWV1"), "PICO")
        self.assertEqual(h("ZUGZIELANZEIGER", "ZZA"), "ESP32")
        self.assertEqual(h("IRGENDWAS", "PICO"), "PICO")          # unbekanntes Geraet: gemeldete Plattform
        self.assertEqual(h("", ""), "")

    def test_names_and_images_of_other_devices(self):
        for key, name in (("ZZA", "Zugzielanzeiger"), ("MLL512V1", "Sound/Servo"), ("MLLS88GWV1", "S88 Gateway")):
            self.assertEqual(self.SP.platform_name(key, ROOT), name)
            self.assertEqual(self.SP.platform_entry(key, ROOT)["platform"], key)
        self.assertEqual(self.SP.platform_image("ZZA", ROOT), "ZZA_image.png")
        self.assertEqual(self.SP.platform_image("MLL512V1", ROOT), "SoundServo_image.jpg")
        self.assertEqual(self.SP.platform_name("ESP32", ROOT), "ESP32")

    def test_transports(self):  # v1.06
        self.assertEqual([self.SP.wlan_allowed(p, ROOT) for p in ("ESP32", "PICO", "AM328")], [True, False, False])


if __name__ == "__main__":
    unittest.main()
