# Datei-Version: 1.00 (2026-12-21) - test_geraete_auswahl.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraete_auswahl.py
# Path:           test_geraete_auswahl.py
# Version:        1.00
# Last Update:    2026-12-21
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-21  Neu: die eine generische Regel der Geräteauswahl (web_device_rules): Gruppe des key (a), Unbekannte Ports anzeigen (b), gespeicherter Anschluss (c), allowIdentityChange, allowDeviceKeyChange
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_geraete_auswahl.py
Prüft web_device_rules.build_spec und evaluate_port mit den echten devices aus csv/Lichtmaschinen_prop.json und den echten Regeln der Hardware.
Nicht geprüft: die Oberfläche (siehe test_hardware_dialog.py, test_hardware_type.py, test_pico_device_dialog.py)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from _web import web_device_rules as DS  # noqa: E402
from _web import web_startpage as SP  # noqa: E402

DEVICES = SP.load_devices(ROOT)
LM = {"kind": "nano", "type": "LICHTMASCHINE"}
LM_ESP = {"platform": "ESP32", "ver": "1"}                                              # LichtMaschine am ESP32 (Antwort ohne type)


def port(dev, hw_set, info=None, usb_group=""):
    return {"dev": dev, "usb_group": usb_group, "sets": {hw_set} if hw_set else set(), "info": info}


def ev(spec, p, show=False):
    return DS.evaluate_port(spec, p, show, hardware_of=SP.hardware_platform_of)


class GroupOfTheKeyTests(unittest.TestCase):  # Regel a.)
    def test_spec_from_devices(self):
        s = DS.build_spec("ZZA", DEVICES, extra_identities=("ZUGZIELANZEIGER",))
        self.assertEqual((s.hardware, s.group, s.is_lichtmaschine, sorted(s.identities)), ("ESP32", "ZZA", False, ["ZUGZIELANZEIGER", "ZZA"]))
        self.assertEqual(s.name, "Zugzielanzeiger")                                     # Name fuer die Sicherheitsabfrage
        s = DS.build_spec("MoLLi", DEVICES)
        self.assertEqual(s.name, "LichtMaschine MoLLi")
        self.assertEqual((s.hardware, s.group, s.is_lichtmaschine), ("PICO", "Pico", True))
        s = DS.build_spec("Pico", DEVICES)                                              # kein key: die Gruppe nennt die Hardware
        self.assertEqual((s.hardware, s.group), ("PICO", "Pico"))

    def test_matching_rule_and_identity_unknown_or_equal_is_listed_in_the_group(self):
        s = DS.build_spec("Pro", DEVICES)
        for info in (None, {"platform": "ESP32", "ver": "1"}, {"platform": "ESP32S3", "type": "LICHTMASCHINE"}):
            r = ev(s, port("COM4", "esp32", info))
            self.assertEqual((r["visible"], r["typ"], r["sel"], r["confirm"]), (True, "Pro", True, False), info)

    def test_other_identity_same_hardware_is_other_device_with_confirmation(self):
        s = DS.build_spec("ZZA", DEVICES, extra_identities=("ZUGZIELANZEIGER",))
        r = ev(s, port("COM4", "esp32", LM_ESP))                                        # LichtMaschine auf einem ESP32
        self.assertEqual((r["visible"], r["typ"], r["sel"], r["confirm"]), (True, "Servo", True, True))
        r = ev(s, port("COM4", "esp32", {"kind": "own", "type": "ZUGZIELANZEIGER", "platform": "ZZA"}))
        self.assertEqual((r["typ"], r["sel"], r["confirm"]), ("ZZA", True, False))

    def test_identity_change_not_allowed_locks_the_other_device(self):
        s = DS.build_spec("ZZA", DEVICES, allow_identity_change=False)
        r = ev(s, port("COM4", "esp32", LM_ESP))
        self.assertEqual((r["visible"], r["typ"], r["sel"], r["confirm"]), (True, "Servo", False, False))

    def test_confirmation_can_be_switched_off(self):                                    # Firmware-Installation des Pico
        s = DS.build_spec("Pico", DEVICES, confirm_identity_change=False)
        r = ev(s, port("COM6", "pico", {"kind": "servo", "type": "PICOSERVO", "platform": "MLL512V1"}))
        self.assertEqual((r["typ"], r["sel"], r["confirm"]), ("Servo", True, False))

    def test_other_hardware_is_not_offered_without_unknown_ports(self):
        s = DS.build_spec("Pro", DEVICES)
        for p in (port("COM3", "am328"), port("COM5", "pico"), port("COM6", "pico", {"kind": "other", "type": "PICOSERVO", "platform": "MLL512V1"})):
            self.assertFalse(ev(s, p)["visible"], p)
        self.assertFalse(ev(s, port("COM12", ""))["visible"])                            # ohne Regel


