# Datei-Version: 1.00 (2026-12-26) - test_hang_dump.py
# ----------------------------------------------------------------------------------------------
# Name:           test_hang_dump.py
# Path:           test_hang_dump.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu: Diagnose langer Befehle (web_logging.start_hang_dump) ohne faulthandler.dump_traceback_later (Issue 333)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_hang_dump.py   (Windows, Linux und macOS; keine Hardware nötig)

Prüft mit den echten Funktionen aus _web/web_logging.py und _web/main/commands.py:
  * nach Ablauf der Frist stehen Kopfzeile und Aufrufe aller Threads in der Datei, ein beendeter Vorgang schreibt keine Aufrufe,
  * anhängen oder neu anfangen, ein nicht anlegbarer Pfad stört den Befehl nicht,
  * stop_hang_dump wartet eine laufende Ausgabe ab, bevor die Datei schließt,
  * kein Programmteil ruft faulthandler.dump_traceback_later auf (der C-Thread liest ohne GIL und bringt den Prozess zum Absturz)."""
import ast
import os
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_logging  # noqa: E402
from _web.main import commands  # noqa: E402
from headless import headless_tempdir  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))


class HangDumpTests(unittest.TestCase):

    def setUp(self):
        self.folder = headless_tempdir.new_folder("hangdump_")
        self.path = os.path.join(self.folder, "hang_dump.txt")

    def content(self):
        with open(self.path, encoding="utf-8", errors="replace") as f:
            return f.read()

    def test_writes_all_threads_after_time(self):
        release = threading.Event()

        def waiting_worker():
            release.wait(10)
        t = threading.Thread(target=waiting_worker)
        t.start()
        try:
            watch = web_logging.start_hang_dump(self.path, "Kopf\n", seconds=0.05)
            watch[0].join(5)
            web_logging.stop_hang_dump(watch)
        finally:
            release.set()
            t.join()
        text = self.content()
        self.assertTrue(text.startswith("Kopf"))
        self.assertIn("waiting_worker", text)
        self.assertIn("test_writes_all_threads_after_time", text)
        self.assertTrue(watch[1].closed)

    def test_nothing_after_stop(self):
        watch = web_logging.start_hang_dump(self.path, "Kopf\n", seconds=0.2)
        web_logging.stop_hang_dump(watch)
        time.sleep(0.4)
        self.assertEqual(self.content(), "Kopf\n")
        self.assertTrue(watch[1].closed)

    def test_append_or_new(self):
        for header, append in (("A\n", True), ("B\n", True)):
            web_logging.stop_hang_dump(web_logging.start_hang_dump(self.path, header, append=append))
        self.assertEqual(self.content(), "A\nB\n")
        web_logging.stop_hang_dump(web_logging.start_hang_dump(self.path, "C\n"))
        self.assertEqual(self.content(), "C\n")

    def test_unusable_path_is_harmless(self):
        watch = web_logging.start_hang_dump(os.path.join(self.folder, "fehlt", "x.txt"))
        self.assertIsNone(watch)
        web_logging.stop_hang_dump(watch)

    def test_stop_waits_for_running_output(self):
        started, closed_during_output = threading.Event(), []

        def slow_dump(file, all_threads):
            started.set()
            time.sleep(0.3)
            closed_during_output.append(file.closed)
        with mock.patch.object(web_logging.faulthandler, "dump_traceback", slow_dump):
            watch = web_logging.start_hang_dump(self.path, seconds=0)
            self.assertTrue(started.wait(2))
            web_logging.stop_hang_dump(watch)
        self.assertEqual(closed_during_output, [False])
        self.assertTrue(watch[1].closed)

    def test_command_uses_it(self):
        area = object.__new__(commands.Commands)
        with mock.patch.object(commands.userdata, "data_dir", lambda: self.folder), \
                mock.patch.object(commands.web_logging.start_hang_dump, "__defaults__", ("", False, 0.05)):
            watch = area.hang_watch_start("Testbefehl")
            watch[0].join(5)
            area.hang_watch_stop(watch)
        self.assertIn("Befehl 'Testbefehl'", self.content())
        self.assertIn("test_command_uses_it", self.content())

    def test_no_c_timer_in_program(self):
        hits = []
        for base, dirs, names in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", "libraries", ".git", ".venv", "venv")]
            for name in names:
                path = os.path.join(base, name)
                if not name.endswith(".py") or name.startswith("test_"):
                    continue
                with open(path, encoding="utf-8", errors="replace") as f:
                    source = f.read()
                if "dump_traceback_later" not in source:
                    continue
                hits += [os.path.relpath(path, ROOT) + ":" + str(n.lineno) for n in ast.walk(ast.parse(source))
                         if isinstance(n, ast.Attribute) and n.attr == "dump_traceback_later"]
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
