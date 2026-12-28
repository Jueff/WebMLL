# -*- coding: utf-8 -*-
#
#         webMobaLedLib: Test
#
# Datei-Version: 1.01 (2026-12-28) - test_datenverlust.py
# ----------------------------------------------------------------------------------------------
# Name:           test_datenverlust.py
# Path:           test_datenverlust.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Version 7.05 (Issue 445): close_session ist asynchron. Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (Version 7.03, Issues 416 bis 419)
# ----------------------------------------------------------------------------------------------
"""Speichern und Laden ohne Datenverlust: gescheitertes Speichern (416), beschädigte Tabellendatei (417), Konfiguration (418), Muster des Timeline Editors (419).

Mit der echten Excel-Schicht, die Oberfläche ist ersetzt."""
import asyncio
import json
import os
import tempfile
import types
import unittest
from unittest import mock

DATA = tempfile.mkdtemp(prefix="mll_datenverlust_")
os.environ["MLL_DATA_DIR"] = DATA

from headless import headless_safe_file as SF


def write(path, text):
    with open(path, "w", encoding="utf8") as handle:
        handle.write(text)


def read(path):
    with open(path, encoding="utf8") as handle:
        return handle.read()


class SafeFile(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(dir=DATA)
        self.path = os.path.join(self.folder, "datei.json")
        SF.PROBLEMS.clear()
        SF._blocked.clear()

    def test_error_keeps_old_file(self):
        write(self.path, '{"alt": 1}')
        with self.assertRaises(TypeError):
            SF.write_json(self.path, {"neu": object()})
        with mock.patch.object(SF.os, "replace", side_effect=OSError("voll")), self.assertRaises(OSError):
            SF.write_json(self.path, {"neu": 1})
        self.assertEqual(read(self.path), '{"alt": 1}')
        self.assertEqual(os.listdir(self.folder), ["datei.json"])

    def test_locked_broken_file_is_kept_before_overwriting(self):
        write(self.path, "{kaputt")
        with mock.patch.object(SF, "_replace", side_effect=PermissionError("gesperrt")):
            self.assertEqual(SF.keep_broken(self.path, "tables", "Test"), "")
            with self.assertRaises(PermissionError):
                SF.write_json(self.path, {"neu": 1})
        self.assertEqual(read(self.path), "{kaputt")
        SF.write_json(self.path, {"neu": 1})
        self.assertEqual([read(p) for p in SF.broken_copies(self.path)], ["{kaputt"])
        SF.write_json(self.path, {"neu": 2})
        self.assertEqual(len(SF.broken_copies(self.path)), 1)

    def test_only_newest_broken_copies_stay(self):
        for number in range(SF.MAX_BROKEN + 2):
            write(self.path, str(number))
            with mock.patch.object(SF.time, "strftime", return_value="2026010%d_000000" % (number + 1)):
                SF.keep_broken(self.path, "tables", "Test")
        self.assertEqual([read(p) for p in SF.broken_copies(self.path)], ["2", "3", "4", "5", "6"])

    def test_config_file(self):
        from mlpyproggen.configfile import ConfigFile
        write(self.path, '{"port": "COM3"}')
        config = ConfigFile({"port": "", "sprache": 0}, "datei.json", filedir=self.folder, keep_broken=True)
        config.data["port"] = object()
        with self.assertLogs(level="WARNING"):
            config.save()
        self.assertEqual(json.loads(read(self.path)), {"port": "COM3"})
        for broken in ("", '{"port": "CO', "[1]"):
            write(self.path, broken)
            config = ConfigFile({"port": "vorgabe"}, "datei.json", filedir=self.folder, keep_broken=True)
            self.assertEqual(config.data, {"port": "vorgabe"})
            self.assertEqual(read(SF.PROBLEMS[-1]["copy"]), broken)
            self.assertFalse(os.path.exists(self.path))
        ConfigFile({}, "fehlt.json", filedir=self.folder, keep_broken=True)
        self.assertEqual(len(SF.take_problems()), 3)                        # eine fehlende Datei ist kein Problem


class Workbooks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import webmobaledlib as program
        program.start_backend()
        from headless.headless_pattgen import HeadlessPatternGeneratorPage
        from _web.main import quit as quit_module, saving
        import ExcelAPI.XLA_Application as P01
        cls.P01, cls.saving, cls.quit = P01, saving, quit_module
        cls.ctrl, cls.wb = program.ctrl, program.page.workbook
        cls.new_pattern_page = staticmethod(lambda: HeadlessPatternGeneratorPage(cls.ctrl))

    def setUp(self):
        SF.PROBLEMS.clear()
        for name in os.listdir(self.ctrl.data_dir):
            if "ProgGenerator" in name or "PatternWorkbook" in name:
                os.remove(os.path.join(self.ctrl.data_dir, name))
        self.wb.workbookfilename, self.wb.load_error = None, ""
        self.close_patterns()
        self.notes = []

        async def io_bound(fn, *args):
            return fn(*args)
        # ui = types.SimpleNamespace(notify=lambda text, **_: self.notes.append(text))  # v1.01 (entfallen)
        ui = types.SimpleNamespace(notify=lambda text, **_: self.notes.append(text), notification=mock.MagicMock())  # v1.01
        for module in (self.saving, self.quit):
            for name, value in (("ui", ui), ("run", types.SimpleNamespace(io_bound=io_bound))):
                patcher = mock.patch.object(module, name, value)
                patcher.start()
                self.addCleanup(patcher.stop)
        state = dict(self.saving._AUTOSAVE, sig_seen=None, sig_saved=None, sig_clean=None, changed_at=0.0, saved_at=-1000.0, running=False)
        patcher = mock.patch.object(self.saving, "_AUTOSAVE", state)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.AUTOSAVE = state
        self.page = types.SimpleNamespace(wb=self.wb, ctrl=self.ctrl, state={"busy": False}, zugziel_state={}, tabs=types.SimpleNamespace(value="pg"),
                                          table=types.SimpleNamespace(sync_all_sheets=lambda: None), autosave_label=mock.Mock())
        self.page.saving = self.saver = self.saving.Saving(self.page)
        self.page.quit = self.quit.Quit(self.page)

    def close_patterns(self):
        self.P01.Workbooks.getlist()[:] = [self.wb]

    def open_patterns(self):
        page = self.new_pattern_page()
        self.saver.remember_loaded(page.workbook)
        return page.workbook

    def cell(self, workbook, value=None):
        sheet = workbook.sheets[0]
        if value is not None:
            with mock.patch.object(self.P01.Application, "EnableEvents", False):
                sheet.Cells(41, 10).Value = value
        return str(sheet.Cells(41, 10).Value)

    def files(self, part):
        return sorted(n for n in os.listdir(self.ctrl.data_dir) if part in n)

    # ---------------------------------------------------------------------- Issue 416
    def test_failed_save_keeps_autosave_and_program_open(self):
        self.saver.save_now()
        main = self.saver.main_workbook_file()
        write(main, "alter Stand")
        self.AUTOSAVE["sig_clean"] = self.saver.workbook_signature()
        self.assertTrue(self.saver.nothing_to_save())
        real = SF._replace

        def locked(source, target):
            if target == main:
                raise PermissionError("gesperrt")
            real(source, target)
        with mock.patch.object(SF, "_replace", locked):
            self.assertFalse(asyncio.run(self.page.quit.close_session(True)))
        self.assertEqual(read(main), "alter Stand")
        self.assertTrue(os.path.exists(self.saver.autosave_path()))
        self.assertIn("gesperrt", self.notes[-1])
        self.assertFalse(self.saver.nothing_to_save())                      # beim nächsten Beenden fragen: „Beenden ohne Speichern“ bleibt möglich
        self.assertTrue(asyncio.run(self.page.quit.close_session(True)))
        self.assertIn("Workbookdata", json.loads(read(main)))
        self.assertFalse(os.path.exists(self.saver.autosave_path()))

    def test_save_into_missing_folder_raises(self):
        with self.assertRaises(OSError):
            self.wb.Save(filename=os.path.join(DATA, "gibt_es_nicht", "x.json"))

    # ---------------------------------------------------------------------- Issue 417
    def test_broken_main_file_is_kept(self):
        from _web import web_file_problems
        main = self.saver.main_workbook_file()
        self.wb.Save(filename=main)
        good = json.loads(read(main))
        for text, kind in ((read(main)[:5000], "tables"), ("", "tables"), (json.dumps({k: v for k, v in good.items() if k != "Workbookdata"}), "tables"),
                           (json.dumps(dict(good, DataVersion="0")), "old")):
            write(main, text)
            self.wb.LoadWorkbook(main, workbookname=self.wb.Name)
            self.assertFalse(os.path.exists(main))
            self.assertEqual((SF.PROBLEMS[-1]["kind"], read(SF.PROBLEMS[-1]["copy"])), (kind, text))
            self.AUTOSAVE["sig_clean"] = self.saver.workbook_signature()
            self.assertFalse(self.saver.nothing_to_save())
            texts = web_file_problems.take_texts()
            self.assertEqual(len(texts), 1)
            self.assertIn(main, texts[0])
        asyncio.run(self.saver.permanent_save())
        self.AUTOSAVE["sig_clean"] = self.saver.workbook_signature()
        self.assertTrue(self.saver.nothing_to_save())

    def test_missing_file_is_first_start(self):
        self.wb.LoadWorkbook(self.saver.main_workbook_file(), workbookname=self.wb.Name)
        self.assertEqual((self.wb.load_error, SF.PROBLEMS), ("", []))

    def test_error_while_applying_keeps_file_and_copy(self):
        main = self.saver.main_workbook_file()
        self.wb.Save(filename=main)
        with mock.patch.object(type(self.wb), "apply_sheet_layout", side_effect=KeyError("Test")):
            self.wb.LoadWorkbook(main, workbookname=self.wb.Name)
        self.assertEqual(read(main), read(SF.PROBLEMS[-1]["copy"]))

    def test_file_chosen_by_user_stays_and_reports(self):
        path = os.path.join(DATA, "gewaehlt.json")
        write(path, "{kaputt")
        with self.assertRaises(ValueError):
            self.wb.Load(filename=path)
        self.assertEqual((read(path), SF.PROBLEMS), ("{kaputt", []))

    # ---------------------------------------------------------------------- Issue 419
    def test_ctrl_s_saves_patterns(self):
        patterns = self.open_patterns()
        self.AUTOSAVE["sig_clean"] = self.saver.workbook_signature()
        self.assertTrue(self.saver.nothing_to_save())
        self.cell(patterns, "Strg+S")
        self.assertFalse(self.saver.nothing_to_save())
        asyncio.run(self.saver.permanent_save())
        self.assertTrue(self.saver.nothing_to_save(), self.notes)
        self.close_patterns()                                               # Absturz, neuer Start
        self.assertEqual(self.cell(self.open_patterns()), "Strg+S")

    def test_autosave_and_recovery(self):
        before = self.saver.workbook_signature()
        patterns = self.open_patterns()
        self.assertEqual(self.saver.workbook_signature(), before)           # nur Öffnen ist keine Änderung
        self.cell(patterns, "alt")
        asyncio.run(self.saver.permanent_save())
        self.cell(patterns, "neu")
        self.assertNotEqual(self.saver.workbook_signature(), self.AUTOSAVE["sig_saved"])
        self.saver.save_now()
        self.assertEqual(len(self.files("PatternWorkbook.autosave.json")), 1)
        self.close_patterns()                                               # Absturz: die Mappe wird erst mit dem Reiter geladen
        self.saver.restore_others(".autosave.json")
        self.assertEqual(self.cell(self.open_patterns()), "neu")

    def test_autosave_of_unchanged_patterns_is_removed(self):
        patterns = self.open_patterns()
        self.cell(patterns, "x")
        self.saver.save_now()
        asyncio.run(self.saver.permanent_save())
        self.assertEqual(self.files("autosave"), [])
        self.saver.save_now()
        self.assertEqual(len(self.files("autosave")), 1)                    # nur der Programm Generator

    def test_quit_without_saving_keeps_patterns_for_next_start(self):
        patterns = self.open_patterns()
        self.cell(patterns, "gespeichert")
        asyncio.run(self.saver.permanent_save())
        for autosave in (False, True):
            self.cell(patterns, "verworfen")
            if autosave:
                self.saver.save_now()
            self.assertTrue(asyncio.run(self.page.quit.close_session(False)))
            self.assertEqual(len(self.files("discarded")), 2)
            self.assertEqual(self.files("autosave"), [])
            self.saver.remove_discarded()
            self.assertEqual(self.files("discarded"), [])
        self.close_patterns()
        self.assertEqual(self.cell(self.open_patterns()), "gespeichert")


if __name__ == "__main__":
    unittest.main(verbosity=2)
