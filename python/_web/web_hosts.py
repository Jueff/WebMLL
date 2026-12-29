# Datei-Version: 1.00 (2026-12-28) - web_hosts.py
# ----------------------------------------------------------------------------------------------
# Name:           web_hosts.py
# Path:           _web/web_hosts.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu (Version 7.06): Host und Origin prüfen (Issue 421)
# ----------------------------------------------------------------------------------------------
"""Schutz vor fremden Webseiten: Die Oberfläche antwortet nur unter Namen, die zu diesem Rechner gehören können.

Ohne diese Prüfung könnte eine fremde Webseite ihren Namen auf 127.0.0.1 zeigen lassen (DNS-Rebinding) und die Oberfläche aus dem Browser des Anwenders
bedienen, ohne Passwort. Zugelassen sind:
* jede IP-Adresse (dafür gibt es kein Rebinding), localhost und Namen ohne Punkt (Rechnername),
* Endungen, die nur im Heimnetz gelten (LOCAL_SUFFIXES), und der eigene Rechnername,
* weitere Namen aus den Programm Einstellungen (web_network.allowed_names) oder MLL_ALLOWED_HOSTS, zum Beispiel für einen Reverse Proxy.
Bei WebSocket und schreibenden Anfragen muss zusätzlich die Herkunft (Origin) zum aufgerufenen Namen passen."""
import html
import ipaddress
import logging
import socket
from urllib.parse import urlsplit

from _web import web_network

logger = logging.getLogger(__name__)

LOCAL_SUFFIXES = (".localhost", ".local", ".localdomain", ".lan", ".home", ".home.arpa", ".internal", ".intranet", ".fritz.box", ".speedport.ip")
READ_ONLY = ("GET", "HEAD", "OPTIONS")


def host_name(value: str) -> str:
    """Name oder Adresse aus einer Host-Kopfzeile oder Origin, ohne Port, klein geschrieben. Leer, wenn sie nicht lesbar ist"""
    value = value.strip()
    try:
        return (urlsplit(value if "://" in value else "//" + value).hostname or "").rstrip(".")
    except ValueError:
        return ""


def is_allowed(name: str) -> bool:
    if not name:
        return False
    try:
        ipaddress.ip_address(name.split("%")[0])
        return True
    except ValueError:
        pass
    return "." not in name or name.endswith(LOCAL_SUFFIXES) or name == socket.gethostname().lower() or name in web_network.allowed_names()


def check(scope) -> str:
    """Grund der Ablehnung: "host", "origin" oder leer (zugelassen)"""
    headers = {}
    for key, value in scope.get("headers", []):
        headers.setdefault(key.lower(), value.decode("latin-1"))
    if b"host" not in headers:                               # kein Browser
        return ""
    host = host_name(headers[b"host"])
    if not is_allowed(host):
        return "host"
    origin = headers.get(b"origin")
    if origin is None or (scope["type"] == "http" and scope.get("method", "GET") in READ_ONLY):
        return ""
    name = host_name(origin) if "://" in origin else ""      # "null": Seite ohne Herkunft, zum Beispiel ein abgeschotteter Rahmen
    return "" if name and (name == host or name in web_network.allowed_names()) else "origin"


class HostMiddleware:
    def __init__(self, app):
        self.app = app
        self._logged: set = set()

    async def __call__(self, scope, receive, send):
        reason = check(scope) if scope["type"] in ("http", "websocket") else ""
        if not reason:
            await self.app(scope, receive, send)
            return
        headers = dict((k.lower(), v.decode("latin-1")) for k, v in scope.get("headers", []))
        name = host_name(headers.get(b"host" if reason == "host" else b"origin", ""))[:100]
        if (reason, name) not in self._logged and len(self._logged) < 100:
            self._logged.add((reason, name))
            logger.warning("Anfrage abgewiesen: %s %r ist nicht zugelassen", "Name" if reason == "host" else "Herkunft", name)
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 1008})
            return
        from _web.web_i18n import tr
        text = tr("Die Oberfläche ist unter dem Namen „{name}“ nicht zugelassen. Bitte die IP-Adresse des Rechners benutzen, zum Beispiel http://192.168.1.20:8080, oder dort den Namen "
                  "eintragen: Einstellungen → Netzzugriff → Weitere Namen.", name=name)
        body = ("<!doctype html><meta charset=utf-8><title>MobaLedLib Studio</title><p style='font-family:sans-serif;max-width:40em;margin:3em auto'>%s</p>" % html.escape(text)).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"text/html; charset=utf-8"), (b"content-length", str(len(body)).encode("ascii"))]})
        await send({"type": "http.response.body", "body": body})
