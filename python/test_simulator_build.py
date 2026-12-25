# Datei-Version: 1.03 (2026-12-21) - test_simulator_build.py
# History: 1.03 2026-12-21 Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp (werden beim Beenden gelöscht). Zeilen mit # v1.03
# History: 1.02 2026-12-13 Test: ohne Erlaubnis kein Neubau (CacheMissing)
# History: 1.01 2026-12-13 Tests fuer #ifdef-Schalter, #define ohne Wert und /* */-Kommentare
# Tests fuer den Simulator-Bau: Quelltext der Extensions (sim_ext_gen) und Hash-Cache (build_simulator).
# Die C++-Uebersetzung selbst wird hier nicht ausgefuehrt (braucht g++).
import os
import sys
import tempfile
from headless import headless_tempdir  # v1.03
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import simulator_linux.sim_ext_gen as SEG
import simulator_linux.build_simulator as BS


class TestSplitIncludes(unittest.TestCase):
    def test_split(self):
        self.assertEqual(SEG.split_includes("A.h, B.h"), ["A.h", "B.h"])

    def test_empty_and_none(self):
        self.assertEqual(SEG.split_includes(None), [])
        self.assertEqual(SEG.split_includes(""), [])
        self.assertEqual(SEG.split_includes(" , "), [])


class TestRenderSource(unittest.TestCase):
    def test_empty_list(self):
        text = SEG.render_source([], [], False)
        self.assertIn("MLLExtension* simExtensions[1] = { 0 };", text)
        self.assertIn("#define SIM_EXT_COUNT 0", text)
        self.assertNotIn("new ", text)
        self.assertNotIn("USE_EXTENSIONS_V2", text)

    def test_two_extensions_with_v2(self):
        text = SEG.render_source(["P_ScheduleExtension(1, 2, 3, 8, 0, 9, 0, 15)", "P_ScheduleDuoExtension(4)"],
                                 ["P_ScheduleMLX.h", "P_ScheduleDuoMLX.h"], True)
        self.assertIn("#define USE_EXTENSIONS_V2", text)
        self.assertIn("#include <P_ScheduleMLX.h>", text)
        self.assertIn("#include <P_ScheduleDuoMLX.h>", text)
        self.assertIn("  new P_ScheduleExtension(1, 2, 3, 8, 0, 9, 0, 15),", text)
        self.assertIn("  new P_ScheduleDuoExtension(4)", text)
        self.assertIn("#define SIM_EXT_COUNT 2", text)
        self.assertIn("void SimExtensionsSetup(MobaLedLib_C& m)", text)
        self.assertIn("void SimExtensionsLoop(MobaLedLib_C& m)", text)

    def test_include_order_before_array(self):
        text = SEG.render_source(["X(1)"], ["X.h"], False)
        self.assertLess(text.index("#include <X.h>"), text.index("MLLExtension* simExtensions"))

    def test_serial_prefix_names(self):
        text = SEG.render_source(["P_ScheduleExtension(0, 0, 0, 8, 0, 9, 0, 15)", "P_ScheduleDuoExtension(4)"], [], False)
        self.assertIn('simExtensionNames[SIM_EXT_COUNT > 0 ? SIM_EXT_COUNT : 1] = { "P_ScheduleExtension", "P_ScheduleDuoExtension" };', text)
        self.assertIn("SimSerialPrefix = simExtensionNames[i]; simExtensions[i]->setup(m);", text)
        self.assertIn("SimSerialPrefix = simExtensionNames[i]; simExtensions[i]->loop(m);", text)

    def test_newline_in_constructor_rejected(self):
        with self.assertRaises(ValueError):
            SEG.render_source(["X(1)\nY(2)"], [], False)


