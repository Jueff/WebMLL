# Datei-Version: 1.03 (2026-12-29) - test_fenster_dateien.py
# ----------------------------------------------------------------------------------------------
# Name:           test_fenster_dateien.py
# Path:           test_fenster_dateien.py
# Version:        1.03
# Last Update:    2026-12-29
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-29  Der Syntaxbaum entsteht nur für Dateien, die proggen oder pattgen nennen (schneller). Zeilen mit '# v1.03'
#   1.02  2026-12-27  Issue 332: Test zum WLAN-Pico entfernt
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): Hardware Optionen, Wartung und Firmware installieren im Anfänger Modus; Meldefenster des WLAN-Pico
#   1.00  2026-12-24  Neu: je Fenster eine Datei in _web/forms/ (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Fenster des Programms (_web/forms/): F00.init_UserForms legt sie direkt an, niemand importiert die alten Tk-Formulare, ohne Browser gilt jedes Fenster als
abgebrochen, und die Eingaben der Fenster Haus und Straßenlaternen ergeben das richtige Makro. Der Browser selbst wird hier nicht geprüft."""
import ast
import os
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")

SKIP_DIRS = {"__pycache__", "libraries", "LEDs_AutoProg", "simulator_linux", ".pio"}


def python_files():
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(".py"):
                yield os.path.join(folder, name)


# def imported_modules(path):  # v1.03 (entfallen)
def imported_modules(path, needed=()):  # v1.03
    """Alle importierten Module einer Datei, auch die aus Funktionen (paket.modul und bei 'from paket import modul' paket.modul)"""
    with open(path, encoding="utf-8", errors="replace") as handle:
        # tree = ast.parse(handle.read())  # v1.03 (entfallen)
        source = handle.read()  # v1.03
    if needed and not any(word in source for word in needed):  # der Import müsste den Namen enthalten: Syntaxbaum nicht nötig  # v1.03
        return  # v1.03
    tree = ast.parse(source)  # v1.03
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module
            yield from (node.module + "." + alias.name for alias in node.names)


class ImportTests(unittest.TestCase):
    def test_no_import_of_removed_forms(self):
        """Jedes importierte Modul aus proggen, pattgen und _web gibt es (die alten Formulare sind gelöscht)"""
        for path in python_files():
            # for name in imported_modules(path):  # v1.03 (entfallen)
            for name in imported_modules(path, ("proggen", "pattgen")):  # v1.03
                parts = name.split(".")
                if len(parts) != 2 or parts[0] not in ("proggen", "pattgen"):
                    continue
                if parts[1].lower().startswith(("userform_", "select_", "selectmacros", "statusmsg")) or parts[1] == "M09_SelectMacro_Treeview":
                    self.assertTrue(os.path.isfile(os.path.join(ROOT, *parts) + ".py"), f"{os.path.relpath(path, ROOT)} importiert {name}")

    def test_forms_without_tk_and_source_reading(self):
        folder = os.path.join(ROOT, "_web", "forms")
        for name in sorted(os.listdir(folder)):
            if name.endswith(".py"):
                used = {m.split(".")[0] for m in imported_modules(os.path.join(folder, name))}
                self.assertFalse(used & {"tkinter", "inspect", "ast", "tkcolorpicker"}, name)


class FormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import userdata
        from headless.headless_app_controller import HeadlessAppController
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.ctrl, cls.page = ctrl, HeadlessProgGeneratorPage(ctrl)
        import ExcelAPI.XLA_Application as P01
        import proggen.F00_mainbuttons as F00
        cls.F00, cls.P01 = F00, P01

    def test_forms_come_from_web_forms(self):
        names = ("StatusMsg_UserForm UserForm_Select_Typ_DCC UserForm_Select_Typ_SX Select_COM_Port_UserForm UserForm_Options UserForm_DialogGuide1 "
                 "UserForm_Description UserForm_Connector Select_ProgGen_Src_Form Select_ProgGen_Dest_Form UserForm_ConfirmLicense").split()
        modules = {type(getattr(self.F00, name)).__module__ for name in names}
        self.assertEqual(len(modules), len(names))                                       # je Fenster eine Datei
        self.assertTrue(all(m.startswith("_web.forms.") for m in modules), modules)

    def test_without_browser_every_form_is_cancelled(self):
        from _web.forms import house, led_color_anim, macro_params, servo_anim
        F00 = self.F00
        self.assertEqual(F00.UserForm_Description.ShowForm("Text"), "<Abort>")
        self.assertFalse(F00.UserForm_ConfirmLicense.ShowForm())
        dist, conn = SimpleNamespace(Value="V1"), SimpleNamespace(Value="3")
        self.assertFalse(F00.UserForm_Connector.Start(dist, conn))
        self.assertEqual((dist.Value, conn.Value), ("V1", "3"))
        F00.UserForm_Select_Typ_DCC.Show()
        self.assertEqual(F00.UserForm_Select_Typ_DCC.Userform_res, "")
        F00.UserForm_Options.Show()
        self.assertFalse(F00.UserForm_Options.IsActive)
        self.assertEqual(F00.Select_COM_Port_UserForm.ShowDialog("", "", "", "LED_Image", "H Hallo; A Abbruch; O Ok", "", True, "", "COM3"), (2, "COM3"))
        cell = SimpleNamespace(Value="")
        for cls, name in ((servo_anim.UserForm_ServoAnim, "ServoAnim"), (led_color_anim.UserForm_LEDColorAnim, "LEDColorAnim")):
            form = cls(self.ctrl)
            form.Show_With_Existing_Data(name, cell, 0, 0)
            self.assertEqual(form.Userform_Res, "")
        form = house.UserForm_House(MacroName="House")
        form.Show_With_Existing_Data("House", cell, 0, 0)
        self.assertEqual(form.Userform_Res, "")
        form = macro_params.UserForm_Other()
        form.Show_UserForm_Other("LED,Cx,InCh", "Const", "", "1", True, 0, 0)
        self.assertEqual(form.UserForm_Res, "<Abort>")

    def test_options_windows_in_beginner_mode(self):
        """Hardware Optionen ohne die Reiter fuer Fortgeschrittene; die eigenen Fenster Wartung und Firmware installieren haben immer Reiter"""
        from _web import web_tabs
        from _web.forms import options
        form, tabs = self.F00.UserForm_Options, {}
        for beginner in (False, True):
            for view in (None, "wartung", "firmware"):
                with mock.patch.object(web_tabs, "is_beginner_mode", return_value=beginner), mock.patch.dict(options.VIEW, {"only": view}):
                    spec = form._web_spec(False)
                    self.assertEqual(spec["view"], view)
                    tabs[beginner, view] = [t["name"] for t in spec["tabs"]]
        self.assertTrue(all(tabs.values()), tabs)
        self.assertEqual({k: v for (b, k), v in tabs.items() if b}, {k: v for (b, k), v in tabs.items() if not b})

    def house_result(self, name, rooms):
        from _web.forms import house

        def answer(_coro, _spec, state, default=None):
            return "ok", dict(state, rooms=rooms)
        form = house.UserForm_House(MacroName=name)
        with mock.patch.object(house.wd, "call_in_loop", side_effect=answer):
            form.Show_With_Existing_Data(name, SimpleNamespace(Value=""), 0, 0)
        return form.Userform_Res

    def test_house_and_gaslights_result(self):
        self.assertIn("House(#LED, #InCh, ", self.house_result("House", ["ROOM_DARK", "ROOM_BRIGHT"]))
        self.assertIn("ROOM_DARK, ROOM_BRIGHT)", self.house_result("House", ["ROOM_DARK", "ROOM_BRIGHT"]))
        self.assertIn("GasLights(#LED, #InCh, GAS_LIGHT)", self.house_result("GasLights", ["GAS_LIGHT"]))


if __name__ == "__main__":
    unittest.main()
