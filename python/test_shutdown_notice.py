# Datei-Version: 1.04 (2026-11-28) - test_shutdown_notice.py
# ----------------------------------------------------------------------------------------------
# Name:           test_shutdown_notice.py
# Path:           test_shutdown_notice.py
# Version:        1.04
# Last Update:    2026-11-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-11-28  Strg+C: Dialog ohne Knopf und ohne Speicherzeile (saved=None), Tests dafuer
#   1.03  2026-11-28  Strg+C: ohne Speicherzeile (saved=None), Test dafuer
#   1.02  2026-11-28  Strg+C: Tests fuer announce_before_close und install_exit_hook (Meldung vor Server.shutdown)
#   1.01  2026-11-28  Strg+C: announce_on_exit (einmal je Programmlauf), Tests dafuer
#   1.00  2026-11-28  Neu: Meldung an die anderen Browser beim Beenden (_web/web_shutdown_notice.py): Texte in allen sieben Sprachen, Skript (mit Node und einem kleinen Ersatz fuer
#                     das DOM ausgefuehrt: Neuverbinden abgeschaltet, Meldung, Knopf Neu verbinden), Verteilen an die Clients ohne den eigenen
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_shutdown_notice.py

Prueft web_shutdown_notice mit dem echten Uebersetzer (use_language 0 bis 6) und Ersatzobjekten fuer die NiceGUI-Clients. Das Skript fuer den Browser wird mit Node gegen ein
kleines Ersatz-DOM ausgefuehrt (Test wird ohne Node uebersprungen). Nicht geprueft: echte Browser (Aussehen, Knopf nach dem Neustart des Servers, Tablet), der Ablauf beim
Beenden mit mehreren geoeffneten Fenstern."""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from _web import web_i18n as I  # noqa: E402
from _web import web_shutdown_notice as N  # noqa: E402

NODE = shutil.which("node")

HARNESS = r"""
const fs = require('fs');
const script = fs.readFileSync(process.argv[2], 'utf8');
const mode = process.argv[3];                       // 'ok': Server antwortet, 'down': Server nicht erreichbar
function el(tag) {
  const e = {tag, children: [], attrs: {}, textContent: '', className: '', id: '', handlers: {}};
  e.appendChild = c => { e.children.push(c); return c; };
  e.setAttribute = (k, v) => { e.attrs[k] = v; };
  e.focus = () => { e.focused = true; };
  return e;
}
const doc = {head: el('head'), body: el('body'), all: {}};
doc.createElement = tag => el(tag);
doc.getElementById = id => (function find(n) { if (n.id === id) return n; for (const c of n.children) { const r = find(c); if (r) return r; } return null; })(doc.body);
let reconnection = 'unset', reloaded = 0, fetched = [];
global.document = doc;
global.window = {socket: {io: {reconnection: v => { reconnection = v; }}}};
global.location = {reload: () => { reloaded++; }};
global.fetch = url => { fetched.push(url); return mode === 'ok' ? Promise.resolve({ok: false, status: 401}) : Promise.reject(new Error('down')); };
global.setTimeout = (f) => f();
eval(script);
eval(script);                                        // zweimal: darf nur eine Meldung geben
const overlay = doc.getElementById('mll-end-overlay');
const box = overlay.children[0];
const texts = box.children.map(c => c.textContent);
const button = box.children.find(c => c.tag === 'button');
const err = box.children.find(c => c.className === 'err');
(async () => {
  let afterClick = null;
  if (button) { button.onclick(); await new Promise(r => setImmediate(r)); await new Promise(r => setImmediate(r)); afterClick = {reloaded, error: err.textContent, fetched}; }
  console.log(JSON.stringify({reconnection, overlays: doc.body.children.length, styles: doc.head.children.length, lang: overlay.lang, texts, button: button ? button.textContent : null,
                              focused: button ? !!button.focused : null, afterClick}));
})();
"""


def run_script(js, mode="ok"):
    folder = tempfile.mkdtemp(prefix="mll_notice_")
    try:
        with open(os.path.join(folder, "script.js"), "w", encoding="utf-8") as fh:
            fh.write(js)
        with open(os.path.join(folder, "harness.js"), "w", encoding="utf-8") as fh:
            fh.write(HARNESS)
        out = subprocess.run([NODE, os.path.join(folder, "harness.js"), os.path.join(folder, "script.js"), mode], capture_output=True, timeout=30, check=True)
        return json.loads(out.stdout.decode("utf-8"))
    finally:
        shutil.rmtree(folder, ignore_errors=True)


class TextTests(unittest.TestCase):
    def test_quit_german(self):
        t = N.texts("quit", saved=True, lang=0)
        self.assertEqual(t["head"], "Programm beendet")
        self.assertEqual(t["lines"], ["Das Fenster kann geschlossen werden.", "Läuft das Programm wieder, kannst du dich neu verbinden.", "Die Daten wurden gespeichert."])
        self.assertEqual(t["button"], "Neu verbinden")
        self.assertEqual(t["html_lang"], "de")
        self.assertEqual(N.texts("quit", saved=False, lang=0)["lines"][-1], "Es wurde nicht gespeichert.")

    def test_reboot_and_poweroff(self):
        r = N.texts("reboot", lang=0)
        self.assertEqual(r["head"], "Der Raspberry Pi startet neu")
        self.assertTrue(r["button"])
        p = N.texts("poweroff", lang=0)
        self.assertEqual(p["head"], "Der Raspberry Pi wird heruntergefahren")
        self.assertEqual(p["button"], "")                                       # ohne Knopf: Neu verbinden hilft nach dem Herunterfahren nicht
        self.assertEqual(len(p["lines"]), 1)

    def test_all_languages_translated(self):
        german = {k: N.texts(k, lang=0) for k in N.KINDS}
        for n in range(1, 7):
            for kind in N.KINDS:
                t = N.texts(kind, lang=n)
                g = german[kind]
                self.assertEqual(t["html_lang"], N.HTML_LANG[n])
                self.assertNotEqual(t["head"], g["head"], "Sprache %d %s head" % (n, kind))
                self.assertEqual(len(t["lines"]), len(g["lines"]))
                for a, b in zip(t["lines"], g["lines"]):
                    self.assertNotEqual(a, b, "Sprache %d %s: %s" % (n, kind, b))
                self.assertNotEqual(t["error"], g["error"], "Sprache %d Fehlertext" % n)
                if g["button"]:
                    self.assertNotEqual(t["button"], g["button"], "Sprache %d Knopf" % n)

    def test_catalog_has_new_texts(self):
        for text in ("Läuft das Programm wieder, kannst du dich neu verbinden.", "Wenn das Programm wieder erreichbar ist (etwa eine Minute), kannst du dich neu verbinden.",
                     "Das Programm ist noch nicht erreichbar. Bitte versuche es gleich noch einmal."):
            for n in range(1, 7):
                with I.use_language(n):
                    out = I.tr(text)
                    self.assertTrue(out.strip() and out != text, (n, text))
                    self.assertNotIn("{", out)

    def test_invalid_language_uses_current(self):
        self.assertEqual(N.texts("quit", lang=None)["head"], I.tr("Programm beendet"))
        self.assertEqual(N.texts("quit", lang=99)["html_lang"], N.HTML_LANG[0] if I.current_language() == 0 else N.HTML_LANG[I.current_language()])


@unittest.skipUnless(NODE, "Node nicht gefunden")
class ScriptTests(unittest.TestCase):
    def test_quit_script(self):
        res = run_script(N.build_script("quit", True, 1), "ok")
        self.assertIs(res["reconnection"], False)                                # kein selbstaendiges Neuverbinden mehr
        self.assertEqual((res["overlays"], res["styles"]), (1, 1))               # zweimal ausgefuehrt: nur eine Meldung
        self.assertEqual(res["lang"], "en")
        self.assertEqual(res["texts"][0], "Program closed")
        self.assertEqual(res["button"], "Reconnect")
        self.assertTrue(res["focused"])
        self.assertEqual(res["afterClick"]["fetched"], ["/mll-version"])
        self.assertEqual(res["afterClick"]["reloaded"], 1)                       # der Server antwortet (auch mit 401): Seite neu laden
        self.assertEqual(res["afterClick"]["error"], "")

    def test_button_when_server_down(self):
        res = run_script(N.build_script("quit", False, 0), "down")
        self.assertEqual(res["afterClick"]["reloaded"], 0)
        self.assertEqual(res["afterClick"]["error"], "Das Programm ist noch nicht erreichbar. Bitte versuche es gleich noch einmal.")

    def test_poweroff_has_no_button(self):
        res = run_script(N.build_script("poweroff", True, 0), "ok")
        self.assertIsNone(res["button"])
        self.assertIs(res["reconnection"], False)

    def test_texts_are_not_html(self):
        js = N.build_script("quit", True, 0)
        self.assertNotIn("innerHTML", js)                                       # Texte nur ueber textContent
        for n in range(7):
            res = run_script(N.build_script("reboot", True, n), "ok")           # in jeder Sprache laeuft das Skript
            self.assertEqual(res["lang"], N.HTML_LANG[n])
            self.assertTrue(res["button"])


class BroadcastTests(unittest.TestCase):
    def setUp(self):
        import nicegui
        from nicegui import Client
        self.Client = Client
        self.saved = dict(Client.instances)
        Client.instances.clear()
        self.sent = []

        def make(cid, fail=False, connected=True):
            def run_javascript(js):
                if fail:
                    raise RuntimeError("weg")
                self.sent.append((cid, js))
            return SimpleNamespace(id=cid, run_javascript=run_javascript, has_socket_connection=connected)
        self.make = make
        self.nicegui = nicegui
        N._SENT["done"] = False                                        # v1.01: je Test frisch
        self.saved_wait = N.EXIT_WAIT
        N.EXIT_WAIT = 0

    def tearDown(self):
        self.Client.instances.clear()
        self.Client.instances.update(self.saved)
        N.EXIT_WAIT = self.saved_wait
        N._SENT["done"] = False

    def test_no_save_line_when_saved_is_none(self):                   # v1.03
        t = N.texts("quit", saved=None, lang=0)
        self.assertEqual(t["lines"], ["Das Fenster kann geschlossen werden."])   # v1.04: wie /beendet
        self.assertEqual(t["button"], "")                                         # v1.04: kein Knopf Neu verbinden

    def test_only_once_per_run(self):                                 # v1.01: Beenden-Knopf, danach Strg+C: nur eine Meldung
        self.Client.instances["a"] = self.make("a")
        self.assertEqual(N.broadcast("quit", True, lang=0), 1)
        self.assertEqual(N.broadcast("quit", False, lang=0), 0)
        self.assertEqual(len(self.sent), 1)

    def test_announce_before_close(self):                                  # v1.01: Strg+C
        self.Client.instances["a"] = self.make("a")
        asyncio.run(N.announce_before_close())
        self.assertEqual(len(self.sent), 1)
        self.assertNotIn("nicht gespeichert", self.sent[0][1])         # v1.03: Strg+C speichert nichts, daher keine Speicherzeile
        self.assertNotIn("gespeichert", self.sent[0][1])
        asyncio.run(N.announce_before_close())                             # zweiter Aufruf: nichts mehr
        self.assertEqual(len(self.sent), 1)

    def test_exit_hook_runs_before_server_shutdown(self):             # v1.02: Uvicorn schliesst die Websockets in Server.shutdown
        self.Client.instances["a"] = self.make("a")
        order = []

        class FakeServer:
            async def shutdown(self, sockets=None):
                order.append(("server", len(self_outer.sent)))
        self_outer = self
        N.install_exit_hook(FakeServer)
        N.install_exit_hook(FakeServer)                              # zweimal: kein zweiter Aufruf
        asyncio.run(FakeServer().shutdown(sockets=None))
        self.assertEqual(order, [("server", 1)])                     # die Meldung ging vor dem Original raus
        self.assertEqual(len(self.sent), 1)

    def test_announce_after_quit_button_is_skipped(self):             # v1.01: Beenden-Knopf schon gesendet
        self.Client.instances["a"] = self.make("a")
        N.broadcast("quit", True, lang=0)
        asyncio.run(N.announce_before_close())
        self.assertEqual(len(self.sent), 1)

    def test_skips_own_client_and_failures(self):
        own, other, broken, gone = self.make("own"), self.make("other"), self.make("broken", fail=True), self.make("gone", connected=False)
        for c in (own, other, broken, gone):
            self.Client.instances[c.id] = c
        n = N.broadcast("quit", True, skip=own, lang=0)
        self.assertEqual(n, 1)
        self.assertEqual([cid for cid, _ in self.sent], ["other"])               # nicht der eigene, nicht der ohne Verbindung, der fehlerhafte zaehlt nicht
        self.assertIn("mll-end-overlay", self.sent[0][1])
        self.assertIn("Programm beendet", self.sent[0][1])

    def test_without_clients_and_unknown_kind(self):
        self.assertEqual(N.broadcast("quit", True, lang=0), 0)
        self.Client.instances["a"] = self.make("a")
        self.assertEqual(N.broadcast("unbekannt", True, lang=0), 1)              # unbekannte Art: wie Beenden
        self.assertIn("Programm beendet", self.sent[0][1])

    def test_language_comes_from_caller(self):
        self.Client.instances["a"] = self.make("a")
        N.broadcast("reboot", True, lang=3)
        self.assertIn("redémarre", self.sent[0][1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
