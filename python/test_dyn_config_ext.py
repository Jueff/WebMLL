# Datei-Version: 1.01 (2026-12-28) - test_dyn_config_ext.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_ext.py
# Path:           test_dyn_config_ext.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Dateiformat 11 (mit Pull Request 398)
#   1.00  2026-12-27  Neu: Konstruktorargumente der Extensions in der Konfigurationsdatei (M38_Extensions 1.12, M06_Write_Header 1.37, headless_dyn_config 1.18, MLLDynConfig.h 1.11)
# ----------------------------------------------------------------------------------------------
"""Prüft mit den echten Funktionen:
* den klassischen Weg (ohne Konfigurationsdatei): der Text der Extension-Zeilen in der Kopfdatei ist unverändert (ATmega, ESP32 und Pico ohne schnelles Update),
* den Weg mit Konfigurationsdatei: SETUP_EXTENSIONS(), Tabelle Ext_Par_Tab und Abschnitt Parameter,
* dass Python und Firmware (MLLDynConfig.h, LEDs_AutoProg.ino) dasselbe Format meinen.
Läuft unter Windows und Linux, ohne Gerät. Die Tests mit dem AVR-Compiler werden ohne Werkzeuge übersprungen."""
import os
import re
import struct
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")
os.chdir(HERE)

from headless import headless_dyn_config as DC
import proggen.M38_Extensions as M38
import proggen.clsExtension as clsext
import test_dyn_config as TD  # MINI_H, SIG

CALL = "P_ScheduleExtension(Var1, Var5, SI_1, 0, 0, 23, 59, 15)"


def V(value):
    """So steht ein Argument in der Tabelle Ext_Par_Tab (mit Prüfung auf eine Zahl von 0 bis 65535)"""
    return "MllExtVal<(long long)(" + value + ")>::value"


def make_extension():
    """Wie P_ScheduleMLX (libraries/P_ScheduleMLX/MobaLedLib.properties): drei Namen/Kanäle und fünf numerische Parameter."""
    ext = clsext.clsExtension()
    ext.Name = "P_ScheduleMLX"
    ext.Id = 7
    ext.Includes = "P_ScheduleMLX.h"
    ext.MacroIncludes = ""
    ext.MinimumMobaLedLibVersion = "3.1.0"
    ctr = M38.clsExtensionConstructor()
    ctr.TypeName = "P_ScheduleExtension"
    ctr.Arguments = ["DstVar1", "DstVarN", "EnableCh", "Start1", "Start2", "End1", "End2", "Zufall"]
    ext.Constructors.append(ctr)
    for name in ("Start1", "Start2", "End1", "End2", "Zufall"):
        par = M38.clsExtensionParameter()
        par.Name = name
        par.TypeName = ""                     # leer = numerisch (Par_Description.csv, Spalte Type)
        ext.Parameters.append(par)
    return ext


def make_text_extension():
    """Eine Extension mit einem Parameter, der kein Zahlenwert ist (Typ 'Time' bleibt im Programm)."""
    ext = clsext.clsExtension()
    ext.Name = "TextMLX"
    ext.Id = 8
    ext.Includes = "TextMLX.h"
    ext.MinimumMobaLedLibVersion = "3.1.0"
    ctr = M38.clsExtensionConstructor()
    ctr.TypeName = "TextExtension"
    ctr.Arguments = ["Pin_Number", "Dauer", "Name"]
    ext.Constructors.append(ctr)
    par = M38.clsExtensionParameter()
    par.Name = "Dauer"
    par.TypeName = "Time"
    ext.Parameters.append(par)
    return ext


def par_type(name):
    """Ersatz für M10.Get_Par_Type ohne geladene Tabellen (die echte Funktion prüft ParTypeTests)"""
    types = {"DstVar1": "Var", "DstVarN": "Var", "EnableCh": "InpVar", "Pin_Number": "PinNr"}
    for ext in M38.Extensions:
        types.update((M38.ExtensionKey + ext.Name + "." + par.Name, par.TypeName) for par in ext.Parameters)
    return types.get(name)


