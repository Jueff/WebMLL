# Datei-Version: 1.00 (2026-12-31) - test_servo_ptr_makros.py
# ----------------------------------------------------------------------------------------------
# Name:           test_servo_ptr_makros.py
# Path:           test_servo_ptr_makros.py
# Version:        1.00
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-31  Neu (Issue 535): Servo2 bis Servo5 verwenden ServoT, MobaLedLibPtr_Create ruft ein vorhandenes Makro auf
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_servo_ptr_makros.py

Liest die Makros aus MobaLedLib.h, ein Compiler ist dafür nicht nötig."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
HEADER = os.path.join(ROOT, "libraries", "MobaLedLib", "src", "MobaLedLib.h")


def macros():
    """Alle #define mit Parametern als Liste (Name, Parameter, Rumpf), Fortsetzungszeilen zusammengefasst."""
    with open(HEADER, encoding="utf-8", errors="replace") as f:
        text = re.sub(r"\\\r?\n", " ", f.read())
    text = re.sub(r"//[^\n]*|/\*.*?\*/", " ", text, flags=re.S)
    return [(m.group(1), [p.strip() for p in m.group(2).split(",")], m.group(3))
            for m in re.finditer(r"^[ \t]*#define[ \t]+(\w+)\(([^)]*)\)(.*)$", text, re.M)]


class ServoMacroTests(unittest.TestCase):
    def test_servo_time_is_used(self):
        servos = [m for m in macros() if re.fullmatch(r"Servo[2-5]", m[0])]
        self.assertEqual(sorted(m[0] for m in servos), ["Servo2", "Servo3", "Servo4", "Servo5"])
        for name, params, body in servos:
            with self.subTest(macro=name):
                self.assertIn("ServoT", params)
                # nach dem Präprozessor steht die Zeit hinter Enable, LEDs, Val0, Val1, Off, Mode
                self.assertRegex(body, r"SI_LocalVar,1,0,255,0,0,\s*ServoT\s*,")


class PtrCreateTests(unittest.TestCase):
    def test_ptr_create_calls_existing_macro(self):
        all_macros = macros()
        names = {m[0] for m in all_macros}
        creates = [m for m in all_macros if m[0] == "MobaLedLibPtr_Create"]
        self.assertEqual(len(creates), 4)  # je ein Zweig für Status speichern und externe Befehle
        for _, _, body in creates:
            for called in re.findall(r"\b(MobaLedLib\w*)\s*\(", body):
                if called != "MobaLedLib_C":  # Klasse, kein Makro
                    self.assertTrue(called in names, called + " ist nicht definiert")


if __name__ == "__main__":
    unittest.main()
