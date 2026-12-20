# Datei-Version: 1.01 (2026-12-20) - test_geraeteauswahl_typwechsel.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraeteauswahl_typwechsel.py
# Path:           test_geraeteauswahl_typwechsel.py
# Version:        1.01
# Last Update:    2026-12-20
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-20  Der Dialog liegt in web_device_select (die Pruefungen des OK-Ablaufs lesen dort); Geraete anderer Hardware stehen mit 'Unbekannte Ports anzeigen' in der Gruppe 'MobaLedLib Geraete mit anderer Plattform' (web_form_comport 1.63). Zeilen mit '# v1.01'
#   1.00  2026-12-16  Neu: Geräteauswahl der LichtMaschine (web_form_comport 1.60, web_form_options 1.98): Geräte anderer Typen mit 'Unbekannte Ports anzeigen', bei OK die Abfrage der LichtMaschine laut USB-Kennung; device_list und store_sheet_device mit echten Aufrufen
# ----------------------------------------------------------------------------------------------
"""Die Oberfläche (NiceGUI) lässt sich hier nicht starten; für den Dialog wird der Aufbau des Quelltexts geprüft, device_list und store_sheet_device mit echten Aufrufen."""
import ast
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "_web", "web_form_comport.py")


def _source():
    with open(SRC, encoding="utf-8") as f:
        return f.read()


DEV_SRC = os.path.join(HERE, "_web", "web_device_select.py")  # v1.01: der generische Dialog


def _dev_source():  # v1.01
    with open(DEV_SRC, encoding="utf-8") as f:
        return f.read()


class TestGeraeteauswahlTypwechsel(unittest.TestCase):

    def test_syntax(self):
        ast.parse(_source(), filename=SRC)

    def test_helper_is_other_type_exists(self):
        tree = ast.parse(_source())
        names = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        self.assertIn("_is_other_type", names)
        self.assertIn("_needs_confirm", names)
        self.assertIn("_apply_group", names)  # v1.01

    def test_other_types_not_filtered_out(self):
        # Die alte Ausblend-Regel (continue bei typ != sheet) ist nur noch auskommentiert.
        for line in _source().splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                continue
            self.assertFalse(
                'typ != sheet and not (typ == "Servo"' in stripped and stripped.endswith("continue"),
                "Geraete anderer Typen werden noch ausgeblendet: " + stripped)

    def test_other_platform_devices_have_their_own_group(self):  # v1.01
        src = _source()
        self.assertIn('"Fremd": tr("MobaLedLib Geräte mit anderer Plattform")', src)
        self.assertIn('"group": "Fremd" if other else typ', src)
        self.assertIn("if other and not self._show_unknown:", src)  # ohne Kontrollkaestchen nur die gleiche Hardware
        self.assertIn('grp = r.get("group", r["typ"])', _dev_source())  # der Dialog setzt den Gruppenkopf aus 'group'

    def test_on_ok_asks_type_for_other_type(self):
        src = _dev_source()  # v1.01: OK-Ablauf steht im generischen Dialog
        self.assertIn('if source._is_other_type(row):', src)
        self.assertIn('key_ = await ask_type(row["dev"], row.get("hw") or row["typ"], opts_)', src)
        self.assertIn('if key_ is None:', src)
        self.assertIn('source._set_type(key_, main_)', src)
        # die LichtMaschine speichert den Typ im Blatt
        self.assertIn('def _set_type(self, key, main):', _source())
        self.assertIn('return self._apply_device(key, main)', _source())

    def test_type_options_come_from_usb_id(self):
        src = _source()
        self.assertIn("def _possible_devices(cp):", src)
        self.assertIn("def _apply_device(self, key, main):", src)
        self.assertIn("WO.store_sheet_device(P01.ActiveSheet, key)", src)
        self.assertIn("def _type_options(self, dev):", src)
        self.assertIn("types_[str(cp.device)] = _possible_devices(cp)", src)

    def test_image_follows_the_list_after_the_device_query(self):  # v1.01: Bild stimmt schon beim Öffnen, nicht erst nach einem Klick
        src = _dev_source()
        body = src.split("def render_list():", 1)[1].split("def refresh_view", 1)[0]
        self.assertIn("refresh_view()", body)  # die Liste zeichnet auch Bild, Text und Hinweis neu, wenn sich Zeilen oder Auswahl ändern
        self.assertIn("view_sig", src)  # nur Änderungen werden gesetzt

    def test_auto_select_never_picks_other_type(self):
        src = _source()
        self.assertIn("not self._not_auto(r)", src)
        self.assertIn("def ask_dialog", _dev_source())  # v1.01: im generischen Dialog


class TestGenerischeFunktionen(unittest.TestCase):
    """device_list und store_sheet_device (web_form_options 1.98)"""

    def test_device_list_is_flat_and_complete(self):
        from _web import web_form_options as WO
        devices = WO.device_list()
        keys = [k for k, _n, _m in devices]
        for key in ("Classic", "Mini", "Uno", "Pro", "PicoZero", "MoLLi"):
            self.assertIn(key, keys)
        self.assertEqual(devices, [d for _g, items in WO.device_groups() for d in items])
        self.assertEqual(WO.device_entry(WO.device_groups(), "Mini"), next(d for d in devices if d[0] == "Mini"))

    def test_store_sheet_device(self):
        from types import SimpleNamespace
        from _web import web_form_options as WO
        sheet = SimpleNamespace(esp32_options={"oled": "Aus"})
        self.assertTrue(WO.store_sheet_device(sheet, "Pro"))
        self.assertEqual(sheet.esp32_options, {"oled": "Aus", "device": "Pro"})
        self.assertFalse(WO.store_sheet_device(sheet, "Pro"))
        self.assertTrue(WO.store_sheet_device(SimpleNamespace(), "Uno"))


if __name__ == "__main__":
    unittest.main()
