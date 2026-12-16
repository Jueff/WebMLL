# Datei-Version: 1.00 (2026-12-15) - test_plattform_ansicht.py
# ----------------------------------------------------------------------------------------------
# Name:           test_plattform_ansicht.py
# Path:           test_plattform_ansicht.py
# Version:        1.00
# Last Update:    2026-12-15
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-15  Neu: Ansicht der Plattformparameter (web_platform_params 1.00, web_tabs 1.48)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_plattform_ansicht.py   (läuft unter Windows, Linux und macOS; keine Hardware, kein Start des Programms)

Prüft mit den echten Funktionen aus _web/web_platform_params.py und _web/web_tabs.py:
  * die echte Datei csv/Platform_Parameters.csv (BOM, mehrzeilige Kommentare, Plattformen aus der Kopfzeile),
  * eine Testdatei mit einer zusätzlichen Plattform: sie erscheint ohne Codeänderung als Spalte,
  * Verweise (=Name), Rückfall aus PLATFORM_FALLBACK (leere Zelle, fehlende Zeile), leere Zellen ohne Rückfall bleiben leer,
  * die Zeile Parent ist kein Parameter,
  * Maskierung im HTML, nicht lesbare Datei, fehlende Kopfzeile,
  * Reiter und Einstellung: OPTIONAL_TABS, Anfänger Modus, PARAM_ADDITIONS, Adresse."""
import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_platform_params as P  # noqa: E402
from _web import web_tabs  # noqa: E402

SAMPLE = (
    "Platform dependend parameters;;One Colum per platform\r\n"
    ";;\r\n"
    "Settings Name;Comment;AM328;ESP32;PICO;ESP32S3;\r\n"
    "Parent;Elternplattform;;;;ESP32;\r\n"
    'SPI_Pins;"SPI Pins\nlist must have leading & trailing blanks";" 10 11 12";" 5 19 23 ";" ";;\r\n'
    "UseHardwareHandshake;Handshake;false;true;true;true;\r\n"
    "TxRepeat;Wie oft senden;2;;;;\r\n"
    "Alias;Verweis;=TxRepeat;=Missing;;;\r\n"
    "Evil;<b>x</b> & \"y\";<script>;;;;\r\n"
)
FALLBACK = {"AM328": {"TxRepeat": 2, "TxQueueMax": 20, "UseHardwareHandshake": False},
            "ESP32": {"TxRepeat": 1, "UseHardwareHandshake": True},
            "PICO": {"TxRepeat": 1}}


class Base(unittest.TestCase):
    def write(self, text, bom=True):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        path = os.path.join(folder, "Platform_Parameters.csv")
        with open(path, "wb") as handle:
            handle.write((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
        return path


class TestRealFile(unittest.TestCase):
    def test_real_csv(self):
        t = P.load(fallbacks={})
        self.assertEqual(t.error, "")
        self.assertIn("AM328", t.platforms)
        self.assertIn("ESP32", t.platforms)
        self.assertIn("PICO", t.platforms)
        names = [r.name for r in t.rows]
        self.assertIn("SPI_Pins", names)
        self.assertIn("A_Pins", names)
        spi = next(r for r in t.rows if r.name == "SPI_Pins")
        self.assertIn("\n", spi.comment)                      # mehrzeiliger Kommentar bleibt ein Feld
        self.assertEqual(spi.values["AM328"], " 10 11 12")    # Leerzeichen am Anfang bleiben (Pin-Listen)
        self.assertEqual(len(names), len(set(names)))

    def test_default_path_is_program_csv(self):
        self.assertTrue(os.path.isfile(P.CSV_FILE))
        self.assertTrue(P.CSV_FILE.endswith(os.path.join("csv", "Platform_Parameters.csv")))

    def test_fallback_table_is_dict(self):
        self.assertIsInstance(P.fallback_table(), dict)       # ohne PLATFORM_FALLBACK im Programmstand: leer


class TestLoad(Base):
    def test_platforms_from_header_including_new_column(self):
        t = P.load(self.write(SAMPLE), fallbacks={})
        self.assertEqual(t.platforms, ["AM328", "ESP32", "PICO", "ESP32S3"])
        self.assertEqual(t.title, "Platform dependend parameters")
        hs = next(r for r in t.rows if r.name == "UseHardwareHandshake")
        self.assertEqual(hs.values, {"AM328": "false", "ESP32": "true", "PICO": "true", "ESP32S3": "true"})

    def test_without_bom(self):
        t = P.load(self.write(SAMPLE, bom=False), fallbacks={})
        self.assertEqual(t.rows[0].name, "SPI_Pins")

    def test_empty_cells_stay_empty_without_fallback(self):
        t = P.load(self.write(SAMPLE), fallbacks={})
        rep = next(r for r in t.rows if r.name == "TxRepeat")
        self.assertEqual(rep.values["ESP32"], "")
        self.assertFalse(rep.fallback)

    def test_parent_row_is_not_a_parameter(self):
        t = P.load(self.write(SAMPLE), fallbacks={})
        self.assertNotIn("Parent", [r.name for r in t.rows])
        self.assertEqual(t.parent.values["ESP32S3"], "ESP32")
        self.assertEqual(t.parent.values["ESP32"], "")        # nicht vorweggenommen: kein Erben
        self.assertIn("mll-pp-parent", P.table_html(t))

    def test_reference(self):
        t = P.load(self.write(SAMPLE), fallbacks={})
        alias = next(r for r in t.rows if r.name == "Alias")
        self.assertEqual(alias.values["AM328"], "2")
        self.assertEqual(alias.refs["AM328"], "TxRepeat")
        self.assertIn("TxRepeat", P.cell_text(alias, "AM328"))
        self.assertEqual(alias.values["ESP32"], "")           # Verweis ins Leere
        self.assertEqual(alias.raw["AM328"], "=TxRepeat")

    def test_reference_loop_ends(self):
        path = self.write("Settings Name;Comment;A\r\nX;;=Y\r\nY;;=X\r\n")
        t = P.load(path, fallbacks={})
        self.assertEqual([r.values["A"] for r in t.rows], ["", ""])

    def test_fallback_for_empty_cell_and_missing_row(self):
        t = P.load(self.write(SAMPLE), fallbacks=FALLBACK)
        rep = next(r for r in t.rows if r.name == "TxRepeat")
        self.assertEqual(rep.values["AM328"], "2")            # steht in der Tabelle: kein Rückfall
        self.assertFalse(rep.fallback.get("AM328"))
        self.assertEqual(rep.values["ESP32"], "1")            # Zelle leer: Rückfall
        self.assertTrue(rep.fallback["ESP32"])
        self.assertTrue(rep.fallback["PICO"])
        self.assertEqual(rep.values["ESP32S3"], "")           # Plattform ohne Rückfall: leer
        self.assertFalse(rep.fallback.get("ESP32S3"))
        self.assertIn("Rückfall", P.cell_text(rep, "ESP32"))
        queue = next(r for r in t.rows if r.name == "TxQueueMax")   # Zeile fehlt in der Tabelle
        self.assertEqual(queue.values["AM328"], "20")
        self.assertTrue(queue.fallback["AM328"])
        self.assertEqual(queue.values["ESP32"], "")
        hs = next(r for r in t.rows if r.name == "UseHardwareHandshake")
        self.assertEqual(hs.values["AM328"], "false")         # steht in der Tabelle
        self.assertFalse(hs.fallback)

    def test_fallback_bool_format(self):
        self.assertEqual((P.format_fallback(True), P.format_fallback(False), P.format_fallback(5)), ("true", "false", "5"))

    def test_html_is_escaped(self):
        html = P.table_html(P.load(self.write(SAMPLE), fallbacks=FALLBACK))
        self.assertNotIn("<script>", html)
        self.assertNotIn("<b>x</b>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn(">ESP32S3</th>", html)
        self.assertEqual(html.count(f'<th style="width: {P.PLATFORM_COL_EM}em">'), 4)   # alle Plattformspalten gleich breit

    def test_errors(self):
        t = P.load(os.path.join(tempfile.gettempdir(), "gibt_es_nicht", "x.csv"), fallbacks={})
        self.assertTrue(t.error)
        self.assertEqual(t.rows, [])
        t = P.load(self.write("a;b\r\n1;2\r\n"), fallbacks={})
        self.assertTrue(t.error)


class TestTab(unittest.TestCase):
    def ctrl(self, **config):
        return SimpleNamespace(getConfigData=lambda key: config.get(key, ""))

    def test_off_by_default(self):
        self.assertFalse(web_tabs.tab_enabled("platform", self.ctrl()))

    def test_on_with_setting(self):
        self.assertTrue(web_tabs.tab_enabled("platform", self.ctrl(ShowPlatformParams="1")))

    def test_hidden_in_beginner_mode(self):
        self.assertFalse(web_tabs.tab_enabled("platform", self.ctrl(ShowPlatformParams="1", BeginnerMode="1")))
        self.assertIn("platform", web_tabs.BEGINNER_HIDDEN_TABS)

    def test_setting_definition_and_address(self):
        self.assertEqual(web_tabs.OPTIONAL_TABS["platform"], P.SETTING_PARAM)
        definition = web_tabs.PARAM_ADDITIONS["ShowPlatformParams"][0]
        self.assertEqual(definition["Type"], "Checkbutton")
        self.assertEqual(definition["Default"], "")           # Vorgabe aus
        self.assertEqual(web_tabs.canonical_name("/plattformparameter"), "Plattformparameter")
        self.assertEqual(web_tabs.TAB_URLS["Plattformparameter"], "platform")
        self.assertIn("platform", web_tabs.TAB_TITLES)


if __name__ == "__main__":
    unittest.main()
