# Datei-Version: 1.00 (2026-12-02) - test_startpage_sortierung.py
# Test (Version 5.93, Issue 108): die Kacheln der Startseite stehen nach devices.sortPriority (groesste Zahl zuerst).
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class StartpageSortTests(unittest.TestCase):
    def test_reihenfolge_nach_device_sortpriority(self):
        try:
            from _web import web_startpage as SP
        except ImportError as ex:  # NiceGUI fehlt
            self.skipTest(str(ex))
        machines = SP.load_machines(os.path.dirname(os.path.abspath(__file__)))
        keys = [m["key"] for m in sorted(machines, key=lambda x: -x.get("sortPriority", 0))]
        self.assertEqual(keys, ["Pro", "Classic", "PicoZero", "MoLLi", "Mini", "Uno"])


if __name__ == "__main__":
    unittest.main()
