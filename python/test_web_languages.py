# Datei-Version: 1.01 (2026-12-28) - test_web_languages.py
# ----------------------------------------------------------------------------------------------
# Name:           test_web_languages.py
# Path:           test_web_languages.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.01'
#   1.00  2026-12-27  Neu (Version 6.83, Issue 331): Vollständigkeit der Übersetzungen in Web_Languages.csv
# ----------------------------------------------------------------------------------------------
"""Prüft die Texte der Web-Oberfläche in csv/Languages.csv (Typ Web): BOM, 7 gefüllte Spalten, keine doppelten Texte, gleiche Platzhalter in allen Sprachen.

Aufruf: python test_web_languages.py"""
# import csv  # v1.01 (entfallen)
import shutil  # v1.01
import tempfile  # v1.01
import os
import re
import unittest

# FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv", "Web_Languages.csv")  # v1.01 (entfallen)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv", "Languages.csv")  # v1.01
PLACEHOLDER = re.compile(r"\{[A-Za-z_]\w*[^{}]*\}")


class TestWebLanguages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # with open(FILE, encoding="utf-8-sig", newline="") as fh:  # v1.01 (entfallen)
            # cls.rows = [r for r in csv.reader(fh, delimiter=";") if r]  # v1.01 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.01
        cls.rows = catalog_rows()  # v1.01

    def test_bom(self):
        with open(FILE, "rb") as fh:
            self.assertEqual(fh.read(3), b"\xef\xbb\xbf")

    def test_eine_datei(self):  # v1.01
        """Web_Languages.csv und Lib_Macros_ext.csv gibt es nicht mehr; nach der Kopfzeile stehen erst die Zeilen der Tabelle, dann die Web-Zeilen"""
        for name in ("Web_Languages.csv", "Lib_Macros_ext.csv", "Lib_Macros_ext2.csv"):
            self.assertFalse(os.path.exists(os.path.join(os.path.dirname(FILE), name)), name)
        from _web import web_i18n
        types = [r[0] for r in web_i18n._read_file(FILE)]
        first = types.index("Web")
        self.assertGreater(first, 1000)
        self.assertEqual(set(types[first:]), {"Web"})
        self.assertGreater(len(self.rows), 2900)

    def test_schreiben_laesst_tabelle_stehen(self):  # v1.01
        """web_i18n.py extract: neue Texte kommen dazu, alle anderen Zeilen der Datei bleiben unverändert"""
        from _web import web_i18n
        folder = tempfile.mkdtemp()
        try:
            path = os.path.join(folder, "Languages.csv")
            shutil.copy(FILE, path)
            before = web_i18n._read_file(path)
            catalog = {r[0]: r for r in self.rows}
            catalog["Zz neuer Text"] = ["Zz neuer Text"]
            web_i18n.write_catalog(catalog, path)
            after = web_i18n._read_file(path)
            self.assertEqual([r for r in after if r[0] != "Web"], [r for r in before if r[0] != "Web"])
            self.assertEqual(sorted(r for r in after if r[0] == "Web"), sorted([r for r in before if r[0] == "Web"] + [["Web", "", "Zz neuer Text"] + [""] * 6]))
        finally:
            shutil.rmtree(folder)

    def test_spalten(self):
        self.assertEqual([r[0][:60] for r in self.rows if len(r) != 7], [])

    def test_alle_sprachen_gefuellt(self):
        self.assertEqual([r[0][:60] for r in self.rows if not all(c.strip() for c in r)], [])

    def test_keine_doppelten_texte(self):
        seen, double = set(), []
        for row in self.rows:
            if row[0] in seen:
                double.append(row[0][:60])
            seen.add(row[0])
        self.assertEqual(double, [])

    def test_platzhalter(self):
        wrong = [r[0][:60] for r in self.rows if any(set(PLACEHOLDER.findall(c)) != set(PLACEHOLDER.findall(r[0])) for c in r[1:])]
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
