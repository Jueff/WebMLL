# Datei-Version: 1.02 (2026-12-31) - test_fake_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fake_firmware.py
# Path:           test_fake_firmware.py
# Version:        1.02
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-31  Issue 535, 6.7: rechter Arduino DCC 1.63. Zeilen mit '# v1.02'
#   1.01  2026-12-28  Kennung id= der LichtMaschine Pro (Issue 288)
#   1.00  2026-12-28  Neu: alle Geräte, Firmwarestände und Störungen der Fakes (fake_firmware.py) gegen die echte Abfrage von webMLL (M07_COM_Port_New) und die Regeln der Geräteauswahl
# ----------------------------------------------------------------------------------------------
"""Die Fakes aller unterstützten Geräte: exakte Texte der Firmware und was webMLL daraus liest. Ohne Hardware, unter Windows und Linux."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import serial  # noqa: E402

import fake_firmware as FF  # noqa: E402
import fake_geraete as FG  # noqa: E402
import fake_start as FS  # noqa: E402
import headless.headless_usb_detect as UD  # noqa: E402
import proggen.M07_COM_Port as M07  # noqa: E402
import serial_transport as ST  # noqa: E402
import proggen.M07_COM_Port_New as N  # noqa: E402
from _web import web_device_rules as DR  # noqa: E402
from _web import web_startpage as SP  # noqa: E402
from test_fake_geraete import FakeAnschluss  # noqa: E402

BASIS = os.path.dirname(os.path.abspath(__file__))
START = "#?LEDs_AutoProg Ver 3: %s 3.6.0 16.12.26 10:00,20,1\r\n"
LM = "type=LICHTMASCHINE "


class Uhr:
    """Uhr für die Fakes, damit Bootloader-Fenster und Verzögerungen keine echte Zeit brauchen."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def geraet(kurzname, **kw):
    """Fake zum Kurznamen, die Anwendung läuft schon; (Gerät, Text beim Start)."""
    art, fw = FF.alle().get(kurzname) or FF.GERAETE[kurzname]
    uhr = Uhr()
    dev = FG.FakeDevice(kw.pop("art", art), fw=fw, clock=uhr, **kw)
    uhr.t += max(FG.BOOT_WINDOW, FG.ANLAUF) + 0.1  # nach dem Anlauf (ESP32, Pico) und dem Bootloader-Fenster (Nano)
    dev.takt()
    start = bytes(dev.rx).decode("utf-8")
    dev.rx.clear()
    return dev, start


def usb_port(name, art, **kw):
    """Der Anschluss des Fake, wie webMLL ihn aus com0com_test_namen.json und com0com_test_usb.json liest (ListPortInfo)."""
    daten = FF.usb_daten(art, **kw)
    with mock.patch.object(ST, "com0com_registry", return_value={r"\Device\com0com20": name}), mock.patch.object(ST, "com0com_names", return_value={name: "Fake"}), \
            mock.patch.object(ST, "com0com_usb", return_value={name: daten} if daten else {}):
        return ST.com0com_extra([])[0]


def frage(dev, text):
    dev.receive(text.encode("utf-8"), 115200)
    antwort = bytes(dev.rx)
    dev.rx.clear()
    return antwort.decode("utf-8", errors="replace")


