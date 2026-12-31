# Datei-Version: 1.07 (2026-12-31) - test_web_aufteilung.py
# ----------------------------------------------------------------------------------------------
# Name:           test_web_aufteilung.py
# Path:           test_web_aufteilung.py
# Version:        1.07
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.07  2026-12-31  JavaScript für Als App installieren (app_install.js)
#   1.06  2026-12-30  JS_COLUMN_FIT prüfen
#   1.05  2026-12-30  JS_APP_OFFLINE und JS_CLOSE_PAGE prüfen
#   1.04  2026-12-30  Die Suche der Windows-App läuft auch unter Linux und macOS im Test, Reihenfolge App vor Standardbrowser. Zeilen mit '# v1.04'
#   1.03  2026-12-30  Suche der installierten Browser-App (Windows, Mac, Linux). Zeilen mit '# v1.03'
#   1.02  2026-12-30  MLL_BROWSER/BROWSER unter Windows. Zeilen mit '# v1.02'
#   1.01  2026-12-27  Issue 356: Temp-Ordner ueber headless_tempdir.new_folder, er wird beim Beenden geloescht
#   1.00  2026-12-24  Neu (Version 6.67, Issue 234): Aufteilung von webmobaledlib.py (web_logic, web_js mit mll_js/, web_start)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_web_aufteilung.py

Prueft die aus webmobaledlib.py herausgeloesten Dateien:
  * webmobaledlib.py uebernimmt jeden Namen aus _web/web_logic.py, _web/web_js.py und _web/web_start.py, den es benutzt, und legt keinen davon noch einmal an
  * jede Datei in _web/mll_js/ hat einen Kopf mit Versionsnummer, der nicht an den Browser geht, und wird von web_js.py benutzt
  * das JavaScript ist gueltig (mit Node.js, sonst uebersprungen); Funktionen fuer AG Grid lassen sich in Klammern setzen
  * Startparameter, Adresse fuer den Browser und Aufruf fuer den Neustart"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from headless import headless_tempdir  # noqa: E402
os.environ.setdefault("MLL_DATA_DIR", headless_tempdir.new_folder("mll_aufteilung_"))
from _web import web_js, web_logic, web_start  # noqa: E402

NODE = shutil.which("node")
PARTS = {"_web.web_logic": web_logic, "_web.web_js": web_js, "_web.web_start": web_start}
EXPRESSIONS = ("JS_CELL_STYLE", "JS_CELL_CONTEXT", "EDIT_CELL_JS", "JS_CELL_KEYDOWN", "JS_EDITABLE", "JS_TOOLTIP", "JS_ROW_HEIGHT")
SCRIPTS = ("JS_FIND", "JS_MENU_FIT", "JS_HOTKEYS", "JS_INCR_SAVE", "JS_COPY_HELPER", "JS_ROW_DRAG", "SCROLL_JS", "CLIP_JS", "DROP_JS", "JS_DBLCLICK", "JS_SPACE_KEY", "JS_DIALOG_KEYS", "JS_APP_OFFLINE", "JS_CLOSE_PAGE", "JS_APP_INSTALL", "JS_COLUMN_FIT")


