# Datei-Version: 1.00 (2026-12-30) - test_spaltenbreiten.py
# ----------------------------------------------------------------------------------------------
# Name:           test_spaltenbreiten.py
# Path:           test_spaltenbreiten.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu (Version 7.22, Issue 560)
# ----------------------------------------------------------------------------------------------
"""Issue 560: Die Spalten der Haupttabelle folgen der Fensterbreite, von Hand gezogene Breiten bleiben erhalten."""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_js  # noqa: E402
from _web.main.selection import Selection  # noqa: E402

NODE = shutil.which("node")
SCRIPT = """
globalThis.window = globalThis;
%s
function grid() {
  var col = {def: {width: 50}, actual: 90, getColDef() { return this.def; }, getActualWidth() { return this.actual; }};
  return {fits: 0, dead: false, col: col, isDestroyed() { return this.dead; }, sizeColumnsToFit() { this.fits++; }, getColumns() { return [col]; }};
}
const wait = () => new Promise(r => setTimeout(r, 200));
(async () => {
  const out = {}, a = grid(), size = (g, w) => mllGridSized({api: g, clientWidth: w});
  size(a, 1000); await wait(); out.aufbau = a.fits;
  size(a, 1100); size(a, 1200); size(a, 1300); await wait(); out.ziehen = a.fits;
  size(a, 1300); await wait(); out.nurHoehe = a.fits;
  size(a, 0); size(a, 1300); await wait(); out.reiter = a.fits;
  size(a, 0); size(a, 900); await wait(); out.reiterAndereBreite = a.fits;
  size(a, 950); size(a, 900); await wait(); out.zurueck = a.fits;
  const b = grid(); size(b, 0); size(b, 800); await wait(); out.verdecktAufgebaut = b.fits;
  const c = grid(); size(c, 800); size(c, 900); c.dead = true; await wait(); out.alteTabelle = c.fits;
  mllColumnSized({api: a, finished: true, source: 'sizeColumnsToFit'}); out.verteilt = a.col.def.width;
  mllColumnSized({api: a, finished: false, source: 'uiColumnResized'}); out.beimZiehen = a.col.def.width;
  mllColumnSized({api: a, finished: true, source: 'uiColumnResized'}); out.gezogen = a.col.def.width;
  console.log(JSON.stringify(out));
})();
"""


class BrowserTests(unittest.TestCase):
    @unittest.skipUnless(NODE, "node fehlt")
    def test_ablauf(self):
        code = web_js.JS_COLUMN_FIT.replace("<script>", "").replace("</script>", "")
        out = subprocess.run([NODE, "-e", SCRIPT % code], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(json.loads(out.stdout), {
            "aufbau": 0, "ziehen": 1, "nurHoehe": 1, "reiter": 1, "reiterAndereBreite": 2, "zurueck": 2,
            "verdecktAufgebaut": 1, "alteTabelle": 0, "verteilt": 50, "beimZiehen": 50, "gezogen": 90})


class SheetTests(unittest.TestCase):
    def resize(self, source):
        widths = {3: 80}

        class Sheet:
            version = 1

            def column_width(self, index, width=None):
                if width is not None:
                    widths[index] = width
                return widths[index]

        async def state(*_args, **_kw):
            return [{"colId": "_rn", "width": 36}, {"colId": "c3", "width": 120}]

        ws = types.SimpleNamespace(tksheet=Sheet(), moveShapesHorizontal=lambda **_kw: None)
        page = types.SimpleNamespace(grid=types.SimpleNamespace(run_grid_method=state), state={"ws": ws},
                                     columns=types.SimpleNamespace(icon_column=lambda _ws: None), table=types.SimpleNamespace(shown={}))
        asyncio.run(Selection(page).on_column_resized(types.SimpleNamespace(args={"finished": True, "source": source})))
        return widths[3]

    def test_nur_von_hand_gezogene_breiten_kommen_ins_blatt(self):
        self.assertEqual(self.resize("sizeColumnsToFit"), 80)
        self.assertEqual(self.resize("uiColumnResized"), 120)


if __name__ == "__main__":
    unittest.main()
