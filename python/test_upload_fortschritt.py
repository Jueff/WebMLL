# Datei-Version: 1.00 (2026-12-18) - test_upload_fortschritt.py
# ----------------------------------------------------------------------------------------------
# Name:           test_upload_fortschritt.py
# Path:           test_upload_fortschritt.py
# Version:        1.00
# Last Update:    2026-12-18
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-18  Neu: Tests fuer rewrite_overwrite_lines und split_overwrite_tail (web_ansi 1.01): Compiler- und Fortschrittszeilen ersetzen die vorige Zeile im Log-Fenster
# ----------------------------------------------------------------------------------------------
# Tests fuer die Zeilen, die im Log-Fenster die vorige Zeile ersetzen. Aufruf: python test_upload_fortschritt.py
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _web.web_ansi import AnsiScreen, rewrite_overwrite_lines, is_overwrite_line, split_overwrite_tail  # noqa: E402


def row_texts(screen):
    return ["".join(c for c, _ in row.cells) for row in screen.rows]


class RewriteOverwriteLinesTest(unittest.TestCase):

    def test_compile_lines_replace_each_other_then_normal_line(self):
        txt, open_line, logged, closed = rewrite_overwrite_lines("Compiling a.o\nCompiling bb.o\nArchiving x.a\n")
        self.assertEqual(txt, "Compiling a.o\x1b[K\rCompiling bb.o\x1b[K\rArchiving x.a\x1b[K\r")
        self.assertTrue(open_line)
        self.assertEqual(logged, ["Compiling a.o", "Compiling bb.o", "Archiving x.a"])
        self.assertEqual(closed, 0)

    def test_normal_line_after_overwrite_line_gets_line_end(self):
        txt, open_line, logged, closed = rewrite_overwrite_lines("Compiling a.o\nGenerating linkerscript x.ld\n")
        self.assertEqual(txt, "Compiling a.o\x1b[K\r\nGenerating linkerscript x.ld\n")
        self.assertFalse(open_line)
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

    def test_blank_line_after_overwrite_line_is_dropped(self):
        txt, open_line, _, closed = rewrite_overwrite_lines("Loading into Flash: [=] 100%\n \nVerifying Flash: [=] 100%\n  OK\n")
        self.assertEqual(txt, "Loading into Flash: [=] 100%\x1b[K\rVerifying Flash: [=] 100%\x1b[K\r\n  OK\n")
        self.assertEqual(closed, 1)

    def test_esp32_erase_and_write_lines_are_overwrite_lines(self):
        self.assertTrue(is_overwrite_line("Flash will be erased from 0x00001000 to 0x00005fff..."))
        self.assertTrue(is_overwrite_line("Writing at 0x00010000... (7 %)"))
        self.assertFalse(is_overwrite_line("Wrote 376512 bytes (214156 compressed) at 0x00010000 in 5.5 seconds"))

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
        txt, open_line, _, closed = rewrite_overwrite_lines("Compiling aaaaaaaaaaaaaa.o\nCompiling b.o\nGenerating linkerscript x.ld\n")
        screen = AnsiScreen()
        screen.write(txt)
        self.assertEqual(row_texts(screen)[0], "Compiling b.o")
        self.assertEqual(row_texts(screen)[1], "Generating linkerscript x.ld")


class ChunkedInputTest(unittest.TestCase):

    def _run(self, chunks):
        tail, out, open_line = "", "", False
        for c in chunks:
            head, tail = split_overwrite_tail(tail + c)
            txt, open_line, _, _ = rewrite_overwrite_lines(head, open_line)
            out += txt
        screen = AnsiScreen()
        screen.write(out)
        return row_texts(screen)

    def test_block_boundaries_inside_a_line_do_not_break_replacement(self):
        data = "".join(("Compiling lib%03d.o\n" if i % 2 == 0 else "Archiving lib%03d.a\n") % i for i in range(30)) + "Generating linkerscript x.ld\n"
        for size in (1, 3, 7, 4096):
            chunks = [data[i:i + size] for i in range(0, len(data), size)]
            rows = self._run(chunks)
            self.assertEqual(len([r for r in rows if r.startswith(("Compiling", "Archiving"))]), 1, size)
            self.assertEqual(rows[0], "Archiving lib029.a", size)
            self.assertEqual(rows[1], "Generating linkerscript x.ld", size)

    def test_block_boundary_between_cr_and_lf(self):
        bars = ["Loading into Flash: [%-30s]  %d%%" % ("=" * (p // 3), p) for p in (0, 3, 6, 9, 12, 85)]
        data = "".join(b + "\r\n" for b in bars)
        for i in range(1, len(data)):
            rows = self._run([data[:i], data[i:]])
            self.assertEqual(len([r for r in rows if r.startswith("Loading")]), 1, i)

    def test_split_tail_keeps_only_possible_overwrite_start(self):
        self.assertEqual(split_overwrite_tail("Hallo\nComp"), ("Hallo\n", "Comp"))
        self.assertEqual(split_overwrite_tail("Hallo\nCompiler"), ("Hallo\nCompiler", ""))
        self.assertEqual(split_overwrite_tail("Hallo\n"), ("Hallo\n", ""))


if __name__ == "__main__":
    unittest.main()
