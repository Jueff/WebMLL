# Datei-Version: 1.01 (2026-12-24) - test_hotkey_f5.py
# ----------------------------------------------------------------------------------------------
# Name:           test_hotkey_f5.py
# Path:           test_hotkey_f5.py
# Version:        1.01
# Last Update:    2026-12-24
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-24  Version 6.67 (Issue 234): JS_HOTKEYS steht jetzt in _web/mll_js/hotkeys.js (web_js)
#   1.00  2026-11-30  Neu (Version 5.73): Taste F5 löst Setup übertragen aus (JS_HOTKEYS), Verhalten mit einem Ersatz für document und emitEvent (Node.js)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_hotkey_f5.py

Holt JS_HOTKEYS aus _web/web_js.py und führt es mit Node.js gegen ein Ersatzobjekt für document aus.
Ohne Node.js werden die Tests übersprungen."""
import json
import os
import shutil
import subprocess
import sys  # v1.01
import tempfile
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)  # v1.01
from _web import web_js  # noqa: E402  # v1.01


def hotkeys_js():
    return web_js.JS_HOTKEYS  # v1.01


HARNESS = """
const events = []; let handler = null; let dialog = false;
global.document = {addEventListener: (t, h) => { handler = h; }, querySelector: () => dialog};
global.emitEvent = (n, a) => events.push([n, a.op]);
%s
function press(o) { const r = {prevented: false}; const e = Object.assign({repeat: false, target: {tagName: 'DIV'}}, o,
  {preventDefault: () => { r.prevented = true; }, stopPropagation: () => {}}); handler(e); return r.prevented; }
const out = {};
out.plain = [press({key: 'F5'}), events.splice(0)];
out.ctrl = [press({key: 'F5', ctrlKey: true}), events.splice(0)];
out.shift = [press({key: 'F5', shiftKey: true}), events.splice(0)];
out.input = [press({key: 'F5', target: {tagName: 'INPUT'}}), events.splice(0)];
out.repeat = [press({key: 'F5', repeat: true}), events.splice(0)];
dialog = true; out.dialog = [press({key: 'F5'}), events.splice(0)]; dialog = false;
out.undo = [press({key: 'z', ctrlKey: true}), events.splice(0)];
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "Node.js fehlt")
class TestF5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        js = hotkeys_js().replace("<script>", "")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.js")
            with open(p, "w", encoding="utf-8") as f:
                f.write(HARNESS % js)
            cls.res = json.loads(subprocess.run(["node", p], capture_output=True, text=True, check=True).stdout)

    def test_f5_loest_transfer_aus(self):
        self.assertEqual(self.res["plain"], [True, [["mll_hotkey", "transfer"]]])

    def test_modifikatoren_bleiben_dem_browser(self):
        self.assertEqual(self.res["ctrl"], [False, []])
        self.assertEqual(self.res["shift"], [False, []])

    def test_kein_neuladen_aber_keine_aktion_in_feld_dialog_wiederholung(self):
        for k in ("input", "repeat", "dialog"):
            self.assertEqual(self.res[k], [True, []], k)

    def test_undo_unveraendert(self):
        self.assertEqual(self.res["undo"], [True, [["mll_hotkey", "undo"]]])


if __name__ == "__main__":
    unittest.main()
