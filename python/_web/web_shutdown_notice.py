# Datei-Version: 1.04 (2026-11-28) - web_shutdown_notice.py
# ----------------------------------------------------------------------------------------------
# Name:           web_shutdown_notice.py
# Path:           _web/web_shutdown_notice.py
# Version:        1.04
# Last Update:    2026-11-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-11-28  Strg+C: Dialog wie die Seite /beendet: nur 'Das Fenster kann geschlossen werden.', kein Knopf Neu verbinden (saved=None)
#   1.03  2026-11-28  Strg+C: keine Zeile zum Speichern (saved=None), denn Strg+C speichert nichts
#   1.02  2026-11-28  Strg+C: Uvicorn schliesst die Websockets vor den on_shutdown-Handlern; die Meldung kommt jetzt vor Server.shutdown (install_exit_hook, announce_before_close)
#   1.01  2026-11-28  Strg+C (Server wird beendet, ohne Knopf Beenden): die Meldung kommt ueber on_shutdown (announce_on_exit), einmal je Programmlauf (_SENT)
#   1.00  2026-11-28  Neu: Wird das Programm beendet (Knopf Beenden, Raspberry Pi herunterfahren oder neu starten), bekommen alle anderen verbundenen Browser eine Meldung
#                     (Dialog wie die Seite /beendet) mit dem Knopf Neu verbinden; das automatische Neuverbinden von NiceGUI (socket.io) wird dabei abgeschaltet
# ----------------------------------------------------------------------------------------------
"""Meldung an die anderen Browser, wenn das Programm beendet wird.

Der Browser, an dem Beenden gedrueckt wurde, wechselt auf die Seite /beendet. Alle anderen Browser (zweites Fenster, Tablet) zeigten bisher nur das Fenster von NiceGUI
"Verbindung verloren, versuche neu zu verbinden" und versuchten endlos, sich neu zu verbinden. Jetzt bekommen sie vor dem Beenden ein Skript, das

  * das automatische Neuverbinden von NiceGUI abschaltet (window.socket.io.reconnection(false)) und dessen Hinweisfenster ausblendet,
  * ueber die Seite einen Dialog legt (Programm beendet, Hinweis zum Speichern, Knopf "Neu verbinden").

Der Knopf fragt /mll-version ab: Antwortet der Server (egal mit welchem Status), wird die Seite neu geladen; sonst erscheint der Hinweis, dass das Programm noch nicht
erreichbar ist. Es gibt kein selbstaendiges Nachfragen. Die Sprache ist die des Programms (sie gilt fuer alle Browser).

Aufruf: broadcast(kind, saved, skip=client, lang=Sprachnummer) vor dem Beenden, kind: "quit" (Beenden), "reboot" (Raspberry Pi startet neu), "poweroff" (Raspberry Pi faehrt herunter, ohne Knopf)."""
import asyncio
import json
import logging

from _web import web_i18n

logger = logging.getLogger(__name__)

KINDS = ("quit", "reboot", "poweroff")
_SENT = {"done": False}   # v1.01: die Meldung geht nur einmal je Programmlauf (Beenden-Knopf und Strg+C)
EXIT_WAIT = 1.0           # v1.01: Sekunden, in denen NiceGUI die Meldung noch an die Browser schicken kann, bevor die Verbindungen schliessen
HTML_LANG = ("de", "en", "nl", "fr", "it", "es", "da")

STYLE = ("#popup,#too_long_message_popup{display:none !important}"                       # Hinweisfenster von NiceGUI (Verbindung verloren)
         "#mll-end-overlay{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);"
         "font-family:sans-serif}"
         "#mll-end-overlay .box{text-align:center;padding:2em 3em;background:#fff;color:#222;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.2);max-width:34em}"
         "#mll-end-overlay h1{margin:0 0 .4em;font-size:2em}#mll-end-overlay p{margin:.3em 0;color:#555}"
         "#mll-end-overlay button{margin-top:1em;padding:.6em 1.6em;font-size:1em;border:0;border-radius:4px;background:#1976d2;color:#fff;cursor:pointer}"
         "#mll-end-overlay .err{color:#c10015;min-height:1.2em}")


def texts(kind: str, saved: bool = True, lang=None) -> dict:
    """Die Texte der Meldung in der Sprache lang (Nummer 0 bis 6, None: eingestellte Sprache). Schluessel: head, lines (Liste), button, error, html_lang.
    button ist leer, wenn es keinen Knopf gibt (poweroff)."""
    tr = web_i18n.tr
    with web_i18n.use_language(lang) as number:
        if kind == "reboot":
            head = tr("Der Raspberry Pi startet neu")
            lines = [tr("Wenn das Programm wieder erreichbar ist (etwa eine Minute), kannst du dich neu verbinden.")]
        elif kind == "poweroff":
            head = tr("Der Raspberry Pi wird heruntergefahren")
            lines = [tr("Warte, bis die grüne LED am Raspberry Pi nicht mehr blinkt (etwa 10 Sekunden), dann kannst du den Strom trennen.")]
        elif saved is None:                                           # Strg+C: wie die Seite /beendet, ohne Speicherzeile und ohne Knopf
            head = tr("Programm beendet")
            lines = [tr("Das Fenster kann geschlossen werden.")]
        else:
            head = tr("Programm beendet")
            lines = [tr("Das Fenster kann geschlossen werden."), tr("Läuft das Programm wieder, kannst du dich neu verbinden.")]
        if kind != "poweroff" and saved is not None:
            lines.append(tr("Die Daten wurden gespeichert.") if saved else tr("Es wurde nicht gespeichert."))
        button = "" if kind == "poweroff" or saved is None else tr("Neu verbinden")
        error = tr("Das Programm ist noch nicht erreichbar. Bitte versuche es gleich noch einmal.")
        html_lang = HTML_LANG[number] if isinstance(number, int) and 0 <= number < len(HTML_LANG) else "de"
    return {"head": head, "lines": lines, "button": button, "error": error, "html_lang": html_lang}


