# Datei-Version: 1.00 (2026-12-12) - test_arbeitsbereich.py
# ----------------------------------------------------------------------------------------------
# Name:           test_arbeitsbereich.py
# Path:           test_arbeitsbereich.py
# Version:        1.00
# Last Update:    2026-12-12
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-12  Neu: MLL-Arbeitsbereiche (Version 6.24): Namen, Anlegen, Duplizieren, Umbenennen, Loeschen, Wechsel, Export und Import
#                     (.MLL_WAF), Tabellen der Einstellungsuebernahme im aktiven Bereich
# ----------------------------------------------------------------------------------------------
import json
import os
import tempfile
import unittest
from unittest import mock

import arbeitsbereich as AB
import userdata

PREFIX = "temp_workbook.table"


def write(path, text="{}"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class AreaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "daten")
        self.env = mock.patch.dict(os.environ, {"MLL_DATA_DIR": self.data})
        self.env.start()
        userdata._cache.clear()
        AB._current.update(name=None, dir=None)
        # Standard: Tabellen, Bilder, Sicherung und Dateien des Rechners
        write(os.path.join(self.data, PREFIX + "_ProgGenerator.json"), '{"a": 1}')
        write(os.path.join(self.data, PREFIX + "_PatternWorkbook.json"), '{"b": 2}')
        write(os.path.join(self.data, PREFIX + "_ProgGenerator.autosave.json"))
        write(os.path.join(self.data, "pattern_pictures", "bild.png"), "png")
        write(os.path.join(self.data, "Sicherungen", "alt_001.json"))
        write(os.path.join(self.data, "MobaLedTest_config.json"))
        write(os.path.join(self.data, "webmobaledlib.log"), "log")
        write(os.path.join(self.data, "extensions.json"))

    def tearDown(self):
        self.env.stop()
        userdata._cache.clear()
        AB._current.update(name=None, dir=None)
        self.tmp.cleanup()

    def test_standard_is_data_dir(self):
        self.assertEqual(AB.active_name(), AB.STANDARD)
        self.assertEqual(AB.start(), userdata.data_dir())
        self.assertEqual([r["name"] for r in AB.list_areas()], [AB.STANDARD])

    def test_names(self):
        self.assertEqual(AB.validate_name(""), AB.MSG_EMPTY)
        self.assertEqual(AB.validate_name("a/b"), AB.MSG_BAD_CHARS)
        self.assertEqual(AB.validate_name("standard"), AB.MSG_EXISTS)
        self.assertEqual(AB.validate_name("CON"), AB.MSG_RESERVED)
        self.assertEqual(AB.validate_name("_x"), AB.MSG_RESERVED)
        self.assertEqual(AB.validate_name("x" * 61), AB.MSG_TOO_LONG)
        self.assertIsNone(AB.validate_name("Bahnhof Frankreich"))
        AB.create("Bahnhof", table_prefix=PREFIX)
        self.assertEqual(AB.validate_name("bahnhof"), AB.MSG_EXISTS)
        self.assertIsNone(AB.validate_name("BAHNHOF", current="Bahnhof"))
        self.assertEqual(AB.suggest_name("Bahnhof"), "Bahnhof 2")

    def test_area_files_only_layout_data(self):
        files = AB.area_files(self.data, PREFIX)
        self.assertIn(PREFIX + "_ProgGenerator.json", files)
        self.assertIn("pattern_pictures/bild.png", files)
        for name in ("MobaLedTest_config.json", "webmobaledlib.log", "extensions.json", PREFIX + "_ProgGenerator.autosave.json",
                     "Sicherungen/alt_001.json"):
            self.assertNotIn(name, files)
        self.assertIn("Sicherungen/alt_001.json", AB.area_files(self.data, PREFIX, with_backups=True))

    def test_new_is_empty_and_duplicate_copies(self):
        AB.create("Leer", table_prefix=PREFIX)
        self.assertEqual(AB.area_files(AB.folder("Leer"), PREFIX), [AB.INFO_FILE])
        AB.create("Kopie", copy_from=AB.STANDARD, table_prefix=PREFIX)
        files = AB.area_files(AB.folder("Kopie"), PREFIX)
        self.assertIn(PREFIX + "_ProgGenerator.json", files)
        self.assertIn("pattern_pictures/bild.png", files)
        self.assertNotIn("MobaLedTest_config.json", os.listdir(AB.folder("Kopie")))
        self.assertEqual(AB.folder("Kopie"), os.path.join(self.data, AB.AREAS_DIR, "Kopie"))

    def test_switch(self):
        AB.create("Bahnhof", table_prefix=PREFIX)
        AB.set_active("bahnhof")                              # Gross/Klein egal
        self.assertEqual(AB.active_name(), "Bahnhof")
        self.assertEqual(AB.start(), AB.folder("Bahnhof"))
        self.assertEqual(AB.current_name(), "Bahnhof")
        status = {r["name"]: (r["current"], r["next"]) for r in AB.list_areas()}
        self.assertEqual(status["Bahnhof"], (True, True))
        self.assertEqual(status[AB.STANDARD], (False, False))

    def test_missing_active_falls_back(self):
        with open(os.path.join(self.data, AB.ACTIVE_FILE), "w", encoding="utf-8") as fh:
            json.dump({"aktiv": "Gibtsnicht"}, fh)
        self.assertEqual(AB.active_name(), AB.STANDARD)

    def test_rename_and_delete_rules(self):
        AB.create("Dorf", table_prefix=PREFIX)
        AB.start()                                           # Standard aktiv
        with self.assertRaises(ValueError):
            AB.rename(AB.STANDARD, "X")
        self.assertEqual(AB.rename("Dorf", "Dorf F"), "Dorf F")
        self.assertTrue(os.path.isdir(AB.folder("Dorf F")))
        AB.set_active("Dorf F")                              # ab dem naechsten Start: nicht loeschbar
        with self.assertRaises(ValueError):
            AB.delete("Dorf F")
        AB.set_active(AB.STANDARD)
        backup = AB.delete("Dorf F", PREFIX, "6.24")
        self.assertFalse(AB.exists("Dorf F"))
        self.assertTrue(os.path.isfile(backup) and backup.endswith(AB.EXTENSION))
        self.assertNotIn("_geloescht", [r["name"] for r in AB.list_areas()])

    def test_export_import(self):
        AB.start()
        data, files = AB.export_zip(AB.STANDARD, PREFIX, "6.24")
        info = AB.inspect_zip(data)
        self.assertEqual(info["name"], AB.STANDARD)
        self.assertEqual(info["count"], len(files))
        name = AB.import_zip(data, AB.suggest_name(info["name"]), "anderer.prefix")
        self.assertEqual(name, "Standard 2")
        imported = os.listdir(AB.folder(name))
        self.assertIn("anderer.prefix_ProgGenerator.json", imported)      # Namensanfang angepasst
        with open(os.path.join(AB.folder(name), "anderer.prefix_ProgGenerator.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"a": 1})
        with self.assertRaises(ValueError):
            AB.import_zip(data, name, PREFIX)                  # vorhandener Bereich wird nie ueberschrieben
        with self.assertRaises(ValueError):
            AB.inspect_zip(b"keine zip")

    def test_settings_import_tables_go_to_area(self):
        from _web import web_settings_transfer as wst
        AB.create("Stadt", table_prefix=PREFIX)
        area = AB.folder("Stadt")
        pending = os.path.join(self.data, wst.PENDING_DIR)
        write(os.path.join(pending, "extensions.json"), '{"neu": 1}')
        write(os.path.join(pending, PREFIX + "_ProgGenerator.json"), '{"neu": 2}')
        self.assertTrue(wst.apply_pending(self.data, area))
        with open(os.path.join(area, PREFIX + "_ProgGenerator.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"neu": 2})
        with open(os.path.join(self.data, PREFIX + "_ProgGenerator.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"a": 1})          # Standard unveraendert
        with open(os.path.join(self.data, "extensions.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"neu": 1})


if __name__ == "__main__":
    unittest.main()
