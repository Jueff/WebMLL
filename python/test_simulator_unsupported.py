# Datei-Version: 1.01 (2026-12-28) - test_simulator_unsupported.py
# Tests fuer die Meldung zu nicht unterstuetzten Extensions im Simulator (M39 1.24): Weiter baut ohne sie, Abbrechen startet nicht.
# Der Dialog wird nachgebildet (kein Browser noetig), die echten Funktionen von M39 und die Texte in csv/Languages.csv werden geprueft.
# v1.01 2026-12-28 Texte aus csv/Languages.csv (Version 6.93)
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M39_Simulator as M39
import proggen.M38_Extensions as M38
from vb2py.vbconstants import vbOK, vbCancel
import _web.web_dialogs as WD
import simulator_linux.compiler_install as CI
from vb2py.vbconstants import vbYes, vbNo

# CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv", "Web_Languages.csv")  # v1.01 (entfallen)


class TestAskUnsupportedExtensions(unittest.TestCase):
    def setUp(self):
        M39._unsupported_answer = None
        # ohne geoeffnete Excel-Arbeitsmappe liefert M09 den Text unveraendert zurueck
        patcher = mock.patch.object(M39.M09, "Get_Language_Str", side_effect=lambda text, *a, **k: text)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_no_unsupported_no_question(self):
        with mock.patch.object(M38, "Get_Simulator_Problems", return_value=[]), \
             mock.patch.object(WD, "web_msgbox_labelled") as box:
            self.assertTrue(M39._ask_unsupported_extensions())
            box.assert_not_called()

    def test_weiter_continues_and_offers_both_buttons(self):
        with mock.patch.object(M38, "Get_Simulator_Problems", return_value=["P_Foo"]), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbOK) as box:
            self.assertTrue(M39._ask_unsupported_extensions())
            args, _ = box.call_args
            self.assertIn("P_Foo", args[0])
            labels = args[3]
            self.assertEqual(labels[vbOK], "Weiter")
            self.assertEqual(labels[vbCancel], "Abbrechen")

    def test_abbrechen_stops(self):
        with mock.patch.object(M38, "Get_Simulator_Problems", return_value=["P_Foo"]), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbCancel):
            self.assertFalse(M39._ask_unsupported_extensions())

    def test_question_asked_once_per_run(self):
        with mock.patch.object(M38, "Get_Simulator_Problems", return_value=["P_Foo"]), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbOK) as box:
            M39._ask_unsupported_extensions()
            M39._ask_unsupported_extensions()
            self.assertEqual(box.call_count, 1)


class TestEnsureCompiler(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(M39.M09, "Get_Language_Str", side_effect=lambda text, *a, **k: text)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _ext(self, has_ext):
        ctors = ["P_ScheduleExtension(1)"] if has_ext else []
        return mock.patch.object(M38, "Get_Simulator_Extension_Info", return_value={"ctors": ctors, "problems": []})

    def test_no_extensions_no_question(self):
        with self._ext(False), mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(WD, "web_msgbox_labelled") as box:
            self.assertTrue(M39._ensure_compiler())
            box.assert_not_called()

    def test_compiler_present_no_question(self):
        with self._ext(True), mock.patch.object(CI, "find_compiler", return_value="g++"), \
             mock.patch.object(WD, "web_msgbox_labelled") as box:
            self.assertTrue(M39._ensure_compiler())
            box.assert_not_called()

    def test_windows_download_yes_installs(self):
        with self._ext(True), mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="win64"), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbYes) as box, \
             mock.patch.object(CI, "install", return_value="g++") as inst, \
             mock.patch.object(M39, "_Log"):
            self.assertTrue(M39._ensure_compiler())
            inst.assert_called_once_with("win64")
            self.assertEqual(box.call_args[0][3][vbYes], "Herunterladen")

    def test_windows_without_compiler_continues(self):
        with self._ext(True), mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="win64"), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbNo), \
             mock.patch.object(CI, "install") as inst:
            self.assertTrue(M39._ensure_compiler())
            inst.assert_not_called()

    def test_windows_cancel_stops(self):
        with self._ext(True), mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="win64"), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbCancel), \
             mock.patch.object(CI, "install") as inst:
            self.assertFalse(M39._ensure_compiler())
            inst.assert_not_called()

    def test_download_error_continues_with_log(self):
        with self._ext(True), mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="win64"), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbYes), \
             mock.patch.object(CI, "install", side_effect=CI.InstallError("Prüfsumme stimmt nicht")), \
             mock.patch.object(M39, "_Log") as log:
            self.assertTrue(M39._ensure_compiler())
            self.assertIn("Prüfsumme", log.call_args_list[-1][0][0])

    def test_linux_shows_command_and_stops(self):
        with self._ext(True), mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="other"), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbCancel) as msg, \
             mock.patch.object(CI, "install") as inst:
            self.assertFalse(M39._ensure_compiler())
            inst.assert_not_called()
            self.assertIn("apt install", msg.call_args[0][0])


