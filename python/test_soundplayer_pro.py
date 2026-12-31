# Datei-Version: 1.00 (2026-12-25) - test_soundplayer_pro.py
# ----------------------------------------------------------------------------------------------
# Name:           test_soundplayer_pro.py
# Path:           test_soundplayer_pro.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu: Makro SOUND_PRO_DEFINITON (Soundmodul Pro am LED-Bus)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_soundplayer_pro.py   (läuft unter Windows und Linux; keine Hardware und keine Toolchain nötig)

Erzeugt die Kopfdatei mit den echten Funktionen des Generators in einem temporären Ordner und prüft:
  * nur Soundmodule Pro, nur serielle Soundmodule und beide zusammen (Reihenfolge und Nummern der Sound Kanäle),
  * die Fehlermeldungen (Nano, doppelter Kanal, unbekannter Typ, falsche Anzahl der Parameter, Kanal zu groß, kein Modul),
  * die Einträge in csv/Lib_Macros.csv und csv/Par_Description.csv passen zusammen,
  * die LichtMaschine ruft SoundModulePro::beforeShow() direkt vor FastLED.show() auf."""
import csv
import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
LED_DIR = os.path.join(ROOT, "LEDs_AutoProg")


def read_table(name):
    with open(os.path.join(ROOT, "csv", name), encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f, delimiter=";"))


class GeneratorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        from headless.headless_proggen import HeadlessProgGeneratorPage
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import ExcelAPI.XLA_Application as P01
        import proggen.M02_Public as M02
        import proggen.M06_Write_Header as M06
        import proggen.M08_ARDUINO as M08
        import proggen.M25_Columns as M25
        import proggen.M30_Tools as M30
        cls.P01, cls.M02, cls.M06, cls.M08, cls.M25, cls.M30 = P01, M02, M06, M08, M25, M30

    def generate(self, lines, board="ESP32", fast=False):
        """lines: (LEDs, LED/Sound Kanal, Makro). Gibt (ok, Kopfdatei, Meldungen) zurück."""
        P01, M02, M25 = self.P01, self.M02, self.M25
        out = tempfile.mkdtemp(prefix="mll_soundpro_")
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        shutil.copytree(LED_DIR, os.path.join(out, "LEDs_AutoProg"), ignore=shutil.ignore_patterns("__pycache__"))
        header = os.path.join(out, "LEDs_AutoProg", "LEDs_AutoProg.h")
        if os.path.exists(header):
            os.remove(header)
        sheet = P01.ActiveWorkbook.Sheets("DCC")
        sheet.Select()
        sheet.Range("A%d:CZ3000" % M02.FirstDat_Row).ClearContents()
        M25.Make_sure_that_Col_Variables_match()
        P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = getattr(M02, "BOARD_" + board)
        self.M30.Clear_Platform_Parameter_Cache()
        data = sheet.tksheet.data                                                    # direkt schreiben: CellDict löst die Ereignisse des Blatts aus
        while len(data) < M02.FirstDat_Row + len(lines):
            data.append([""] * len(data[0]))
        for i, (leds, channel, macro) in enumerate(lines):
            cells = {M02.Enable_Col: "x", M25.Config__Col: macro, M25.LEDs____Col: leds, M25.LED_Cha_Col: str(channel)}
            if "#InCh" in macro:
                cells.update({M25.DCC_or_CAN_Add_Col: str(10 + i), M25.Inp_Typ_Col: "Rot", M25.InCnt___Col: "1"})
            for col, value in cells.items():
                data[M02.FirstDat_Row + i - 1][col - 1] = value
        messages = []
        with mock.patch.object(self.M08, "GetWorkbookPath", lambda: out), \
             mock.patch.object(P01, "MsgBox", lambda msg="", *a, **k: messages.append(str(msg)) or 1):
            ok = self.M06.Create_HeaderFile(False, HeaderOnly=True, DynamicConfig=fast)
        text = ""
        if os.path.exists(header):
            with open(header, encoding="utf-8", errors="replace") as f:
                text = f.read()
        return ok, text, messages

    def assertFails(self, lines, part, **kw):
        ok, _, messages = self.generate(lines, **kw)
        self.assertFalse(ok)
        self.assertTrue(any(part in m for m in messages), messages)

    LED = ("1", 0, "ConstRGB(#LED, SI_1, 0, 0, 0, 20, 20, 20)")
    PRO0 = ("1", 0, "SOUND_PRO_DEFINITON(#LED, 0, JQ6500, MP3-TF-16P-NO-CRC, MP3-TF-16P)")

    def test_nur_pro(self):
        for board, fast in (("ESP32", False), ("ESP32", True), ("PICO", False), ("ESP32S3", False)):
            with self.subTest(board=board, fast=fast):
                ok, h, messages = self.generate([self.LED, self.PRO0, ("1", 0, "SOUND_PRO_DEFINITON(#LED, 3, MP3-TF-16P, MP3-TF-16P, MP3-TF-16P-NO-CRC)"),
                                                 ("S", 4, "SOUND_CHANNEL_PLAY_TRACK(#LED, #InCh, 7)")], board, fast)
                self.assertTrue(ok, messages)
                self.assertIn('#include "SoundPlayerProTiny.h"', h)
                # 1 + 4*8 + 3*64 = 225,  3 + 3*8 + 4*64 = 283
                self.assertIn("SoundModulePro* proModules[] {new SoundModulePro(1, 225), new SoundModulePro(2, 283)};", h)
                self.assertIn("SoundPlayer* soundPlayers[] {" + ", ".join("new SoundPlayerPro(proModules[%d], %d)" % (m, p) for m in (0, 1) for p in (0, 1, 2)) + "};", h)
                self.assertIn("SoundProcessor soundProcessor(NULL, 0, soundPlayers);", h)
                self.assertIn("#define _ENABLE_EXT_PROC", h)
                self.assertNotIn("serBuffer", h)
                self.assertNotIn("Additional_Loop_Proc2", h)
                self.assertRegex(h, r"#define SOUND_CHANNEL_4\s+4")
                self.assertRegex(h, r"SOUND_CHANNEL_PLAY_TRACK\(4, *\w+, 7\)")
                self.assertGreaterEqual(int(re.search(r"#define NUM_LEDS\s+(\d+)", h).group(1)), 3)   # die LEDs der Module werden mitgezählt
                self.assertLess(h.index("proModules[] {"), h.index("soundPlayers[] {"))

    def test_nicht_belegter_anschluss(self):
        ok, h, messages = self.generate([("1", 0, "SOUND_PRO_DEFINITON(#LED, 5, NONE, JQ6500, MP3-TF-16P)")])
        self.assertTrue(ok, messages)
        self.assertIn("new SoundModulePro(0, %d)" % (1 * 8 + 3 * 64), h)
        self.assertIn("soundPlayers[] {new SoundPlayerPro(proModules[0], 1), new SoundPlayerPro(proModules[0], 2)};", h)
        self.assertNotIn("SOUND_CHANNEL_5 ", h)
        self.assertRegex(h, r"#define SOUND_CHANNEL_6\s+0")
        # die letzten Anschlüsse dürfen über den Kanal 7 hinausgehen, wenn sie nicht belegt sind
        ok, h, messages = self.generate([("1", 0, "SOUND_PRO_DEFINITON(#LED, 7, JQ6500, NONE, NONE)")])
        self.assertTrue(ok, messages)

    def test_seriell_und_pro(self):
        ok, h, messages = self.generate([("S", 3, "SOUND_CHANNEL_DEFINITON(4, JQ6500)"), self.PRO0])
        self.assertTrue(ok, messages)
        self.assertIn("new JQ6500SoundPlayer(", h)
        self.assertRegex(h, r"#define SOUND_CHANNEL_3\s+0")
        self.assertRegex(h, r"#define SOUND_CHANNEL_0\s+1")
        self.assertIn("#define _SOUND_SERBUFFER_SIZE 20", re.sub(" +", " ", h))
        self.assertIn("soundProcessor(serBuffer, _SOUND_SERBUFFER_SIZE, soundPlayers)", h)
        self.assertIn("soundProcessor.process()", h)

    def test_nur_seriell_wie_bisher(self):
        for board in ("NANO_NEW", "ESP32"):
            with self.subTest(board=board):
                ok, h, messages = self.generate([("S", 0, "SOUND_CHANNEL_DEFINITON(4, MP3-TF-16P)")], board)
                self.assertTrue(ok, messages)
                self.assertRegex(h, r"soundPlayers\[\] \{new MP3TF16PSoundPlayer\( ?0, SoundProcessor::CreateSoftwareSerial\(4, 9600\)\)\};")
                self.assertNotIn("SoundPlayerProTiny", h)

    def test_fehler(self):
        self.assertFails([self.PRO0], "ESP32 oder Raspberry Pi Pico", board="NANO_NEW")
        self.assertFails([self.PRO0, ("1", 0, "SOUND_PRO_DEFINITON(#LED, 2, MP3-TF-16P, MP3-TF-16P, MP3-TF-16P)")], "'2' ist schon definiert")
        self.assertFails([("1", 0, "SOUND_PRO_DEFINITON(#LED, 0, JQ6500, XY, NONE)")], "'XY' wird nicht unterstützt")
        self.assertFails([("1", 0, "SOUND_PRO_DEFINITON(#LED, 0, JQ6500, NONE)")], "Ungültiges Kommando")
        self.assertFails([("1", 0, "SOUND_PRO_DEFINITON(#LED, 6, JQ6500, JQ6500, JQ6500)")], "'8' ist ungültig")
        self.assertFails([("1", 0, "SOUND_PRO_DEFINITON(#LED, a, JQ6500, JQ6500, JQ6500)")], "'a' ist ungültig")
        self.assertFails([("1", 0, "SOUND_PRO_DEFINITON(#LED, 0, NONE, NONE, NONE)")], "kein Soundmodul angegeben")


class TabellenTest(unittest.TestCase):
    def test_makro_und_parameter(self):
        rows = [r for r in read_table("Lib_Macros.csv") if len(r) > 16 and r[16] == "SOUND_PRO_DEFINITON"]
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0][2], rows[0][3]), ("1", "0"))                        # eine RGB LED, kein Eingang
        params = {r[0]: r for r in read_table("Par_Description.csv") if r}
        names = [p.strip() for p in rows[0][14].split("(")[1].rstrip(")").split(",")]
        self.assertEqual(names[0], "#LED")
        from proggen.M06_Write_Header_Sound import PRO_MODULE_TYPES
        for name in names[1:]:
            self.assertIn(name, params)
        for name in names[2:]:
            for value in params[name][6].split("Values:")[1].split(","):
                self.assertIn(value.strip(), PRO_MODULE_TYPES)

    def test_texte_uebersetzt(self):
        with open(os.path.join(ROOT, "proggen", "M06_Write_Header_Sound.py"), encoding="utf-8") as f:
            texts = re.findall(r'Error\("(Fehler Zeile[^"]+)"', f.read())
        known = {r[2] for r in read_table("Languages.csv") if len(r) > 2}
        self.assertGreaterEqual(len(texts), 6)
        for text in texts:
            self.assertIn(text, known)


class LichtMaschineTest(unittest.TestCase):
    def test_aufruf_vor_show(self):
        with open(os.path.join(LED_DIR, "LEDs_AutoProg.ino"), encoding="utf-8") as f:
            ino = f.read()
        self.assertRegex(ino, r"#ifdef USE_SOUND_PRO.*\n\s*SoundModulePro::beforeShow\(\);.*\n#endif.*\n\s*FastLED\.show\(\);")


if __name__ == "__main__":
    unittest.main()