class TexteDerFirmware(unittest.TestCase):
    """Wortlaut je Gerät und Stand. Die Texte stehen hier ein zweites Mal, damit eine Änderung am Katalog auffällt."""

    INFO = {
        ("lm_esp32:esp32", "V1"): LM + "platform=ESP32 ver=6.36",
        ("lm_esp32:esp32", "V2"): LM + "platform=PRO hw=ESP32 ver=6.78 id=240AC4000001",
        ("lm_esp32:s3", "V1"): LM + "platform=ESP32S3 ver=6.36",
        ("lm_esp32:s3", "V2"): LM + "platform=PRO hw=ESP32S3 ver=6.78 id=240AC4000001",
        ("lm_pico", "V1"): LM + "platform=PICO ver=6.36",
        ("lm_pico", "V2"): LM + "platform=PICO hw=RP2040 ver=6.78",
        ("picoservo", "V1"): "type=PICOSERVO platform=MLL512V1 ver=1.1",
        ("picoservo", "V2"): "type=PICOSERVO platform=MLL512V1 hw=RP2040 ver=1.3",
        ("picosound", "V1"): "type=PICOSOUND platform=MLL512V1 ver=1.1",
        ("picosound", "V2"): "type=PICOSOUND platform=MLL512V1 hw=RP2040 ver=1.2",
        ("pico2x3", "V1"): "type=PICO2X3 platform=MLL512V1 ver=1.1",
        ("pico2x3", "V2"): "type=PICO2X3 platform=MLL512V1 hw=RP2040 ver=1.3",
        ("picosoundpro", "V2"): "type=PICOSOUNDPRO platform=MLL512V1 hw=RP2040 ver=0.5",
        ("pico2x3pro", "V2"): "type=PICO2X3PRO platform=MLL512V1 hw=RP2040 ver=0.5",
        ("picocharlieplexing", "V2"): "type=PICOCHARLIEPLEXING platform=MLL512V1 hw=RP2040 ver=0.5",
        ("s88gateway", "V1"): "type=S88GATEWAY ver=0.1 platform=MLLS88GWV1",
        ("s88gateway", "V2"): "type=S88GATEWAY hw=RP2040 ver=0.6 platform=MLLS88GWV1",
        ("picosoundpro", "V1"): "type=PICOSOUNDPRO platform=MLL512V1 ver=0.5",
        ("pico2x3pro", "V1"): "type=PICO2X3PRO platform=MLL512V1 ver=0.5",
        ("picocharlieplexing", "V1"): "type=PICOCHARLIEPLEXING platform=MLL512V1 ver=0.5",
        ("zza", "V1"): "type=ZUGZIELANZEIGER platform=ZZA ver=1.03",
        ("zza", "V2"): "type=ZUGZIELANZEIGER platform=ZZA hw=ESP32 ver=1.03",
        ("svp:old", "V1"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.00",
        ("svp:new", "V1"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.00",
        ("svp:full", "V1"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.00",
        ("svp:old", "V2"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.01 hw=AM328(DA:O)",
        ("svp:new", "V2"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.01 hw=AM328(DA:N)",
        ("svp:full", "V2"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.01 hw=AM328(DE)",
    }

    # rechter Arduino (DCC, Selectrix, LNet): je Bootloader eine Kennung in V2 (hw=); Versionen wie in FakeDevice/fake_firmware
    INFO.update({("%s:%s" % (name, boot), stand): text
                 # for name, typ, ver in (("dcc", "DCC_INTERFACE", "1.62"), ("selectrix", "SX_INTERFACE", "1.60"), ("loconet", "LNET_INTERFACE", "1.30"))  # v1.02 (entfallen)
                 for name, typ, ver in (("dcc", "DCC_INTERFACE", "1.63"), ("selectrix", "SX_INTERFACE", "1.60"), ("loconet", "LNET_INTERFACE", "1.30"))  # v1.02
                 for boot, hw in (("old", "AM328(DA:O)"), ("new", "AM328(DA:N)"), ("full", "AM328(DE)"))
                 for stand, text in (("V1", "type=%s platform=Classic ver=%s" % (typ, ver)),
                                     ("V2", "type=%s platform=Classic ver=%s hw=%s" % (typ, ver, hw)))})

    def test_mllinfo_jedes_geraet_und_jeder_stand(self):
        for name, (art, typ) in FF.alle().items():
            for stand in FF.finde(typ, art).staende:
                erwartet = self.INFO.get((name, stand))
                with self.subTest(geraet=name, stand=stand):
                    dev, _ = geraet(name, stand=stand)
                    if dev.isp:                                      # versteht nur STK500 und antwortet auf jedes fremde Byte mit NOSYNC
                        self.assertNotIn("MLLINFO", frage(dev, "~MLLINFO\n"))
                        continue
                    ende = "\n" if dev.firmware.protokoll == "sender" else "\r\n"  # der rechte Arduino sendet nur \\n (Right_Arduino_Serial.h)
                    self.assertEqual(frage(dev, "~MLLINFO\n"), "~MLLINFO %s%s" % (erwartet, ende) if erwartet else "")

    def test_startmeldung_der_lichtmaschinen(self):
        for name, token, neu in (("lm_nano:old", "AM328", "AM328(DA:O)"), ("lm_nano:new", "AM328", "AM328(DA:N)"), ("lm_nano:full", "AM328", "AM328(DE)"),
                                 ("lm_uno", "AM328", "AM328(DE)"), ("lm_esp32:esp32", "ESP32", "ESP32"), ("lm_esp32:s3", "ESP32S3", "ESP32S3"), ("lm_pico", "PICO", "PICO")):
            for stand, t in (("V1", token), ("V2", neu)):
                with self.subTest(geraet=name, stand=stand):
                    dev, boot = geraet(name, stand=stand)
                    self.assertEqual(frage(dev, "#?\r\n"), START % t)
                    self.assertTrue(boot.endswith("LEDs_AutoProg Ver 3: %s 3.6.0 16.12.26 10:00\r\n" % t), boot)

    def test_alte_lichtmaschine_ohne_antworten(self):
        dev, boot = geraet("lm_nano:new", stand="V0")
        self.assertEqual(boot, "LEDs_AutoProg Ver 1: Ver_3.1.0 16.12.26 10:00\r\n")
        self.assertEqual(frage(dev, "#?\r\n~MLLINFO\n"), "")
        dev, _ = geraet("lm_esp32:esp32", stand="V0")                    # kennt '#?', aber kein '~'
        self.assertEqual(frage(dev, "~MLLINFO\n~MLLCFG INFO\n#?\n"), START % "ESP32")

    def test_andere_geraete_beantworten_die_startabfrage_nicht_als_lichtmaschine(self):
        hilfe = "Debug level: 0 = off, 1 = status every 5 s, 2 = + S88 frames on change, 3 = + every S88 frame / KEY reset\r\nCommands: 0..3 = set level, i = info, ? = help\r\n"
        erwartet = {("s88gateway", "V2"): hilfe}
        for stand in ("V1", "V2"):
            for name in ("svp:old", "svp:new", "svp:full"):
                erwartet[name, stand] = "~MLLINFO %s\r\n" % self.INFO[name, stand]
        for name in ("dcc:old", "dcc:new", "dcc:full", "selectrix:old", "selectrix:new", "selectrix:full", "loconet:old", "loconet:new", "loconet:full"):
            for stand in ("V1", "V2"):
                erwartet[name, stand] = "~MLLINFO %s\n" % self.INFO[name, stand]  # rechter Arduino antwortet mit Zeilenende \n
        for name, (art, typ) in FF.alle().items():
            if typ != FF.LM:
                for stand in FF.finde(typ, art).staende:
                    with self.subTest(geraet=name, stand=stand):
                        self.assertEqual(frage(geraet(name, stand=stand)[0], "#?\r\n"), erwartet.get((name, stand), "\x15\x15" if name == "tinyuniprog" else ""))  # zweimal NOSYNC

    def test_bootmeldungen_der_anderen_geraete(self):
        self.assertEqual(geraet("picosound")[1], "")                 # still, solange der Debug-Taster nicht gedrückt ist
        self.assertTrue(geraet("picosound", stand="V2", bootmeldung="debug")[1].startswith("MobaLedLib Pico 6x Sound ATTiny V1.2\r\n"))
        for name, text in (("dcc", "\nDCC_Rail_Decoder\n"), ("selectrix", "\nSelectrix_Interface\n"), ("loconet", "\nLNet_Decoder\nInit Done\n")):
            self.assertEqual(geraet(name, stand="V0")[1], text)
        for stand, kennung in (("V1", {"old": "", "new": "", "full": ""}), ("V2", {"old": " AM328(DA:O)", "new": " AM328(DA:N)", "full": " AM328(DE)"})):
            for boot, hw in kennung.items():
                # self.assertEqual(geraet("dcc:" + boot, stand=stand)[1], "\nDCC_Rail_Decoder Serial Version 1.62%s\n" % hw)  # v1.02 (entfallen)
                self.assertEqual(geraet("dcc:" + boot, stand=stand)[1], "\nDCC_Rail_Decoder Serial Version 1.63%s\n" % hw)  # v1.02
                self.assertEqual(geraet("selectrix:" + boot, stand=stand)[1], "\nSelectrix_Interface 1.60%s\n" % hw)
                self.assertEqual(geraet("loconet:" + boot, stand=stand)[1], "\nLNet_Decoder Serial Version 1.30%s\nInit Done\n" % hw)
        self.assertIn("5V Netzteil angeschlossen\r\n", geraet("svp")[1])
        with self.assertRaises(ValueError):
            geraet("lm_esp32:esp32", bootmeldung="debug")

    def test_fehlertexte_je_protokoll(self):
        for name, ende, lang, zu_lang, unbekannt in (("picosound", "\n", 29, "line", "cmd"), ("s88gateway", "\n", 29, "line", "cmd"), ("lm_pico", "\n", 259, "line", "cmd"),
                                                     ("zza", "\r\n", 255, "COMMAND", "COMMAND"), ("svp", "\r\n", 23, "line", "COMMAND")):
            with self.subTest(geraet=name):
                dev, _ = geraet(name)
                self.assertEqual(frage(dev, "~" + "A" * lang + ende), "~MLLERR %s\r\n" % unbekannt)
                self.assertEqual(frage(dev, "~" + "A" * (lang + 1) + ende), "~MLLERR %s\r\n" % zu_lang)
                self.assertEqual(frage(dev, "~MLLIDENT 1" + ende + "~MLLIDENT 0" + ende), "")

    def test_identity_nur_bei_zza_und_svp(self):
        for name in ("zza", "svp"):
            self.assertTrue(frage(geraet(name)[0], "~MLLIDENTITY\r\n").startswith("~MLLIDENTITY type="))
        self.assertEqual(frage(geraet("picosound")[0], "~MLLIDENTITY\n"), "~MLLERR cmd\r\n")

    def test_reset_nur_beim_neuen_pico(self):
        dev, _ = geraet("lm_pico", stand="V2")
        vorher = dev.resets
        self.assertTrue(frage(dev, "~MLLRESET\n").startswith("~MLLRESET OK\r\n"))
        dev.clock.t += FG.ANLAUF + 0.1                              # der Pico startet nach dem Reset erst nach dem Anlauf
        dev.takt()
        self.assertTrue(bytes(dev.rx).decode().startswith("LEDs_AutoProg Ver 3: PICO"))
        dev.rx.clear()
        self.assertEqual(dev.resets, vorher + 1)
        for name, stand in (("lm_pico", "V1"), ("lm_esp32:esp32", "V2"), ("picosound", "V2")):
            self.assertEqual(frage(geraet(name, stand=stand)[0], "~MLLRESET\n"), "~MLLERR cmd\r\n", name)

    def test_zeichenweise_gesendet_wie_beim_nano(self):
        for name in ("svp", "picosound", "s88gateway", "zza", "lm_esp32:esp32", "dcc"):
            dev, _ = geraet(name)
            for zeichen in b"~MLLINFO\r\n":
                dev.receive(bytes([zeichen]), 115200)
            self.assertEqual(bytes(dev.rx).count(b"~MLLINFO type="), 1, name)


class Stoerungen(unittest.TestCase):

    def test_jede_stoerung_aendert_etwas_und_nur_ihre_meldung(self):
        richtig, boot = geraet("lm_nano:old", stand="V2")
        esp, esp_boot = geraet("lm_esp32:esp32", stand="V2")
        gut = {"startmeldung": frage(richtig, "#?\n"), "mllinfo": frage(esp, "~MLLINFO\n"), "bootmeldung": boot}
        for name, (_, felder) in FF.STOERUNGEN.items():
            with self.subTest(stoerung=name):
                nano, boot = geraet("lm_nano:old", stand="V2", stoerungen=[name])
                esp, _ = geraet("lm_esp32:esp32", stand="V2", stoerungen=[name])
                ist = {"startmeldung": frage(nano, "#?\n"), "mllinfo": frage(esp, "~MLLINFO\n"), "bootmeldung": boot}
                geaendert = {k for k in ist if ist[k] != gut[k]}
                erwartet = set(felder)
                if name.startswith("boot_id"):
                    erwartet.discard("mllinfo")                      # der ESP32 meldet keine Bootloader-Kennung
                self.assertEqual(geaendert, erwartet)

    def test_bootkennung_beim_sicherungsverteiler(self):
        for art, name, hw in (("nano_old", "boot_id_wrong", "DA:N"), ("nano_new", "boot_id_wrong", "DA:O"), ("nano_old", "boot_id_unknown", "DA"), ("nano_full", "boot_id_unknown", "DE")):
            dev, _ = geraet("svp", art=art, stand="V2", stoerungen=[name])
            self.assertIn("hw=AM328(%s)\r\n" % hw, frage(dev, "~MLLINFO\n"))

    def test_verspaetete_antwort(self):
        dev, _ = geraet("lm_pico", stoerungen=["mllinfo_late"])
        self.assertEqual(frage(dev, "~MLLINFO\n"), "")
        dev.clock.t += 2.9
        dev.takt()
        self.assertEqual(bytes(dev.rx), b"")
        dev.clock.t += 0.2
        dev.takt()
        self.assertIn(b"type=LICHTMASCHINE", bytes(dev.rx))

    def test_rechter_arduino(self):
        """Störungen und eigene Texte wirken auch hier; die Antwort endet immer mit '\\n' allein."""
        # gut = "~MLLINFO type=DCC_INTERFACE platform=Classic ver=1.62\n"  # v1.02 (entfallen)
        gut = "~MLLINFO type=DCC_INTERFACE platform=Classic ver=1.63\n"  # v1.02
        for befehl in ("#?\r\n", "~MLLINFO\n", "Muell #?\n", "~MLLI#?\n", "#?~MLLINFO\r"):
            self.assertEqual(frage(geraet("dcc", stand="V1")[0], befehl), gut, befehl)
        for befehl in ("#? \n", "#?x\n", "~MLLINFO", "~mllinfo\n", "~MLLIDENT 1\n", "?\n"):
            self.assertEqual(frage(geraet("dcc", stand="V1")[0], befehl), "", befehl)
        for kw, text in ((dict(stoerungen=["no_mllinfo"]), ""), (dict(stoerungen=["mllinfo_error"]), "~MLLERR cmd\n"), (dict(mllinfo="~MLLINFO type=X"), "~MLLINFO type=X\n"),
                         # (dict(stoerungen=["mllinfo_no_version"]), gut.replace(" ver=1.62", "")), (dict(stoerungen=["mllinfo_late"]), "")):  # v1.02 (entfallen)
                         (dict(stoerungen=["mllinfo_no_version"]), gut.replace(" ver=1.63", "")), (dict(stoerungen=["mllinfo_late"]), "")):  # v1.02
            self.assertEqual(frage(geraet("dcc", stand="V1", **kw)[0], "#?\n"), text, kw)

    def test_eigene_texte(self):
        dev, boot = geraet("lm_esp32:esp32", mllinfo="~MLLINFO type=X", startmeldung="none", bootmeldung="Hallo")
        self.assertEqual(boot, "rst:0x1 (POWERON),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\nHallo\r\n")
        self.assertEqual(frage(dev, "~MLLINFO\n#?\n"), "~MLLINFO type=X\r\n")

    def test_unbekannte_angaben(self):
        for kw in (dict(stand="V9"), dict(stoerungen=["gibt_es_nicht"])):
            with self.assertRaises(ValueError):
                geraet("lm_esp32:esp32", **kw)


class AbfrageVonWebmll(FakeAnschluss):
    """Die echte Abfrage von webMLL (Query_Info, Query_Nano_Device) und die Regel der Geräteauswahl an den Fakes."""

    PORT = "COM41"

    def setUp(self):
        super().setUp()
        for d in (M07.SERVO_PORTS, N.OTHER_TYPES):
            d.pop(self.PORT, None)
            self.addCleanup(d.pop, self.PORT, None)

    def _info(self, name, **kw):
        """Antwort wie in _info_one der Geräteauswahl; (nano, fw)."""
        art, fw = FF.alle().get(name) or FF.GERAETE[name]
        dev = self.bus.add(self.PORT, art, fw=fw, **kw)
        dev.boot_until = 0.0                                         # der Bootloader ist vorbei
        dev.anlauf_bis = 0.0                                         # der Anlauf nach dem Reset ist vorbei
        if dev.nano:
            return N.Query_Nano_Device(self.PORT, 0.15)
        return None, N.Query_Info(self.PORT, "esp32" if dev.is_esp else "pico", 0.3, with_cfg=False)[1]

    def test_jedes_unterstuetzte_geraet_wird_erkannt(self):
        """Zu jedem Gerät aus csv/Lichtmaschinen_prop.json gibt es ein Fake, das die Geräteauswahl als dieses Gerät einordnet."""
        fakes = {"Classic": ("lm_nano:new",), "Mini": ("lm_nano:new",), "Uno": ("lm_uno",), "Pro": ("lm_esp32:esp32", "lm_esp32:s3"), "PicoZero": ("lm_pico",), "MoLLi": ("lm_pico",),
                 "MLL512V1": ("picoservo", "picosound", "pico2x3", "picosoundpro", "pico2x3pro", "picocharlieplexing"),
                 "MLLS88GWV1": ("s88gateway",), "ZZA": ("zza",), "SVP": ("svp:old", "svp:new", "svp:full"),
                 "DCC": ("dcc", "selectrix", "loconet"), "COMM": ("dcc", "selectrix", "loconet"), "TinyUniProg": ("tinyuniprog",)}  # der rechte Arduino heisst in main DCC, im Testordner COMM (Kommunikations-Arduino); identity enthaelt DCC_INTERFACE usw.
        geraete = SP.load_devices(BASIS)
        bekannt = {d["key"] for d in geraete}
        self.assertEqual(bekannt - set(fakes), set(), "neues Gerät in Lichtmaschinen_prop.json: Fake ergänzen")
        for key, namen in fakes.items():
            if key not in bekannt:                                   # ein älterer Stand von webMLL
                continue
            for name in namen:
                art, typ = FF.alle().get(name) or FF.GERAETE[name]
                sets = {str(s).lower() for s in UD.platforms_for_port(usb_port(self.PORT, art))}
                for stand in FF.finde(typ, art).staende:
                    if stand == "V0":
                        continue                                     # beantwortet keine Abfrage
                    with self.subTest(key=key, geraet=name, stand=stand):
                        nano, fw = self._info(name, stand=stand)
                        if key == "TinyUniProg":  # beantwortet keine Abfrage
                            self.assertFalse(nano or fw)
                        else:  # der rechte Arduino antwortet ab V1 mit seiner Kennung (type=DCC_INTERFACE platform=Classic)
                            self.assertTrue(nano or fw)
                        info = dict(fw) if fw else ({"kind": "nano"} if nano else None)
                        if fw:
                            info["kind"] = "lm" if fw.get("type") == FF.LM else "other"
                        ev = DR.evaluate_port(DR.build_spec(key, geraete), {"dev": self.PORT, "usb_group": "", "sets": sets, "info": info}, False)
                        self.assertEqual(ev["reason"], "identity" if key == "DCC" and stand != "V0" else "own")  # key DCC (main) kennt die Typen der drei Sketche nicht als eigene Kennung, sie sind über allow_identity_change wählbar
                        self.assertEqual((ev["visible"], ev["sel"]), (True, True))

    def test_nano_startmeldung(self):
        nano, fw = self._info("lm_nano:old")
        self.assertEqual((nano["board"].split("(")[0], nano["ver"], nano["date"], fw), ("AM328", "3.6.0", "16.12.26 10:00", None))
        self.assertEqual(self._info("lm_nano:new", stand="V0"), (None, None))

    def test_sicherungsverteiler(self):
        nano, fw = self._info("svp", stand="V2")
        self.assertIsNone(nano)
        self.assertEqual((fw["type"], fw["hw"]), ("SICHERUNGSVERTEILER", "AM328(DA:N)"))
        self.assertEqual(N.OTHER_TYPES[self.PORT], "SICHERUNGSVERTEILER")

    def test_stoerungen_am_nano(self):
        for name in ("silent", "no_start_message", "wrong_start_message", "start_message_truncated"):
            self.assertEqual(self._info("lm_nano:new", stoerungen=[name]), (None, None), name)
        self.assertEqual(self._info("lm_nano:new", stoerungen=["start_message_other_board"])[0]["board"], "ESP32")
        self.assertEqual(self._info("lm_nano:new", stoerungen=["start_message_no_version"])[0]["ver"], "")
        self.assertEqual(self._info("lm_nano:new", stoerungen=["start_message_no_leds"])[0]["ver"], "3.6.0")
        self.assertEqual(self._info("lm_nano:new", stoerungen=["wrong_boot_message"])[0]["board"].split("(")[0], "AM328")

    def test_stoerungen_bei_mllinfo(self):
        """Was webMLL heute aus fehlenden und falschen Antworten liest; es darf nie ein Fehler auftreten."""
        for name in ("silent", "no_mllinfo", "mllinfo_late"):
            self.assertIsNone(self._info("lm_esp32:esp32", stoerungen=[name])[1], name)
        self.assertEqual(self._info("lm_esp32:esp32", stoerungen=["mllinfo_error"])[1], {"_err": "1"})
        for name in ("mllinfo_empty", "mllinfo_no_type", "mllinfo_empty_type"):
            self.assertFalse((self._info("lm_esp32:esp32", stoerungen=[name])[1] or {}).get("type"), name)
        self.assertIn(self._info("lm_esp32:esp32", stoerungen=["mllinfo_empty_type"])[1]["platform"], ("PRO", "ESP32"))   # das Feld hinter dem leeren type= bleibt erhalten
        for name, feld, wert in (("mllinfo_unknown_type", "type", "UNBEKANNT"), ("mllinfo_unknown_platform", "platform", "XYZ"), ("mllinfo_unknown_chip", "hw", "XYZ"),
                                 ("mllinfo_other_chip", "hw", "ESP32S3"), ("mllinfo_no_version", "type", FF.LM), ("mllinfo_no_platform", "type", FF.LM),
                                 ("mllinfo_garbage", "type", FF.LM)):
            self.assertEqual(self._info("lm_esp32:esp32", stand="V2", stoerungen=[name])[1][feld], wert, name)

    def test_firmware_ohne_protokoll(self):
        for name in FF.alle():
            self.assertIsNone(self._info(name, stand="V0")[1], name)


class TinyUniProg(unittest.TestCase):
    """Programmiergerät: STK500 mit den Antworten von 02.Tiny_UniProg.ino und ein ATtiny85 dahinter."""

    def setUp(self):
        self.dev, _ = geraet("tinyuniprog")

    def stk(self, *teile):
        self.dev.receive(b"".join(t if isinstance(t, bytes) else bytes([t]) for t in teile), 19200)
        antwort = bytes(self.dev.rx)
        self.dev.rx.clear()
        return antwort

    def test_bootmeldung_kommt_nur_ohne_verkehr(self):
        for stand, kopf in (("V0", "Hardi\t"), ("V1", "Hardi   V.1.3\t"), ("V2", "Hardi   V.1.3 AM328(DE)\t")):
            dev, start = geraet("tinyuniprog", stand=stand)
            self.assertEqual(start, "")
            dev.clock.t += 0.6
            dev.takt()
            self.assertIn(("ArduinoISP Tiny_UniProg by " + kopf).encode(), bytes(dev.rx))
        self.assertEqual(self.stk(b"0 "), b"\x14\x10")
        self.dev.clock.t += 5
        self.dev.takt()
        self.assertEqual(bytes(self.dev.rx), b"")

    def test_abfragen(self):
        self.assertEqual(self.stk(b"1 "), b"\x14AVR ISP\x10")
        self.assertEqual([self.stk(b"A", p, b" ")[1] for p in (0x80, 0x81, 0x82, 0x93, 0x98)], [2, 1, 18, ord("S"), 0])
        self.assertEqual(self.stk(b"u "), b"\x14\x1e\x93\x0b\x10")
        self.assertEqual(b"".join(self.stk(b"V\x30\x00", k, b"\x00 ")[1:2] for k in range(3)), b"\x1e\x93\x0b")
        self.assertEqual((self.stk(b" "), self.stk(b"z "), self.stk(b"0x"), self.stk(b"d\x00\x01X")), (b"\x15", b"\x12", b"\x15", b"\x11"))
        self.assertEqual((self.stk(b"d"), self.stk(b"\x00\x02F"), self.stk(b"ab "), self.stk(b"\x60\x00\x00 "), self.stk(b"a\x00 ")), (b"", b"", b"\x14\x10", b"\x14\x10", b"\x14\x10"))

    def test_schreiben_lesen_loeschen(self):
        seite = bytes(range(64))
        self.assertEqual((self.stk(b"U\x20\x00 "), self.stk(b"d\x00\x40F", seite, b" ")), (b"\x14\x10",) * 2)
        self.assertEqual(self.stk(b"t\x00\x40F "), b"\x14" + seite + b"\x10")
        self.assertEqual(bytes(self.dev.target.flash[64:128]), seite)
        self.assertEqual(self.dev.flash.count(0xFF), FG.FLASH_SIZE)       # der Uno selbst bleibt unverändert
        self.assertEqual((self.stk(b"d\x00\x02E\x01\x02 "), self.stk(b"t\x00\x02E ")), (b"\x14\x10", b"\x14\x01\x02\x10"))
        self.stk(b"V\xac\xa8\x00\xd7 ")                                  # EESAVE programmiert
        self.assertEqual(self.stk(b"V\x58\x08\x00\x00 "), b"\x14\xd7\x10")
        self.stk(b"V\xac\x80\x00\x00 ")
        self.assertEqual((self.dev.target.flash.count(0xFF), bytes(self.dev.target.eeprom[64:66])), (8192, b"\x01\x02"))
        self.stk(b"V\xac\xa8\x00\xdf V\xac\x80\x00\x00 ")
        self.assertEqual(self.dev.target.eeprom.count(0xFF), 512)
        self.dev.target.flash[:64] = seite
        self.dev.reset()
        self.assertEqual(bytes(self.dev.target.flash[:64]), seite)        # ein Reset des Uno ändert den ATtiny nicht

    def test_bootloader_des_uno_bleibt_erreichbar(self):
        self.dev.reset()
        self.dev.receive(b"u ", 115200)
        self.assertEqual(bytes(self.dev.rx), b"\x14" + FG.SIG_328P + b"\x10")
        self.dev.rx.clear()
        self.dev.receive(b"B\x86" + bytes(19) + b" ", 115200)
        self.assertTrue(self.dev.in_bootloader())
        self.dev.rx.clear()
        self.dev.receive(b"B\x14" + bytes(19) + b" u ", 115200)          # com0com ohne Baudrate: avrdude für den ATtiny
        self.assertEqual(bytes(self.dev.rx), b"\x14\x10\x14\x1e\x93\x0b\x10")
        self.assertFalse(self.dev.in_bootloader())


class UsbKennung(unittest.TestCase):
    """Erkennung nach VID, PID und Texten mit den echten Regeln (detectionRules)."""

    TYP = {"nano_old": "Nano", "nano_new": "Nano", "nano_full": "Nano", "uno": "Nano", "esp32": "ESP32", "esp32_no_cfg": "ESP32", "esp32s3": "ESP32", "pico": "Pico"}

    def test_jede_art_wird_an_der_kennung_erkannt(self):
        self.assertEqual(set(self.TYP), set(FG.KINDS) - {"silent"})
        for art, typ in self.TYP.items():
            for linux in (False, True):
                with self.subTest(art=art, linux=linux), mock.patch.object(ST, "testfake_plattform", side_effect=AssertionError("Typ kommt aus der Art statt aus der USB-Kennung")):
                    port = usb_port("COM41", art, linux=linux)
                    self.assertEqual(M07.Classify_Port(port), typ)
                    self.assertTrue(ST.ist_testfake(port))
                    self.assertEqual("%04X:%04X" % (port.vid, port.pid), FF.USB_JE_ART[art])

    def test_chip_der_lichtmaschine_pro(self):
        for kw, chip in ((dict(art="esp32"), "ESP32"), (dict(art="esp32s3"), "ESP32S3"), (dict(art="esp32s3", usbid="303a:1001"), "ESP32S3_USB")):
            for linux in (False, True):
                self.assertEqual(UD.chip_for_port(usb_port("COM41", linux=linux, **kw)), chip)

    def test_andere_kennung_gilt_statt_der_art(self):
        self.assertEqual(M07.Classify_Port(usb_port("COM41", "nano_new", usbid="2E8A:000A")), "Pico")
        self.assertEqual(M07.Classify_Port(usb_port("COM41", "nano_new", usbid="0403:6001")), "Nano")
        self.assertEqual(M07.Classify_Port(usb_port("COM41", "nano_new", usbid="1234:5678")), "")      # fremder Chip: nicht erkannt, wie beim echten Gerät

    def test_ohne_kennung_gilt_die_art(self):
        port = usb_port("COM41", "esp32", usbid="none")
        self.assertEqual((port.vid, port.hwid), (None, "com0com"))
        with mock.patch.object(ST, "testfake_plattform", return_value="ESP32"):
            self.assertEqual(M07.Classify_Port(port), "ESP32")
        self.assertIsNone(FF.usb_daten("silent"))

    def test_ungueltige_kennung(self):
        for text in ("1A86", "1A86:75", "XYZW:1234", "1A86-7523"):
            with self.assertRaises(ValueError):
                FF.usb_daten("nano_new", text)

    def test_linux_aendert_nur_die_texte(self):
        for art in self.TYP:
            windows, linux = FF.usb_daten(art), FF.usb_daten(art, linux=True)
            self.assertEqual(windows["usbid"], linux["usbid"])
            self.assertNotEqual(windows["description"], linux["description"])

    def test_dateien_eintragen_und_entfernen(self):
        with tempfile.TemporaryDirectory() as ordner, mock.patch.dict(os.environ, {"MLL_DATA_DIR": ordner}), \
                mock.patch.object(ST, "com0com_registry", return_value={r"\Device\com0com20": "COM41", r"\Device\com0com21": "COM43"}):
            FS._partner_eintragen("COM41", "Fake", "pico", FF.usb_daten("pico"))
            FS._partner_eintragen("COM43", "Fake", "nano_old", FF.usb_daten("nano_old"))
            self.assertEqual([(p.device, p.vid, p.pid) for p in ST.com0com_extra([])], [("COM41", 0x2E8A, 0x000A), ("COM43", 0x1A86, 0x7523)])
            FS._partner_eintragen("COM41", None, None, None)
            self.assertEqual([(p.device, p.vid) for p in ST.com0com_extra([])], [("COM41", None), ("COM43", 0x1A86)])
            with open(os.path.join(ordner, "com0com_test_usb.json"), "w", encoding="utf-8") as f:
                f.write("[kaputt")
            self.assertEqual([p.vid for p in ST.com0com_extra([])], [None, None])                      # eine kaputte Datei stört die Liste nicht
            for port, wert, offen in (("com41", True, {"COM41"}), ("COM43", True, {"COM41", "COM43"}), ("COM41", None, {"COM43"})):
                FS._eintragen(ST.TEST_OFFEN, port, wert)
                self.assertEqual(ST.com0com_fake_ports(), offen)


class Startskript(unittest.TestCase):

    def test_liste_nennt_alle_geraete_und_stoerungen(self):
        aus = io.StringIO()
        with contextlib.redirect_stdout(aus):
            self.assertEqual(FS.main(["--list"]), 0)
        for name in list(FF.GERAETE) + list(FF.STOERUNGEN):
            self.assertIn(" %s " % name, aus.getvalue())

    def test_bootloader_bei_jedem_atmega(self):
        """Der Bootloader kommt aus dem Board des Geräts, nicht aus einer Liste von Geräten."""
        for name, (art, _) in FF.GERAETE.items():
            moeglich = {"old": "nano_old", "new": "nano_new", "full": "nano_full"} if art in FF.NANO else {"full": "uno"} if art == "uno" else {}
            self.assertEqual(bool(moeglich), FG.KINDS[art]["nano"], name)
            for boot in FF.BOOTLOADER:
                if boot in moeglich:
                    self.assertEqual(FF.hardware(name, boot=boot), moeglich[boot], name)
                else:
                    with self.assertRaises(ValueError, msg=(name, boot)):
                        FF.hardware(name, boot=boot)
            self.assertIsNone(FF.hardware(name))

    def test_chip_nur_beim_esp32(self):
        self.assertEqual((FF.hardware("lm_esp32", chip="esp32"), FF.hardware("lm_esp32", chip="s3"), FF.hardware("lm_esp32")), ("esp32", "esp32s3", None))
        for name in ("lm_nano", "lm_pico", "zza", "picosound"):
            with self.assertRaises(ValueError, msg=name):
                FF.hardware(name, chip="s3")

    def test_jedes_geraet_hat_v0_bis_v2(self):
        for f in FF.KATALOG + (FF.finde("MEINGERAET", "pico"),):
            self.assertEqual(tuple(f.staende), FF.STAENDE, f.name)
            for art in f.arten:
                self.assertEqual(FG.FakeDevice(art, fw=f.typ).stand, "V2")

    def test_v2_meldet_immer_die_hardware(self):
        """Nur V2 nennt die Hardware, und zwar immer die der Art (KINDS), auch mit jedem Bootloader."""
        for name, (art, typ) in FF.alle().items():
            for stand in FF.finde(typ, art).staende:
                dev, boot = geraet(name, stand=stand)
                if dev.isp:                                          # meldet sich erst nach 0,5 s
                    dev.clock.t += FG.ISP_WAIT + 0.1
                    dev.takt()
                    boot = bytes(dev.rx).decode("utf-8")
                meldung = boot if dev.nano and "hw=" not in dev.fws.info else frage(dev, "~MLLINFO\n")
                kennung = " " + FG.KINDS[art]["hw"] if dev.nano and "hw=" not in dev.fws.info else "hw=" + FG.KINDS[art]["hw"]
                self.assertEqual(kennung + " " in meldung.replace("\r", " ").replace("\n", " ").replace("\t", " "), stand == "V2", (name, stand, meldung))

    def test_falsche_kombinationen(self):
        port = ["--port", "COM1"]
        for argumente in (["--device", "picosound"], ["--device", "lm_nano", "--type", "nano_new", "--bootloader", "old"] + port,
                          ["--device", "lm_esp32", "--bootloader", "old"] + port, ["--device", "lm_uno", "--bootloader", "old"] + port,
                          ["--device", "lm_nano", "--variant", "s3"] + port, ["--device", "zza", "--type", "nano_new"] + port,
                          ["--device", "lm_esp32", "--bootmessage=V3"] + port, ["--fw", "FREI", "--type", "esp32"] + port):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ende:
                FS.main(argumente)
            self.assertEqual(ende.exception.code, 2, argumente)


if __name__ == "__main__":
    unittest.main()
