# Datei-Version: 1.01 (2026-12-24) - test_erkennung_plattform.py
# ----------------------------------------------------------------------------------------------
# Name:           test_erkennung_plattform.py
# Path:           test_erkennung_plattform.py
# Version:        1.01
# Last Update:    2026-12-24
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.00  2026-12-21  Neu: Die Erkennung haengt an der Plattform (Lichtmaschinen_prop.json 1.18, headless_usb_detect 1.07, web_startpage 1.21, web_form_options 1.101).
#                     Die Geraeteauswahl (devices_for_port, Regel-Sets, Plattformen, Gruppen im Menue, Haupttyp-Mengen) ist fuer alle devices wie vorher, als Vergleich dient die
#                     alte Tabelle (devices.detect und eigene Liste detectionRules, Stand 1.17), die hier eingebettet ist.
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_erkennung_plattform.py

Vergleicht die Erkennung der LichtMaschinen nach dem Umbau (Regeln bei der Plattform, devices.platform) mit der Erkennung davor (devices.detect, Liste detectionRules)
an vielen Ersatzanschluessen (VID, PID, Beschreibung, Hardware-Kennung), je mit und ohne schwache Regeln und mit der Einstellung ESP32-S3 an und aus.
Nicht geprueft: echte Anschluesse und Hardware."""
import itertools
import json
import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from headless import headless_usb_detect as UD  # noqa: E402
from _web.forms import options as WO  # noqa: E402
from _web import web_startpage as SP  # noqa: E402

# Stand vor dem Umbau (Lichtmaschinen_prop.json 1.17): Regel-Sets und devices.detect
OLD_RULES = {
    "PICO": {"priority": 1, "filters": [{"vid": "2E8A"}, {"vid": "239A", "pid": "813D"},
                                        {"hwid": ["VID:PID=2E8A:", "VID:PID=239A:813D", "VID_2E8A&PID_", "VID_239A&PID_813D"]}]},
    "ESP32": {"priority": 2, "filters": [{"vid": "10C4"}, {"text": ["CP210x", "CP2102 USB to UART"]}, {"vid": "303A", "s3": True}, {"vid": "1A86", "pid": "55D3", "s3": True}]},
    "Uno": {"priority": 3, "filters": [{"vid": ["2341", "2A03"], "pid": ["0043", "0001", "0243"]}, {"text": "Arduino Uno"}, {"vid": "1A86", "not": {"pid": "55D3"}},
                                       {"text": ["CH340", "CH341"]},
                                       {"text": ["USB Serial Port", "Serielles USB-Gerät", "USB Serial Device", "tty"], "weak": True, "not": {"vid": "303A", "s3": True}}]},
    "AM328": {"priority": 4, "filters": [{"vid": ["1A86", "0403", "2341", "2A03"], "not": {"vid": "1A86", "pid": "55D3"}},
                                         {"text": ["CH340", "CH341", "Arduino", "FT232", "USB2.0-Ser"]}, {"hwid": "VID:PID=0403:"},
                                         {"text": ["USB Serial Port", "Serielles USB-Gerät", "USB Serial Device", "tty"], "weak": True, "not": {"vid": "303A", "s3": True}}]},
}
OLD_DETECT = [("Classic", "AM328", "AM328"), ("Mini", "AM328", "AM328"), ("Pro", "ESP32", "ESP32"), ("PicoZero", "Pico", "PICO"), ("MoLLi", "Pico", "PICO"),
              ("Uno", "UNO", "AM328")]  # (key, devices.detect, devices.platform)


def make_port(vid, pid, desc, hwid=None):
    if hwid is None:
        hwid = ("USB VID:PID=%04X:%04X" % (vid, pid)) if vid is not None else "n/a"
    return SimpleNamespace(vid=vid, pid=pid, description=desc, hwid=hwid, manufacturer="", product="", device="COM9")


def all_ports():
    vids = [None, 0x0403, 0x1A86, 0x2341, 0x2A03, 0x2E8A, 0x239A, 0x10C4, 0x303A, 0x1234]
    pids = [None, 0x0043, 0x0001, 0x0243, 0x813D, 0x55D3, 0x6001, 0x7523, 0x000A]
    texts = ["", "Arduino Uno", "Arduino Nano", "Arduino", "USB-SERIAL CH340", "CH341", "FT232R USB UART", "USB2.0-Serial", "USB Serial Port", "USB Serial Device",
             "Serielles USB-Gerät", "ttyUSB0 tty", "CP210x USB to UART Bridge", "CP2102 USB to UART", "Raspberry Pi Pico", "Sonstiges"]
    ports = [make_port(v, p, t) for v, p, t in itertools.product(vids, pids, texts) if (v is None) == (p is None)]
    ports += [make_port(None, None, t, hwid=h) for h in ("USB VID:PID=0403:6001", "USB VID_2E8A&PID_000A", "USB VID:PID=239A:813D") for t in texts[:6]]
    return ports


def old_devices(port, weak, rules):
    """Geraete wie vor dem Umbau: Regel-Sets nach priority, dann die LichtMaschinen mit passendem devices.detect (Reihenfolge der Liste)"""
    out = []
    for s in UD.rule_sets_for_port(port, weak=weak, rules=rules):
        for k, det, _p in OLD_DETECT:
            if det.lower() == s.lower() and k not in out:
                out.append(k)
    return out


def old_platforms(port, weak, rules):
    out = []
    for s in UD.rule_sets_for_port(port, weak=weak, rules=rules):
        plats = [p for _k, det, p in OLD_DETECT if det.lower() == s.lower()] or ([s.upper()] if s.upper() in UD.LEGACY_TYPES else [])
        for p in plats:
            if p not in out:
                out.append(p)
    return out


class SameSelectionAsBefore(unittest.TestCase):
    def setUp(self):
        self.s3_saved = UD.S3_PROVIDER
        self.old_rules = UD.normalize_rules(OLD_RULES)
        UD._cache.update(path=None, mtime=None, rules=None, links=None)

    def tearDown(self):
        UD.S3_PROVIDER = self.s3_saved
        UD._cache.update(path=None, mtime=None, rules=None, links=None)

    def test_devices_sets_platforms_for_all_ports(self):
        ports = all_ports()
        self.assertGreater(len(ports), 1000)
        for s3 in (True, False):
            UD.S3_PROVIDER = lambda s3=s3: s3
            for p in ports:
                for weak in (False, True):
                    ctx = (s3, weak, p.vid, p.pid, p.description, p.hwid)
                    self.assertEqual(UD.devices_for_port(p, weak=weak), old_devices(p, weak, self.old_rules), ctx)
                    self.assertEqual(UD.rule_sets_for_port(p, weak=weak), UD.rule_sets_for_port(p, weak=weak, rules=self.old_rules), ctx)
                    self.assertEqual(UD.platforms_for_port(p, weak=weak), old_platforms(p, weak, self.old_rules), ctx)
                    self.assertEqual(UD.legacy_type(UD.platform_for_port(p, weak=weak)),
                                     UD.legacy_type((old_platforms(p, weak, self.old_rules) or [""])[0]), ctx)

    def test_uno_has_own_rules_but_group_am328(self):
        with open(os.path.join(ROOT, UD.RULES_FILE), encoding="utf-8") as fh:
            data = json.load(fh)
        uno = next(p for p in data["platforms"] if p["platform"] == "Uno")
        self.assertEqual(uno["group"], "AM328")
        self.assertEqual(SP.platform_group("Uno"), "AM328")
        self.assertEqual(SP.platform_group("AM328"), "AM328")                         # ohne group: die Plattform selbst
        self.assertEqual(next(d["platform"] for d in data["devices"] if d["key"] == "Uno"), "Uno")
        ftdi = make_port(0x0403, 0x6001, "FT232R USB UART")                            # ein Nano, kein Uno
        self.assertEqual(UD.devices_for_port(ftdi), ["Classic", "Mini"])
        self.assertEqual(UD.devices_for_port(make_port(0x2341, 0x0043, "Arduino Uno")), ["Uno", "Classic", "Mini"])
        self.assertEqual(UD.platforms_for_port(make_port(0x2341, 0x0043, "Arduino Uno")), ["AM328"])   # Typ Nano wie vorher

    def test_menu_groups_and_main_types_as_before(self):
        groups = [(g, [(k, m) for k, _n, m in items]) for g, items in WO.device_groups()]
        self.assertEqual(groups, [("ESP32", [("Pro", "Pro")]),
                                  ("Raspberry Pico", [("PicoZero", "Pico"), ("MoLLi", "Pico")]),
                                  ("ATMega", [("Classic", "Classic"), ("Mini", "Classic"), ("Uno", "Uno")])])        # Uno bleibt in der Gruppe ATMega
        self.assertEqual({m: WO.detect_sets_for_main(m) for m in ("Classic", "Uno", "Pro", "Pico")},
                         {"Classic": {"am328"}, "Uno": {"uno"}, "Pro": {"esp32"}, "Pico": {"pico"}})
        self.assertEqual(SP.protocols_for_platform("AM328"), ["DCC", "LNet", "CAN", "Selectrix"])
        self.assertIsNone(SP.protocols_for_platform("Uno"))                           # Uno zaehlt zur Gruppe AM328
        self.assertEqual([SP.machine_for_port_type(t) for t in ("Nano", "ESP32", "Pico")], ["Classic", "Pro", "PicoZero"])

    def test_new_platform_with_rules_is_found_and_belongs_to_its_group(self):
        folder = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(folder, "csv"))
            data = {"devices": [{"key": "X1", "name": "X1", "platform": "XA", "board": "Nano"}, {"key": "X2", "name": "X2", "platform": "XB", "board": "Nano"}],
                    "platforms": [{"platform": "XA", "detectionRules": {"priority": 1, "filters": [{"vid": "1234"}]}},
                                  {"platform": "XB", "group": "XA", "detectionRules": {"priority": 2, "filters": [{"vid": "1234", "pid": "0001"}]}}]}
            with open(os.path.join(folder, "csv", "Lichtmaschinen_prop.json"), "w", encoding="utf-8") as fh:
                json.dump(data, fh)
            self.assertEqual(UD.devices_for_port(make_port(0x1234, 0x0001, ""), base_dir=folder), ["X1", "X2"])      # nach priority der Plattformen
            self.assertEqual(UD.devices_for_port(make_port(0x1234, 0x0002, ""), base_dir=folder), ["X1"])
            self.assertEqual(UD.platforms_for_port(make_port(0x1234, 0x0001, ""), base_dir=folder), ["XA"])   # XB gehoert zur Gruppe XA
            self.assertEqual(UD.devices_for_port(make_port(0x4321, 0x0001, ""), base_dir=folder), [])
        finally:
            shutil.rmtree(folder, ignore_errors=True)
            UD._cache.update(path=None, mtime=None, rules=None, links=None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
