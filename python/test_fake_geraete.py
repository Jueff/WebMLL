# Datei-Version: 1.05 (2026-12-31) - test_fake_geraete.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fake_geraete.py
# Path:           test_fake_geraete.py
# Version:        1.05
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.05  2026-12-31  Issue 535, 6.7: rechter Arduino DCC 1.63. Zeilen mit '# v1.05'
#   1.04  2026-12-31  Issue 539 (N10.1, N10.2): eigene Prüfungen der Konfiguration, Zustand ohne Konfiguration, '~' mitten in der Zeile und ohne Zeilenende
#   1.03  2026-12-30  Farbtest, DCC, Rückmeldung, rechter Arduino, Anschlussfehler, RTS-Reset und Pico-Neustart; nach '#?' folgt '#X' wie bei webMLL, ein zweites Öffnen wird abgelehnt
#   1.02  2026-12-29  ESP32: Partitionstabelle im Flash und Lesen mit esptool (READ_FLASH)
#   1.01  2026-12-28  Kennung id= der LichtMaschine Pro (Issue 288)
#   1.00  2026-12-28  Neu: Verbinden, Identifikation und Hochladen mit den Fake-Geräten (fake_geraete.py, fake_start.py)
# ----------------------------------------------------------------------------------------------
"""Nano (STK500 und LEDs_AutoProg), ESP32, ESP32-S3 und Pico: es laufen die echten Funktionen von M07 und M07_COM_Port_New und der echte esptool, nur der Anschluss ist
nachgebildet. Keine Hardware. Die Geräte, Firmwarestände und Störungen prüft test_fake_firmware.py."""
import re
import contextlib
import hashlib
import io
import json
import os
import socket
import struct
import sys
import threading  # v1.03
import zlib
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import serial  # noqa: E402

import fake_firmware as FF  # noqa: E402
import fake_geraete as FG  # noqa: E402
import fake_start as FS  # noqa: E402
import headless.headless_right_arduino as RA  # noqa: E402  # v1.03
import serial_transport as ST  # noqa: E402  # v1.03
import headless.headless_dyn_config as DC  # noqa: E402
import proggen.M02_Public as M02  # noqa: E402
import proggen.M07_COM_Port as M07  # noqa: E402
import proggen.M07_COM_Port_New as N  # noqa: E402
import mlpyproggen.Prog_Generator as PG  # noqa: E402


class FakeAnschluss(unittest.TestCase):
    """Gemeinsamer Aufbau: ein Fake-Bus statt pyserial, Bootloader-Pruefung eingeschaltet."""

    def setUp(self):
        self.bus = FG.FakeBus()
        for name, value in ((serial, "Serial"),):
            patcher = mock.patch.object(name, value, new=lambda *a, **k: self.bus.make_port(*a, **k))
            patcher.start()
            self.addCleanup(patcher.stop)
        # ohne geoeffnete Excel-Arbeitsmappe fehlt der Controller: die Erkennung braucht nur das Attribut arduino
        patcher = mock.patch.object(PG, "global_controller", new=types.SimpleNamespace(arduino=None))
        patcher.start()
        self.addCleanup(patcher.stop)

    def warte_bis_anwendung(self):
        """Nach einem Reset bietet der Nano den Bootloader kurz an; erst danach antwortet er als LEDs_AutoProg."""
        time.sleep(FG.BOOT_WINDOW + 0.1)


class FakeGeraetSelbsttest(unittest.TestCase):
    """Prueft das Fake selbst: die Antworten muessen dem entsprechen, was webMLL erwartet."""

    def test_stk_sync_nur_bei_richtiger_baudrate(self):
        dev = FG.FakeDevice("nano_old")
        dev.receive(b"\x30\x20", 115200)
        self.assertEqual(bytes(dev.rx), b"")  # alter Bootloader nur bei 57600
        time.sleep(FG.BOOT_WINDOW + 0.1)
        dev.receive(b"\x30\x20", 57600)
        self.assertEqual(bytes(dev.rx), b"LEDs_AutoProg Ver 3: AM328(DA:O) 3.6.0 16.12.26 10:00\r\n")  # nach dem Fenster: Bootmeldung der Anwendung, kein Sync mehr

    def test_stk_antworten_im_fenster(self):
        dev = FG.FakeDevice("nano_new")
        dev.receive(b"\x30\x20", 115200)
        self.assertEqual(bytes(dev.rx), b"\x14\x10")
        dev.rx.clear()
        dev.receive(b"\x41\x81\x20", 115200)
        self.assertEqual(bytes(dev.rx), b"\x14\x06\x10")
        dev.rx.clear()
        dev.receive(b"\x75\x20", 115200)
        self.assertEqual(bytes(dev.rx), b"\x14\x1e\x95\x0f\x10")

    def test_mll_antworten(self):
        dev = FG.FakeDevice("esp32")
        dev.rx.clear()  # die Boot-ROM-Zeile nach dem Einschalten nicht mitzaehlen
        dev.receive(b"~MLLINFO\n", 115200)
        self.assertEqual(bytes(dev.rx), b"~MLLINFO type=LICHTMASCHINE platform=PRO hw=ESP32 ver=6.78 id=240AC4000001\r\n")
        dev.rx.clear()
        dev.receive(b"~MLLIDENT 1\n", 115200)
        self.assertEqual(bytes(dev.rx), b"")

    def test_stumm_antwortet_nie(self):
        dev = FG.FakeDevice("silent")
        dev.receive(b"~MLLINFO\n~MLLCFG INFO\n", 115200)
        self.assertEqual(bytes(dev.rx), b"")


class NanoIdentifikation(FakeAnschluss):

    def test_alter_bootloader_57600(self):
        self.bus.add("COM7", "nano_old")
        self.assertEqual(M07.Get_Arduino_Baudrate("COM7", 115200, 0, ""), 57600)
        self.assertEqual(N.Query_Nano_Bootloader("COM7"), M02.BOARD_NANO_OLD)

    def test_neuer_bootloader_115200(self):
        self.bus.add("COM7", "nano_new")
        self.assertEqual(M07.Get_Arduino_Baudrate("COM7", 115200, 0, ""), 115200)
        self.assertEqual(N.Query_Nano_Bootloader("COM7"), M02.BOARD_NANO_NEW)

    def test_full_memory_optiboot_108_1(self):
        self.bus.add("COM7", "nano_full")
        self.assertEqual(N.Query_Nano_Bootloader("COM7"), M02.BOARD_NANO_FULL)

    def test_kein_geraet_ergibt_nichts(self):
        self.assertIsNone(N.Query_Nano_Bootloader("COM7"))
        self.assertIsNone(N.Query_Nano_Info("COM7", Timeout=0.3))


class NanoVerbinden(FakeAnschluss):

    def test_startmeldung_nach_dem_reset(self):
        self.bus.add("COM7", "nano_new")
        N.Query_Nano_Bootloader("COM7")  # Reset per DTR, danach Bootloader
        self.warte_bis_anwendung()
        info = N.Query_Nano_Info("COM7", Timeout=1.5)
        self.assertIsNotNone(info)
        self.assertEqual(info["board"].split("(")[0], "AM328")
        self.assertEqual(info["ver"], "3.6.0")

    def test_startmeldung_bei_altem_bootloader(self):
        self.bus.add("COM7", "nano_old")
        N.Query_Nano_Bootloader("COM7")
        self.warte_bis_anwendung()
        info = N.Query_Nano_Info("COM7", Timeout=1.5)
        self.assertEqual(info["ver"], "3.6.0")


class EspUndPico(FakeAnschluss):

    def test_esp32_identitaet(self):
        self.bus.add("COM25", "esp32")
        cfg, fw = N.Query_Info("COM25", "esp32", 1.5)
        self.assertIsNotNone(cfg)
        self.assertEqual(cfg["proto"], "2")
        self.assertEqual(fw["type"], "LICHTMASCHINE")
        self.assertIn(fw["platform"], ("PRO", "ESP32"))  # neuere webMLL-Stände setzen platform nach hw= ein
        self.assertEqual(fw["ver"], "6.78")

    def test_esp32s3_identitaet(self):
        self.bus.add("COM25", "esp32s3")
        cfg, fw = N.Query_Info("COM25", "esp32", 1.5)
        self.assertIn(fw["platform"], ("PRO", "ESP32S3"))

    def test_pico_identitaet(self):
        self.bus.add("COM9", "pico")
        cfg, fw = N.Query_Info("COM9", "pico", 1.5)
        self.assertEqual(fw["platform"], "PICO")
        self.assertIsNotNone(cfg)

    def test_esp32_ohne_konfiguration_bleibt_erkannt(self):
        self.bus.add("COM25", "esp32_no_cfg")
        cfg, fw = N.Query_Info("COM25", "esp32", 1.5)
        self.assertIsNone(cfg)  # MLLERR: keine dynamische Konfiguration
        self.assertIn(fw["platform"], ("PRO", "ESP32"))

    def test_boot_zeile_stoert_nicht(self):
        dev = self.bus.add("COM25", "esp32")
        dev.reset()  # Boot-ROM-Zeile 'rst:...' liegt schon im Puffer
        cfg, fw = N.Query_Info("COM25", "esp32", 1.5)
        self.assertIn(fw["platform"], ("PRO", "ESP32"))

    def test_stummes_geraet_ergibt_nichts(self):
        self.bus.add("COM9", "silent")
        self.assertEqual(N.Query_Info("COM9", "pico", 0.6), (None, None))


