# Datei-Version: 1.01 (2027-01-01) - test_app_install.py
# ----------------------------------------------------------------------------------------------
# Name:           test_app_install.py
# Path:           test_app_install.py
# Version:        1.01
# Last Update:    2027-01-01
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2027-01-01  Version 7.35: Die Adressen der Symbole liefern nur die Symbole. Zeilen mit '# v1.01'
#   1.00  2026-12-31  Neu (Version 7.28): Als App installieren
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_app_install.py

Prüft _web/web_app_install.py (Manifest, Symbole, Anleitung je Browser, Texte in allen Sprachen) und mll_js/app_install.js mit einem nachgebildeten Browser (Node.js).
Nicht geprüft: das Installationsfenster des Browsers selbst."""
import json
import os
import re
import shutil
import struct
import subprocess
import unittest
from unittest import mock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from _web import web_app_install as A
from _web import web_i18n
from _web import web_js
from _web import web_start

NODE = shutil.which("node")
HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("chrome", "edge", "firefox", "safari", "ios", "android", "other")
BROWSER = """
const events = {}, sent = [], store = {}, cls = new Set();
const emitEvent = (n, a) => sent.push([n, a]), isSecureContext = CASE.secure !== false, location = {hostname: 'localhost'};
const media = {matches: !!CASE.app, addEventListener() {}};
const matchMedia = () => media, console = {warn() {}}, navigator = {userAgent: CASE.ua, maxTouchPoints: CASE.touch || 0};
const localStorage = {getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v; }, removeItem: k => { delete store[k]; }};
const document = {documentElement: {classList: {toggle: (n, on) => on ? cls.add(n) : cls.delete(n)}}};
const window = {addEventListener: (n, f) => { events[n] = f; }};
let prompts = 0;
const offer = () => events.beforeinstallprompt({preventDefault() {}, prompt: () => { prompts++; return new Promise(() => {}); }});
SCRIPT
const state = () => ({button: cls.has('mll-app-offer'), can: cls.has('mll-app-can'), stored: store['mll-app-button'] || null, prompts, sent: sent.length});
(async () => { const out = []; for (const step of CASE.steps) {
  if (step === 'offer') offer(); else if (step === 'installed') events.appinstalled(); else if (step === 'hide') window.mllAppHideButton();
  else if (step === 'click') out.push(await window.mllAppInstall());
  out.push(state()); }
  process.stdout.write(JSON.stringify(out)); })();