class WithExtensions(unittest.TestCase):
    """Setzt die Zustände des Moduls (Extensions, benutzte Extensions, Zeilen) und stellt sie wieder her."""

    def setUp(self):
        self.saved = (M38.Extensions, getattr(M38, "__ExtensionsActive"), getattr(M38, "__ExtensionLines"))
        M38.Extensions = [make_extension(), make_text_extension()]
        setattr(M38, "__ExtensionsActive", {})
        setattr(M38, "__ExtensionLines", {})
        patcher = mock.patch.object(M38.M10, "Get_Par_Type", par_type)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        M38.Extensions, active, lines = self.saved
        setattr(M38, "__ExtensionsActive", active)
        setattr(M38, "__ExtensionLines", lines)

    def add(self, call):
        ok, _ = M38.Add_Extension_Entry(M38.ExtensionKey + call)
        self.assertTrue(ok)

    def written(self, func, *args):
        """Text, den eine Schreibfunktion in die Kopfdatei schreibt"""
        fp = M38.FreeFile()
        with tempfile.TemporaryDirectory() as tmp:
            name = os.path.join(tmp, "out.h")
            M38.VBFiles.openFile(fp, name, "w")
            try:
                self.assertNotEqual(func(fp, *args), False)
            finally:
                M38.VBFiles.closeFile(fp)
            with open(name, "rb") as fh:
                return fh.read().decode("utf-8").replace("\r\n", "\n")


class CallTests(WithExtensions):
    def test_all_numbers_and_names_are_dynamic(self):
        self.add(CALL)
        calls, values = M38.Get_Dynamic_Calls()
        self.assertEqual(values, ["Var1", "Var5", "SI_1", "0", "0", "23", "59", "15"])
        self.assertEqual(calls, [("P_ScheduleExtension(" + ", ".join("MllExtPar(%d)" % i for i in range(8)) + ")", True)])

    def test_text_and_non_numeric_parameter_stay_in_the_program(self):
        self.add('TextExtension(5, Fast, "Text")')
        calls, values = M38.Get_Dynamic_Calls()
        self.assertEqual(values, ["5"])                        # 'Dauer' hat den Typ Time, 'Name' ist eine Zeichenkette
        self.assertEqual(calls, [('TextExtension(MllExtPar(0), Fast, "Text")', True)])

    def test_names_only_for_channels(self):
        """A0 oder LED_BUILTIN haben beim AVR-Compiler (Tabelle) den Wert des Nano: Namen für Pins und Zahlen bleiben im Programm"""
        self.add('TextExtension(A0, 5, "Text")')
        self.add("P_ScheduleExtension(Var1, Var5, SI_1, A0, 0, 23, 59, 0x0F)")
        calls, values = M38.Get_Dynamic_Calls()
        self.assertEqual(calls[0], ('TextExtension(A0, 5, "Text")', False))
        self.assertEqual(values, ["Var1", "Var5", "SI_1", "0", "23", "59", "0x0F"])
        self.assertIn("MllExtPar(2), A0, MllExtPar(3)", calls[1][0])

    def test_expression_stays_in_the_program(self):
        self.add("P_ScheduleExtension(Var1, Var5, SI_1 + 1, 0, 0, 23, 59, -1)")
        calls, values = M38.Get_Dynamic_Calls()
        self.assertEqual(len(values), 6)
        self.assertEqual(calls[0][0], "P_ScheduleExtension(MllExtPar(0), MllExtPar(1), SI_1 + 1, MllExtPar(2), MllExtPar(3), MllExtPar(4), MllExtPar(5), -1)")

    def test_nested_commas_and_quotes(self):
        self.add('TextExtension(f(1, 2), Fast, "a,b\\"c")')
        self.assertEqual(M38.Get_Dynamic_Calls(), ([('TextExtension(f(1, 2), Fast, "a,b\\"c")', False)], []))

    def test_call_that_can_not_be_parsed_stays_unchanged(self):
        for call in ("TextExtension(5, Fast", "TextExtension(5,, 6)", "TextExtension"):
            setattr(M38, "__ExtensionLines", {})
            self.add(call)
            self.assertEqual(M38.Get_Dynamic_Calls(), ([(call, False)], []))

    def test_limit_of_values(self):
        for _ in range(10):
            self.add(CALL)                                     # 80 Argumente, 64 passen in die Tabelle
        calls, values = M38.Get_Dynamic_Calls()
        self.assertEqual(len(values), DC.MAX_EXT_PAR)
        self.assertEqual(calls[7][0].count("MllExtPar("), 8)
        self.assertEqual(calls[8], (CALL, False))              # was nicht mehr passt, bleibt im Programm