class NameTests(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            self.tree = ast.parse(fh.read())

    def test_imported_names_exist_and_are_not_defined_twice(self):
        own = {n.name for n in self.tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        own |= {t.id for n in self.tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
        found = set()
        for node in self.tree.body:
            if isinstance(node, ast.ImportFrom) and node.module in PARTS:
                found.add(node.module)
                for alias in node.names:
                    self.assertTrue(hasattr(PARTS[node.module], alias.name), alias.name)
                    self.assertNotIn(alias.name, own)
        self.assertEqual(found, set(PARTS))

    def test_no_part_needs_the_main_file(self):
        for module in PARTS.values():
            with open(module.__file__, encoding="utf-8") as fh:
                self.assertNotRegex(fh.read(), r"(?m)^\s*(import webmobaledlib|from webmobaledlib)")


class ScriptFileTests(unittest.TestCase):
    def test_header_and_use(self):
        with open(web_js.__file__, encoding="utf-8") as fh:
            source = fh.read()
        names = sorted(os.listdir(web_js.FOLDER))
        self.assertEqual(sorted(set(re.findall(r'load\("([^"]+)"\)', source))), names)
        for name in names:
            with open(os.path.join(web_js.FOLDER, name), encoding="utf-8") as fh:
                head = "".join(fh.readline() for _ in range(8))
            self.assertRegex(head, r"Datei-Version:\s*\d+\.\d+", name)
            self.assertNotIn("Datei-Version", web_js.load(name), name)

    def test_script_tags_are_closed(self):
        for name in SCRIPTS:
            text = getattr(web_js, name)
            self.assertEqual(text.count("<script>"), text.count("</script>"), name)

    def test_renderer_gets_the_element(self):
        text = web_js.cell_renderer_js(4711)
        self.assertIn("getElement(4711)", text)
        self.assertNotIn("BRIDGE_ID", text)

    @unittest.skipUnless(NODE, "Node.js fehlt")
    def test_javascript_is_valid(self):
        texts = {n: re.sub(r"</?script>", "", getattr(web_js, n)) for n in SCRIPTS}
        texts.update({n: "return (" + getattr(web_js, n) + ")" for n in EXPRESSIONS})     # so wertet NiceGUI sie aus
        texts["cell_renderer_js"] = "return (" + web_js.cell_renderer_js(1) + ")"
        code = ("const t = JSON.parse(require('fs').readFileSync(0, 'utf8')); const bad = [];"
                "for (const [n, s] of Object.entries(t)) { try { const f = new Function(s); if (s.startsWith('return') && typeof f() !== 'function') bad.push(n); }"
                " catch (e) { bad.push(n + ': ' + e.message); } } console.log(JSON.stringify(bad));")
        res = subprocess.run([NODE, "-e", code], input=json.dumps(texts), capture_output=True, text=True, timeout=30, encoding="utf-8")
        self.assertEqual(json.loads(res.stdout), [], res.stderr)


class StartTests(unittest.TestCase):
    def test_arguments(self):
        with mock.patch.dict(os.environ, {"MLL_PORT": "8123"}), mock.patch.object(sys, "argv", ["webmobaledlib.py", "--no-browser", "--unbekannt"]):
            args = web_start.parse_arguments()
        self.assertEqual((args.host, args.port, args.no_browser, args.restart, args.open_if_running), (None, 8123, True, False, False))

    @unittest.skipUnless(os.name == "nt", "nur Windows")  # v1.02
    def test_mll_browser_before_default_browser(self):  # v1.02
        app = sys.executable
        for value in (app, f'"{app}"', f'"{app}" --app-id=abc'):
            with mock.patch.dict(os.environ, {"MLL_BROWSER": value, "BROWSER": ""}), mock.patch.object(web_start, "_run_opener", return_value=True) as run, mock.patch.object(web_start.os, "startfile") as start:
                self.assertTrue(web_start.open_browser("http://localhost:8080").startswith("MLL_BROWSER"), value)
            self.assertEqual(run.call_args[0][0][0], app)
            self.assertEqual(run.call_args[0][0][-1], "http://localhost:8080")
            start.assert_not_called()

    @unittest.skipUnless(os.name == "nt", "nur Windows")  # v1.02
    def test_default_browser_without_usable_mll_browser(self):  # v1.02
        for value in ("", "gibt_es_nicht.exe", '"offen'):
            with mock.patch.dict(os.environ, {"MLL_BROWSER": value, "BROWSER": ""}), mock.patch.object(web_start.os, "startfile") as start, mock.patch.object(web_start, "find_browser_app", return_value=[]):  # v1.03
                self.assertEqual(web_start.open_browser("http://localhost:8080"), "Standardbrowser (Windows)", value)
            start.assert_called_once_with("http://localhost:8080")

    @unittest.skipUnless(os.name == "nt", "nur Windows")  # v1.03
    def test_installed_app_is_opened_without_url(self):  # v1.03
        app = [r"C:\x\chrome_proxy.exe", "--app-id=abc"]
        with mock.patch.dict(os.environ, {"MLL_BROWSER": "", "BROWSER": ""}), mock.patch.object(web_start, "find_browser_app", return_value=app), mock.patch.object(web_start, "_run_opener", return_value=True) as run, mock.patch.object(web_start.os, "startfile") as start:
            self.assertEqual(web_start.open_browser("http://localhost:8080"), "installierte App")
        self.assertEqual(run.call_args[0][0], app)
        start.assert_not_called()

    @unittest.skipUnless(os.name == "nt", "nur Windows")  # v1.03
    def test_app_search_only_for_default_address_without_mll_browser(self):  # v1.03
        for value, url in (("", "http://localhost:8123"), (sys.executable, "http://localhost:8080")):
            with mock.patch.dict(os.environ, {"MLL_BROWSER": value, "BROWSER": ""}), mock.patch.object(web_start, "find_browser_app") as find, mock.patch.object(web_start, "_run_opener", return_value=True), mock.patch.object(web_start.os, "startfile"):
                web_start.open_browser(url)
            find.assert_not_called()

    @unittest.skipIf(os.name == "nt", "nur Linux und macOS")  # v1.04
    def test_installed_app_first_then_default_browser(self):  # v1.04
        app, url = ["chrome", "--app-id=abc"], "http://localhost:8080"
        for works in (True, False):
            with mock.patch.dict(os.environ, {"MLL_BROWSER": "", "BROWSER": ""}), mock.patch.object(web_start, "find_browser_app", return_value=app), mock.patch.object(web_start.shutil, "which", return_value="/usr/bin/x"), mock.patch.object(web_start, "_run_opener", side_effect=lambda cmd, *_a: cmd != app or works) as run:
                name = web_start.open_browser(url)
            self.assertEqual(name == "installierte App", works, name)
            self.assertEqual(run.call_args_list[0][0][0], app)
            self.assertEqual(run.call_count, 1 if works else 2)

    @mock.patch.object(web_start.os, "name", "nt")  # v1.04
    @mock.patch.object(web_start.sys, "platform", "win32")  # v1.04
    def test_find_browser_app(self):  # v1.03
        line = 'C:\\x\\chrome_proxy.exe\t --profile-directory="Profile 1" --app-id=abc\n'
        for output, expected in (("C:\\x\\anderes.exe\t--app-id=abc\n" + line, ["C:\\x\\chrome_proxy.exe", "--profile-directory=Profile 1", "--app-id=abc"]), ("", [])):
            with mock.patch.object(web_start.subprocess, "run", return_value=mock.Mock(stdout=output)), mock.patch.object(web_start.os.path, "isfile", return_value=True):
                self.assertEqual(web_start.find_browser_app(), expected)
        with mock.patch.object(web_start.subprocess, "run", side_effect=OSError):
            self.assertEqual(web_start.find_browser_app(), [])

    def test_find_mac_app(self):  # v1.03
        import plistlib
        import tempfile
        with tempfile.TemporaryDirectory() as home:
            self.assertEqual(web_start._find_mac_app(home), [])
            app = os.path.join(home, "Applications", "MobaLedLib Studio.app")
            os.makedirs(os.path.join(app, "Contents"))
            for info, expected in (({"CFBundleIdentifier": "com.example.tool"}, []), ({"CFBundleIdentifier": "com.apple.Safari.WebApp.1"}, ["open", app]),
                                   ({"CrAppModeShortcutID": "abc"}, ["open", app])):
                with open(os.path.join(app, "Contents", "Info.plist"), "wb") as handle:
                    plistlib.dump(info, handle)
                self.assertEqual(web_start._find_mac_app(home), expected, info)

    def test_find_linux_app(self):  # v1.03
        import tempfile
        program = sys.executable.replace("\\", "/")
        with tempfile.TemporaryDirectory() as folder:
            def write(name, text):
                with open(os.path.join(folder, name), "w", encoding="utf-8") as handle:
                    handle.write(text)
            write("MobaLedLibStudio.desktop", "[Desktop Entry]\nName=MobaLedLib Studio\nExec=start_linux.sh\n")
            write("anderes.desktop", f'[Desktop Entry]\nName=Anderes\nExec="{program}" --app-id=x\n')
            self.assertEqual(web_start._find_linux_app(folder), [])
            write("chrome-abc-Default.desktop", f'[Desktop Entry]\nName=MobaLedLib Studio\nExec="{program}" --app-id=abc %U\n[Desktop Action neu]\nExec=falsch\n')
            self.assertEqual(web_start._find_linux_app(folder), [program, "--app-id=abc"])

    def test_browser_host(self):
        self.assertEqual([web_start.browser_host(h) for h in ("0.0.0.0", "127.0.0.1", "192.168.1.5", "fe80::1")], ["localhost", "localhost", "192.168.1.5", "[fe80::1]"])

    def test_restart_starts_the_main_file(self):
        with mock.patch.object(web_start.subprocess, "Popen") as popen, mock.patch.object(sys, "argv", ["webmobaledlib.py", "--port", "8123", "--open-if-running"]):
            self.assertTrue(web_start.spawn_restart())
        cmd, kwargs = popen.call_args[0][0], popen.call_args[1]
        kwargs["stdout"].close()
        self.assertEqual(cmd[1:], [os.path.join(ROOT, "webmobaledlib.py"), "--port", "8123", "--restart", "--no-browser"])
        self.assertEqual(kwargs["cwd"], ROOT)

    def test_wait_ends_when_the_port_is_free(self):
        with mock.patch.object(web_start, "port_in_use", side_effect=[True, True, False]) as used, mock.patch.object(web_start.time, "sleep") as sleep:
            web_start.wait_for_old_instance("127.0.0.1", 8123)
        self.assertEqual((used.call_count, sleep.call_count), (3, 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
