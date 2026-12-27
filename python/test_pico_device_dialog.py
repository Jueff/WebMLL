# Datei-Version: 1.10 (2026-12-27) - test_pico_device_dialog.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pico_device_dialog.py
# Path:           test_pico_device_dialog.py
# Version:        1.10
# Last Update:    2026-12-27
# Author:         Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.10  2026-12-27  devices enthält das Programmiergerät Tiny-UniProg (Issue 283). Zeilen mit '# v1.10'
#   1.09  2026-12-26  Parse_Kv: ein Feld ohne Wert verschluckt das nächste Feld nicht. Zeilen mit '# v1.09'
#   1.08  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.07  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.06  2026-12-23  Plattform Uno (Gruppe AM328) in platforms der Lichtmaschinen_prop.json 1.19; platforms haben das Feld group; Geraet SVP (Sicherungsverteiler PRO). Zeilen mit '# v1.06'
#   1.05  2026-12-21  Regel b und c der Geräteauswahl (web_form_comport 1.63): Geräte anderer Hardware stehen mit 'Unbekannte Ports anzeigen' gesperrt in ihrer Gruppe, ZZA nur mit dem Kontrollkästchen; ~MLLIDENT nach der Hardware des gewählten Geräts; Lichtmaschinen_prop.json 1.18: Sound/Servo, S88 Gateway und ZZA stehen in devices (type, identity), platforms enthält nur AM328, ESP32 und PICO. Zeilen mit '# v1.05'
#   1.04  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.04)
#   1.03  2026-12-20  Eigene ZZA-Plattform und Bild in der Gerätesuche prüfen (Pull Request 247); Bild SoundServo_image.jpg für MLL512V1 (Pull Request 250). Zeilen mit '# v1.03'
#   1.02  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.01  2026-11-27  Normaler Modus (web_form_comport 1.52): nur Geraete des Typs des Blattes; platforms der Lichtmaschinen_prop.json 1.06 enthaelt auch AM328, ESP32, PICO;
#                     load_platforms liefert auch defaultDevice (web_startpage 1.14). Zeilen mit '# v1.01'
#   1.00  2026-11-26  Neu: Geraeteauswahl fuer die Firmware-Installation des Pico (web_form_comport 1.45, _fw_mode): nur Pico-Geraete, auch unbekannte und andere MobaLedLib Geraete
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_pico_device_dialog.py

Prueft die Regeln der Geraeteauswahl im Firmware-Modus ohne Browser: Liste (nur Pico-Geraete, Servo-Module waehlbar), Blatt und Build Optionen bleiben unveraendert.
Die Anschlussliste des Rechners wird ersetzt, es wird kein Anschluss geoeffnet."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir  # v1.04
#os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_test_")  # v1.04 (entfallen)
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")  # v1.04
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def port(device, vid, desc, pid=0x0001, serial=""):
    return SimpleNamespace(device=device, description=desc, hwid="USB VID:PID=%04X:%04X" % (vid, pid), vid=vid, pid=pid, serial_number=serial)


PORTS = [port("COM3", 0x1A86, "USB-SERIAL CH340 (COM3)", 0x7523),                 # Nano
         port("COM4", 0x10C4, "Silicon Labs CP210x USB to UART Bridge (COM4)", 0xEA60),  # ESP32
         port("COM5", 0x2E8A, "USB Serial Device (COM5)", 0x000A, "E661"),         # Pico
         port("COM6", 0x2E8A, "USB Serial Device (COM6)", 0x000A, "E662"),         # Pico, spaeter als Servo-Modul erkannt
         port("COM7", 0x0403, "FTDI Geraet (COM7)", 0x6001),                        # FTDI: gilt als Nano
         port("COM8", 0x1234, "Mystery Device (COM8)", 0x0001)]                    # keinem Typ zuzuordnen


class FirmwareDeviceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.F00_mainbuttons as F00
        import proggen.M07_COM_Port as M07
        import proggen.M07_COM_Port_New as M07New
        cls.F00, cls.M07, cls.M07New = F00, M07, M07New

    def setUp(self):
        self.form = self.F00.Select_COM_Port_UserForm
        self.original = self.M07.portlist.comports
        self.M07.portlist.comports = lambda include_links=False: list(PORTS)
        self.saved = (self.M07New.Ident_Send_Keepalive, self.M07New._Ident_Post)
        self.M07New.Ident_Send_Keepalive = lambda *a, **k: None
        self.M07New._Ident_Post = lambda *a, **k: None
        self.form._info_refresh = lambda *a, **k: None                        # keine Abfrage ueber die Anschluesse
        self.form._info, self.form._boot, self.form._boot_busy = {}, {}, set()
        self.form._rows, self.form._sel_dev, self.form._prev_devs, self.form._old_comport = [], None, None, None
        self.form._stored_port = ""
        self.form._show_unknown = False
        self.form._fw_platform, self.form._sel_user = "", False
        self.form._fw_mode = True

    def tearDown(self):
        self.form._fw_mode = False
        self.M07.portlist.comports = self.original
        self.M07New.Ident_Send_Keepalive, self.M07New._Ident_Post = self.saved
        self.M07.SERVO_PORTS.pop("COM6", None)

    def test_firmware_selection_blinks_with_mllident_for_the_selected_pico(self):  # v1.05: ~MLLIDENT nach der Hardware des gewaehlten Geraets, nicht nach dem Blatt
        import proggen.M07_COM_Port_New as N
        self.addCleanup(N.Ident_Set_Device, None, None)
        self.form._compute_new()
        sel = self.form._sel_dev
        self.assertIn(sel, ("COM5", "COM6"))
        self.assertIsNone(N._Ident_Board())                                            # nach dem Blatt gaebe es kein ~MLLIDENT (kein Pico im Blatt)
        self.assertEqual(N.Ident_Board_For(sel), "pico")                               # nach der Hardware des gewaehlten Geraets schon
        self.assertIsNone(N.Ident_Board_For("COM4"))                                   # ein anderer Anschluss: nicht
        self.form._show_unknown = True                                                  # mit Kontrollkaestchen: andere Hardware gesperrt in der Liste, ein unbekannter Anschluss
        self.form._compute_new()
        self.form._sel_dev = "COM8"
        self.form._compute_new()
        self.assertIsNone(N._IDENT_DEVICE["port"])                                     # unbekannter Anschluss: kein ~MLLIDENT

    def test_only_pico_devices_are_listed(self):
        self.form._compute_new()
        self.assertEqual([r["dev"] for r in self.form._rows], ["COM5", "COM6"])        # Nano, ESP32 und das unbekannte Geraet fehlen
        self.assertEqual({r["typ"] for r in self.form._rows}, {"Pico"})

    def test_unknown_ports_with_checkbox(self):
        self.form._show_unknown = True                                                 # Kontrollkaestchen eingeschaltet
        self.form._compute_new()
        rows = {r["dev"]: r["typ"] for r in self.form._rows}
        # self.assertEqual(rows, {"COM5": "Pico", "COM6": "Pico", "COM8": "unbekannt"})  # Nano und ESP32 bleiben ausgeschlossen  # v1.05 (entfallen)
        self.assertEqual(rows, {"COM5": "Pico", "COM6": "Pico", "COM8": "unbekannt", "COM3": "Classic", "COM7": "Classic", "COM4": "Pro"})  # v1.05: Regel b: andere Hardware in ihrer Gruppe, gesperrt
        self.assertEqual({r["dev"] for r in self.form._rows if self.form._is_selectable(r)}, {"COM5", "COM6", "COM8"})  # v1.05: ohne allowDeviceKeyChange

    def test_no_image_for_other_mobaledlib_devices(self):
        self.M07.SERVO_PORTS["COM6"] = "Servo"
        self.form._compute_new()
        self.form._sel_dev = "COM5"
        self.assertTrue(self.form._board_view()["image"])                              # Pico: Bild
        self.form._sel_dev = "COM6"
        self.assertEqual(self.form._board_view()["image"], "")                         # Andere MobaLedLib Geraete: kein Bild

    def test_device_with_same_platform_as_firmware_is_preferred(self):
        self.form._fw_platform = "MLL512V1"
        self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)
        self.form._info["COM5"] = (0, {"platform": "PICO", "ver": "1.0"}, 1)
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM6")                                   # COM5 waere sonst die erste Zeile
        self.form._sel_dev, self.form._sel_user = "COM5", True                         # eigene Wahl des Anwenders bleibt
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM5")

    def test_without_platform_the_first_device_is_selected(self):
        self.form._fw_platform = ""
        self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)
        self.form._compute_new()
        self.assertEqual(self.form._sel_dev, "COM5")

    def test_identity_string_is_parsed_tolerantly(self):
        kv = self.M07New._Kv
        for typ in ("PICOSERVO", "PICOSOUND", "PICO2X3"):                              # die Zeilen der Geraete
            self.assertEqual(kv("~MLLINFO type=%s platform=MLL512V1 ver=1.1\r\n" % typ, "~MLLINFO "),
                             {"type": typ, "platform": "MLL512V1", "ver": "1.1"})
        base = {"type": "PICOSERVO", "platform": "MLL512V1", "ver": "1.1"}
        cases = [
            "~MLLINFO type=PICOSERVO platform=MLL512V1 ver=1.1 neu=abc",               # unbekannter Schluessel wird ignoriert
            "~MLLINFO neu=abc type=PICOSERVO platform=MLL512V1 ver=1.1 nochmehr=1=2",
            "~MLLINFO type=PICOSERVO platform=MLL512V1 ver=1.1 allein",                # Eintrag ohne =
            "~MLLINFO TYPE=picoservo Platform=MLL512V1 VER=1.1",                       # Gross-/Kleinschreibung
            "~MLLINFO type=\"PICOSERVO\" platform='MLL512V1' ver=1.1",                  # Anfuehrungszeichen
            "~MLLINFO type=PICOSERVO,platform=MLL512V1;ver=1.1",                       # Komma und Semikolon
            "rst:0x1 (POWERON) ~MLLINFO   type=PICOSERVO   platform=MLL512V1\tver=1.1\x00",   # Zeichen davor, mehrere Trenner, Steuerzeichen
            "~MLLINFO type = PICOSERVO platform = MLL512V1 ver = 1.1",                 # Leerzeichen um das =
        ]
        for line in cases:
            got = kv(line, "~MLLINFO ")
            for key, value in base.items():
                self.assertEqual(got.get(key), value, line)
        self.assertIsNone(kv("~MLLINFO", "~MLLINFO "))                                  # Echo des Befehls ohne Angaben
        self.assertEqual(kv("~MLLINFO ", "~MLLINFO "), {})
        self.assertEqual(self.M07New.Parse_Kv("a=1 a=2"), {"a": "1"})                  # doppelter Schluessel: der erste gilt
        self.assertEqual(self.M07New.Parse_Kv(None), {})

    def test_empty_value_does_not_swallow_the_next_field(self):  # v1.09
        kv = self.M07New.Parse_Kv  # v1.09
        rest = {"platform": "ESP32", "ver": "6.77"}  # v1.09
        for text in ("type= platform=ESP32 ver=6.77", "type=   platform=ESP32 ver=6.77", "type = platform = ESP32 ver = 6.77", "type=, platform=ESP32 ver=6.77",
                     'type="" platform=ESP32 ver=6.77', "type=\tplatform=ESP32 ver=6.77\r\n"):  # v1.09
            self.assertEqual(kv(text), dict(rest, type=""), text)  # v1.09
        self.assertEqual(kv("type=LICHTMASCHINE platform= ver=6.77"), {"type": "LICHTMASCHINE", "platform": "", "ver": "6.77"})  # v1.09
        self.assertEqual(kv("platform=ESP32 type="), {"platform": "ESP32", "type": ""})  # v1.09: am Ende der Zeile
        self.assertEqual(kv("type= platform=PRO hw=ESP32S3")["type"], "")  # v1.09
        self.assertEqual(kv("a=1=2 b = 3"), {"a": "1=2", "b": "3"})  # v1.09: wie bisher

    def test_allowed_protocols_come_from_the_machine_list(self):
        from _web import web_startpage as SP
        self.assertEqual(SP.protocols_for_platform("PICO"), ["DCC"])                     # PicoZero und MoLLi: nur DCC
        self.assertEqual(SP.protocols_for_platform("ESP32"), ["DCC", "LNet", "CAN", "Selectrix"])
        self.assertEqual(SP.protocols_for_platform("AM328"), ["DCC", "LNet", "CAN", "Selectrix"])   # Classic: alle (Mini nur DCC), Vereinigung
        self.assertIsNone(SP.protocols_for_platform("MLL512V1"))                         # kein Lichtmaschinen-Eintrag (isCentral aus)
        self.assertIsNone(SP.protocols_for_platform(None))

    def test_missing_or_empty_image_is_detected(self):
        from _web import web_startpage as SP
        self.assertTrue(SP.image_exists(ROOT, "LED_image.png"))
        self.assertFalse(SP.image_exists(ROOT, ""))                                     # leer: leeres Bild
        self.assertFalse(SP.image_exists(ROOT, None))
        self.assertFalse(SP.image_exists(ROOT, "gibt_es_nicht.png"))                   # Datei fehlt: leeres Bild
        self.assertFalse(SP.image_exists(ROOT, "../csv/Lichtmaschinen_prop.json"))     # nur Dateien aus dem Ordner images

    def test_devices_and_platforms_are_separate_lists(self):
        from _web import web_startpage as SP
        machines = SP.load_machines(ROOT)
        import json  # v1.01
        with open(os.path.join(ROOT, "csv", "Lichtmaschinen_prop.json"), encoding="utf-8") as fh:  # v1.01
            data = json.load(fh)  # v1.01
        # self.assertEqual([m["key"] for m in machines], [d["key"] for d in data["devices"]])  # v1.01: nur Lichtmaschinen (devices), auch mit weiteren Eintraegen (Uno)  # v1.05 (entfallen)
        self.assertEqual([m["key"] for m in machines], [d["key"] for d in data["devices"] if d.get("type", "lichtmaschine") == "lichtmaschine"])  # v1.01  # v1.05: andere MobaLedLib Geraete (type) sind keine LichtMaschinen
        # self.assertEqual({d["key"] for d in data["devices"] if d.get("type", "lichtmaschine") != "lichtmaschine"}, {"MLL512V1", "MLLS88GWV1", "ZZA", "SVP"})  # v1.05  # v1.06  # v1.10 (entfallen)
        self.assertEqual({d["key"] for d in data["devices"] if d.get("type", "lichtmaschine") != "lichtmaschine"}, {"MLL512V1", "MLLS88GWV1", "ZZA", "SVP", "TinyUniProg"})  # v1.10
        self.assertTrue({"Classic", "Mini", "Pro", "PicoZero", "MoLLi"} <= {m["key"] for m in machines})  # v1.01
        self.assertTrue(all("isCentral" not in m for m in machines))
        platforms = {m["platform"]: m for m in SP.load_platforms(ROOT)}
        # self.assertEqual(set(platforms), {"AM328", "ESP32", "PICO", "MLL512V1", "MLLS88GWV1"})  # v1.01: Lichtmaschinen_prop.json 1.06 nennt auch die Plattformen der Lichtmaschinen (Namen der Gruppen in den Hardware Optionen)  # v1.03 (entfallen)
        # self.assertEqual(set(platforms), {"AM328", "ESP32", "PICO", "MLL512V1", "MLLS88GWV1", "ZZA"})  # v1.03  # v1.05 (entfallen)
        self.assertEqual(set(platforms), {"AM328", "Uno", "ESP32", "PICO"})  # v1.03  # v1.06: nur die Hardware; Uno hat eigene Regeln (Gruppe AM328)
        for entry in platforms.values():
            # self.assertEqual(set(entry), {"platform", "name", "text", "image", "defaultDevice", "sortPriority"})  # v1.01: web_startpage 1.14, 1.15  # v1.05 (entfallen)
            self.assertEqual(set(entry), {"platform", "name", "text", "image", "defaultDevice", "sortPriority", "group"})  # v1.01  # v1.06: group (web_startpage 1.22)
        self.assertIn("Selectrix", SP.supported_protocols("Classic"))                    # Feld protocols (frueher centrals)
        self.assertNotIn("Selectrix", SP.supported_protocols("PicoZero"))
        self.assertEqual(SP.machine_for_port_type("Pico"), "PicoZero")

    def test_platform_name_and_image(self):
        import json
        import tempfile
        from _web import web_startpage as SP
        with tempfile.TemporaryDirectory() as base:
            os.makedirs(os.path.join(base, "csv"))
            os.makedirs(os.path.join(base, "images"))
            open(os.path.join(base, "images", "mit.png"), "wb").write(b"x")
            data = {"devices": [{"key": "A", "name": "LichtMaschine A", "platform": "PICO", "board": "Pico", "protocols": ["DCC"]}],  # v1.05
                    "platforms": [{"platform": "P1", "name": "Mit Bild", "image": "mit.png"}, {"platform": "P2", "name": "Ohne Bild", "image": ""},
                                  {"platform": "P3", "name": "Datei fehlt", "image": "fehlt.png"}]}
            with open(os.path.join(base, "csv", "Lichtmaschinen_prop.json"), "w", encoding="utf-8") as fh:
                json.dump(data, fh)
            self.assertEqual(SP.platform_name("P1", base), "Mit Bild")
            self.assertEqual(SP.platform_name("p2", base), "Ohne Bild")                  # Gross-/Kleinschreibung egal
            self.assertEqual(SP.platform_name("PICO", base), "LichtMaschine A")          # nicht in platforms: die devices  # v1.05
            self.assertIsNone(SP.platform_name("UNBEKANNT", base))
            self.assertEqual(SP.platform_image("P1", base), "mit.png")
            self.assertIsNone(SP.platform_image("P2", base))                             # kein Bild eingetragen
            self.assertIsNone(SP.platform_image("P3", base))                             # Datei nicht gefunden
            self.assertIsNone(SP.platform_image("PICO", base))                           # devices haben hier kein Plattform-Bild
            self.assertIsNone(SP.platform_image("", base))

    def test_sound_servo_platform_has_image(self):  # v1.03
        from _web import web_startpage as SP  # v1.03
        self.assertEqual(SP.platform_image("MLL512V1"), "SoundServo_image.jpg")    # Lichtmaschinen_prop.json, platforms: Sound/Servo/2x3  # v1.03

    def test_dialog_image_comes_from_platforms_when_available(self):
        from _web import web_startpage as SP
        original = SP.platform_image
        SP.platform_image = lambda plat, base_dir=None: "PICO_image.png" if plat == "MLL512V1" else None
        try:
            self.form._compute_new()
            self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "MLL512V1"}, 1)
            self.M07.SERVO_PORTS["COM6"] = "1.0"
            self.form._compute_new()
            self.form._sel_dev = "COM6"
            self.assertEqual(self.form._board_view()["image"], "/mll_images/PICO_image.png")       # Bild der Plattform, auch bei 'Andere MobaLedLib Geraete'
            self.form._info["COM6"] = (0, {"kind": "servo", "type": "PICOSERVO", "ver": "1.0", "platform": "UNBEKANNT"}, 1)
            self.assertEqual(self.form._board_view()["image"], "")                                  # kein Bild bekannt: wie bisher keines
            self.form._sel_dev = "COM5"
            self.assertTrue(self.form._board_view()["image"])                                       # Pico: Bild des Boards
        finally:
            SP.platform_image = original

    def test_zza_platform_image_in_device_search_keeps_lightmachine_selection_blocked(self):  # v1.03
        self.M07.SERVO_PORTS["COM6"] = "1.03"  # v1.03
        self.form._info["COM6"] = (0, {"kind": "other", "type": "ZUGZIELANZEIGER", "ver": "1.03", "platform": "ZZA"}, 1)  # v1.03
        self.form._show_unknown = True  # v1.05: das ZZA (ESP32) ist andere Hardware als der Pico: nur mit 'Unbekannte Ports anzeigen' in der Liste
        self.form._compute_new()  # v1.03
        self.form._sel_dev = "COM6"  # v1.03
        self.assertEqual(self.form._device_platform("COM6"), "ZZA")  # v1.03
        self.assertEqual(self.form._board_view()["image"], "/mll_images/ZZA_image.png")  # v1.03
        self.assertFalse(self.form._is_selectable(self.form._row("COM6")))  # v1.03  # v1.05: gesperrt (kein allowDeviceKeyChange)

    def test_other_mobaledlib_devices_are_selectable(self):
        self.M07.SERVO_PORTS["COM6"] = "Servo"                                         # als Servo-Modul erkannt
        self.form._compute_new()
        rows = {r["dev"]: r for r in self.form._rows}
        self.assertEqual(rows["COM6"]["typ"], "Servo")
        self.assertTrue(self.form._is_selectable(rows["COM6"]))
        self.assertFalse(rows["COM6"]["confirm"])                                      # v1.05: in der Firmware-Auswahl ohne Sicherheitsabfrage (confirmIdentityChange aus)

    def test_stored_port_that_is_gone_is_not_listed(self):
        self.form._stored_port = "COM9"
        self.form._compute_new()
        self.assertNotIn("COM9", [r["dev"] for r in self.form._rows])

    def test_sheet_is_not_touched(self):
        self.assertEqual(self.form._sheet_group(), "Pico")
        self.assertFalse(self.form._apply_group("Classic"))
        self.assertFalse(self.form._apply_group("Pro"))

    def test_placeholder_port_is_no_device(self):
        for value in ("COM?", "NO DEVICE", "999", "-3", "", None):
            self.assertEqual(self.form._norm_port(value), "", value)
        self.assertEqual(self.form._norm_port("COM3"), "COM3")
        self.form._fw_mode = False
        self.M07.portlist.comports = lambda include_links=False: []           # kein Geraet angeschlossen
        self.form._stored_port = self.form._norm_port("COM?")
        self.form._compute_new()
        self.assertEqual(self.form._rows, [])                                 # keine Zeile COM?
        self.assertIsNone(self.form._sel_dev)                                 # nichts gewaehlt

    def test_normal_mode_is_unchanged(self):
        self.form._fw_mode = False
        self.form._compute_new()
        devs = [r["dev"] for r in self.form._rows]
        self.assertIn("COM3", devs)
        self.assertNotIn("COM4", devs)  # v1.01: ESP32 und Pico fehlen bei einem Classic-Blatt
        self.assertNotIn("COM5", devs)  # v1.01


if __name__ == "__main__":
    unittest.main(verbosity=2)
