# Datei-Version: 1.00 (2026-12-18) - test_upload_fortschritt.py
# ----------------------------------------------------------------------------------------------
# Name:           test_upload_fortschritt.py
# Path:           test_upload_fortschritt.py
# Version:        1.00
# Last Update:    2026-12-18
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-18  Neu: Tests fuer rewrite_overwrite_lines (web_ansi 1.01): Compiler- und Fortschrittszeilen ersetzen die vorige Zeile im Log-Fenster
# ----------------------------------------------------------------------------------------------
# Tests fuer die Zeilen, die im Log-Fenster die vorige Zeile ersetzen. Aufruf: python test_upload_fortschritt.py
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _web.web_ansi import AnsiScreen, rewrite_overwrite_lines, is_overwrite_line  # noqa: E402


def row_texts(screen):
    return ["".join(c for c, _ in row.cells) for row in screen.rows]


class RewriteOverwriteLinesTest(unittest.TestCase):

    def test_compile_lines_replace_each_other_then_normal_line(self):
        txt, open_line, logged, closed = rewrite_overwrite_lines("Compiling a.o\nCompiling bb.o\nArchiving x.a\n")
        self.assertEqual(txt, "Compiling a.o\x1b[K\rCompiling bb.o\x1b[K\r\nArchiving x.a\n")
        self.assertFalse(open_line)
        self.assertEqual(logged, ["Compiling a.o", "Compiling bb.o"])
        self.assertEqual(closed, 1)

    def test_flash_progress_lines_are_overwrite_lines(self):
        txt, open_line, logged, closed = rewrite_overwrite_lines("Loading into Flash: [=   ]  4%\n")
        self.assertEqual(txt, "Loading into Flash: [=   ]  4%\x1b[K\r")
        self.assertTrue(open_line)
        self.assertEqual(logged, ["Loading into Flash: [=   ]  4%"])
        self.assertEqual(closed, 0)

    def test_ordinary_lines_unchanged(self):
        txt, open_line, logged, closed = rewrite_overwrite_lines("Hello\r\nWorld\n")
        self.assertEqual(txt, "Hello\r\nWorld\n")
        self.assertFalse(open_line)
        self.assertEqual(logged, [])
        self.assertEqual(closed, 0)

    def test_partial_line_closes_open_overwrite_line(self):
        txt, open_line, logged, closed = rewrite_overwrite_lines("Compiling a.o\n")
        txt2, open2, _, closed2 = rewrite_overwrite_lines("Comp", open_line)
        self.assertEqual(txt2, "\nComp")
        self.assertFalse(open2)
        self.assertEqual(closed2, 1)

    def test_open_line_continues_across_blocks(self):
        t1, o1, _, _ = rewrite_overwrite_lines("Compiling a.o\n")
        t2, o2, logged, closed = rewrite_overwrite_lines("Compiling bb.o\n", o1)
        self.assertEqual(t2, "Compiling bb.o\x1b[K\r")
        self.assertTrue(o2)
        self.assertEqual(closed, 0)

    def test_color_codes_do_not_hide_overwrite_line(self):
        self.assertTrue(is_overwrite_line("\x1b[32mCompiling a.o\x1b[0m"))
        self.assertFalse(is_overwrite_line("Compiler Warnung: Compiling"))


class ScreenResultTest(unittest.TestCase):

    def test_screen_shows_only_latest_compile_line(self):
        txt, open_line, _, closed = rewrite_overwrite_lines("Compiling aaaaaaaaaaaaaa.o\nCompiling b.o\nArchiving x.a\n")
        screen = AnsiScreen()
        screen.write(txt)
        self.assertEqual(row_texts(screen)[0], "Compiling b.o")
        self.assertEqual(row_texts(screen)[1], "Archiving x.a")


if __name__ == "__main__":
    unittest.main()