class UnknownPortsTests(unittest.TestCase):  # Regel b.)
    def test_other_hardware_in_its_group_and_ports_without_rule_in_unknown(self):
        s = DS.build_spec("Pro", DEVICES)
        r = ev(s, port("COM3", "am328"), show=True)
        self.assertEqual((r["visible"], r["typ"]), (True, "Classic"))
        r = ev(s, port("COM5", "pico"), show=True)
        self.assertEqual((r["visible"], r["typ"]), (True, "Pico"))
        r = ev(s, port("COM6", "pico", {"kind": "other", "type": "PICOSERVO", "platform": "MLL512V1"}), show=True)
        self.assertEqual((r["typ"], r["sel"]), ("Servo", False))                         # kein LichtMaschinen-Typ: gesperrt, auch mit allowDeviceKeyChange
        r = ev(s, port("COM12", ""), show=True)
        self.assertEqual((r["visible"], r["typ"], r["sel"], r["hardware"]), (True, "unbekannt", True, ""))

    def test_device_key_change_only_for_lichtmaschinen(self):
        s = DS.build_spec("Pro", DEVICES, allow_key_change=True)
        r = ev(s, port("COM5", "pico", {"platform": "PICO", "ver": "1"}), show=True)     # eine LichtMaschine anderer Hardware
        self.assertEqual((r["typ"], r["sel"], r["rekey"]), ("Pico", True, True))
        r = ev(s, port("COM3", "am328"), show=True)                                      # noch keine Antwort: Plattform ist bekannt
        self.assertEqual((r["sel"], r["rekey"]), (True, True))
        r = ev(s, port("COM6", "pico", {"kind": "other", "type": "PICOSERVO", "platform": "MLL512V1"}), show=True)
        self.assertEqual((r["sel"], r["rekey"]), (False, False))                         # anderes MobaLedLib Gerät: gesperrt
        s = DS.build_spec("ZZA", DEVICES, allow_key_change=True)                         # nur bei LichtMaschinen
        r = ev(s, port("COM5", "pico", {"platform": "PICO"}), show=True)
        self.assertEqual((r["sel"], r["rekey"]), (False, False))
        s = DS.build_spec("Pro", DEVICES, allow_key_change=False)
        self.assertFalse(ev(s, port("COM5", "pico"), show=True)["sel"])

    def test_same_hardware_without_the_cpu_type_of_the_key(self):                        # Nano beim Uno
        s = DS.build_spec("Uno", DEVICES, sets={"uno"})
        r = ev(s, port("COM3", "am328"))
        self.assertFalse(r["visible"])
        r = ev(s, port("COM3", "am328"), show=True)
        self.assertEqual((r["visible"], r["typ"]), (True, "unbekannt"))


class StoredPortTests(unittest.TestCase):  # Regel c.)
    def test_stored_port_is_exempt_from_the_rules(self):
        s = DS.build_spec("Pro", DEVICES, stored_port="COM12")
        r = ev(s, port("COM12", ""))                                                     # keine Regel erkennt ihn, kein Kontrollkaestchen
        self.assertEqual((r["visible"], r["typ"], r["sel"]), (True, "Pro", True))        # gilt als gültiges Board
        s = DS.build_spec("Uno", DEVICES, sets={"uno"}, stored_port="COM3")
        self.assertEqual(ev(s, port("COM3", "am328"))["typ"], "Classic")  # CPU-Typ stimmt nicht, trotzdem in der Gruppe des key

    def test_stored_port_of_other_hardware_stays_listed(self):
        s = DS.build_spec("Pro", DEVICES, stored_port="COM5")
        r = ev(s, port("COM5", "pico"))
        self.assertTrue(r["visible"])
        self.assertFalse(r["sel"])                                                       # ohne allowDeviceKeyChange gesperrt

    def test_stored_port_with_other_identity_is_an_other_device(self):
        s = DS.build_spec("ZZA", DEVICES, stored_port="COM4")
        self.assertEqual(ev(s, port("COM4", "esp32", LM_ESP))["typ"], "Servo")


class HardwareTests(unittest.TestCase):
    def test_hardware_from_answer_rules_or_usb_group(self):
        self.assertEqual(DS.port_hardware(port("C", "", {"kind": "nano"})), "AM328")
        self.assertEqual(DS.port_hardware(port("C", "esp32", {"platform": "ESP32S3"}), SP.hardware_platform_of), "ESP32")
        self.assertEqual(DS.port_hardware(port("C", "", {"kind": "other", "type": "PICOSERVO", "platform": "MLL512V1"}), SP.hardware_platform_of), "PICO")
        self.assertEqual(DS.port_hardware(port("C", "uno")), "AM328")
        self.assertEqual(DS.port_hardware(port("C", "", usb_group="Pro")), "ESP32")
        self.assertEqual(DS.port_hardware(port("C", "")), "")


if __name__ == "__main__":
    unittest.main()