"""
CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36"
AGENTS = {"chrome": CHROME, "edge": CHROME + " Edg/147.0.0.0", "other": CHROME + " OPR/120.0.0.0",
          "firefox": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:147.0) Gecko/20100101 Firefox/147.0",
          "android": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Mobile Safari/537.36",
          "ios": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
          "safari": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"}


def browser(steps, ua=CHROME, **case):
    script = re.sub(r"</?script>", "", web_js.JS_APP_INSTALL)
    code = "const CASE = " + json.dumps(dict(case, ua=ua, steps=steps)) + ";" + BROWSER.replace("SCRIPT", script)
    res = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30, encoding="utf-8")
    return json.loads(res.stdout) if res.returncode == 0 else res.stderr


class ServerTests(unittest.TestCase):
    def test_manifest_and_icons(self):
        app = FastAPI()
        A.install(app, 8080)
        client = TestClient(app)
        answer = client.get(A.MANIFEST_URL)
        self.assertIn("manifest+json", answer.headers["content-type"])
        data = answer.json()
        self.assertEqual((data["name"], data["id"], data["start_url"], data["display"]), ("MobaLedLib Studio", "/", "/", "standalone"))
        self.assertEqual([i["sizes"] for i in data["icons"]], ["192x192", "512x512"])      # beide verlangt Chrome
        for icon in data["icons"]:
            image = client.get(icon["src"]).content
            self.assertEqual("%dx%d" % struct.unpack(">II", image[16:24]), icon["sizes"])

    def test_icon_address_serves_only_the_icon(self):  # v1.01
        app = FastAPI()  # v1.01
        A.install(app, 8080)  # v1.01
        client = TestClient(app)  # v1.01
        routes = {route.path: route for route in app.routes}  # v1.01
        for size, name in A.ICONS.items():  # v1.01
            url = f"/mll-app-icon-{size}.png"  # v1.01
            self.assertEqual(routes[url].dependant.query_params, [])  # v1.01
            with open(os.path.join(A.INSTALL_DIR, name), "rb") as fh:  # v1.01
                icon = fh.read()  # v1.01
            answer = client.get(url, params={"path": os.path.abspath(__file__)})  # v1.01
            self.assertEqual((answer.status_code, answer.content), (200, icon))  # v1.01

    def test_other_port_has_a_name_the_start_does_not_find(self):
        name = A.manifest(8090)["name"]
        self.assertIn("8090", name)
        self.assertFalse(name.startswith("MobaLedLib Studio"))
        self.assertIn("'MobaLedLib Studio*.lnk'", web_start._APP_SEARCH)


class GuideTests(unittest.TestCase):
    def test_every_browser_has_steps_in_every_language(self):
        texts = set()
        with mock.patch.object(web_i18n, "current_language", return_value=0):
            for kind in KINDS:
                for secure in (True, False):
                    steps = A.steps({"kind": kind, "secure": secure})
                    self.assertTrue(steps and all(steps), kind)
                    self.assertNotIn("{", "".join(steps))
        for path in ("_web/web_app_install.py", "_web/main/app_install.py"):
            with open(os.path.join(HERE, path), encoding="utf-8") as fh:
                texts |= set(re.findall(r'tr\("([^"]+)"', fh.read()))
        self.assertGreater(len(texts), 20)
        rows = {row[0]: row for row in web_i18n.catalog_rows()}
        for text in texts | {"Als App installieren …"}:
            self.assertTrue(text in rows, text)
            self.assertTrue(all(cell.strip() for cell in rows[text]), text)

    def test_installed_app_needs_no_steps(self):
        self.assertEqual(len(A.steps({"kind": "chrome", "secure": True, "installed": True})), 1)

    def test_network_address_points_to_the_own_computer(self):
        with mock.patch.dict(A.SERVER, port=8080):
            self.assertIn("http://localhost:8080", A.steps({"kind": "chrome", "secure": False, "host": "192.168.1.5"})[0])

    def test_edge_only_on_the_own_windows_computer(self):
        info = {"kind": "firefox", "host": "localhost"}
        with mock.patch.object(A.os, "name", "nt"):
            self.assertTrue(A.edge_possible(info))
            self.assertFalse(A.edge_possible(dict(info, host="192.168.1.5")))
            self.assertFalse(A.edge_possible(dict(info, kind="chrome")))
        with mock.patch.object(A.os, "name", "posix"):
            self.assertFalse(A.edge_possible(info))


@unittest.skipUnless(NODE, "Node.js fehlt")
class BrowserTests(unittest.TestCase):
    def test_browser_is_recognized(self):
        for kind, ua in AGENTS.items():
            self.assertEqual(browser(["click"], ua)[0]["kind"], kind)
        self.assertEqual(browser(["click"], AGENTS["safari"], touch=5)[0]["kind"], "ios")      # iPad meldet sich als Mac

    def test_offer_is_used_once(self):
        first, info, after, again, _end = browser(["offer", "click", "click"])
        self.assertTrue(first["button"] and first["can"])
        self.assertTrue(info["prompt"])
        self.assertFalse(after["can"])
        self.assertFalse(again["prompt"])

    def test_button_disappears_and_returns_after_uninstall(self):
        installed, removed = browser(["installed", "offer"])
        self.assertEqual((installed["button"], installed["stored"], installed["sent"]), (False, "installed", 1))
        self.assertTrue(removed["button"])
        hidden, offered = browser(["hide", "offer"])
        self.assertFalse(hidden["button"] or offered["button"])

    def test_no_button_where_it_cannot_work(self):
        self.assertTrue(browser(["-"])[0]["button"])
        self.assertFalse(browser(["-"], secure=False)[0]["button"])
        self.assertFalse(browser(["-"], AGENTS["ios"])[0]["button"])
        inside = browser(["click"], app=True)
        self.assertTrue(inside[0]["app"])
        self.assertEqual((inside[1]["button"], inside[1]["stored"]), (False, "installed"))


if __name__ == "__main__":
    unittest.main()
