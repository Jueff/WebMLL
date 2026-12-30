# Datei-Version: 1.00 (2026-12-30) - test_app_offline.py
# ----------------------------------------------------------------------------------------------
# Name:           test_app_offline.py
# Path:           test_app_offline.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu (Version 7.20): Seite "MobaLedLib Studio läuft nicht" und Linktyp mobaledlib://
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_app_offline.py

Prüft _web/web_app_offline.py: Texte in allen Sprachen, Skript des Service Workers (Syntax mit Node.js) und wann der Linktyp eingetragen wird (winreg ist nachgebildet).
Nicht geprüft: Rückfrage des Browsers und Start über den Link unter Windows."""
import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from _web import web_app_offline as A
from _web import web_i18n

NODE = shutil.which("node")


class FakeRegistry:
    HKEY_CURRENT_USER, REG_SZ = "HKCU", 1

    def __init__(self, command=""):
        self.values = {(A.KEY + r"\shell\open\command", ""): command} if command else {}

    @contextlib.contextmanager
    def OpenKey(self, _root, path):
        if not any(p == path for p, _n in self.values):
            raise FileNotFoundError(path)
        yield path

    @contextlib.contextmanager
    def CreateKey(self, _root, path):
        yield path

    def QueryValueEx(self, key, name):
        return self.values[(key, name)], 1

    def SetValueEx(self, key, name, _zero, _kind, value):
        self.values[(key, name)] = value

    @property
    def command(self):
        return self.values.get((A.KEY + r"\shell\open\command", ""), "")


class PageTests(unittest.TestCase):
    def test_all_languages(self):
        heads = set()
        for lang in range(7):
            with web_i18n.use_language(lang):
                page = A.offline_page(True)
            self.assertIn(f'<html lang="{A.HTML_LANG[lang]}">', page)
            self.assertNotRegex(page, "@[A-Z]+@")
            heads.add(page.split("<h1>")[1].split("</h1>")[0])
        self.assertEqual(len(heads), 7)

    def test_button_only_with_link(self):
        self.assertIn('<button id="start">', A.offline_page(True))
        self.assertNotIn("<button", A.offline_page(False))

    @unittest.skipUnless(NODE, "Node.js fehlt")
    def test_scripts_are_valid(self):
        page = A.offline_page(True)
        for text in (A.worker_script(), page.split("<script>")[1].split("</script>")[0]):
            res = subprocess.run([NODE, "-e", "new Function(require('fs').readFileSync(0, 'utf8'))"], input=text, capture_output=True, text=True, encoding="utf-8", timeout=30)
            self.assertEqual(res.returncode, 0, res.stderr)


class LinkTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.new, self.other = (self.project(name) for name in ("Jürgen", "Testkopie"))

    def project(self, name):
        root = os.path.join(self.folder.name, name)
        os.makedirs(os.path.join(root, "venv_web", "Scripts"))
        for path in (os.path.join(root, "venv_web", "Scripts", "pythonw.exe"), os.path.join(root, "webmobaledlib.py")):
            open(path, "w").close()
        return A.start_command(root)

    def register(self, registry, by_starter, port=8080, env=None, command=None):
        command = self.new if command is None else command
        with mock.patch.dict(sys.modules, winreg=registry), mock.patch.object(A.os, "name", "nt"), mock.patch.object(A, "start_command", return_value=command), \
                mock.patch.dict(os.environ, env or {}):
            if not env:
                os.environ.pop("MLL_DATA_DIR", None)
            return A.register_link(port, by_starter)

    def test_first_start(self):
        registry = FakeRegistry()
        self.assertTrue(self.register(registry, False))
        self.assertEqual(registry.command, self.new)
        self.assertEqual(registry.values[(A.KEY, "URL Protocol")], "")
        self.assertNotIn("%1", self.new)                     # nichts aus dem Link kommt in den Befehl

    def test_only_the_starter_replaces_a_usable_entry(self):
        registry = FakeRegistry(self.other)
        self.assertTrue(self.register(registry, False))
        self.assertEqual(registry.command, self.other)
        self.assertTrue(self.register(registry, True))
        self.assertEqual(registry.command, self.new)

    def test_broken_entry_is_replaced(self):
        registry = FakeRegistry('"C:\\weg\\pythonw.exe" "C:\\weg\\webmobaledlib.py"')
        self.assertTrue(self.register(registry, False))
        self.assertEqual(registry.command, self.new)

    def test_no_entry_for_other_port_data_dir_or_without_installer(self):
        for kwargs in ({"port": 8090}, {"env": {"MLL_DATA_DIR": "x"}}, {"command": ""}):
            registry = FakeRegistry()
            self.assertFalse(self.register(registry, True, **kwargs), kwargs)
            self.assertEqual(registry.values, {})

    @unittest.skipIf(os.name == "nt", "nicht unter Windows")
    def test_other_systems(self):
        self.assertFalse(A.register_link(8080, True))


if __name__ == "__main__":
    unittest.main()