class ClassicHeaderTests(WithExtensions):
    """Ohne Konfigurationsdatei (DynMode False, auch der Standard): der Text ist Byte für Byte der von vorher (Referenz: erzeugte Kopfdatei für Nano, ESP32 und Pico)."""
    EXPECTED = (
        "// ----- dynamic extensions section begin -----\n"
        "#include <MLLExtension.h>\n"
        "\n"
        "// Extension P_ScheduleMLX\n"
        "#include <P_ScheduleMLX.h>\n"
        "\n"
        "\n"
        "// ----- dynamic extensions section begin -----\n"
        "MLLExtension* mllExtensions[] = {\n"
        "  new P_ScheduleExtension(Var1, Var5, SI_1, 0, 0, 23, 59, 15)\n"
        "} ;\n"
        "#define MLL_EXTENSIONS_COUNT 1\n"
        "\n"
        "// ----- dynamic Extensions section end -----\n"
        "\n")

    def test_default_is_classic(self):
        self.add(CALL)
        self.assertEqual(self.written(M38.Write_Header_File_Extension_After_Config), self.EXPECTED)

    def test_explicit_false_is_classic(self):
        self.add(CALL)
        self.assertEqual(self.written(M38.Write_Header_File_Extension_After_Config, False), self.EXPECTED)

    def test_two_calls(self):
        self.add(CALL)
        self.add("P_ScheduleExtension(Var2, Var3, SI_2, 1, 2, 3, 4, 5)")
        text = self.written(M38.Write_Header_File_Extension_After_Config)
        self.assertIn("  new P_ScheduleExtension(Var1, Var5, SI_1, 0, 0, 23, 59, 15),\n  new P_ScheduleExtension(Var2, Var3, SI_2, 1, 2, 3, 4, 5)\n} ;\n#define MLL_EXTENSIONS_COUNT 2\n", text)
        self.assertNotIn("MllExtPar", text)
        self.assertNotIn("SETUP_EXTENSIONS", text)

    def test_no_table_without_config_file(self):
        """Die Tabelle gibt es nur mit Konfigurationsdatei: M06 ruft sie nur im Zweig DynMode auf."""
        with open(os.path.join(HERE, "proggen", "M06_Write_Header.py"), "r", encoding="utf-8") as fh:
            text = fh.read()
        call = text.index("\n        M38.Write_Extension_Par_Table(fp)")                 # im Block der Startwerte: MARK_BEGIN, CONFIG_ONLY, Tabelle, #endif, MARK_END, else
        self.assertLess(text.rindex("\n    if DynMode:", 0, call), text.rindex("'#ifdef CONFIG_ONLY'", 0, call))
        self.assertRegex(text[call:], r"^\n.*\n        VBFiles\.writeText\(fp, '#endif', '\\n'\).*\n        VBFiles\.writeText\(fp, DC\.MARK_END, '\\n'\).*\n    else:")
        self.assertIn("M38.Write_Header_File_Extension_After_Config(fp, DynMode)", text)


