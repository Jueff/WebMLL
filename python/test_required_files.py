# Datei-Version: 1.00 (2026-12-28) - test_required_files.py
# ----------------------------------------------------------------------------------------------
# Name:           test_required_files.py
# Path:           test_required_files.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu (Version 7.04, Issue 457)
# ----------------------------------------------------------------------------------------------
"""REQUIRED_FILES in webmobaledlib.py: je Datei ein Eintrag, und die Datei hat mindestens diese Version."""
import ast
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def entries(source):
    """[(Datei, Version)] in der Reihenfolge des Quelltexts, doppelte Schlüssel bleiben erhalten"""
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "REQUIRED_FILES" for t in node.targets):
            return [(k.value, v.value) for k, v in zip(node.value.keys, node.value.values)]
    raise AssertionError("REQUIRED_FILES nicht gefunden")


def duplicates(items):
    names = [name for name, _version in items]
    return sorted({name for name in names if names.count(name) > 1})


def number(version):
    return tuple(int(x) for x in version.split("."))


class RequiredFilesTest(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "webmobaledlib.py"), encoding="utf-8") as fh:
            self.items = entries(fh.read())

    def test_ein_eintrag_je_datei(self):
        self.assertEqual(duplicates(self.items), [], "doppelte Einträge: nur den mit der höheren Version behalten")

    def test_doppelte_eintraege_fallen_auf(self):
        self.assertEqual(duplicates(entries('REQUIRED_FILES = {"a.py": "1.02", "b.py": "1.00", "a.py": "1.01"}')), ["a.py"])

    def test_dateien_haben_mindestens_diese_version(self):
        for name, wanted in self.items:
            with self.subTest(datei=name), open(os.path.join(HERE, *name.split("/")), encoding="utf-8", errors="replace") as fh:
                found = re.search(r"Datei-Version:\s*(\d+\.\d+)", "".join(fh.readline() for _ in range(8)))
                self.assertIsNotNone(found)
                self.assertGreaterEqual(number(found.group(1)), number(wanted))


if __name__ == "__main__":
    unittest.main()