class TestDefines(unittest.TestCase):
    HEADER = "#define Var1                    0    // Z21: Eingang 1\n#define Var3  2\n#define Other 9\nint x;\n"

    def test_collects_only_used_names(self):
        defs = SEG.collect_defines(self.HEADER, ["P_ScheduleExtension(Var1, Var3, SI_1, 0, 0, 23, 59, 1)"])
        self.assertEqual(defs, ["#ifndef Var1\n#define Var1 0\n#endif", "#ifndef Var3\n#define Var3 2\n#endif"])

    def test_render_contains_defines_before_includes(self):
        defs = SEG.collect_defines(self.HEADER, ["X(Var1)"])
        text = SEG.render_source(["X(Var1)"], ["X.h"], False, defs)
        self.assertIn("#define Var1 0", text)
        self.assertLess(text.index("#define Var1 0"), text.index("#include <X.h>"))

    def test_empty_header(self):
        self.assertEqual(SEG.collect_defines("", ["X(Var1)"]), [])

    def test_define_without_value(self):  # v1.01: #define _PeterDebug ohne Wert
        defs = SEG.collect_defines("#define _PeterDebug\n", ["X(1)"], {"_PeterDebug"})
        self.assertEqual(defs, ["#ifndef _PeterDebug\n#define _PeterDebug\n#endif"])

    def test_define_without_value_with_comment(self):  # v1.01
        defs = SEG.collect_defines("#define _PeterDebug\t\t\t// allgemeiner Debug\n", ["X(1)"], {"_PeterDebug"})
        self.assertEqual(defs, ["#ifndef _PeterDebug\n#define _PeterDebug\n#endif"])

    def test_define_without_value_with_block_comment(self):  # v1.01: Zeile aus LEDs_AutoProg.h mit /* */
        line = "  #define _PeterDebug                    /* Excel row 3 */\n"
        defs = SEG.collect_defines(line, ["X(1)"], {"_PeterDebug"})
        self.assertEqual(defs, ["#ifndef _PeterDebug\n#define _PeterDebug\n#endif"])

    def test_value_with_block_comment_is_cut(self):  # v1.01
        defs = SEG.collect_defines("#define Var1 0 /* Eingang */\n", ["X(Var1)"])
        self.assertEqual(defs, ["#ifndef Var1\n#define Var1 0\n#endif"])

    def test_condition_names_from_extension_header(self):  # v1.01
        text = "#if defined(_PeterDebug) || defined(_PeterDebugDuo_Intern)\n#ifdef _Other\n#ifndef _Third\n"
        self.assertEqual(SEG.condition_names([text]), {"_PeterDebug", "_Other", "_Third"})

    def test_switch_from_header_is_passed_through(self):  # v1.01: nicht als Argument, nur ueber den Extension-Header
        defs = SEG.collect_defines("#define _PeterDebug\n#define Other 9\n", ["X(Var1)"], SEG.condition_names(["#ifdef _PeterDebug"]))
        self.assertEqual(defs, ["#ifndef _PeterDebug\n#define _PeterDebug\n#endif"])

    def test_switch_not_in_header_is_ignored(self):  # v1.01
        self.assertEqual(SEG.collect_defines("#define Other 9\n", ["X(Var1)"], {"_PeterDebug"}), [])


class TestDayNight(unittest.TestCase):
    def test_off_without_period(self):
        text = SEG.collect_daynight("int x;\n")
        self.assertIn("void SimDayAndNightUpdate(MobaLedLib_C& m)", text)
        self.assertNotIn("DayState", text)

    def test_on_with_period_only(self):
        text = SEG.collect_daynight("#define DayAndNightTimer_Period    234.0   // x\n")
        self.assertIn("#define DayAndNightTimer_Period 234.0", text)
        self.assertNotIn("#define DayAndNightTimer_InCh", text)
        self.assertIn("DayState = SunSet", text)

    def test_on_with_input_channel(self):
        text = SEG.collect_daynight("#define DayAndNightTimer_Period 234.0\n#define DayAndNightTimer_InCh 5\n")
        self.assertIn("#define DayAndNightTimer_InCh 5", text)
        self.assertIn("m.Get_Input(DayAndNightTimer_InCh)", text)

    def test_render_calls_update_after_defines(self):
        text = SEG.render_source([], [], False, (), SEG.collect_daynight("#define DayAndNightTimer_Period 234.0\n"))
        self.assertIn("  SimDayAndNightUpdate(m);", text)
        self.assertLess(text.index("#define DayAndNightTimer_Period"), text.index("void SimDayAndNightUpdate(MobaLedLib_C& m)\n{"))


class TestHash(unittest.TestCase):
    def setUp(self):
#        self.tmp = tempfile.mkdtemp(prefix="test_sim_hash_")  # v1.03 (entfallen)
        self.tmp = headless_tempdir.new_folder("test_sim_hash_")  # v1.03

    def _write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def test_same_content_same_hash(self):
        a = self._write("a.h", "x")
        self.assertEqual(BS.source_hash([a], "e"), BS.source_hash([a], "e"))

    def test_changed_content_changes_hash(self):
        a = self._write("a.h", "x")
        before = BS.source_hash([a], "e")
        self._write("a.h", "y")
        self.assertNotEqual(before, BS.source_hash([a], "e"))

    def test_extra_changes_hash(self):
        a = self._write("a.h", "x")
        self.assertNotEqual(BS.source_hash([a], "g++ 13"), BS.source_hash([a], "g++ 14"))

    def test_source_files_filters_extensions(self):
        self._write("a.h", "x")
        self._write("b.cpp", "x")
        self._write("c.txt", "x")
        names = [os.path.basename(p) for p in BS.source_files(self.tmp)]
        self.assertEqual(names, ["a.h", "b.cpp"])

    def test_cache_dir_name(self):
        d = BS.cache_dir_for(os.path.join("out"), "0123456789abcdef" * 4)
        self.assertEqual(os.path.basename(d), "cache_0123456789abcdef")