class DynamicHeaderTests(WithExtensions):
    def test_setup_extensions_block(self):
        self.add(CALL)
        text = self.written(M38.Write_Header_File_Extension_After_Config, True)
        self.assertIn("MLLExtension* mllExtensions[1];\n#define MLL_EXTENSIONS_COUNT 1\n#define MLL_EXT_PAR_COUNT 8", text)
        self.assertIn("#define SETUP_EXTENSIONS()", text)
        self.assertIn("mllExtensions[0] = MLL_EXT_PAR_OK(MLL_EXT_PAR_COUNT) ? (MLLExtension*)new P_ScheduleExtension("
                      "MllExtPar(0), MllExtPar(1), MllExtPar(2), MllExtPar(3), MllExtPar(4), MllExtPar(5), MllExtPar(6), MllExtPar(7)) : (MLLExtension*)&mllNoExtension;", text)
        self.assertNotIn("new P_ScheduleExtension(Var1", text)             # die Werte stehen nicht mehr im Programm
        self.assertNotIn("mllExtensions[] = {", text)
        self.assertNotIn("&mllNoExtension; \\", text)                       # die letzte (hier einzige) Zeile des Makros hat kein Fortsetzungszeichen

    def test_values_do_not_change_the_program_text(self):
        self.add(CALL)
        first = self.written(M38.Write_Header_File_Extension_After_Config, True)
        setattr(M38, "__ExtensionLines", {})
        self.add("P_ScheduleExtension(Var3, Var4, SI_2, 9, 30, 10, 15, 3)")
        self.assertEqual(self.written(M38.Write_Header_File_Extension_After_Config, True), first)

    def test_fixed_arguments_stay_in_the_program(self):
        self.add('TextExtension(5, Fast, "Text")')
        text = self.written(M38.Write_Header_File_Extension_After_Config, True)
        self.assertIn("(MLLExtension*)new TextExtension(MllExtPar(0), Fast, \"Text\") : (MLLExtension*)&mllNoExtension;", text)

    def test_no_dynamic_argument_no_table_and_no_check(self):
        self.add('TextExtension(Pin_A + 1, Fast, "Text")')
        text = self.written(M38.Write_Header_File_Extension_After_Config, True)
        self.assertNotIn("MLL_EXT_PAR_OK", text)
        self.assertIn("  mllExtensions[0] = new TextExtension(Pin_A + 1, Fast, \"Text\");", text)
        self.assertEqual(self.written(M38.Write_Extension_Par_Table), "")

    def test_table(self):
        self.add(CALL)
        text = self.written(M38.Write_Extension_Par_Table)
        self.assertEqual(text, ("#define MLL_HAS_EXT_PAR\n"
                                "template<long long V> struct MllExtVal { static_assert(V >= 0 && V <= 0xFFFF, \"Extension argument must be a number from 0 to 65535\"); static const uint16_t value = (uint16_t)V; };\n"
                                "const uint16_t Ext_Par_Tab[] __attribute__ ((section (\".MLLExtConfig\"))) = { " + ", ".join(V(v) for v in ("Var1", "Var5", "SI_1", "0", "0", "23", "59", "15")) + " };\n"))

    def test_two_extensions_one_table(self):
        self.add(CALL)
        self.add("P_ScheduleExtension(Var2, Var3, SI_2, 1, 2, 3, 4, 5)")
        table = self.written(M38.Write_Extension_Par_Table)
        self.assertIn("{ " + ", ".join(V(v) for v in ("Var1", "Var5", "SI_1", "0", "0", "23", "59", "15", "Var2", "Var3", "SI_2", "1", "2", "3", "4", "5")) + " };", table)
        setup = self.written(M38.Write_Header_File_Extension_After_Config, True)
        self.assertIn("MllExtPar(8), MllExtPar(9)", setup)                  # die zweite Extension zählt weiter
        self.assertEqual(setup.count("&mllNoExtension; \\\n"), 1)                  # nur die erste Zeile des Makros wird fortgesetzt
        self.assertIn("#define MLL_EXT_PAR_COUNT 16", setup)

    def test_signature_ignores_the_values(self):
        """normalize_header (Signatur der Firmware): die Tabelle liegt zwischen den Marken, der Programmteil enthält keine Werte"""
        def header(call):
            setattr(M38, "__ExtensionLines", {})
            self.add(call)
            return ("#define X 1\n" + DC.MARK_BEGIN + "\n" + self.written(M38.Write_Extension_Par_Table) + DC.MARK_END + "\n"
                    + "#ifndef CONFIG_ONLY\n" + self.written(M38.Write_Header_File_Extension_After_Config, True) + "#endif\n")
        a = DC.normalize_header(header(CALL))
        b = DC.normalize_header(header("P_ScheduleExtension(Var3, Var4, SI_2, 9, 30, 10, 15, 3)"))
        self.assertEqual(a, b)
        self.assertNotIn("Ext_Par_Tab", a)


