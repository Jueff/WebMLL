# Datei-Version: 1.01 (2027-01-01) - web_app_install.py
# ----------------------------------------------------------------------------------------------
# Name:           web_app_install.py
# Path:           _web/web_app_install.py
# Version:        1.01
# Last Update:    2027-01-01
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2027-01-01  Sicherheitslücke (Version 7.35): Über ?path= an der Adresse der Symbole ließ sich jede Datei lesen. Zeilen mit '# v1.01'
#   1.00  2026-12-31  Neu (Version 7.28): Angaben für den Browser (Manifest, Symbole) und Anleitung je Browser für "Als App installieren"
# ----------------------------------------------------------------------------------------------
"""MobaLedLib Studio als App installieren: was der Browser dafür braucht, und welche Schritte in welchem Browser gelten.

* Chrome und Edge zeigen ihr Installationsfenster nur mit einem Manifest (Name, Symbole mit 192 und 512 Pixeln) und nur unter localhost oder https.
* Der Name MobaLedLib Studio ist wichtig: web_start.find_browser_app sucht die App beim Start unter diesem Namen. Unter einem anderen Port heißt sie anders,
  sonst würde das Programm die App einer Testkopie öffnen.
* id und start_url sind "/": Eine schon installierte App behält damit ihre Kennung.

Der Knopf, der Menüeintrag und das Fenster stehen in _web/main/app_install.py, der Teil im Browser in _web/mll_js/app_install.js."""
import os
from urllib.parse import urlsplit

from _web import web_js, web_start
from _web.web_i18n import tr

MANIFEST_URL = "/mll-app.webmanifest"
ICONS = {192: "mobaledlib_192.png", 512: "mobaledlib.png"}
INSTALL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "install")
APP_PORT = urlsplit(web_start.APP_URL).port
SERVER = {"port": APP_PORT}
CSS = """.mll-app-btn, .mll-app-ready { display: none !important; }
html.mll-app-offer .mll-app-btn, html.mll-app-can .mll-app-ready { display: inline-flex !important; }
html.mll-app-can .mll-app-wait, body.mll-full .mll-app-btn { display: none !important; }
.mll-app-btn { white-space: nowrap; }
.mll-compact .mll-app-btn { min-height: 22px !important; padding: 0 8px !important; font-size: 11px; }
.mll-compact .mll-app-btn .q-icon { display: none; }
@media (max-width: 700px) { html .mll-app-btn { display: none !important; } }"""


def head_html() -> str:
    # use-credentials: mit eingerichtetem Passwort holt der Browser das Manifest sonst ohne Anmeldung
    return (f'<link rel="manifest" href="{MANIFEST_URL}" crossorigin="use-credentials"><link rel="apple-touch-icon" href="/mll-app-icon-192.png">'
            f"<style>{CSS}</style>{web_js.JS_APP_INSTALL}")


def manifest(port: int) -> dict:
    name = "MobaLedLib Studio" if port == APP_PORT else f"Studio {port} (MobaLedLib)"
    return {"name": name, "short_name": name, "id": "/", "start_url": "/", "scope": "/", "display": "standalone",
            "icons": [{"src": f"/mll-app-icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png"} for size in ICONS]}


def address() -> str:
    return f"http://localhost:{SERVER['port']}"


def is_local(info: dict) -> bool:
    return info.get("host") in ("localhost", "127.0.0.1", "[::1]")


def edge_possible(info: dict) -> bool:
    """Windows hat Edge immer dabei: Dort kann das Programm die Seite für den Anwender in Edge öffnen (nur am eigenen Rechner)"""
    return os.name == "nt" and is_local(info) and not info.get("app") and info.get("kind") in ("firefox", "other")


def steps(info: dict) -> list:
    """Anleitung für den Browser, den mll_js/app_install.js gemeldet hat"""
    kind = info.get("kind")
    if info.get("app"):
        return [tr("MobaLedLib Studio läuft hier schon als App.")]
    if info.get("installed"):
        return [tr("MobaLedLib Studio ist als App installiert.")]
    if kind == "ios":
        return [tr("Tippe auf „Teilen“ (Quadrat mit Pfeil nach oben) und dann auf „Zum Home-Bildschirm“.")]
    if kind == "android":
        return [tr("Tippe oben rechts auf ⋮ und dann auf „Zum Startbildschirm hinzufügen“.")]
    if kind == "safari":
        return [tr("Klicke oben im Menü „Ablage“ auf „Zum Dock hinzufügen“ (ab macOS Sonoma).")]
    if not info.get("secure"):
        return [tr("Unter dieser Adresse lässt der Browser keine Installation zu. Richte die App an dem Rechner ein, auf dem das Programm läuft. Öffne dort in Chrome oder Edge {adresse}.", adresse=address())]
    known = tr("Steht im Menü stattdessen „In MobaLedLib Studio öffnen“, ist die App schon installiert.")
    if kind == "chrome":
        return [tr("Klicke oben rechts auf ⋮, dann auf „Streamen, speichern und teilen“ und auf „Seite als App installieren“."), known]
    if kind == "edge":
        return [tr("Klicke oben rechts auf …, dann auf „Weitere Tools“, „Apps“ und „Diese Website als App installieren“."), known]
    other = tr("Am einfachsten geht es mit Chrome oder Edge. Öffne dort {adresse} und klicke wieder auf „Als App installieren“.", adresse=address())
    if kind == "firefox":
        return [other, tr("Firefox kann es nur unter Windows ab Version 143: Klicke in der Adressleiste auf das Symbol für Web-Apps.")]
    return [tr("Dieser Browser bietet die Installation nicht an."), other]


def _icon_route(path: str):  # v1.01
    """Funktion für die Adresse genau einer Datei. Der Pfad darf kein Parameter von app_icon sein: FastAPI macht aus jedem Parameter einen Abfrageparameter, auch aus Vorgabewerten."""  # v1.01
    from fastapi.responses import FileResponse  # v1.01

    def app_icon():  # v1.01
        return FileResponse(path, media_type="image/png")  # v1.01

    return app_icon  # v1.01


def install(app, port: int) -> None:
    # from fastapi.responses import FileResponse, JSONResponse  # v1.01 (entfallen)
    from fastapi.responses import JSONResponse  # v1.01
    SERVER["port"] = port

    @app.get(MANIFEST_URL)
    def app_manifest():
        return JSONResponse(manifest(port), media_type="application/manifest+json", headers={"Cache-Control": "no-cache"})

    for size, name in ICONS.items():
        # app.add_api_route(f"/mll-app-icon-{size}.png", lambda path=os.path.join(INSTALL_DIR, name): FileResponse(path, media_type="image/png"), methods=["GET"])  # v1.01 (entfallen)
        app.add_api_route(f"/mll-app-icon-{size}.png", _icon_route(os.path.join(INSTALL_DIR, name)), methods=["GET"])  # v1.01
