# Datei-Version: 1.00 (2026-12-30) - test_doppelbelegung_sound.py
# ----------------------------------------------------------------------------------------------
# Name:           test_doppelbelegung_sound.py
# Path:           test_doppelbelegung_sound.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu: Doppelbelegungsprüfung der Schalter A bis D (untereinander, LED, LDR, Clock, Reset, Sound) und ihre Reihenfolge
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_doppelbelegung_sound.py   (keine Hardware nötig)

Benutzt die echten Funktionen No_Duplicates_in_InpLists und Check_Sound_Duplicates; nur MsgBox und die Übersetzung sind ersetzt."""
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
os.environ.setdefault("MLL_DATA_DIR", tempfile.mkdtemp(prefix="mll_test_doppel_"))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import ExcelAPI.XLA_Application as P01                          # noqa: E402
import proggen.M06_Write_Header_SW as M06SW                     # noqa: E402
import proggen.M06_Write_Header_Sound as M06Sound               # noqa: E402
import proggen.M09_Language as M09                              # noqa: E402

# Je Gruppe eigene Pins, damit nur die gewollte Kollision vorkommt
PINS = {"A": "20", "B": "21", "C": "22 23", "D": "24 25"}


class DoppelbelegungTests(unittest.TestCase):
    def setUp(self):
        self.messages = []
        for target, name, new in ((P01, "MsgBox", lambda text, *a, **k: self.messages.append(str(text)) or 1),
                                  (M09, "Get_Language_Str", lambda text, *a, **k: text)):
            patcher = mock.patch.object(target, name, new)
            patcher.start()
            self.addCleanup(patcher.stop)

    def check(self, used, sound="", function=None, pins=None, led="6", ldr="30", read_ldr=False):
        values = {"LED_PINNr_List": led, "LDR_Pin_Number": ldr, "Read_LDR": read_ldr, "CLK_Pin_Number": "31", "RST_Pin_Number": "32", "Serial_PinLst": sound + " " if sound else ""}
        for letter, lst in dict(PINS, **(pins or {})).items():
            values["Switch%s_InpLst" % letter] = lst
            values["Switch%s_InpCnt" % letter] = 1 if letter in used else 0
        self.messages.clear()
        with mock.patch.multiple(M06SW, **values):
            return (function or M06SW.No_Duplicates_in_InpLists)()

    def assert_reported(self, text_parts, used, **kwargs):
        self.assertFalse(self.check(used, **kwargs))
        self.assertEqual(len(self.messages), 1, self.messages)
        for part in text_parts:
            self.assertIn(part, self.messages[0])

    def assert_ok(self, used, **kwargs):
        self.assertTrue(self.check(used, **kwargs), self.messages)
        self.assertEqual(self.messages, [])

    def test_sound_pin_der_gruppe_wird_gemeldet(self):
        for letter, lst in PINS.items():
            with self.subTest(gruppe=letter):
                pin = lst.split()[-1]
                self.assertFalse(self.check(letter, pin))
                self.assertEqual(len(self.messages), 1)
                for part in ("'%s'" % pin, "'%s'" % letter, "als SOUND Pin"):
                    self.assertIn(part, self.messages[0])

    def test_keine_meldung_fuer_unbenutzte_gruppe(self):
        for used, other in (("B", "A"), ("C", "A"), ("D", "A"), ("A", "B"), ("A", "C"), ("A", "D"), ("", "B")):
            with self.subTest(benutzt=used, kollision=other):
                self.assertTrue(self.check(used, PINS[other].split()[0]), self.messages)
                self.assertEqual(self.messages, [])

    def test_gruppen_untereinander(self):
        for first, second in ("AB", "AC", "AD", "BC", "BD", "CD"):
            with self.subTest(paar=first + second):
                pins = {first: "50", second: "50"}
                self.assert_reported(("'50'", "'%s' und '%s'" % (first, second)), first + second, pins=pins)
                self.assert_ok(first, pins=pins)
                self.assert_ok(second, pins=pins)

    def test_led_und_ldr_je_gruppe(self):
        for letter in PINS:
            with self.subTest(gruppe=letter):
                self.assert_reported(("als LED Pin",), letter, pins={letter: "6"})
                self.assert_reported(("als LDR Pin", "Set_LDR_Pin_Number()"), letter, pins={letter: "30"}, read_ldr=True)
                self.assert_ok(letter, pins={letter: "30"})

    def test_clock_und_reset_nur_mit_b_oder_c(self):
        for letter in PINS:
            for pin, name in (("31", "Clock"), ("32", "Reset")):
                with self.subTest(gruppe=letter, signal=name):
                    if letter in "BC":
                        self.assert_reported((name,), letter, pins={letter: pin})
                    else:
                        self.assert_ok(letter, pins={letter: pin})
                        self.assert_reported((name,), letter + "B", pins={letter: pin})

    def test_reihenfolge_erster_treffer(self):
        # Je Gruppe: folgende Gruppen, LED, LDR, Reset, Clock, Sound; danach erst die nächste Gruppe
        self.assert_reported(("'A' und 'B'",), "ABCD", pins={"A": "50", "B": "50", "C": "50"}, led="50")
        self.assert_reported(("'B'", "als LED Pin"), "ABCD", pins={"B": "6", "C": "22 23", "D": "24"}, sound="21")
        self.assert_reported(("'A'", "als LED Pin"), "AB", pins={"A": "6 30 32 31"}, read_ldr=True, sound="6")
        self.assert_reported(("'A'", "als LDR Pin"), "AB", pins={"A": "30 32 31"}, read_ldr=True, sound="30")
        self.assert_reported(("Reset",), "AB", pins={"A": "31 32"}, sound="31")
        self.assert_reported(("Clock",), "AB", pins={"A": "31"}, sound="31")
        self.assert_reported(("'A'", "als SOUND Pin"), "AB", pins={"B": "6"}, sound="20")

    def test_check_sound_duplicates_je_gruppe(self):
        function = M06Sound.Check_Sound_Duplicates
        for letter, lst in PINS.items():
            with self.subTest(gruppe=letter):
                pin = lst.split()[-1]
                self.assert_reported(("'%s'" % pin, "'Switch %s'" % letter), letter, function=function, sound=pin)
                self.assert_ok("", function=function, sound=pin)

    def test_check_sound_duplicates_reihenfolge(self):
        function = M06Sound.Check_Sound_Duplicates
        self.assert_reported(("'LED'",), "ABCD", function=function, sound="6 20")
        self.assert_reported(("'Switch A'",), "ABCD", function=function, sound="24 21 20")
        self.assert_reported(("'Switch B'",), "ABCD", function=function, sound="24 22 21")
        self.assert_reported(("'Switch C'",), "ABCD", function=function, sound="31 24 22")
        self.assert_reported(("'Switch D'",), "ABCD", function=function, sound="31 24")


if __name__ == "__main__":
    unittest.main()