class ParTypeTests(unittest.TestCase):
    """M10.Get_Par_Type mit den echten Tabellen und den mitgelieferten Extensions (Load_Extensions trägt deren Parameter in Par_Description ein)"""

    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=HERE, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        HeadlessProgGeneratorPage(ctrl)
        M38.Load_Extensions()

    def test_types(self):
        for name, typ in (("DstVar1", "Var"), ("DstVarN", "Var"), ("EnableCh", "InpVar"), ("InCh", "#"), ("Pin_Number", "PinNr"), ("Duration", "Time"),
                          ("EX.P_ScheduleMLX.Start1", ""), ("GibtEsNicht", None)):
            self.assertEqual(M38.M10.Get_Par_Type(name), typ, name)

    def test_only_the_last_part_of_the_type_counts(self):
        sheet = M38.PG.ThisWorkbook.Sheets(M38.M02.PAR_DESCR_SH)
        row = M38.M30.LastUsedRowIn(sheet) + 1
        sheet.CellDict[row, M38.M10.ParName_COL] = "EX.Test.Par"
        for typ, last in (("Domain.Class.Time", "Time"), ("Domain.Class.Var", "Var"), ("Domain.Class.", "")):
            sheet.CellDict[row, M38.M10.ParType_COL] = typ
            self.assertEqual(M38.M10.Get_Par_Type("EX.Test.Par"), last, typ)

    def test_delivered_extension_is_completely_dynamic(self):
        ext = M38.GetExtensionByTypeName("P_ScheduleExtension")
        args = M38.ME.parse_call(CALL)[1]
        self.assertEqual([M38.Is_Dynamic_Argument(ext, "P_ScheduleExtension", i, a) for i, a in enumerate(args)], [True] * 8)


class BlobTests(unittest.TestCase):
    """Abschnitt Parameter: u16 Anzahl und je Argument u16, nach den Mainboard LEDs und vor den Texten"""

    @staticmethod
    def parse_like_the_firmware(p):
        """MllParseParams() in MLLDynConfig.h (nur die Reihenfolge der Felder)"""
        num, start, total, n = struct.unpack_from("<HHHB", p, 0)
        pos = 7 + 2 * n
        ctrl = p[pos]
        pos += 1 + 6 * ctrl
        mb = p[pos]
        pos += 1 + 4 * mb
        ext_count = struct.unpack_from("<H", p, pos)[0]
        pos += 2
        ext = list(struct.unpack_from("<%dH" % ext_count, p, pos))
        pos += 2 * ext_count
        texts = p[pos:].split(b"\0")
        return ext, texts

    def params(self, ext):
        return DC.pack_params({"num_leds": 20, "channels": [20], "controller_count": 1, "controllers": [[0, 0, 0, 20]], "mainboard": [(255, 1, 3)],
                               "leds_per_channel": ",20", "start_msg": "Start", "ext_par": ext})

    def test_roundtrip(self):
        ext, texts = self.parse_like_the_firmware(self.params([0, 4, 0, 8, 0, 9, 0, 15, 65535]))
        self.assertEqual(ext, [0, 4, 0, 8, 0, 9, 0, 15, 65535])
        self.assertEqual(texts[:2], [b",20", b"Start"])

    def test_empty_table(self):
        ext, texts = self.parse_like_the_firmware(self.params([]))
        self.assertEqual(ext, [])
        self.assertEqual(texts[:2], [b",20", b"Start"])

    def test_missing_key_is_empty_table(self):
        p = DC.pack_params({"num_leds": 1, "channels": [1], "controller_count": 0, "controllers": []})
        self.assertEqual(self.parse_like_the_firmware(p)[0], [])

    def test_invalid_values(self):
        with self.assertRaises(DC.DynConfigError):
            self.params([65536])
        with self.assertRaises(DC.DynConfigError):
            self.params([-1])
        with self.assertRaises(DC.DynConfigError):
            self.params([0] * (DC.MAX_EXT_PAR + 1))

    def test_blob_header_carries_the_new_version(self):
        blob = DC.pack_blob(b"c", b"", b"", b"", b"", 4, "0123456789abcdef", self.params([1]))
        self.assertEqual(blob[4], 11)  # v1.01


