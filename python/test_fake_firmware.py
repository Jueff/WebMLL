# Datei-Version: 1.00 (2026-12-26) - test_fake_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fake_firmware.py
# Path:           test_fake_firmware.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu: alle Geräte, Firmwarestände und Störungen der Fakes (fake_firmware.py) gegen die echte Abfrage von webMLL (M07_COM_Port_New) und die Regeln der Geräteauswahl
# ----------------------------------------------------------------------------------------------
"""Die Fakes aller unterstützten Geräte: exakte Texte der Firmware und was webMLL daraus liest. Ohne Hardware, unter Windows und Linux."""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import serial  # noqa: E402
from serial.tools.list_ports_common import ListPortInfo  # noqa: E402

import fake_firmware as FF  # noqa: E402
import fake_geraete as FG  # noqa: E402
import fake_start as FS  # noqa: E402
import headless.headless_usb_detect as UD  # noqa: E402
import proggen.M07_COM_Port as M07  # noqa: E402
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
    art, fw = FF.alle()[kurzname]
    uhr = Uhr()
    dev = FG.FakeDevice(kw.pop("art", art), fw=fw, clock=uhr, **kw)
    uhr.t += FG.BOOT_WINDOW + 0.1
    dev.takt()
    start = bytes(dev.rx).decode("utf-8")
    dev.rx.clear()
    return dev, start


def frage(dev, text):
    dev.receive(text.encode("utf-8"), 115200)
    antwort = bytes(dev.rx)
    dev.rx.clear()
    return antwort.decode("utf-8", errors="replace")