class StkProgrammierung(unittest.TestCase):
    """Die Programmierbefehle des Fake (ohne avrdude): Seite schreiben, Seite lesen, Signatur."""

    def test_seite_schreiben_und_lesen(self):
        dev = FG.FakeDevice("nano_new")
        dev.receive(b"\x30\x20", 115200)
        dev.rx.clear()
        dev.receive(b"\x50\x20", 115200)                        # ENTER_PROGMODE
        dev.receive(b"\x55\x00\x00\x20", 115200)                # LOAD_ADDRESS 0
        self.assertEqual(bytes(dev.rx), b"\x14\x10\x14\x10")
        dev.rx.clear()
        dev.receive(b"\x64\x00\x04F\x01\x02\x03\x04\x20", 115200)  # PROG_PAGE, 4 Bytes Flash
        self.assertEqual(bytes(dev.rx), b"\x14\x10")
        self.assertEqual(bytes(dev.flash[:4]), b"\x01\x02\x03\x04")
        dev.rx.clear()
        dev.receive(b"\x55\x00\x00\x20", 115200)
        dev.receive(b"\x74\x00\x04F\x20", 115200)               # READ_PAGE
        self.assertEqual(bytes(dev.rx), b"\x14\x10\x14\x01\x02\x03\x04\x10")

    def test_signatur_per_universal(self):
        dev = FG.FakeDevice("nano_new")
        dev.receive(b"\x30\x20", 115200)
        dev.rx.clear()
        dev.receive(b"\x56\x30\x00\x01\x00\x20", 115200)  # Index 1 im dritten Byte nach dem Befehl
        self.assertEqual(bytes(dev.rx), b"\x14\x95\x10")

    def test_teilbefehl_wartet_auf_rest(self):
        dev = FG.FakeDevice("nano_new")
        dev.receive(b"\x30\x20", 115200)
        dev.rx.clear()
        dev.receive(b"\x64\x00\x04F\x01\x02", 115200)           # Befehl unvollstaendig
        self.assertEqual(bytes(dev.rx), b"")
        dev.receive(b"\x03\x04\x20", 115200)
        self.assertEqual(bytes(dev.rx), b"\x14\x10")

    def test_jeder_verkehr_verlaengert_das_bootloader_fenster(self):
        # wie optiboot: solange Befehle kommen, bleibt der Bootloader da (avrdude synct mehrmals)
        dev = FG.FakeDevice("nano_new")
        dev.receive(b"\x30\x20", 115200)
        time.sleep(FG.BOOT_WINDOW * 0.6)
        dev.receive(b"\x30\x20", 115200)
        time.sleep(FG.BOOT_WINDOW * 0.6)
        self.assertTrue(dev.in_bootloader())  # das erste Fenster waere abgelaufen, das zweite gilt noch
        dev.rx.clear()
        dev.receive(b"\x30\x20", 115200)
        self.assertEqual(bytes(dev.rx), b"\x14\x10")

    def test_leave_startet_die_anwendung(self):
        dev = FG.FakeDevice("nano_new")
        dev.receive(b"\x30\x20\x50\x20", 115200)
        self.assertTrue(dev.in_bootloader())
        dev.receive(b"\x51\x20", 115200)                         # LEAVE_PROGMODE
        self.assertFalse(dev.in_bootloader())


class LernTest(unittest.TestCase):
    """Grundlage der Tests mit learn: eigene Uhr, Hinweise des Fake in einer Liste."""

    def setUp(self):
        self.zeit = 1000.0
        self.hinweise = []

    def fake(self, art, learn=True, **kwargs):
        dev = FG.FakeDevice(art, clock=lambda: self.zeit, learn=learn, **kwargs)
        dev.melden = self.hinweise.append
        return dev

    def nach(self, dev, sekunden):
        """Was das Geraet nach dieser Zeit gesendet hat."""
        self.zeit += sekunden + 0.1
        dev.takt()
        return dev.nimm()

    def frage(self, dev, befehl):
        dev.receive(befehl + b"\n", 115200)
        antwort = dev.nimm()
        if befehl == b"#?":                        # wie webMLL: den Farbmodus wieder verlassen  # v1.03
            dev.receive(b"#X\n", 115200)           # v1.03
            dev.nimm()                             # v1.03
        return antwort