class FirmwareMatchesPython(unittest.TestCase):
    def read(self, *path):
        with open(os.path.join(HERE, *path), "r", encoding="utf-8") as fh:
            return fh.read()

    def test_format_version(self):
        self.assertEqual(int(re.search(r"#define MLL_CFG_VERSION\s+(\d+)", self.read("LEDs_AutoProg", "MLLDynConfig.h")).group(1)), DC.BLOB_VERSION)

    def test_table_size(self):
        h = self.read("LEDs_AutoProg", "MLLDynConfig.h")
        self.assertEqual(int(re.search(r"#define MLL_EXT_PAR_MAX\s+(\d+)", h).group(1)), DC.MAX_EXT_PAR)

    def test_firmware_reads_the_table_after_the_mainboard_leds(self):
        h = self.read("LEDs_AutoProg", "MLLDynConfig.h")
        self.assertLess(h.index("MbCount"), h.index("ExtCount"))
        self.assertLess(h.index("ExtCount"), h.index("const char *Txt[2]"))
        self.assertIn("mllExtParCount = ExtCount", h)
        self.assertIn("#define MLL_EXT_PAR_OK(n)    (mllDyn.valid && mllExtParCount == (n))", h)

    def test_setup_extensions_runs_before_the_extensions_start(self):
        # MLLTask (ESP32) ruft extensions.loop() sofort auf: das Feld mllExtensions[] muss vorher gefüllt sein, und erst nach dem Laden der Konfigurationsdatei
        ino = self.read("LEDs_AutoProg", "LEDs_AutoProg.ino")
        self.assertEqual(ino.count("SETUP_EXTENSIONS();"), 1)
        call = ino.index("SETUP_EXTENSIONS();")
        self.assertLess(ino.index("MllDynLoad();"), call)                      # erst die Konfigurationsdatei laden
        self.assertLess(call, ino.index("xTaskCreatePinnedToCore(MLLTask"))    # vor dem Start von MLLTask (extensions.loop())
        self.assertLess(call, ino.index("extensions.setup(MobaLedLib);"))


class BuildWithTheCompiler(WithExtensions):
    """Die Tabelle mit dem AVR-Compiler übersetzen (ohne Werkzeuge übersprungen): Namen werden aufgelöst, Zeichenketten und zu große Werte sind ein Fehler (Rückfall auf das ganze Programm)."""

    DEFINES = "#define Var1 0\n#define Var5 4\n#define SI_1 2047\n"

    def build(self, extra_defines="", call=CALL):
        tools = DC.find_avr_tools([], [])
        if not tools:
            self.skipTest("keine AVR-Werkzeuge (Arduino15/PlatformIO) gefunden")
        self.add(call)
        table = self.written(M38.Write_Extension_Par_Table)
        header = TD.MINI_H + self.DEFINES + extra_defines + table
        with tempfile.TemporaryDirectory() as tmp:
            sk = os.path.join(tmp, "LEDs_AutoProg")
            os.makedirs(sk)
            with open(os.path.join(sk, "LEDs_AutoProg.h"), "w", encoding="utf-8") as fh:
                fh.write(header)
            lib = os.path.join(HERE, "libraries", "MobaLedLib", "src")
            return DC.build_blob(sk, lib, tools, os.path.join(sk, "dyn"), TD.SIG)

    def test_names_are_resolved_by_the_compiler(self):
        blob = self.build()
        params = blob[DC.BLOB_HEADER.size + sum(DC.BLOB_HEADER.unpack(blob[:DC.BLOB_HEADER.size])[4:9]):]
        ext, _texts = BlobTests.parse_like_the_firmware(params)
        self.assertEqual(ext, [0, 4, 2047, 0, 0, 23, 59, 15])

    def test_a_string_name_is_an_error(self):
        with self.assertRaises(DC.DynConfigError):
            self.build('#define MYSTR "abc"\n', "P_ScheduleExtension(Var1, Var5, MYSTR, 0, 0, 23, 59, 15)")

    def test_a_value_above_65535_is_an_error(self):
        with self.assertRaises(DC.DynConfigError):
            self.build("#define BIG 70000\n", "P_ScheduleExtension(Var1, Var5, BIG, 0, 0, 23, 59, 15)")


if __name__ == "__main__":
    unittest.main()