class TestPickPath(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(M39.M09, "Get_Language_Str", side_effect=lambda text, *a, **k: text)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_cancelled_picker_stops(self):
        with mock.patch.object(CI, "pick_path_dialog", return_value=""), \
             mock.patch.object(CI, "remember_path") as rem:
            self.assertFalse(M39._pick_compiler_path())
            rem.assert_not_called()

    def test_valid_path_is_remembered(self):
        with mock.patch.object(CI, "pick_path_dialog", return_value="C:/x/g++.exe"), \
             mock.patch.object(CI, "check_compiler", return_value=True), \
             mock.patch.object(CI, "remember_path") as rem, mock.patch.object(M39, "_Log"):
            self.assertTrue(M39._pick_compiler_path())
            rem.assert_called_once_with("C:/x/g++.exe")

    def test_wrong_program_is_not_remembered(self):
        with mock.patch.object(CI, "pick_path_dialog", return_value="C:/x/python.exe"), \
             mock.patch.object(CI, "check_compiler", return_value=False), \
             mock.patch.object(CI, "remember_path") as rem, mock.patch.object(M39, "_Log") as log:
            self.assertTrue(M39._pick_compiler_path())
            rem.assert_not_called()
            self.assertIn("kein g++", log.call_args[0][0])

    def test_linux_button_pick_path_leads_to_picker(self):
        with mock.patch.object(M38, "Get_Simulator_Extension_Info", return_value={"ctors": ["x"], "problems": []}), \
             mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="other"), \
             mock.patch.object(M39.P01, "MsgBox", return_value=vbOK), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbOK), \
             mock.patch.object(M39, "_pick_compiler_path", return_value=True) as pick:
            self.assertTrue(M39._ensure_compiler())
            pick.assert_called_once()

    def test_windows_extra_button_is_offered(self):
        with mock.patch.object(M38, "Get_Simulator_Extension_Info", return_value={"ctors": ["x"], "problems": []}), \
             mock.patch.object(CI, "find_compiler", return_value=None), \
             mock.patch.object(CI, "platform_key", return_value="win64"), \
             mock.patch.object(WD, "web_msgbox_labelled", return_value=vbCancel) as box:
            self.assertFalse(M39._ensure_compiler())
            self.assertIn(M39._PICK_PATH, box.call_args[0][4])


class TestTranslationRows(unittest.TestCase):
    def test_new_texts_have_seven_columns(self):
        # with open(CSV, encoding="utf-8-sig") as fh:  # v1.01 (entfallen)
            # lines = fh.read().splitlines()  # v1.01 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.01
        lines = catalog_rows()  # v1.01
        for key in ["Diese Extensions laufen im Simulator nicht und werden übersprungen:",
                    "Weiter: Der Simulator wird ohne diese Extensions übersetzt. Abbrechen: Der Simulator wird nicht gestartet.",
                    "Der Simulator wurde abgebrochen."]:
            # rows = [l for l in lines if l.split(";")[0] == key]  # v1.01 (entfallen)
            rows = [l for l in lines if l[0] == key]  # v1.01
            self.assertEqual(len(rows), 1, key)
            # self.assertEqual(len(rows[0].split(";")), 7, key)  # v1.01 (entfallen)
            self.assertEqual(len(rows[0]), 7, key)  # v1.01


if __name__ == "__main__":
    unittest.main()