class TestBuildErrors(unittest.TestCase):
    def test_no_rebuild_without_permission(self):  # v1.02: Setup uebertragen darf den Simulator nicht neu bauen
#        tmp = tempfile.mkdtemp(prefix="test_sim_nobuild_")  # v1.03 (entfallen)
        tmp = headless_tempdir.new_folder("test_sim_nobuild_")  # v1.03
        wrapper = os.path.join(tmp, "wrapper.cpp")
        ext = os.path.join(tmp, "ext.cpp")
        for p in (wrapper, ext):
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("x")
        with self.assertRaises(BS.CacheMissing):
            BS.build(os.path.join(tmp, "lib"), os.path.join(tmp, "stub"), wrapper, ext, [], os.path.join(tmp, "out"),
                     cxx=sys.executable, allow_build=False)
        self.assertFalse(os.path.isdir(os.path.join(tmp, "out")))  # v1.02: nichts gebaut

    def test_missing_compiler_gives_build_error(self):
        with self.assertRaises(BS.BuildError) as cm:
            BS.build("lib", "stub", "wrapper.cpp", "ext.cpp", [], "out", cxx="no-such-compiler-webmll-test")
        self.assertIn("fehlt", str(cm.exception))

    def test_short_path_ascii_unchanged(self):
        self.assertEqual(BS.short_path("C:/abc/def"), "C:/abc/def")


class TestPruneCaches(unittest.TestCase):  # v1.00
    def test_only_current_cache_is_kept(self):
        with tempfile.TemporaryDirectory() as out:
            for name in ("cache_aaaa", "cache_bbbb", "sonst_ordner"):
                os.makedirs(os.path.join(out, name))
            BS.prune_caches(out, os.path.join(out, "cache_aaaa"))
            self.assertTrue(os.path.isdir(os.path.join(out, "cache_aaaa")))
            self.assertFalse(os.path.isdir(os.path.join(out, "cache_bbbb")))
            self.assertTrue(os.path.isdir(os.path.join(out, "sonst_ordner")))


class TestPruneAtStart(unittest.TestCase):  # v1.00
    def test_newest_cache_per_platform_is_kept(self):
        with tempfile.TemporaryDirectory() as cfg:
            win = os.path.join(cfg, "win_amd64")
            lin = os.path.join(cfg, "linux_x86_64")
            default = os.path.join(cfg, "default")
            for d in (win, lin, default):
                os.makedirs(d)
            old = os.path.join(win, "cache_aaaa")
            new = os.path.join(win, "cache_bbbb")
            os.makedirs(old)
            os.makedirs(new)
            os.utime(old, (1000, 1000))
            os.utime(new, (2000, 2000))
            single = os.path.join(lin, "cache_cccc")
            os.makedirs(single)
            removed = BS.prune_at_start(cfg)
            self.assertEqual(removed, [old])
            self.assertTrue(os.path.isdir(new))
            self.assertTrue(os.path.isdir(single))
            self.assertTrue(os.path.isdir(default))


class TestRememberPerSheet(unittest.TestCase):  # v1.00
    def test_two_sheets_keep_their_caches(self):
        with tempfile.TemporaryDirectory() as cfg:
            win = os.path.join(cfg, "win_amd64")
            for n in ("cache_aaaa", "cache_bbbb", "cache_cccc"):
                os.makedirs(os.path.join(win, n))
            BS.remember_cache(win, "Blatt1", "cache_aaaa")
            BS.remember_cache(win, "Blatt2", "cache_bbbb")
            BS.prune_at_start(cfg)
            self.assertTrue(os.path.isdir(os.path.join(win, "cache_aaaa")))
            self.assertTrue(os.path.isdir(os.path.join(win, "cache_bbbb")))
            self.assertFalse(os.path.isdir(os.path.join(win, "cache_cccc")))


if __name__ == "__main__":
    unittest.main()