class TexteDerFirmware(unittest.TestCase):
    """Wortlaut je Gerät und Stand. Die Texte stehen hier ein zweites Mal, damit eine Änderung am Katalog auffällt."""

    INFO = {
        ("lm_esp32:esp32", "V2"): LM + "platform=ESP32 ver=6.36",
        ("lm_esp32:esp32", "V3"): LM + "platform=PRO hw=ESP32 ver=6.78",
        ("lm_esp32:s3", "V2"): LM + "platform=ESP32S3 ver=6.36",
        ("lm_esp32:s3", "V3"): LM + "platform=PRO hw=ESP32S3 ver=6.78",
        ("lm_pico", "V2"): LM + "platform=PICO ver=6.36",
        ("lm_pico", "V3"): LM + "platform=PICO hw=RP2040 ver=6.78",
        ("picoservo", "V1"): "type=PICOSERVO ver=1.1",
        ("picoservo", "V2"): "type=PICOSERVO platform=MLL512V1 ver=1.1",
        ("picoservo", "V3"): "type=PICOSERVO platform=MLL512V1 hw=RP2040 ver=1.3",
        ("picosound", "V1"): "type=PICOSOUND ver=1.1",
        ("picosound", "V2"): "type=PICOSOUND platform=MLL512V1 ver=1.1",
        ("picosound", "V3"): "type=PICOSOUND platform=MLL512V1 hw=RP2040 ver=1.2",
        ("pico2x3", "V1"): "type=PICO2X3 ver=1.1",
        ("pico2x3", "V2"): "type=PICO2X3 platform=MLL512V1 ver=1.1",
        ("pico2x3", "V3"): "type=PICO2X3 platform=MLL512V1 hw=RP2040 ver=1.3",
        ("picosoundpro", "V3"): "type=PICOSOUNDPRO platform=MLL512V1 hw=RP2040 ver=0.5",
        ("pico2x3pro", "V3"): "type=PICO2X3PRO platform=MLL512V1 hw=RP2040 ver=0.5",
        ("picocharlieplexing", "V3"): "type=PICOCHARLIEPLEXING platform=MLL512V1 hw=RP2040 ver=0.5",
        ("s88gateway", "V2"): "type=S88GATEWAY ver=0.1 platform=MLLS88GWV1",
        ("s88gateway", "V3"): "type=S88GATEWAY hw=RP2040 ver=0.6 platform=MLLS88GWV1",
        ("zza", "V2"): "type=ZUGZIELANZEIGER platform=ZZA ver=1.03",
        ("svp", "V1"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.00",
        ("svp", "V2"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.00",
        ("svp", "V3"): "type=SICHERUNGSVERTEILER platform=SVP ver=1.01 hw=AM328(DA:N)",
    }

    def test_mllinfo_jedes_geraet_und_jeder_stand(self):
        for name, (art, typ) in FF.alle().items():
            for stand in FF.finde(typ, art).staende:
                erwartet = self.INFO.get((name, stand))
                with self.subTest(geraet=name, stand=stand):
                    dev, _ = geraet(name, stand=stand)
                    self.assertEqual(frage(dev, "~MLLINFO\n"), "~MLLINFO %s\r\n" % erwartet if erwartet else "")

    def test_startmeldung_der_lichtmaschinen(self):
        for name, token, neu in (("lm_nano:old", "AM328", "AM328(DA:O)"), ("lm_nano:new", "AM328", "AM328(DA:N)"), ("lm_nano:full", "AM328", "AM328(DE)"),
                                 ("lm_uno", "AM328", "AM328(DE)"), ("lm_esp32:esp32", "ESP32", "ESP32"), ("lm_esp32:s3", "ESP32S3", "ESP32S3"), ("lm_pico", "PICO", "PICO")):
            for stand, t in (("V2", token), ("V3", neu)):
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
        erwartet = {("s88gateway", "V3"): hilfe}
        for stand in ("V2", "V3"):
            erwartet["svp", stand] = "~MLLINFO %s\r\n" % self.INFO["svp", stand]
        for name, (art, typ) in FF.alle().items():
            if typ != FF.LM:
                for stand in FF.finde(typ, art).staende:
                    with self.subTest(geraet=name, stand=stand):
                        self.assertEqual(frage(geraet(name, stand=stand)[0], "#?\r\n"), erwartet.get((name, stand), ""))

    def test_bootmeldungen_der_anderen_geraete(self):
        self.assertEqual(geraet("picosound")[1], "")                 # still, solange der Debug-Taster nicht gedrückt ist
        self.assertTrue(geraet("picosound", bootmeldung="debug")[1].startswith("MobaLedLib Pico 6x Sound ATTiny V1.2\r\n"))
        self.assertEqual(geraet("dcc")[1], "\nDCC_Rail_Decoder Serial Version 1.61\n")
        self.assertEqual(geraet("selectrix")[1], "\nSelectrix_Interface 1.5\n")
        self.assertIn("LNet_Decoder Serial Version 1.2\n", geraet("loconet")[1])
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
        dev, _ = geraet("lm_pico", stand="V3")
        vorher = dev.resets
        self.assertTrue(frage(dev, "~MLLRESET\n").startswith("~MLLRESET OK\r\nLEDs_AutoProg Ver 3: PICO"))
        self.assertEqual(dev.resets, vorher + 1)
        for name, stand in (("lm_pico", "V2"), ("lm_esp32:esp32", "V3"), ("picosound", "V3")):
            self.assertEqual(frage(geraet(name, stand=stand)[0], "~MLLRESET\n"), "~MLLERR cmd\r\n", name)

    def test_zeichenweise_gesendet_wie_beim_nano(self):
        for name in ("svp", "picosound", "s88gateway", "zza", "lm_esp32:esp32"):
            dev, _ = geraet(name)
            for zeichen in b"~MLLINFO\r\n":
                dev.receive(bytes([zeichen]), 115200)
            self.assertEqual(bytes(dev.rx).count(b"~MLLINFO type="), 1, name)


class Stoerungen(unittest.TestCase):

    def test_jede_stoerung_aendert_etwas_und_nur_ihre_meldung(self):
        richtig, boot = geraet("lm_nano:old", stand="V3")
        esp, esp_boot = geraet("lm_esp32:esp32", stand="V3")
        gut = {"startmeldung": frage(richtig, "#?\n"), "mllinfo": frage(esp, "~MLLINFO\n"), "bootmeldung": boot}
        for name, (_, felder) in FF.STOERUNGEN.items():
            with self.subTest(stoerung=name):
                nano, boot = geraet("lm_nano:old", stand="V3", stoerungen=[name])
                esp, _ = geraet("lm_esp32:esp32", stand="V3", stoerungen=[name])
                ist = {"startmeldung": frage(nano, "#?\n"), "mllinfo": frage(esp, "~MLLINFO\n"), "bootmeldung": boot}
                geaendert = {k for k in ist if ist[k] != gut[k]}
                erwartet = set(felder)
                if name.startswith("boot_id"):
                    erwartet.discard("mllinfo")                      # der ESP32 meldet keine Bootloader-Kennung
                self.assertEqual(geaendert, erwartet)

    def test_bootkennung_beim_sicherungsverteiler(self):
        for art, name, hw in (("nano_old", "boot_id_wrong", "DA:N"), ("nano_new", "boot_id_wrong", "DA:O"), ("nano_old", "boot_id_unknown", "DA"), ("nano_full", "boot_id_unknown", "DE")):
            dev, _ = geraet("svp", art=art, stand="V3", stoerungen=[name])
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

    def test_eigene_texte(self):
        dev, boot = geraet("lm_esp32:esp32", mllinfo="~MLLINFO type=X", startmeldung="none", bootmeldung="Hallo")
        self.assertEqual(boot, "rst:0x1 (POWERON),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\nHallo\r\n")
        self.assertEqual(frage(dev, "~MLLINFO\n#?\n"), "~MLLINFO type=X\r\n")

    def test_unbekannte_angaben(self):
        for kw in (dict(stand="V1"), dict(stoerungen=["gibt_es_nicht"])):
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
        art, fw = FF.alle()[name]
        dev = self.bus.add(self.PORT, art, fw=fw, **kw)
        dev.boot_until = 0.0                                         # der Bootloader ist vorbei
        if dev.nano:
            return N.Query_Nano_Device(self.PORT, 0.15)
        return None, N.Query_Info(self.PORT, "esp32" if dev.is_esp else "pico", 0.3, with_cfg=False)[1]

    def test_jedes_unterstuetzte_geraet_wird_erkannt(self):
        """Zu jedem Gerät aus csv/Lichtmaschinen_prop.json gibt es ein Fake, das die Geräteauswahl als dieses Gerät einordnet."""
        fakes = {"Classic": ("lm_nano:new",), "Mini": ("lm_nano:new",), "Uno": ("lm_uno",), "Pro": ("lm_esp32:esp32", "lm_esp32:s3"), "PicoZero": ("lm_pico",), "MoLLi": ("lm_pico",),
                 "MLL512V1": ("picoservo", "picosound", "pico2x3", "picosoundpro", "pico2x3pro", "picocharlieplexing"),
                 "MLLS88GWV1": ("s88gateway",), "ZZA": ("zza",), "SVP": ("svp",)}
        geraete = SP.load_devices(BASIS)
        self.assertEqual({d["key"] for d in geraete}, set(fakes), "neues Gerät in Lichtmaschinen_prop.json: Fake ergänzen")
        for key, namen in fakes.items():
            for name in namen:
                art, typ = FF.alle()[name]
                port = ListPortInfo(self.PORT, skip_link_detection=True)
                port.hwid, port.description = "com0com", FS.NAMEN_JE_ART[FS._art_gruppe(art)]
                sets = {str(s).lower() for s in UD.platforms_for_port(port)}
                for stand in FF.finde(typ, art).staende:
                    if stand in ("V0", "V1"):
                        continue                                     # Stand 'old' der Module meldet die Plattform noch nicht
                    with self.subTest(key=key, geraet=name, stand=stand):
                        nano, fw = self._info(name, stand=stand)
                        self.assertTrue(nano or fw)
                        info = dict(fw) if fw else {"kind": "nano"}
                        if fw:
                            info["kind"] = "lm" if fw.get("type") == FF.LM else "other"
                        ev = DR.evaluate_port(DR.build_spec(key, geraete), {"dev": self.PORT, "usb_group": "", "sets": sets, "info": info}, False)
                        self.assertEqual((ev["reason"], ev["visible"], ev["sel"]), ("own", True, True))

    def test_nano_startmeldung(self):
        nano, fw = self._info("lm_nano:old")
        self.assertEqual((nano["board"], nano["ver"], nano["date"], fw), ("AM328", "3.6.0", "16.12.26 10:00", None))
        self.assertEqual(self._info("lm_nano:new", stand="V0"), (None, None))

    def test_sicherungsverteiler(self):
        self.assertEqual(self._info("svp", stand="V1"), (None, None))   # beantwortet '#?' noch nicht
        nano, fw = self._info("svp", stand="V3")
        self.assertIsNone(nano)
        self.assertEqual((fw["type"], fw["hw"]), ("SICHERUNGSVERTEILER", "AM328(DA:N)"))
        self.assertEqual(N.OTHER_TYPES[self.PORT], "SICHERUNGSVERTEILER")

    def test_stoerungen_am_nano(self):
        for name in ("silent", "no_start_message", "wrong_start_message", "start_message_truncated"):
            self.assertEqual(self._info("lm_nano:new", stoerungen=[name]), (None, None), name)
        self.assertEqual(self._info("lm_nano:new", stoerungen=["start_message_other_board"])[0]["board"], "ESP32")
        self.assertEqual(self._info("lm_nano:new", stoerungen=["start_message_no_version"])[0]["ver"], "")
        self.assertEqual(self._info("lm_nano:new", stoerungen=["start_message_no_leds"])[0]["ver"], "3.6.0")
        self.assertEqual(self._info("lm_nano:new", stoerungen=["wrong_boot_message"])[0]["board"], "AM328")

    def test_stoerungen_bei_mllinfo(self):
        """Was webMLL heute aus fehlenden und falschen Antworten liest; es darf nie ein Fehler auftreten."""
        for name in ("silent", "no_mllinfo", "mllinfo_late"):
            self.assertIsNone(self._info("lm_esp32:esp32", stoerungen=[name])[1], name)
        self.assertEqual(self._info("lm_esp32:esp32", stoerungen=["mllinfo_error"])[1], {"_err": "1"})
        # Heutiger Stand von Parse_Kv: hinter 'type=' ohne Wert wird das nächste Feld als Wert gelesen. Wird das behoben, gehört die Störung in die Schleife darunter.
        self.assertEqual(self._info("lm_esp32:esp32", stoerungen=["mllinfo_empty_type"])[1]["type"], "PLATFORM=ESP32")
        for name in ("mllinfo_empty", "mllinfo_no_type"):
            self.assertFalse((self._info("lm_esp32:esp32", stoerungen=[name])[1] or {}).get("type"), name)
        for name, feld, wert in (("mllinfo_unknown_type", "type", "UNBEKANNT"), ("mllinfo_unknown_platform", "platform", "XYZ"), ("mllinfo_unknown_chip", "hw", "XYZ"),
                                 ("mllinfo_other_chip", "hw", "ESP32S3"), ("mllinfo_no_version", "type", FF.LM), ("mllinfo_no_platform", "type", FF.LM),
                                 ("mllinfo_garbage", "type", FF.LM)):
            self.assertEqual(self._info("lm_esp32:esp32", stand="V3", stoerungen=[name])[1][feld], wert, name)

    def test_firmware_ohne_protokoll(self):
        for name in ("lm_esp32:esp32", "lm_pico", "picoservo", "picosound", "pico2x3"):
            self.assertIsNone(self._info(name, stand="V0")[1], name)


class Startskript(unittest.TestCase):

    def test_liste_nennt_alle_geraete_und_stoerungen(self):
        aus = io.StringIO()
        with contextlib.redirect_stdout(aus):
            self.assertEqual(FS.main(["--list"]), 0)
        for name in list(FF.GERAETE) + list(FF.STOERUNGEN):
            self.assertIn(" %s " % name, aus.getvalue())

    def test_bootloader_nur_bei_atmega(self):
        for name in ("lm_nano", "svp", "dcc", "selectrix", "loconet"):
            for bootloader, art in (("old", "nano_old"), ("new", "nano_new"), ("full", "nano_full"), (None, None)):
                self.assertEqual(FF.hardware(name, bootloader=bootloader), art, name)
        for name, (art, _) in FF.GERAETE.items():
            if not art.startswith("nano"):
                with self.assertRaises(ValueError, msg=name):
                    FF.hardware(name, bootloader="new")

    def test_chip_nur_beim_esp32(self):
        self.assertEqual((FF.hardware("lm_esp32", chip="esp32"), FF.hardware("lm_esp32", chip="s3"), FF.hardware("lm_esp32")), ("esp32", "esp32s3", None))
        for name in ("lm_nano", "lm_pico", "zza", "picosound"):
            with self.assertRaises(ValueError, msg=name):
                FF.hardware(name, chip="s3")

    def test_v3_meldet_immer_die_hardware(self):
        for f in FF.KATALOG:
            for stand, texte in f.staende.items():
                meldung = texte.info or texte.start
                self.assertEqual("hw=" in meldung or "{chip_hw}" in meldung, stand == "V3", (f.name, stand))

    def test_falsche_kombinationen(self):
        port = ["--port", "COM1"]
        for argumente in (["--device", "picosound"], ["--device", "lm_nano", "--type", "nano_new", "--bootloader", "old"] + port,
                          ["--device", "lm_esp32", "--bootloader", "old"] + port, ["--device", "lm_uno", "--bootloader", "old"] + port,
                          ["--device", "lm_nano", "--variant", "s3"] + port, ["--device", "zza", "--type", "nano_new"] + port,
                          ["--device", "lm_esp32", "--bootmessage=V1"] + port, ["--device", "lm_esp32", "--bootmessage=V9"] + port, ["--fw", "FREI", "--type", "esp32"] + port):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ende:
                FS.main(argumente)
            self.assertEqual(ende.exception.code, 2, argumente)


if __name__ == "__main__":
    unittest.main()
