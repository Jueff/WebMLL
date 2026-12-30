# Datei-Version: 1.00 (2026-12-30) - web_app_offline.py
# ----------------------------------------------------------------------------------------------
# Name:           web_app_offline.py
# Path:           _web/web_app_offline.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu (Version 7.20): Seite "MobaLedLib Studio läuft nicht" mit dem Knopf Starten für die installierte Browser-App
# ----------------------------------------------------------------------------------------------
"""Die installierte Browser-App (oder ein angeheftetes Symbol) öffnet nur ein Fenster mit http://localhost:8080. Läuft das Programm nicht, kam die Fehlerseite des Browsers.

* Ein Service Worker (_web/mll_js/app_offline.js) zeigt dann eine eigene Seite. Er wird beim Öffnen der Oberfläche eingerichtet, das Programm muss also einmal im selben
  Browser gelaufen sein. Browser erlauben das nur unter localhost, nicht unter der Adresse eines anderen Rechners.
* Windows: Der Knopf Starten öffnet mobaledlib://start. Diesen Linktyp trägt das Programm beim Start für den Benutzer ein (HKEY_CURRENT_USER, ohne Administrator).
  Der Befehl ist fest und bekommt nichts aus dem Link: Eine fremde Webseite kann höchstens das Programm starten, und der Browser fragt vorher.
* Die Seite fragt /mll-version ab und lädt die Oberfläche, sobald das Programm antwortet."""
import html
import json
import logging
import os
import sys
from urllib.parse import urlsplit

from _web import web_i18n, web_js, web_start

logger = logging.getLogger(__name__)

PROTOCOL = "mobaledlib"
WORKER_URL = "/mll-app-offline.js"
KEY = "Software\\Classes\\" + PROTOCOL
HTML_LANG = ("de", "en", "nl", "fr", "it", "es", "da")
REGISTER_JS = ("<script>if('serviceWorker' in navigator && ['localhost', '127.0.0.1'].includes(location.hostname)) "
               "navigator.serviceWorker.register('" + WORKER_URL + "', {updateViaCache: 'none'}).catch(e => console.warn('Service Worker:', e));</script>")
STATE = {"button": False}                                    # der Knopf Starten erscheint nur, wenn der Linktyp eingetragen ist

PAGE = """<!doctype html><html lang="@LANG@"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>MobaLedLib Studio</title>
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#eceff1;color:#222;font-family:sans-serif}
main{text-align:center;padding:2em 3em;background:#fff;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.2);max-width:34em}
h1{margin:0 0 .4em;font-size:1.7em}p{margin:.3em 0;color:#555}button{margin-top:1em;padding:.6em 1.6em;font-size:1.1em;border:0;border-radius:4px;background:#1976d2;color:#fff;cursor:pointer}
button:disabled{background:#90a4ae;cursor:default}#info{min-height:2.6em;margin-top:1em}</style></head>
<body><main><h1>@HEAD@</h1><p>@TEXT@</p>@BUTTON@<p id="info" role="status"></p></main>
<script>
const T = @TEXTS@, info = document.getElementById('info'), button = document.getElementById('start');
let timer = 0;
if (button) {
  button.onclick = () => {
    button.disabled = true;
    info.textContent = T.wait;
    clearTimeout(timer);
    timer = setTimeout(() => { button.disabled = false; info.textContent = T.slow; }, 90000);
    location.href = '@LINK@';
  };
  button.focus();
}
async function look() {
  try {
    const r = await fetch('/mll-version', {cache: 'no-store'});
    if (r.status === 401 || (r.ok && (await r.text()).startsWith('webmobaledlib '))) { location.replace('/'); return; }
  } catch (e) { }
  setTimeout(look, 1500);
}
look();
</script></body></html>"""


def offline_page(button: bool) -> str:
    """Die Seite in der eingestellten Sprache. button: mit dem Knopf Starten, sonst mit dem Hinweis auf das Programmsymbol"""
    tr = web_i18n.tr
    texts = {"wait": tr("MobaLedLib Studio startet. Das kann bis zu einer Minute dauern."),
             "slow": tr("Das Programm antwortet noch nicht. Bitte starte es über das Symbol auf dem Desktop.")}
    text = tr("Die Seite öffnet sich von selbst, sobald das Programm läuft.") if button else \
        tr("Bitte starte das Programm. Die Seite öffnet sich dann von selbst.")
    number = web_i18n.current_language()
    lang = HTML_LANG[number] if 0 <= number < len(HTML_LANG) else "de"
    parts = {"@LANG@": lang, "@HEAD@": html.escape(tr("MobaLedLib Studio läuft nicht")), "@TEXT@": html.escape(text),
             "@BUTTON@": '<button id="start">%s</button>' % html.escape(tr("Starten")) if button else "",
             "@TEXTS@": json.dumps(texts).replace("<", "\\u003c"), "@LINK@": PROTOCOL + "://start"}
    page = PAGE
    for name, value in parts.items():
        page = page.replace(name, value)
    return page


def worker_script() -> str:
    return web_js.JS_APP_OFFLINE.replace("OFFLINE_PAGE", json.dumps(offline_page(STATE["button"])), 1)


def start_command(project: str = web_start.PROJECT) -> str:
    """Befehl für den Linktyp, leer ohne die Python-Umgebung des Installers. Wie start_windows.bat, aber ohne das kurz sichtbare Konsolenfenster"""
    python = os.path.join(project, "venv_web", "Scripts", "pythonw.exe")
    script = os.path.join(project, "webmobaledlib.py")
    return f'"{python}" "{script}" --open-if-running --no-browser' if os.path.isfile(python) and os.path.isfile(script) else ""


def _registered(winreg) -> str:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY + r"\shell\open\command") as key:
            return str(winreg.QueryValueEx(key, "")[0])
    except OSError:
        return ""


def _usable(command: str) -> bool:
    """Gibt es beide Dateien des eingetragenen Befehls noch?"""
    parts = command.split('"')
    return len(parts) > 3 and os.path.isfile(parts[1]) and os.path.isfile(parts[3])


def register_link(port: int, by_starter: bool) -> bool:
    """Linktyp eintragen (nur Windows). Rückgabe: Der Knopf Starten kann benutzt werden.
    Eine Testkopie (anderer Port, eigener Datenordner, nicht über den Starter gestartet) übernimmt einen brauchbaren Eintrag nicht."""
    if os.name != "nt" or port != urlsplit(web_start.APP_URL).port or os.environ.get("MLL_DATA_DIR"):
        return False
    try:
        import winreg
        old, new = _registered(winreg), start_command()
        if new and old != new and (by_starter or not _usable(old)):
            for path, name, value in ((KEY, "", "URL:MobaLedLib Studio"), (KEY, "URL Protocol", ""), (KEY + r"\shell\open\command", "", new)):
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, path) as key:
                    winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)
            logger.info("Linktyp %s:// eingetragen: %s", PROTOCOL, new)
            old = new
        return _usable(old)
    except Exception:                                        # noqa: BLE001  der Start darf daran nie scheitern
        logger.warning("Linktyp %s:// nicht eingetragen", PROTOCOL, exc_info=True)
        return False


def install(app, port: int) -> None:
    from fastapi.responses import Response
    STATE["button"] = register_link(port, "--open-if-running" in sys.argv)

    @app.get(WORKER_URL)
    def worker():
        return Response(worker_script(), media_type="text/javascript", headers={"Cache-Control": "no-cache"})
