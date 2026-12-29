# Datei-Version: 1.00 (2026-12-28) - test_codereview_kleine_punkte.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codereview_kleine_punkte.py
# Path:           test_codereview_kleine_punkte.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu (Version 7.04): Issues 420, 424, 425, 436 bis 438, 448, 449, 451, 455
# ----------------------------------------------------------------------------------------------
"""Kleine Punkte aus dem Code-Review: Installation auf dem Pi ohne sudo, Meldungen beim Hochladen, Erweiterungen, Tabellenabgleich, Übersetzungen."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_kleine_punkte_")
sys.path.insert(0, HERE)

from _web import web_file_problems, web_i18n
from headless import headless_extensions as HE
from headless import headless_safe_file as SF
from headless import headless_table_sync as TS


@unittest.skipUnless(sys.platform.startswith("linux") and shutil.which("bash"), "braucht bash")
class InstallPi(unittest.TestCase):
    def test_options_survive_the_restart_with_sudo(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, body in (("id", "echo 1000"), ("sudo", 'printf "%s\\n" "$@"')):
                path = os.path.join(folder, name)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write("#!/bin/sh\n" + body + "\n")
                os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
            script = os.path.join(HERE, "pi", "install_pi.sh")
            for options in (["--local-only", "--port", "8090", "--password", "zwei Worte"], []):
                done = subprocess.run(["bash", script] + options, capture_output=True, text=True, env=dict(os.environ, PATH=folder + os.pathsep + os.environ["PATH"]))
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), ["-E", "bash", script] + options)


class Extensions(unittest.TestCase):
    def setUp(self):
        self.entry = {"id": "Probe", "name": "Probe", "url": "https://example.com/probe.zip"}
        self.dest = os.path.join(HE.cache_dir(), "Probe")
        shutil.rmtree(self.dest, ignore_errors=True)
        os.makedirs(self.dest)
        Path(self.dest, HE.PROPS).write_text("alt", encoding="utf-8")

    def new_version(self):
        src = tempfile.mkdtemp()
        os.makedirs(os.path.join(src, "Probe-main"))
        Path(src, "Probe-main", HE.PROPS).write_text("neu", encoding="utf-8")
        return src

    def content(self):
        return Path(self.dest, HE.PROPS).read_text(encoding="utf-8")

    def test_new_version_replaces_the_old_one(self):
        HE._store(self.entry, self.new_version())
        self.assertEqual(self.content(), "neu")
        self.assertEqual(os.listdir(HE.cache_dir()), ["Probe"])

    def test_old_version_stays_when_moving_fails(self):
        rename = os.rename
        def second_fails(a, b):
            if a.endswith(".neu"):
                raise OSError("gesperrt")
            rename(a, b)
        for name, effect in (("rename", second_fails), ("rename", OSError("gesperrt"))):
            with self.subTest(effect=effect), mock.patch.object(HE.os, name, side_effect=effect), self.assertRaises(HE.ExtensionError):
                HE._store(self.entry, self.new_version())
            self.assertEqual(self.content(), "alt")
        with mock.patch.object(HE.shutil, "move", side_effect=OSError("voll")), self.assertRaises(HE.ExtensionError):
            HE._store(self.entry, self.new_version())
        self.assertEqual(self.content(), "alt")

    def test_too_much_unpacked_content(self):
        path = os.path.join(tempfile.mkdtemp(), "x.zip")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("Probe-main/" + HE.PROPS, "neu" + " " * 100000)
        with open(path, "rb") as source:
            source.headers = {}
            answer = mock.MagicMock()
            answer.__enter__.return_value = source
            with mock.patch.object(HE.urllib.request, "urlopen", return_value=answer), mock.patch.object(HE, "MAX_UNPACKED_BYTES", 50000):
                with self.assertRaisesRegex(HE.ExtensionError, "ungewöhnlich viele"):
                    HE.download(self.entry)
        self.assertEqual(self.content(), "alt")


class TableSyncSettings(unittest.TestCase):
    def read(self, text):
        SF.PROBLEMS.clear()
        folder = tempfile.mkdtemp()
        Path(folder, TS.SETTINGS).write_text(text, encoding="utf-8")
        return folder, TS.read_settings(folder)

    def test_unreadable_file_gives_defaults_and_a_message(self):
        for text in ("", "{kaputt", "[1]"):
            with self.subTest(text=text):
                folder, settings = self.read(text)
                self.assertEqual(settings["selected"], [])
                self.assertTrue(settings["code"])
                self.assertEqual(len([n for n in os.listdir(folder) if SF.MARK in n]), 1)
                self.assertIn("Tabellenabgleichs", web_file_problems.take_texts()[0])

    def test_missing_and_wrong_values_are_completed(self):
        _folder, settings = self.read(json.dumps({"name": "Büro", "selected": None, "eigenes": 1}))
        self.assertEqual((settings["name"], settings["selected"], settings["source"], settings["eigenes"]), ("Büro", [], "", 1))
        self.assertEqual(SF.PROBLEMS, [])


class Upload(unittest.TestCase):
    def setUp(self):
        os.environ["MLL_HEADLESS"] = "1"
        import proggen.M08_ARDUINO as M08
        self.M08 = M08

    def answer(self, number):
        M08 = self.M08
        cells = mock.MagicMock()
        cells.__ne__ = lambda *_a: True
        with mock.patch.object(M08.F00, "Select_COM_Port_UserForm") as form, mock.patch.object(M08.P01, "Cells", return_value=cells), \
                mock.patch.object(M08.P01, "CellDict", {}) as stored, mock.patch.object(M08.M06, "Ext_AddrTxt_Used", return_value=True), \
                mock.patch.object(M08.M25, "Make_sure_that_Col_Variables_match"), mock.patch.object(M08.M25, "Page_ID", "DCC"), \
                mock.patch.object(M08.M30, "Get_Current_Platform_Bool", return_value=True), mock.patch.object(M08.M30, "EndProg"), \
                mock.patch.object(M08, "Right_Arduino_Cable_Text", return_value=""), mock.patch.object(M08.M09, "Get_Language_Str", side_effect=str), \
                mock.patch.object(M08, "Compile_and_Upload_Prog_to_Right_Arduino", return_value=False) as upload:
            form.ShowDialog.return_value = (number, 0)
            return M08.Upload_the_Right_Arduino_Prog_if_needed(), len(stored), upload.called

    def test_cancel_stops_the_upload(self):
        self.assertEqual(self.answer(2), (False, 0, False))        # Abbrechen: nichts hochladen, nicht als installiert merken
        self.assertEqual(self.answer(3), (True, 1, False))         # Ja, ist installiert
        self.assertEqual(self.answer(1), (False, 0, True))         # Installieren


class Texts(unittest.TestCase):
    def test_restart_notice_in_every_language(self):
        from _web.main import update
        for index in range(7):
            with web_i18n.use_language(index):
                script = update.restart_js()
                self.assertIn(json.dumps(web_i18n.tr("Der automatische Neustart hat nicht geklappt.")), script)
            self.assertNotIn("__", script)
            self.assertEqual("nicht geklappt" in script, index == 0)

    def test_installation_problems_are_translated(self):
        import webmobaledlib as W
        with web_i18n.use_language(1):
            self.assertEqual(W.installation_problem_text("fehlt: _web/x.py"), "missing: _web/x.py")
        self.assertEqual(W.installation_problem_text("etwas anderes"), "etwas anderes")

    def test_check_reads_forms_and_backend(self):
        project = tempfile.mkdtemp()
        for name, text in (("webmobaledlib.py", ""), ("_web/a.py", ""), ("_web/forms/b.py", 'ui.label("Neuer Text im Formular")\n'), ("headless/c.py", 'tr("Neuer Text im Kern")\nnotify("nur intern")\n')):
            path = Path(project, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.assertEqual(web_i18n.coverage({}, project)["missing"], ["Neuer Text im Formular", "Neuer Text im Kern"])

    def test_every_text_has_an_entry(self):
        self.assertEqual(web_i18n.coverage()["missing"], [])


class PackageVersions(unittest.TestCase):
    def test_differences(self):
        import run_tests
        path = os.path.join(tempfile.mkdtemp(), "c.txt")
        Path(path).write_text('# Kopf\neins==1.0; python_version >= "3.11"\neins==0.9; python_version < "3.11"\nzwei==2.0\nfehlt==1\n', encoding="utf-8")
        def installed(name):
            if name == "fehlt":
                raise run_tests.importlib.metadata.PackageNotFoundError(name)
            return {"eins": "1.0", "zwei": "2.1"}[name]
        self.assertEqual(run_tests.package_differences(path, installed, (3, 13)), ["zwei 2.1 (Anwender: 2.0)"])
        self.assertEqual(run_tests.package_differences(path, installed, (3, 10)), ["eins 1.0 (Anwender: 0.9)", "zwei 2.1 (Anwender: 2.0)"])


if __name__ == "__main__":
    unittest.main()