class MeldungAusDemUpload(LernTest):
    """Mit learn meldet sich ein Nano nach dem Upload wie das hochgeladene Programm."""

    MELDUNG = b"LEDs_AutoProg Ver 3: AM328 3.6.1 27.12.26 23:48"
    LIEST_FUSE = b"\x80\x93\x57\x00\x84\x91"      # sts SPMCSR, r24; lpm r24, Z (boot_lock_fuse_bits_get)
    # DCC_INFO = b"~MLLINFO type=DCC_INTERFACE platform=Classic ver=1.62\n"  # v1.04 (entfallen)
    DCC_INFO = b"~MLLINFO type=DCC_INTERFACE platform=Classic ver=1.63\n"  # v1.05

    def geraet(self, stand="V0", art="nano_old", learn=True, **kwargs):
        return self.fake(art, learn, stand=stand, **kwargs)

    def nach_reset(self, dev):
        """Reset und warten, bis die Anwendung laeuft: was sie beim Start sendet."""
        dev.reset()
        dev.nimm()
        return self.nach(dev, FG.BOOT_WINDOW)

    def hochladen(self, dev, programm):
        """Wie avrdude: Seiten zu 128 Bytes schreiben, danach Programmiermodus verlassen."""
        dev.reset()
        dev.receive(b"\x30\x20\x50\x20", dev.speed)
        for start in range(0, len(programm), 128):
            seite = programm[start:start + 128]
            dev.receive(b"\x55" + struct.pack("<H", start // 2) + b"\x20", dev.speed)
            dev.receive(b"\x64" + struct.pack(">H", len(seite)) + b"F" + seite + b"\x20", dev.speed)
        self.assertEqual(dev.nimm().replace(b"\x14\x10", b""), b"")      # nur Bestaetigungen
        dev.receive(b"\x51\x20", dev.speed)
        self.assertEqual(dev.nimm(), b"\x14\x10")

    def lm(self, leds=b"\0,20,1\0", fuse=b""):
        return b"\x0c\x94" * 50 + b"\0" + self.MELDUNG + leds + b"\x12\x34" * 40 + fuse + b"\0\0"

    def test_vor_dem_upload_antwortet_v0_wie_bisher(self):
        dev = self.geraet()
        self.assertIn(b"LEDs_AutoProg Ver 1: Ver_3.1.0", self.nach_reset(dev))
        self.assertEqual(self.frage(dev, b"#?"), b"")

    def test_meldungen_kommen_nach_dem_upload_aus_dem_programm(self):
        dev = self.geraet()
        self.hochladen(dev, self.lm())
        for _ in range(2):                                             # bleibt auch bei weiteren Resets
            self.assertEqual(self.nach_reset(dev), self.MELDUNG + b"\r\n")
            self.assertEqual(self.frage(dev, b"#?"), b"#?" + self.MELDUNG + b",20,1\r\n")
        self.assertEqual(self.frage(dev, b"~MLLINFO"), b"")
        self.assertEqual(len(self.hinweise), 1)

    def test_die_anwendung_startet_gleich_nach_dem_upload(self):
        dev = self.geraet()
        self.hochladen(dev, self.lm())
        dev.takt()
        self.assertEqual(dev.nimm(), self.MELDUNG + b"\r\n")

    def test_kennung_des_bootloaders_nur_wenn_das_programm_das_fuse_liest(self):
        for art, kennung in (("nano_old", b"AM328(DA:O)"), ("nano_new", b"AM328(DA:N)"), ("nano_full", b"AM328(DE)"), ("uno", b"AM328(DE)")):
            dev = self.geraet(art=art)
            self.hochladen(dev, self.lm(fuse=self.LIEST_FUSE))
            self.assertEqual(self.nach_reset(dev), self.MELDUNG.replace(b"AM328", kennung) + b"\r\n")

    def test_ohne_leds_je_kanal_bleibt_die_abfrage_ohne_antwort(self):
        dev = self.geraet()
        self.hochladen(dev, self.lm(leds=b"\0"))
        self.assertEqual(self.nach_reset(dev), self.MELDUNG + b"\r\n")
        self.assertEqual(self.frage(dev, b"#?"), b"")

    def test_zweiter_kuerzerer_upload_ersetzt_die_meldung(self):
        dev = self.geraet()
        self.hochladen(dev, b"\0" * 1000 + self.lm())
        self.nach_reset(dev)
        # self.hochladen(dev, b"\0\nDCC_Rail_Decoder Serial Version 1.62\n\0" + self.DCC_INFO + b"\0")   # die alte Meldung steht noch weiter hinten im Flash  # v1.04 (entfallen)
        self.hochladen(dev, b"\0\nDCC_Rail_Decoder Serial Version 1.63\n\0" + self.DCC_INFO + b"\0")   # die alte Meldung steht noch weiter hinten im Flash  # v1.05
        self.assertIn(self.MELDUNG, bytes(dev.flash))
        # self.assertEqual(self.nach_reset(dev), b"\nDCC_Rail_Decoder Serial Version 1.62\n")  # v1.04 (entfallen)
        self.assertEqual(self.nach_reset(dev), b"\nDCC_Rail_Decoder Serial Version 1.63\n")  # v1.05
        self.assertEqual(self.frage(dev, b"#?"), self.DCC_INFO)
        self.assertEqual(self.frage(dev, b"~MLLINFO"), self.DCC_INFO)

    def test_unbekanntes_programm_aendert_nichts(self):
        dev = self.geraet()
        self.hochladen(dev, b"\0Blink 1.0\0")
        self.assertIn(b"LEDs_AutoProg Ver 1:", self.nach_reset(dev))
        self.assertIn("keine bekannte Startmeldung", self.hinweise[0])

    def test_gilt_fuer_jeden_stand(self):
        for stand in FF.STAENDE:
            dev = self.geraet(stand)
            self.assertNotIn(self.MELDUNG, self.nach_reset(dev))
            self.hochladen(dev, self.lm())
            self.assertEqual(self.nach_reset(dev), self.MELDUNG + b"\r\n")
            self.assertEqual(self.frage(dev, b"#?"), b"#?" + self.MELDUNG + b",20,1\r\n")

    def test_ohne_learn_aendert_ein_upload_nichts(self):
        for stand in FF.STAENDE:
            dev = self.geraet(stand, learn=False)
            vorher = self.nach_reset(dev), self.frage(dev, b"#?")
            self.hochladen(dev, self.lm())
            self.assertEqual((self.nach_reset(dev), self.frage(dev, b"#?")), vorher)
        self.assertEqual(self.hinweise, [])

    def test_learn_nur_wo_es_etwas_zu_lernen_gibt(self):
        for art, fw, stand in (("silent", FF.LM, None), ("uno", "TINYUNIPROG", None), ("pico", FF.LM, "V0"), ("pico", "PICOSERVO", None)):
            with self.assertRaises(ValueError):
                FG.FakeDevice(art, fw=fw, stand=stand, learn=True)

    def test_stoerung_wirkt_auch_nach_dem_upload(self):
        dev = self.geraet(stoerungen=["no_start_message"])
        self.hochladen(dev, self.lm())
        self.assertEqual(self.nach_reset(dev), self.MELDUNG + b"\r\n")
        self.assertEqual(self.frage(dev, b"#?"), b"")

    def test_mitgelieferte_firmware_des_rechten_arduino(self):
        ordner = os.path.join(os.path.dirname(os.path.abspath(__file__)), "libraries", "MobaLedLib", "firmware")
        for datei, name in (("23_A.DCC_Interface.hex", b"DCC_Rail_Decoder"), ("23_A.Selectrix_Interface.hex", b"Selectrix_Interface"), ("23_A.LNet_Interface.hex", b"LNet_Decoder")):
            programm = bytearray(b"\xff" * FG.FLASH_SIZE)
            with open(os.path.join(ordner, datei), encoding="ascii") as f:
                for satz in (bytes.fromhex(zeile.strip()[1:]) for zeile in f):
                    if satz[3] == 0:                                   # Datensatz: Laenge, Adresse, Typ, Daten, Pruefsumme
                        start = satz[1] << 8 | satz[2]
                        programm[start:start + satz[0]] = satz[4:4 + satz[0]]
            dev = self.geraet()
            self.hochladen(dev, bytes(programm))
            self.assertRegex(self.nach_reset(dev), rb"^\n" + name + rb"[ \w]* \d\.\d+\n( ?Init Done\n)?$")


def _esp_rahmen(op, data=b"", chk=0):
    """Anfrage an den ROM-Bootloader: SLIP-Rahmen mit Kopf (Richtung 0, Befehl, Groesse, Pruefsumme)."""
    kopf = bytes([0x00, op]) + struct.pack("<H", len(data)) + struct.pack("<I", chk)
    return b"\xc0" + FG._slip_encode(kopf + data) + b"\xc0"


def _esp_antworten(dev):
    """Antworten aus dem Fake lesen: Liste aus (Befehl, Wert, Inhalt)."""
    roh = bytes(dev.rx)
    dev.rx.clear()
    result = []
    for teil in roh.split(b"\xc0"):
        if not teil:
            continue
        f = FG._slip_decode(teil)
        op = f[1]
        groesse = f[2] | (f[3] << 8)
        wert = struct.unpack("<I", bytes(f[4:8]))[0]
        result.append((op, wert, bytes(f[8:8 + groesse])))
    return result


class EspRomProtokoll(unittest.TestCase):
    """Das Fake spricht den ROM-Bootloader wie esptool (ohne esptool)."""

    def test_sync_und_chip_erkennung(self):
        dev = FG.FakeDevice("esp32")
        dev.rx.clear()
        dev.receive(_esp_rahmen(0x08, b"\x07\x07\x12\x20" + b"\x55" * 32), 115200)
        self.assertEqual(_esp_antworten(dev), [(0x08, 1, b"\x00\x00\x00\x00")] * 8)  # acht Antworten auf SYNC; Wert ungleich 0 wie das ROM (0 hiesse 'Stub laeuft')
        dev.receive(_esp_rahmen(0x0A, struct.pack("<I", 0x40001000)), 115200)
        self.assertEqual(_esp_antworten(dev), [(0x0A, 0x00F01D83, b"\x00\x00\x00\x00")])

    def test_chip_erkennung_s3(self):
        dev = FG.FakeDevice("esp32s3")
        dev.rx.clear()  # die Boot-ROM-Zeile 'rst:...' nach dem Einschalten nicht mitzaehlen
        dev.receive(_esp_rahmen(0x0A, struct.pack("<I", 0x40001000)), 115200)
        self.assertEqual(_esp_antworten(dev)[0][1], 0x00000009)

    def test_flash_schreiben_und_ende(self):
        dev = FG.FakeDevice("esp32")
        dev.rx.clear()
        daten = bytes(range(256)) * 8  # 2048 Bytes in zwei Bloecken zu 1024
        dev.receive(_esp_rahmen(0x02, struct.pack("<IIII", len(daten), 2, 1024, 0x1000)), 115200)
        self.assertEqual(_esp_antworten(dev)[0][2][:1], b"\x00")
        for seq in range(2):
            teil = daten[seq * 1024:(seq + 1) * 1024]
            kopf = struct.pack("<IIII", len(teil), seq, 0, 0)
            dev.receive(_esp_rahmen(0x03, kopf + teil, FG._esp_pruefsumme(teil)), 115200)
            self.assertEqual(_esp_antworten(dev)[0][2][:1], b"\x00")
        self.assertEqual(bytes(dev.esp_flash[0x1000:0x1000 + len(daten)]), daten)
        self.assertTrue(dev.esp_rom)
        dev.receive(_esp_rahmen(0x04, struct.pack("<I", 0)), 115200)  # FLASH_END, Wert 0: Anwendung starten
        _esp_antworten(dev)
        self.assertFalse(dev.esp_rom)

    def test_falsche_pruefsumme_wird_gemeldet(self):
        dev = FG.FakeDevice("esp32")
        dev.receive(_esp_rahmen(0x02, struct.pack("<IIII", 4, 1, 1024, 0)), 115200)
        _esp_antworten(dev)
        teil = b"\x01\x02\x03\x04"
        dev.receive(_esp_rahmen(0x03, struct.pack("<IIII", 4, 0, 0, 0) + teil, 0x00), 115200)
        self.assertEqual(_esp_antworten(dev)[0][2][:2], b"\x01\x07")


class EsptoolDownload(unittest.TestCase):
    """Der echte esptool schreibt eine Datei ueber socket:// in das Fake-ESP32 (Flash-Download)."""

    def setUp(self):
        import tempfile
        import headless.headless_esp32_ota as OTA
        self.esptool = OTA.platformio_packages() / "tool-esptoolpy" / "esptool.py"
        if not self.esptool.is_file():
            self.skipTest("kein esptool.py im PlatformIO-Paket gefunden")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ordner = tmp.name

    def _download(self, baud, *schalter):
        """16 KB ab 0x1000 schreiben und im Flash des Fake vergleichen: (Geraet, Ausgabe von esptool)."""
        import subprocess
        dev = FG.FakeDevice("esp32")
        dev.rx.clear()  # beim Verbinden gibt es keinen Reset, also keine 'rst:'-Zeile vor der ersten Antwort
        bruecke = FG.TcpBruecke(dev)
        self.addCleanup(bruecke.schliessen)
        daten = bytes(range(256)) * 64
        ein = os.path.join(self.ordner, "app.bin")
        with open(ein, "wb") as f:
            f.write(daten)
        befehl = [sys.executable, str(self.esptool), "--chip", "esp32", "--port", "socket://127.0.0.1:%d" % bruecke.port, "--baud", str(baud),
                  "--before", "no_reset", "--after", "no_reset", *schalter, "write_flash", "0x1000", ein]
        ergebnis = subprocess.run(befehl, capture_output=True, timeout=120)
        text = (ergebnis.stdout + ergebnis.stderr).decode("utf-8", errors="replace")
        self.assertEqual(ergebnis.returncode, 0, text)
        self.assertEqual(bytes(dev.esp_flash[0x1000:0x1000 + len(daten)]), daten)
        return dev, text

    def test_download_ohne_stub(self):
        dev, _text = self._download(115200, "--no-stub")
        self.assertTrue(dev.esp_rom)  # --after no_reset: esptool laesst den Chip im Bootloader (FLASH_END ohne Neustart)

    def test_download_mit_stub(self):
        """Wie PlatformIO und die Chip-Pruefung von webMLL: esptool laedt den Stub und wartet auf dessen 'OHAI'."""
        self.assertIn("Stub running", self._download(460800)[1])

    def test_read_flash_mit_stub(self):
        """webMLL liest die Partitionstabelle mit read_flash (Stub, READ_FLASH 0xD2): der Inhalt muss dem Geschriebenen entsprechen."""
        import subprocess
        dev, _text = self._download(460800)
        bruecke = FG.TcpBruecke(dev)
        self.addCleanup(bruecke.schliessen)
        aus = os.path.join(self.ordner, "lese.bin")
        befehl = [sys.executable, str(self.esptool), "--chip", "esp32", "--port", "socket://127.0.0.1:%d" % bruecke.port, "--baud", "460800",
                  "--before", "no_reset", "--after", "no_reset", "read_flash", "0x1000", str(5000), aus]
        ergebnis = subprocess.run(befehl, capture_output=True, timeout=120)
        text = (ergebnis.stdout + ergebnis.stderr).decode("utf-8", errors="replace")
        self.assertEqual(ergebnis.returncode, 0, text)
        with open(aus, "rb") as f:
            gelesen = f.read()
        self.assertEqual(gelesen, bytes(dev.esp_flash[0x1000:0x1000 + 5000]))
        self.assertEqual(gelesen[:256], bytes(range(256)))

    def test_read_flash_ohne_stub_abgelehnt(self):
        """Das ROM kennt READ_FLASH nicht: esptool meldet einen Fehler statt Daten."""
        import subprocess
        dev = FG.FakeDevice("esp32")
        dev.rx.clear()
        bruecke = FG.TcpBruecke(dev)
        self.addCleanup(bruecke.schliessen)
        aus = os.path.join(self.ordner, "rom.bin")
        befehl = [sys.executable, str(self.esptool), "--chip", "esp32", "--port", "socket://127.0.0.1:%d" % bruecke.port, "--baud", "115200",
                  "--before", "no_reset", "--after", "no_reset", "--no-stub", "read_flash", "0x8000", "0xC00", aus]
        ergebnis = subprocess.run(befehl, capture_output=True, timeout=120)
        self.assertNotEqual(ergebnis.returncode, 0)
        self.assertFalse(os.path.isfile(aus) and os.path.getsize(aus) == 0xC00)

    def test_standard_partitionstabelle(self):
        """ESP32 liefert die Standard-Partitionstabelle (OTA: otadata, app0, app1); partitions=False: leerer Flash."""
        import headless.headless_esp32_ota as OTA
        tabelle = bytes(FG.FakeDevice("esp32").esp_flash[FG.ESP_PTABLE_OFFSET:FG.ESP_PTABLE_OFFSET + 0xC00])
        slots = OTA.ota_partitions(tabelle)
        self.assertEqual(len(slots), 3)
        self.assertEqual(slots[(1, 0)][:2], (0xE000, 0x2000))
        self.assertEqual(slots[(0, 0x10)][0], 0x10000)
        self.assertEqual(slots[(0, 0x11)][0], 0x150000)
        leer = FG.FakeDevice("esp32", partitions=False)
        self.assertEqual(OTA.ota_partitions(bytes(leer.esp_flash[FG.ESP_PTABLE_OFFSET:FG.ESP_PTABLE_OFFSET + 0xC00])), {})

    def test_partitionstabelle_wie_im_boardpaket(self):
        """Byte für Byte gleich mit der Tabelle, die das ESP32-Boardpaket aus default.csv erzeugt."""
        import subprocess
        import headless.headless_esp32_ota as OTA
        werkzeuge = OTA.platformio_packages() / "framework-arduinoespressif32" / "tools"
        if not (werkzeuge / "gen_esp32part.py").is_file():
            self.skipTest("kein ESP32-Boardpaket gefunden")
        aus = os.path.join(self.ordner, "partitions.bin")
        subprocess.run([sys.executable, str(werkzeuge / "gen_esp32part.py"), "-q", str(werkzeuge / "partitions" / "default.csv"), aus], check=True, capture_output=True, timeout=60)
        with open(aus, "rb") as f:
            self.assertEqual(FG.esp_partitionstabelle(), f.read())

    def test_abgebrochenes_lesen_stoert_danach_nicht(self):
        """Bricht esptool das Lesen des Flash ab (keine Bestätigungen), antwortet das Gerät nach dem Reset sofort wieder auf SYNC und auf ~MLLINFO."""
        def rahmen(op, daten):
            return b"\xc0" + FG._slip_encode(struct.pack("<BBHI", 0, op, len(daten), 0) + daten) + b"\xc0"
        for anfrage, antwort in ((rahmen(0x08, b"\x07\x07\x12\x20" + b"\x55" * 32), b"\xc0\x01\x08"), (b"~MLLINFO\n", b"~MLLINFO type=")):
            dev = FG.FakeDevice("esp32")
            dev.esp_rom = dev.esp_stub = True
            dev.receive(rahmen(0xD2, struct.pack("<IIII", 0x8000, 0xC00, 0x1000, 64)), 115200)
            dev.reset()
            dev.anlauf_bis = 0.0  # Anlauf nach dem Reset nicht abwarten
            dev.takt()
            dev.rx.clear()
            dev.receive(anfrage, 115200)
            dev.takt()
            self.assertIn(antwort, bytes(dev.rx))


class LernenMitSchnellemUpdate(LernTest):
    """ESP32 lernt Programm und Konfiguration, der Pico nur die Konfiguration."""

    SIG = "29a3ad0465bc492a"
    MELDUNG = "LEDs_AutoProg Ver 3: ESP32 3.6.1 28.12.26 10:00"
    INFO = b"\0MLLINFO\x006.95\0~MLLINFO type=LICHTMASCHINE platform=PRO hw=ESP32 ver=%s id=%s\0"
    SCHNELL = (b"\xe9\0\0" + SIG.encode() + b"\0~MLLCFG INFO proto=2 sig=%s cfg=%08lx valid=%d free=%lu\0" + INFO
               + b"0123456789abcdef\0,0\0LEDs_AutoProg: no configuration\0")
    KLASSISCH = b"\xe9\0" + INFO + b"#?\0" + MELDUNG.encode() + b"\0,30,5\0" + b"\x01\x02" * 4000 + b"\0,7\0"   # ',7' weit weg: passt nur zufaellig

    def geraet(self, art="esp32", **kwargs):
        dev = self.fake(art, **kwargs)
        dev.nimm()                                                     # die Meldungen beim Einschalten
        return dev

    def neustart(self, dev):
        return self.nach(dev, FG.ANLAUF)

    def frage(self, dev, befehl):
        return super().frage(dev, befehl).decode("ascii")

    def hochladen(self, dev, programm):
        """Wie esptool ohne Stub: SYNC, FLASH_BEGIN, FLASH_DATA; danach der Reset ueber RTS."""
        groesse = 0x400
        dev.receive(_esp_rahmen(0x08, b"\x07\x07\x12\x20" + b"\x55" * 32), 115200)
        teile = [programm[i:i + groesse].ljust(groesse, b"\xff") for i in range(0, len(programm), groesse)]
        dev.receive(_esp_rahmen(0x02, struct.pack("<IIII", len(teile) * groesse, len(teile), groesse, 0x10000)), 115200)
        for nr, teil in enumerate(teile):
            dev.receive(_esp_rahmen(0x03, struct.pack("<IIII", len(teil), nr, 0, 0) + teil, FG._esp_pruefsumme(teil)), 115200)
        self.assertTrue(all(inhalt[:2] == b"\0\0" for _, _, inhalt in _esp_antworten(dev)))
        dev.reset()
        return self.neustart(dev)

    def konfiguration(self, dev, sig=SIG, leds=",20,7"):
        params = DC.pack_params(dict(num_leds=27, channels=[20, 0x107], controllers=[[27, 0, 0, 20]], mainboard=[(2, 1, 0x105)], leds_per_channel=leds, start_msg=self.MELDUNG))
        datei = DC.pack_blob(b"\1\2\0", b"", b"", b"", b"", 10, sig, params)
        self.frage(dev, b"~MLLCFG BEGIN %d %08x" % (len(datei), DC.blob_crc(datei)))
        for pos in range(0, len(datei), 100):
            self.frage(dev, b"~MLLCFG DATA %d %s" % (pos, datei[pos:pos + 100].hex().encode()))
        return self.frage(dev, b"~MLLCFG END"), self.neustart(dev).decode("ascii")

    def test_esp32_mit_schnellem_update(self):
        for stand in FF.STAENDE:
            dev = self.geraet(stand=stand, sig="ALTALTALTALTALT1")
            self.assertIn(b"LEDs_AutoProg: no configuration\r\n", self.hochladen(dev, self.SCHNELL))
            self.assertEqual(self.frage(dev, b"~MLLINFO"), "~MLLINFO type=LICHTMASCHINE platform=PRO hw=ESP32 ver=6.95 id=240AC4000001\r\n")
            self.assertIn("sig=%s cfg=00000000 valid=0" % self.SIG, self.frage(dev, b"~MLLCFG INFO"))
            self.assertEqual(self.frage(dev, b"#?"), "#?LEDs_AutoProg: no configuration,0\r\n")
            antwort, start = self.konfiguration(dev)
            self.assertIn("~MLLCFG OK", antwort)
            self.assertIn(self.MELDUNG, start)
            self.assertEqual(self.frage(dev, b"#?"), "#?%s,20,7\r\n" % self.MELDUNG)

    def test_neues_programm_mit_anderer_signatur_verwirft_die_konfiguration(self):
        dev = self.geraet()
        self.hochladen(dev, self.SCHNELL)
        self.konfiguration(dev)
        self.hochladen(dev, self.SCHNELL)                              # gleiche Signatur: die Konfiguration bleibt
        self.assertIn(self.MELDUNG, self.frage(dev, b"#?"))
        self.hochladen(dev, self.SCHNELL.replace(self.SIG.encode(), b"00000000000000ff"))
        self.assertIn("no configuration", self.frage(dev, b"#?"))
        self.assertIn("MLLERR invalid", self.konfiguration(dev)[0])

    def test_esp32_ohne_schnelles_update(self):
        dev = self.geraet()
        self.assertIn(self.MELDUNG.encode(), self.hochladen(dev, self.KLASSISCH))
        self.assertEqual(self.frage(dev, b"#?"), "#?%s,30,5\r\n" % self.MELDUNG)
        self.assertEqual(self.frage(dev, b"~MLLCFG INFO"), "~MLLERR MLLCFG not supported\r\n")
        self.assertIn("ver=6.95", self.frage(dev, b"~MLLINFO"))

    def test_esp32_ohne_upload_bleibt_beim_stand(self):
        dev = self.geraet()
        dev.reset()
        self.assertIn(b"LEDs_AutoProg Ver 3: ESP32 3.6.0", self.neustart(dev))
        self.assertEqual(self.hinweise, [])

    def test_pico_lernt_die_konfiguration(self):
        dev = self.geraet("pico", sig=self.SIG)
        vorher = self.frage(dev, b"~MLLINFO")
        self.assertIn(self.MELDUNG, self.konfiguration(dev)[1])
        self.assertEqual(self.frage(dev, b"#?"), "#?%s,20,7\r\n" % self.MELDUNG)
        self.assertEqual(self.frage(dev, b"~MLLINFO"), vorher)         # das Programm selbst sieht das Fake nicht
        self.konfiguration(dev, leds=",1")
        self.assertIn(",1\r\n", self.frage(dev, b"#?"))

    def test_ohne_learn_aendert_die_konfiguration_nichts(self):
        dev = FG.FakeDevice("pico", clock=lambda: self.zeit, sig=self.SIG)
        dev.nimm()
        vorher = self.frage(dev, b"#?")
        self.assertIn("~MLLCFG OK", self.konfiguration(dev)[0])
        self.assertEqual(self.frage(dev, b"#?"), vorher)

    def test_unlesbare_konfiguration(self):
        datei = DC.pack_blob(b"\1", b"", b"", b"", b"", 10, self.SIG, DC.pack_params(dict(leds_per_channel=",1", start_msg="LEDs_AutoProg {x}")))
        self.assertEqual(FF.aus_konfiguration(datei)["start"], "#?LEDs_AutoProg {{x}},1")
        for kaputt in (b"", b"MLLC", datei[:-1], b"XXXX" + datei[4:], datei + b"\1", DC.pack_blob(b"\1", b"", b"", b"", b"", 10, self.SIG, b"\0" * 7)):
            self.assertIsNone(FF.aus_konfiguration(kaputt))


def _blob(sig):
    """Ladbare Konfigurationsdatei mit dieser Signatur im Kopf, 144 Bytes."""
    params = DC.pack_params(dict(leds_per_channel=",1", start_msg="LEDs_AutoProg"))  # v1.04
    return DC.pack_blob(bytes(144 - DC.BLOB_HEADER.size - len(params)), b"", b"", b"", b"", 0, sig, params)  # v1.04


class KonfigurationPruefung(unittest.TestCase):  # v1.04
    """Das Fake prüft die Konfiguration selbst (N10.1) und meldet ohne ladbare Konfiguration 'no configuration' (N10.2)."""

    SIG = "29a3ad0465bc492a"
    OHNE = "#?LEDs_AutoProg: no configuration,0\r\n"

    def geraet(self, **kwargs):
        self.zeit = 1000.0
        dev = FG.FakeDevice("esp32", clock=lambda: self.zeit, sig=self.SIG, **kwargs)
        dev.nimm()
        return dev

    def frage(self, dev, befehl, ende=b"\n"):
        dev.receive(befehl.encode("ascii") + ende, 115200)
        return dev.nimm().decode("ascii", errors="replace")

    def warte(self, dev, sekunden):
        self.zeit += sekunden
        dev.takt()
        return dev.nimm().decode("ascii", errors="replace")

    def uebertrage(self, dev, datei):
        self.frage(dev, "~MLLCFG BEGIN %d %08x" % (len(datei), zlib.crc32(datei)))
        for pos in range(0, len(datei), 100):
            self.frage(dev, "~MLLCFG DATA %d %s" % (pos, datei[pos:pos + 100].hex()))
        return self.frage(dev, "~MLLCFG END")

    def test_eigene_werte_wie_in_der_firmware(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "LEDs_AutoProg", "MLLDynConfig.h"), encoding="utf-8") as f:
            h = f.read()
        self.assertEqual(int(re.search(r"#define MLL_CFG_VERSION\s+(\d+)", h).group(1)), FG.CFG_VERSION)
        self.assertIn('mllStartMsgTxt = "%s"' % FG.OHNE_KONFIGURATION, h)

    def test_kaputter_kopf_wird_bei_end_abgelehnt(self):
        gut = _blob(self.SIG)
        dev = self.geraet()
        vorher = dev.cfg_store
        for name, datei in (("Kennung", b"XXXX" + gut[4:]), ("Version", gut[:4] + b"\x63" + gut[5:]), ("Summe der Längen", gut + b"\0")):
            self.assertIn("MLLERR invalid configuration data", self.uebertrage(dev, datei), name)
            self.assertEqual(dev.cfg_store, vorher, name)

    def test_kaputter_inhalt_wird_gespeichert_aber_nicht_geladen(self):
        gut = _blob(self.SIG)
        falsche_crc = gut[:-1] + bytes([gut[-1] ^ 1])
        kaputte_parameter = DC.pack_blob(b"\1", b"", b"", b"", b"", 0, self.SIG, b"\0" * 7)
        for name, datei in (("CRC", falsche_crc), ("Parameter", kaputte_parameter)):
            dev = self.geraet()
            self.assertIn("~MLLCFG OK", self.uebertrage(dev, datei), name)
            self.assertIn("no configuration", self.warte(dev, FG.ANLAUF), name)
            self.assertIn("cfg=00000000 valid=0", self.frage(dev, "~MLLCFG INFO"), name)

    def test_standard_hat_eine_gueltige_konfiguration(self):
        dev = self.geraet()
        self.assertIn("valid=1", self.frage(dev, "~MLLCFG INFO"))
        self.assertTrue(self.frage(dev, "#?").endswith(",20,1\r\n"))

    def test_ohne_konfiguration(self):
        self.zeit = 1000.0
        dev = FG.FakeDevice("esp32", clock=lambda: self.zeit, sig=self.SIG, konfiguriert=False)
        self.assertIn(b"\nLEDs_AutoProg: no configuration\r\n", dev.nimm())
        self.assertIn("cfg=00000000 valid=0", self.frage(dev, "~MLLCFG INFO"))
        self.assertIn("type=LICHTMASCHINE", self.frage(dev, "~MLLINFO"))
        self.assertEqual(self.frage(dev, "#?"), self.OHNE)
        self.frage(dev, "#L0 ff 0 0 5")
        self.assertEqual(dev.farben, {})                              # NUM_LEDS ist 0
        self.frage(dev, "#X")
        self.assertIn("~MLLCFG OK", self.uebertrage(dev, _blob(self.SIG)))
        self.warte(dev, FG.ANLAUF)
        self.assertIn("Ver 3: ESP32", self.frage(dev, "#?"))

    def test_tilde_mitten_in_der_zeile(self):
        dev = self.geraet()
        self.assertIn("type=LICHTMASCHINE", self.frage(dev, "xx~MLLINFO"))
        self.assertEqual(self.frage(dev, "@   1 00", b""), "")
        self.assertIn("type=LICHTMASCHINE", self.frage(dev, "~MLLINFO"))
        self.frage(dev, " 01")                                        # die angefangene DCC-Zeile geht weiter
        self.assertEqual(dev.dcc, [(1, 0, 1)])

    def test_tilde_zeile_ohne_ende_verfaellt_nach_einer_sekunde(self):
        dev = self.geraet()
        self.assertEqual(self.frage(dev, "~MLLINFO", b""), "")
        self.assertEqual(self.warte(dev, 0.9), "")
        self.assertEqual(self.warte(dev, 0.2), "~MLLERR line\r\n")
        self.assertIn("type=LICHTMASCHINE", self.frage(dev, "~MLLINFO"))


class KonfigurationUebertragung(unittest.TestCase):
    """~MLLCFG BEGIN/DATA/END am Fake (wie MLLDynConfig.h): dieselbe Funktion wie in webMLL (DC.send_blob)."""

    def setUp(self):
        import logging
        self.sig = "29a3ad0465bc492a"
        self.blob = _blob(self.sig)
        self.bus = FG.FakeBus()
        self.bus.add("COM41", "esp32s3", sig=self.sig)
        self.log = logging.getLogger("test_fake_cfg")

    def _link(self):
        link = DC.Link.__new__(DC.Link)
        link.log = self.log
        link.ser = self.bus.make_port()
        link.ser.port = "COM41"
        link.ser.timeout = 0.1
        link.ser.open()
        link.buf = b""
        return link

    def test_uebertragung_ohne_fehler(self):
        link = self._link()
        self.assertEqual(DC.query_info(link, 5.0)["cfg"], "%08x" % DC.blob_crc(self.bus.devices["COM41"].vorgabe))  # v1.04
        DC.send_blob(link, self.blob)
        link.ser.close()                           # v1.03
        info = DC.query_info(self._link(), 5.0)
        self.assertEqual(info["valid"], "1")
        self.assertEqual(info["cfg"], "%08x" % DC.blob_crc(self.blob))
        self.assertEqual(info["sig"], self.sig)

    def test_falsche_signatur_wird_abgelehnt(self):
        with self.assertRaises(DC.DynConfigError):
            DC.send_blob(self._link(), _blob("0" * DC.SIG_LEN), attempts=1)
        dev = self.bus.devices["COM41"]
        self.assertEqual(dev.cfg_store, dev.vorgabe)  # v1.04: die vorhandene Konfiguration bleibt


class FirmwareTreue(unittest.TestCase):
    """Das Fake antwortet wie die Firmware (LEDs_AutoProg/MLLAdminCommunication.h 1.04 und MLLDynConfig.h 1.08)."""

    SIG = "29a3ad0465bc492a"

    def _dev(self, kind="esp32", **kw):
        dev = FG.FakeDevice(kind, sig=self.SIG, **kw)
        dev.rx.clear()  # die Boot-ROM-Zeile nach dem Einschalten nicht mitzaehlen
        return dev

    def _frage(self, dev, text):
        dev.receive(text.encode("utf-8") + b"\n", 115200)
        antwort = bytes(dev.rx).decode("utf-8")
        dev.rx.clear()
        return antwort

    def test_befehle_werden_exakt_verglichen(self):
        dev = self._dev()
        self.assertEqual(self._frage(dev, "~MLLINFO "), "~MLLERR cmd\r\n")  # MllAdminReceive: strcmp, kein Trimmen
        self.assertEqual(self._frage(dev, "~mllinfo"), "~MLLERR cmd\r\n")
        self.assertTrue(self._frage(dev, " ~MLLINFO").startswith("~MLLINFO "))   # '~' beginnt auch mitten in der Zeile (MllAdminReceive je Zeichen)  # v1.04
        self.assertEqual(self._frage(dev, "~MLLCFG"), "~MLLERR cmd\r\n")     # 'MLLCFG ' mit Leerzeichen
        self.assertEqual(self._frage(dev, "~MLLCFG GIBTESNICHT"), "~MLLERR MLLCFG\r\n")

    def test_zeile_zu_lang(self):
        dev = self._dev()
        self.assertEqual(self._frage(dev, "~" + "A" * FG.MLL_ZEILE_MAX), "~MLLERR cmd\r\n")        # genau am Rand: nur unbekannt
        self.assertEqual(self._frage(dev, "~" + "A" * (FG.MLL_ZEILE_MAX + 1)), "~MLLERR line\r\n")  # eins mehr: Zeilenpuffer der Firmware voll

    def test_zeile_ohne_ende_waechst_nicht_ohne_grenze(self):
        dev = self._dev()
        dev.receive(b"A" * (FG.MAX_ZEILE + 1), 115200)
        self.assertEqual(len(dev.inbuf), 0)

    def test_identify_nur_eins_oder_null(self):
        dev = self._dev()
        self.assertEqual(self._frage(dev, "~MLLIDENT 1"), "")
        self.assertEqual(self._frage(dev, "~MLLIDENT 0"), "")
        self.assertEqual(self._frage(dev, "~MLLIDENT 2"), "~MLLERR MLLIDENT\r\n")
        self.assertEqual(self._frage(dev, "~MLLIDENT"), "~MLLERR cmd\r\n")

    def test_ohne_konfiguration_antwortet_jede_mllcfg_zeile_mit_dem_stub(self):
        dev = self._dev("esp32_no_cfg")
        for zeile in ("~MLLCFG INFO", "~MLLCFG BEGIN 100 0", "~MLLCFG DATA 0 00", "~MLLCFG END"):
            self.assertEqual(self._frage(dev, zeile), "~MLLERR MLLCFG not supported\r\n", zeile)

    def test_begin_liest_zahlen_wie_strtoul(self):
        dev = self._dev()
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN abc 0"), "~MLLERR size\r\n")    # keine Ziffer: 0, also zu klein
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN 10 0"), "~MLLERR size\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN %d 0" % FG.CFG_FREE), "~MLLERR full\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN 144 zz"), "~MLLCFG READY\r\n")  # CRC ohne Hexziffer: 0 (spaeter 'invalid')
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN"), "~MLLERR MLLCFG\r\n")        # 'BEGIN ' mit Leerzeichen

    def test_begin_beendet_eine_laufende_uebertragung_auch_bei_fehler(self):
        dev = self._dev()
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN 144 0"), "~MLLCFG READY\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN 1 0"), "~MLLERR size\r\n")        # MllRxAbort() kommt vor der Pruefung
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 00"), "~MLLERR nobegin\r\n")

    def test_data_prueft_erst_laenge_dann_hex(self):
        dev = self._dev()
        self._frage(dev, "~MLLCFG BEGIN 144 0")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 5 00"), "~MLLERR pos\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 ZZZ"), "~MLLERR len\r\n")       # ungerade Laenge, obwohl auch kein Hex
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 ZZ"), "~MLLERR hex\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 " + "00" * 145), "~MLLERR line\r\n")   # die Zeile passt nicht in den Zeilenpuffer (259 Zeichen)
        self._frage(dev, "~MLLCFG BEGIN 60 0")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 " + "00" * 61), "~MLLERR len\r\n")     # ueber die angekuendigte Groesse
        dev.rx.clear()
        dev._cfg_befehl("DATA 0 " + "00" * (FG.MLL_DATA_MAX + 1))                               # Puffer der Firmware (130 Bytes), ueber die Zeile nicht erreichbar
        self.assertEqual(bytes(dev.rx), b"~MLLERR len\r\n")
        dev.rx.clear()

    def test_data_je_zeile_hoechstens_122_bytes_bei_position_0(self):
        # 'MLLCFG DATA 0 ' sind 14 Zeichen, die Zeile darf 259 haben: 122 Bytes (244 Hexziffern) passen, 123 nicht.
        # (Der Kommentar in headless_dyn_config.CHUNK_BYTES 'die Firmware nimmt bis 130' stimmt deshalb nicht; webMLL sendet 96.)
        dev = self._dev()
        self._frage(dev, "~MLLCFG BEGIN 200 0")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 " + "00" * 123), "~MLLERR line\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 0 " + "00" * 122), "~MLLCFG ACK 122\r\n")
        self.assertEqual(self._frage(dev, "~MLLCFG DATA 122 "), "~MLLCFG ACK 122\r\n")      # leere Daten sind erlaubt

    def test_uebertragung_speichert_und_startet_per_software_neu(self):
        dev = self._dev()
        blob = _blob(self.SIG)
        crc = DC.blob_crc(blob)
        self.assertEqual(self._frage(dev, "~MLLCFG BEGIN %d %08x" % (len(blob), crc)), "~MLLCFG READY\r\n")
        for pos in range(0, len(blob), 80):
            teil = blob[pos:pos + 80]
            self.assertEqual(self._frage(dev, "~MLLCFG DATA %d %s" % (pos, teil.hex())), "~MLLCFG ACK %d\r\n" % (pos + len(teil)))
        antwort = self._frage(dev, "~MLLCFG END")
        self.assertTrue(antwort.startswith("~MLLCFG OK\r\n"), antwort)
        self.assertIn("SW_CPU_RESET", antwort)                      # der Neustart nach END ist ein Software-Neustart, kein Einschalten
        self.assertEqual(dev.cfg_store, blob)
        time.sleep(FG.ANLAUF + 0.1)                                 # nach dem Neustart startet die Anwendung erst nach dem Anlauf (echte Uhr)
        info = self._frage(dev, "~MLLCFG INFO")
        self.assertIn("valid=1", info)
        self.assertIn("free=%d" % (FG.CFG_FREE - len(blob)), info)  # die Datei belegt Platz im Dateisystem

    def test_andere_firmware_kennt_nur_mllinfo(self):
        dev = self._dev("pico", fw="PICOSERVO")
        self.assertEqual(self._frage(dev, "~MLLINFO"), "~MLLINFO type=PICOSERVO platform=MLL512V1 hw=RP2040 ver=1.3\r\n")
        self.assertEqual(self._frage(dev, "~MLLIDENT 1"), "")
        for zeile in ("~MLLCFG INFO", "~GIBTESNICHT"):
            self.assertEqual(self._frage(dev, zeile), "~MLLERR cmd\r\n", zeile)
        self.assertEqual(self._frage(dev, "#?"), "")                  # keine LED-Startmeldung
        eigener = self._dev("pico", fw="MEINGERÄT")
        self.assertEqual(self._frage(eigener, "~MLLINFO"), "~MLLINFO type=MEINGERÄT platform=PICO hw=RP2040 ver=6.36\r\n")

    def test_firmwaretyp_nur_beim_pico(self):
        with self.assertRaises(ValueError):
            FG.FakeDevice("esp32", fw="PICOSERVO")
        bus = FG.FakeBus()
        bus.add("COM9", "pico", fw="PICOSERVO")
        self.assertEqual(bus.devices["COM9"].fw, "PICOSERVO")


class EspRomGrenzen(unittest.TestCase):
    """ROM-Bootloader: Grenzen, Fehlercodes und komprimiertes Schreiben."""

    def _dev(self):
        dev = FG.FakeDevice("esp32")
        dev.anlauf_bis = 0.0      # der Anlauf nach dem Reset ist hier nicht das Thema
        dev.rx.clear()
        return dev

    def _fehler(self, dev, op, daten, chk=0):
        dev.receive(_esp_rahmen(op, daten, chk), 115200)
        return _esp_antworten(dev)[0][2][:2]

    def test_flash_begin_ausserhalb_des_flash(self):
        dev = self._dev()
        self.assertEqual(self._fehler(dev, 0x02, struct.pack("<IIII", 0x100, 1, 1024, FG.ESP_FLASH_SIZE - 0x10)), b"\x01\x06")
        self.assertEqual(len(dev.esp_flash), FG.ESP_FLASH_SIZE)           # der Speicher waechst nicht still

    def test_flash_data_ueber_das_ende(self):
        dev = self._dev()
        self.assertEqual(self._fehler(dev, 0x02, struct.pack("<IIII", 8, 1, 1024, FG.ESP_FLASH_SIZE - 8)), b"\x00\x00")
        teil = bytes(16)
        self.assertEqual(self._fehler(dev, 0x03, struct.pack("<IIII", 16, 0, 0, 0) + teil, FG._esp_pruefsumme(teil)), b"\x01\x08")
        self.assertEqual(len(dev.esp_flash), FG.ESP_FLASH_SIZE)

    def test_zu_kurzer_rahmen_ist_ungueltige_nachricht(self):
        self.assertEqual(self._fehler(self._dev(), 0x02, b"\x01\x02\x03\x04"), b"\x01\x05")

    def test_komprimiert_ohne_begin(self):
        teil = b"x"
        self.assertEqual(self._fehler(self._dev(), 0x11, struct.pack("<IIII", 1, 0, 0, 0) + teil, FG._esp_pruefsumme(teil)), b"\x01\x06")
        self.assertEqual(self._fehler(self._dev(), 0x12, struct.pack("<I", 1)), b"\x01\x06")

    def test_kaputter_zlib_strom(self):
        dev = self._dev()
        self.assertEqual(self._fehler(dev, 0x10, struct.pack("<IIII", 64, 1, 1024, 0x1000)), b"\x00\x00")
        teil = b"das ist kein zlib-Strom"
        self.assertEqual(self._fehler(dev, 0x11, struct.pack("<IIII", len(teil), 0, 0, 0) + teil, FG._esp_pruefsumme(teil)), b"\x01\x0b")

    def test_komprimiert_schreiben_und_md5(self):
        dev = self._dev()
        daten = bytes(range(256)) * 16
        gepackt = zlib.compress(daten)
        self.assertEqual(self._fehler(dev, 0x10, struct.pack("<IIII", len(daten), 1, 1024, 0x2000)), b"\x00\x00")
        self.assertEqual(self._fehler(dev, 0x11, struct.pack("<IIII", len(gepackt), 0, 0, 0) + gepackt, FG._esp_pruefsumme(gepackt)), b"\x00\x00")
        self.assertEqual(self._fehler(dev, 0x12, struct.pack("<I", 1)), b"\x00\x00")   # 1: im Bootloader bleiben
        self.assertTrue(dev.esp_rom)
        self.assertTrue(dev.esp_geschrieben)
        self.assertEqual(bytes(dev.esp_flash[0x2000:0x2000 + len(daten)]), daten)
        dev.receive(_esp_rahmen(0x13, struct.pack("<IIII", 0x2000, len(daten), 0, 0)), 115200)
        self.assertEqual(_esp_antworten(dev)[0][2][:16], hashlib.md5(daten).digest())

    def test_reset_loescht_den_deflate_zustand_aber_nicht_den_flash(self):
        dev = self._dev()
        self._fehler(dev, 0x10, struct.pack("<IIII", 4, 1, 1024, 0x1000))
        dev.esp_flash[0x1000:0x1004] = b"abcd"
        dev.reset()
        self.assertIsNone(dev.esp_defl)
        self.assertEqual(bytes(dev.esp_flash[0x1000:0x1004]), b"abcd")

    def test_pico_und_nano_kennen_kein_rom_protokoll(self):
        for kind in ("pico", "nano_new", "silent"):
            dev = FG.FakeDevice(kind)
            dev.rx.clear()
            dev.receive(_esp_rahmen(0x08, b"\x07\x07\x12\x20" + b"\x55" * 32), 115200)
            self.assertFalse(dev.esp_rom, kind)


class FakeAnschlussWieSerial(unittest.TestCase):
    """FakePort verhaelt sich wie serial.Serial; Pico mit 1200 Baud; TCP-Bruecke."""

    def test_konstruktor_mit_anschluss_oeffnet_sofort(self):
        bus = FG.FakeBus()
        dev = bus.add("COM7", "nano_new")
        port = bus.make_port("COM7", 115200, timeout=0.1)
        self.assertTrue(port.is_open)
        self.assertEqual((port.baudrate, port.timeout, port.name), (115200, 0.1, "COM7"))
        self.assertTrue(port.dtr and port.rts)                     # pyserial: nach dem Oeffnen an
        self.assertEqual(dev.resets, 2)                            # Einschalten und DTR-Flanke beim Oeffnen
        with self.assertRaisesRegex(serial.SerialException, "PermissionError"):  # v1.03
            bus.make_port("COM7", 9600)            # v1.03
        port.close()                               # v1.03
        with bus.make_port("COM7", 9600) as zweiter:
            self.assertTrue(zweiter.is_open)
        self.assertFalse(zweiter.is_open)

    def test_ohne_anschluss_bleibt_der_port_zu(self):
        port = FG.FakeBus().make_port()
        self.assertFalse(port.is_open)
        self.assertEqual((port.port, port.baudrate), (None, 9600))

    def test_unbekannter_anschluss(self):
        with self.assertRaises(serial.SerialException):
            FG.FakeBus().make_port("COM99", 115200)

    def test_pico_1200_baud_ist_bootmodus(self):
        bus = FG.FakeBus()
        dev = bus.add("COM9", "pico")
        bus.make_port("COM9", 115200).close()
        self.assertEqual(dev.touch_1200, 0)                        # normales Oeffnen und Schliessen beruehrt nichts
        bus.make_port("COM9", 1200).close()
        self.assertEqual(dev.touch_1200, 1)
        self.assertTrue(dev.bootsel)
        with self.assertRaises(serial.SerialException):
            bus.make_port("COM9", 115200)                          # im Bootmodus gibt es keinen seriellen Anschluss
        dev.receive(b"~MLLINFO\n", 115200)
        self.assertEqual(bytes(dev.rx), b"")
        dev.bootsel_verlassen()
        port = bus.make_port("COM9", 115200)
        self.assertTrue(port.is_open)
        port.close()

    def test_1200_baud_beruehrt_nur_den_pico(self):
        bus = FG.FakeBus()
        for name, kind in (("COM1", "nano_new"), ("COM2", "esp32"), ("COM3", "silent")):
            bus.add(name, kind)
            bus.make_port(name, 1200).close()
            self.assertFalse(bus.devices[name].bootsel, kind)
            self.assertEqual(bus.devices[name].touch_1200, 0, kind)

    def test_tcp_bruecke_bedient_mehrere_verbindungen(self):
        dev = FG.FakeDevice("esp32")
        dev.rx.clear()
        bruecke = FG.TcpBruecke(dev)
        self.addCleanup(bruecke.schliessen)
        for _ in range(2):                                         # esptool oeffnet je Aufruf neu
            with socket.create_connection(("127.0.0.1", bruecke.port), timeout=5) as s:
                s.sendall(b"~MLLINFO\n")
                self.assertIn(b"type=LICHTMASCHINE", s.recv(200))


class StartSkript(unittest.TestCase):
    """Hilfen und Pruefungen in fake_start.py."""

    def test_signatur_wird_nur_nach_beschriebenem_flash_uebernommen(self):
        dev = FG.FakeDevice("esp32", sig="ALTALTALTALTALT1")
        dev.cfg_store = b"konfiguration"
        neu = lambda: "NEUNEUNEUNEUNEU"  # noqa: E731
        self.assertIsNone(FS.sig_nach_flash(dev, None, neu))        # ohne Flash (blosses Oeffnen durch webMLL): nichts aendert sich
        self.assertEqual(dev.sig, "ALTALTALTALTALT1")
        self.assertEqual(dev.cfg_store, b"konfiguration")
        dev.esp_geschrieben = True
        self.assertEqual(FS.sig_nach_flash(dev, None, neu), "NEUNEUNEUNEUNEU")
        self.assertEqual(dev.sig, "NEUNEUNEUNEUNEU")
        self.assertIsNone(dev.cfg_store)                           # das Dateisystem der neuen Firmware ist leer
        self.assertFalse(dev.esp_geschrieben)                      # einmalig je Hochladen

    def test_feste_signatur_bleibt(self):
        dev = FG.FakeDevice("esp32", sig="ALTALTALTALTALT1")
        dev.esp_geschrieben = True
        self.assertIsNone(FS.sig_nach_flash(dev, "ALTALTALTALTALT1", lambda: "NEUNEUNEUNEUNEU"))   # --sig angegeben
        self.assertEqual(dev.sig, "ALTALTALTALTALT1")
        self.assertFalse(dev.esp_geschrieben)

    def test_gleiche_signatur_loescht_die_konfiguration_nicht(self):
        dev = FG.FakeDevice("esp32", sig="GLEICHGLEICHGLEI")
        dev.cfg_store = b"x"
        dev.esp_geschrieben = True
        self.assertIsNone(FS.sig_nach_flash(dev, None, lambda: "GLEICHGLEICHGLEI"))
        self.assertEqual(dev.cfg_store, b"x")

    def test_partner_im_paar(self):
        eintraege = [{"DeviceID": "COM40", "Name": "com0com - serial port emulator CNCA2 (COM40)"}, {"DeviceID": "COM41", "Name": "com0com - serial port emulator CNCB2 (COM41)"},
                     {"DeviceID": "COM42", "Name": "com0com - serial port emulator CNCA3 (COM42)"}, {"DeviceID": "COM3", "Name": "Silicon Labs CP210x (COM3)"}]
        with mock.patch.object(FS.subprocess, "run", return_value=types.SimpleNamespace(stdout=json.dumps(eintraege).encode("utf-8"))):
            self.assertEqual([FS._partner_port(p) for p in ("COM40", "com41", "COM42", "COM3")], ["COM41", "COM40", None, None])

    def _main_fehler(self, *argumente):
        fehler = io.StringIO()
        with contextlib.redirect_stderr(fehler), self.assertRaises(SystemExit) as ende:
            FS.main(list(argumente))
        self.assertEqual(ende.exception.code, 2)
        return fehler.getvalue()

    def test_fw_nur_beim_pico(self):
        self.assertIn("--fw", self._main_fehler("--type", "esp32", "--port", "COM1", "--fw", "PICOSERVO"))

    def test_guru_nur_beim_esp32(self):
        self.assertIn("--guru", self._main_fehler("--type", "pico", "--port", "COM1", "--guru"))

    def test_signatur_braucht_16_zeichen(self):
        self.assertIn("--sig", self._main_fehler("--type", "esp32", "--port", "COM1", "--sig", "zukurz"))

    def test_anschluss_der_sich_nicht_oeffnen_laesst_ergibt_klartext_und_rueckgabewert_1(self):
        fehler = io.StringIO()
        with contextlib.redirect_stderr(fehler):
            ergebnis = FS.main(["--type", "silent", "--port", "COM_GIBT_ES_NICHT_99"])
        self.assertEqual(ergebnis, 1)
        self.assertIn("COM_GIBT_ES_NICHT_99", fehler.getvalue())


class AnlaufNachReset(unittest.TestCase):
    """ESP32/S3 und Pico starten nach einem Reset erst nach ANLAUF Sekunden. Die Eingabe davor geht verloren, es gibt keine Antwort."""

    def test_antwortet_erst_nach_dem_anlauf(self):
        for kind in ("esp32", "esp32s3", "pico"):
            with self.subTest(kind=kind):
                t = [1000.0]
                dev = FG.FakeDevice(kind, clock=lambda: t[0])
                dev.rx.clear()
                dev.reset("SW")
                dev.rx.clear()                    # die Boot-ROM-Zeile des ESP32 ist nicht Thema
                t[0] += FG.ANLAUF / 2
                dev.receive(b"~MLLINFO\r\n", 115200)
                self.assertEqual(bytes(dev.rx), b"", "im Anlauf keine Antwort")
                t[0] += FG.ANLAUF
                dev.receive(b"~MLLINFO\r\n", 115200)
                self.assertIn(b"MLLINFO", bytes(dev.rx), "nach dem Anlauf antwortet das Gerät")

    def test_nano_unveraendert(self):
        t = [1000.0]
        dev = FG.FakeDevice("nano_new", clock=lambda: t[0])
        self.assertEqual(dev.anlauf_bis, 0.0)

    def test_esptool_erreicht_den_rom_bootloader_sofort(self):
        """esptool synchronisiert direkt nach dem Reset, lange bevor die Anwendung startet."""
        dev = FG.FakeDevice("esp32", clock=lambda: 1000.0)
        dev.reset()
        dev.rx.clear()
        dev.receive(_esp_rahmen(0x08, b"\x07\x07\x12\x20" + b"\x55" * 32, 0), 115200)
        self.assertEqual(len(_esp_antworten(dev)), 8)


class _Rechnersteuerung:  # v1.03
    """Das, was headless_right_arduino.query vom Controller braucht: Senden und Break über serial_transport, Empfangszeilen aus dem FakePort."""

    def __init__(self, port):
        self.port, self.rx_listeners = port, []

    def _empfangen(self):
        while zeile := self.port.readline():
            for listener in self.rx_listeners:
                listener(zeile.decode("ascii"))

    def send_to_ARDUINO(self, text):
        ST.write_item(ST.TxItem(self.port, text), sleep=lambda s: None)
        self._empfangen()

    def send_break(self):
        ST.write_item(ST.TxItem(self.port, "", break_time=0.05), sleep=lambda s: None)
        self._empfangen()


class Laufzeitbefehle(unittest.TestCase):  # v1.03
    """Was webMLL nach dem Verbinden an die LichtMaschine sendet."""

    def setUp(self):
        self.uhr = 1000.0
        self.bus = FG.FakeBus()

    def geraet(self, art="nano_new", **kwargs):
        dev = self.bus.add("COM7", art, clock=lambda: self.uhr, **kwargs)
        self.uhr += 10
        dev.takt()
        dev.rx.clear()
        return dev

    def sende(self, dev, text):
        dev.receive(text.encode("ascii"), 115200)
        return dev.nimm()

    def test_farbtest(self):
        dev = self.geraet()
        self.assertTrue(self.sende(dev, "#?\n").startswith(b"#?LEDs_AutoProg"))
        self.assertTrue(dev.farbmodus)
        self.assertEqual(self.sende(dev, "#L 01 ff 80 00 2\n"), b"")
        self.assertEqual(dev.farben, {1: (255, 128, 0), 2: (255, 128, 0)})
        self.sende(dev, "#L 00 00 00 00 7FFF\n")              # webMLL: alle LEDs aus
        self.assertEqual(dev.farben, {})
        self.sende(dev, "#L1 64 0 0 1\n")                     # Form des Servo-Tests
        self.assertEqual(dev.farben, {1: (100, 0, 0)})
        self.sende(dev, "#X\n")
        self.assertFalse(dev.farbmodus)
        self.assertEqual(dev.zeilen()[-1], "#X")

    def test_farbtest_fehler(self):
        dev = self.geraet()
        self.assertEqual(self.sende(dev, "#L 01 02\n"), b"#Wrong Cnt:'L 01 02':2\r\n")
        self.assertEqual(self.sende(dev, "~MLLINFO\n"), b"#Unknown cmd:'~MLLINFO'\r\n")
        self.assertFalse(dev.farbmodus)

    def test_dcc_befehl(self):
        dev = self.geraet()
        befehl = "@" + (str(319) + "   ")[:4] + " " + (str(1) + " ")[:2] + " 00\n"   # wie _web/main/dcc_buttons.py
        for zeichen in befehl:
            self.sende(dev, zeichen)
        self.assertEqual(dev.dcc, [(319, 1, 0)])
        self.assertEqual(self.sende(dev, "@319  1  00 zu lang\n"), b" Length Error\r\n")

    def test_rueckmeldung(self):
        dev = self.geraet(eingaenge=[1, 0, 0, 0, 0, 0, 1, 1])
        antwort = self.sende(dev, "?*\n")
        self.assertEqual(antwort[:4], bytes([0xD0, 3, 0x41, 0x40]))
        summe = 0
        for wert in antwort:
            summe ^= wert
        self.assertEqual(summe, 0xFF)                           # Prüfung in web_serial._read_feedback
        dev.setze_eingaenge([0] * 8)
        self.assertEqual(dev.nimm()[:4], bytes([0xD0, 3, 0, 0]))  # Änderung ohne Frage
        self.bus = FG.FakeBus()
        self.assertEqual(self.sende(self.geraet(), "?*\n"), b"")  # ohne Eingänge keine Antwort

    def test_rechter_arduino(self):
        # for stand, rechts, erwartet in (("V2", "!DCC 1.62", RA.VERSION), ("V2", None, RA.NO_ANSWER), ("V1", "!DCC 1.62", RA.LED_OLD)):  # v1.04 (entfallen)
        for stand, rechts, erwartet in (("V2", "!DCC 1.63", RA.VERSION), ("V2", None, RA.NO_ANSWER), ("V1", "!DCC 1.63", RA.LED_OLD)):  # v1.05
            self.bus = FG.FakeBus()
            self.geraet(stand=stand, commversion=rechts)
            port = self.bus.make_port()
            port.port, port.dtr = "COM7", False
            port.open()
            self.uhr += 10
            port.in_waiting
            port.reset_input_buffer()
            with mock.patch.object(RA, "ANSWER_TIMEOUT", 0.02):
                gefunden = RA.query(_Rechnersteuerung(port))
            self.assertEqual(gefunden.state, erwartet, (stand, rechts))


class Anschlussfehler(unittest.TestCase):  # v1.03
    """FakePort: belegt, abgezogen, hängt; Reset des ESP32 über RTS; Neustart des Pico."""

    def setUp(self):
        self.uhr = 1000.0
        self.bus = FG.FakeBus()

    def geraet(self, art, **kwargs):
        return self.bus.add("COM7", art, clock=lambda: self.uhr, **kwargs)

    def test_von_fremdem_programm_belegt(self):
        dev = self.geraet("nano_new")
        dev.belegt = True
        with self.assertRaisesRegex(serial.SerialException, "PermissionError"):
            self.bus.make_port("COM7", 115200)
        dev.belegt = False
        self.bus.make_port("COM7", 115200).close()

    def test_abziehen_und_anstecken(self):
        dev = self.geraet("nano_new")
        port = self.bus.make_port("COM7", 115200)
        dev.abziehen()
        for zugriff in (lambda: port.read(1), lambda: port.write(b"x"), lambda: port.in_waiting, port.reset_input_buffer):
            self.assertRaises(serial.SerialException, zugriff)
        self.assertEqual(self.bus.anschluesse(), [])
        self.assertRaises(serial.SerialException, self.bus.make_port, "COM7", 115200)
        dev.anstecken()
        self.assertRaises(serial.SerialException, port.read, 1)     # der alte Anschluss bleibt ungültig
        neu = self.bus.make_port("COM7", 115200)                    # und sperrt den neuen nicht
        neu.write(b"x")
        port.close()
        neu.close()

    def test_schreiben_haengt(self):
        dev = self.geraet("nano_new")
        port = self.bus.make_port("COM7", 115200, write_timeout=0.01)
        dev.schreibt_nicht = True
        self.assertRaises(serial.SerialTimeoutException, port.write, b"#?\n")
        ohne_grenze = threading.Thread(target=port.flush, daemon=True)
        ohne_grenze.start()
        ohne_grenze.join(0.1)
        self.assertTrue(ohne_grenze.is_alive())
        port.close()                                               # Schließen beendet das Warten
        ohne_grenze.join(1)
        self.assertFalse(ohne_grenze.is_alive())

    def test_esp32_reset_ueber_rts(self):
        dev = self.geraet("esp32")
        port = self.bus.make_port()
        port.port, port.dtr, port.rts = "COM7", False, False
        port.open()
        vorher = dev.resets
        ST.pulse_esp32_reset(port, sleep=lambda s: None)
        self.assertEqual(dev.resets, vorher + 1)
        self.assertIn(b"rst:", port.read(200))

    def test_pico_verschwindet_beim_neustart(self):
        dev = self.geraet("pico")
        port = self.bus.make_port("COM7", 115200)
        port.write(b"~MLLRESET\n")
        self.assertEqual(port.readline(), b"~MLLRESET OK\r\n")
        self.uhr += FG.PICO_NEUSTART
        self.assertRaises(serial.SerialException, port.read, 1)
        self.assertEqual(self.bus.anschluesse(), [])
        self.uhr += FG.PICO_USB_PAUSE
        self.assertEqual(self.bus.anschluesse(), ["COM7"])
        port.close()
        neu = self.bus.make_port("COM7", 115200)
        self.uhr += FG.ANLAUF
        neu.reset_input_buffer()
        neu.in_waiting                                             # die Anwendung startet und meldet sich
        neu.reset_input_buffer()
        neu.write(b"~MLLINFO\n")
        self.assertIn(b"platform=PICO", neu.readline())


if __name__ == "__main__":
    unittest.main()