def build_script(kind: str, saved: bool = True, lang=None) -> str:
    """JavaScript, das im Browser die Meldung aufbaut und das Neuverbinden von NiceGUI abschaltet. Die Texte stehen als JSON im Skript (textContent, kein HTML)."""
    t = texts(kind, saved, lang)
    return ("(function(){"
            "if(document.getElementById('mll-end-overlay'))return;"
            "var T=" + json.dumps(t, ensure_ascii=False) + ",S=" + json.dumps(STYLE) + ";"
            "try{if(window.socket&&window.socket.io)window.socket.io.reconnection(false);}catch(e){}"                    # kein selbstaendiges Neuverbinden mehr
            "var st=document.createElement('style');st.textContent=S;document.head.appendChild(st);"
            "var o=document.createElement('div');o.id='mll-end-overlay';o.setAttribute('role','alertdialog');o.lang=T.html_lang;"
            "var b=document.createElement('div');b.className='box';o.appendChild(b);"
            "var h=document.createElement('h1');h.textContent=T.head;b.appendChild(h);"
            "T.lines.forEach(function(x){var p=document.createElement('p');p.textContent=x;b.appendChild(p);});"
            "if(T.button){"
            "var e=document.createElement('p');e.className='err';b.appendChild(e);"
            "var k=document.createElement('button');k.textContent=T.button;b.appendChild(k);"
            "k.onclick=function(){e.textContent='';"
            "fetch('/mll-version',{cache:'no-store'}).then(function(){location.reload();}).catch(function(){e.textContent=T.error;});};"
            "setTimeout(function(){k.focus();},0);}"
            "document.body.appendChild(o);})();")


def broadcast(kind: str = "quit", saved: bool = True, skip=None, lang=None) -> int:
    """Die Meldung an alle verbundenen Browser schicken, ausser skip (der Browser, der selbst auf /beendet wechselt). lang: Sprache (Nummer), weil das Programm
    nach dem Schliessen Deutsch liefert. Rueckgabe: Anzahl der Browser."""
    if kind not in KINDS:
        kind = "quit"
    if _SENT["done"]:                                                  # v1.01: schon gesendet (Beenden-Knopf, dann Strg+C)
        return 0
    try:
        from nicegui import Client
        clients = [c for c in list(Client.instances.values()) if c is not skip and getattr(c, "has_socket_connection", True)]
    except Exception:                                                  # noqa: BLE001  eine Meldung darf das Beenden nie verhindern
        logger.warning("Beenden: Browser konnten nicht benachrichtigt werden", exc_info=True)
        return 0
    script = build_script(kind, saved, lang)
    sent = 0
    for client in clients:
        try:
            client.run_javascript(script)
            sent += 1
        except Exception:                                              # noqa: BLE001
            logger.debug("Beenden: Meldung nicht an Client %s gesendet", getattr(client, "id", "?"), exc_info=True)
    if sent:
        _SENT["done"] = True                                           # v1.01: erst wenn wirklich ein Browser die Meldung bekommt
    logger.info("Beenden: %d weitere(r) Browser benachrichtigt (%s)", sent, kind)
    return sent


async def announce_before_close() -> None:
    """v1.02: Meldung vor dem Schliessen der Verbindungen (Strg+C, Dienst). Ohne Angabe zum Speichern (Strg+C speichert nichts).
    Danach EXIT_WAIT Sekunden warten, damit die Meldung beim Browser ankommt."""
    if broadcast("quit", saved=None):
        await asyncio.sleep(EXIT_WAIT)


def install_exit_hook(server_cls) -> None:
    """v1.02: Uvicorn ruft bei Strg+C (und beim Dienst-Stopp) zuerst Server.shutdown auf; dort schliesst es die Websockets (Code 1012).
    Die on_shutdown-Handler kommen erst danach, die Browser haben dann schon die Verbindung verloren. Deshalb wird Server.shutdown
    um announce_before_close ergaenzt. Ein zweiter Aufruf tut nichts."""
    if getattr(server_cls, "_mll_exit_hook", False):
        return
    original = server_cls.shutdown

    async def shutdown(self, sockets=None):
        try:
            await announce_before_close()
        except Exception:                                              # noqa: BLE001  eine Meldung darf das Beenden nie verhindern
            logger.debug("Beenden: Meldung vor dem Schliessen nicht gesendet", exc_info=True)
        return await original(self, sockets)

    server_cls.shutdown = shutdown
    server_cls._mll_exit_hook = True
