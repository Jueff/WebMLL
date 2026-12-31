# Datei-Version: 1.03 (2026-12-28) - web_network.py
# ----------------------------------------------------------------------------------------------
# Name:           web_network.py
# Path:           _web/web_network.py
# Version:        1.03
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-28  Issue 421: weitere zugelassene Namen der Oberfläche (allowed_names, set_allowed_names). Zeilen mit '# v1.03'
#   1.02  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.00  2026-10-19  Neu: Einstellung Zugriff aus dem Netz (Datei network.json im Datenordner), Rangfolge der Adresse des Servers (Aufruf, MLL_HOST, Einstellung, Voreinstellung)
#   1.01  2026-10-26  Zusammengesetzte Meldungen (Verkettungen und f-Strings) mit tr(...) uebersetzbar gemacht
# ----------------------------------------------------------------------------------------------
"""Einstellung "Zugriff aus dem Netz erlauben" (Programm Einstellungen) fuer Windows, macOS und Linux-Desktop.

Bisher musste dafuer MLL_HOST=0.0.0.0 von Hand in die Startdatei (start_windows.bat ...) eingetragen werden. Jetzt genuegt der Schalter in der Oberflaeche: Er steht
in der Datei network.json im Datenordner (siehe userdata.py) und gilt beim naechsten Start des Programms.

Rangfolge der Adresse, auf der der Server lauscht (resolve_host):
  1. der Startparameter --host (Aufruf),
  2. die Umgebungsvariable MLL_HOST (Dienst auf dem Raspberry Pi, eigene Startdatei),
  3. die Einstellung in network.json (0.0.0.0 bei Zugriff aus dem Netz, sonst 127.0.0.1),
  4. die Voreinstellung 127.0.0.1 (nur auf diesem Rechner).
Ist die Adresse von Aufruf oder Umgebung vorgegeben, hat der Schalter keine Wirkung; die Oberflaeche zeigt das an."""
from __future__ import annotations

import json
import logging
import os

import userdata
from headless import headless_safe_file  # v1.03
try:  # v1.01
    from _web.web_i18n import tr  # v1.01
except ImportError:                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v1.01
    def tr(text, **values):  # v1.01
        return text.format(**values) if values else text  # v1.01

logger = logging.getLogger(__name__)

FILE = userdata.path("network.json")
_names: list | None = None                             # gelesene weitere Namen (jede Anfrage prüft sie)  # v1.03
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")
OPEN_HOST = "0.0.0.0"
# Woher die Adresse des laufenden Servers stammt (setzt resolve_host beim Start): "cli", "env", "setting" oder "default"
SOURCE = {"name": "default"}


def _load() -> dict:  # v1.03
    try:  # v1.03
        with open(FILE, "r", encoding="utf-8") as fh:  # v1.03
            data = json.load(fh)  # v1.03
    except (OSError, ValueError):  # v1.03
        return {}  # v1.03
    return data if isinstance(data, dict) else {}  # v1.03


def _store(**values) -> None:  # v1.03
    """Einzelne Werte sichern, die übrigen bleiben"""  # v1.03
    headless_safe_file.write_json(FILE, dict(_load(), **values))  # v1.03


def parse_names(text) -> list:  # v1.03
    """Namen aus einem Text, getrennt durch Komma, Semikolon oder Leerzeichen. Auch ganze Adressen: Es zählt nur der Name"""  # v1.03
    from _web.web_hosts import host_name  # v1.03
    names = []  # v1.03
    for part in str(text or "").replace(",", " ").replace(";", " ").split():  # v1.03
        name = host_name(part)  # v1.03
        if name and name not in names:  # v1.03
            names.append(name)  # v1.03
    return names  # v1.03


def allowed_names() -> list:  # v1.03
    """Weitere Namen, unter denen die Oberfläche antwortet: Einstellung und Umgebungsvariable MLL_ALLOWED_HOSTS"""  # v1.03
    global _names  # v1.03
    if _names is None:  # v1.03
        _names = parse_names(" ".join(str(n) for n in _load().get("names") or []))  # v1.03
    return _names + parse_names(os.environ.get("MLL_ALLOWED_HOSTS"))  # v1.03


def set_allowed_names(text) -> list:  # v1.03
    """Einstellung sichern. Sie gilt sofort. Rückgabe: die gespeicherten Namen"""  # v1.03
    global _names  # v1.03
    names = parse_names(text)  # v1.03
    _store(names=names)  # v1.03
    _names = names  # v1.03
    logger.info("Weitere Namen der Oberfläche: %s", ", ".join(names) or "keine")  # v1.03
    return names  # v1.03


def lan_access() -> bool:
    """Ist der Zugriff aus dem Netz eingeschaltet (Einstellung, gilt ab dem naechsten Start)?"""
    # try:  # v1.03 (entfallen)
        # with open(FILE, "r", encoding="utf-8") as fh:  # v1.03 (entfallen)
            # return bool(json.load(fh).get("lan_access"))  # v1.03 (entfallen)
    # except (OSError, ValueError, AttributeError):  # v1.03 (entfallen)
        # return False  # v1.03 (entfallen)
    return bool(_load().get("lan_access"))  # v1.03


def set_lan_access(value: bool) -> None:
    """Einstellung sichern (erst in eine Zwischendatei, dann ersetzen: ein Abbruch laesst die alte Datei heil)"""
    # tmp = FILE + ".tmp"  # v1.03 (entfallen)
    # with open(tmp, "w", encoding="utf-8") as fh:  # v1.03 (entfallen)
        # json.dump({"lan_access": bool(value)}, fh)  # v1.03 (entfallen)
    # os.replace(tmp, FILE)  # v1.03 (entfallen)
    _store(lan_access=bool(value))  # v1.03
    logger.info("Zugriff aus dem Netz: %s (gilt nach dem Neustart)", "ein" if value else "aus")


def resolve_host(cli_host: str | None = None) -> tuple[str, str]:
    """Adresse des Servers und woher sie stammt: (Adresse, "cli" | "env" | "setting" | "default")"""
    if cli_host:
        result = (cli_host, "cli")
    elif os.environ.get("MLL_HOST"):
        result = (os.environ["MLL_HOST"], "env")
    elif lan_access():
        result = (OPEN_HOST, "setting")
    else:
        result = ("127.0.0.1", "default")
    SOURCE["name"] = result[1]
    return result


def is_open(host: str) -> bool:
    """Lauscht ein Server auf dieser Adresse auch fuer andere Rechner?"""
    return host not in LOCAL_HOSTS


def describe(setting: bool, running_host: str, source: str) -> tuple[str, bool]:
    """Text zum Zustand und ob ein Neustart noetig ist, damit die Einstellung wirkt: (Text, Neustart)"""
    if source in ("cli", "env"):
        what = "Startparameter --host" if source == "cli" else "Umgebungsvariable MLL_HOST"
        return tr('Die Adresse ist fest vorgegeben ({what} = {running_host}). Der Schalter hat dann keine Wirkung.', what=what, running_host=running_host), False  # v1.01
    running_open = is_open(running_host)
    if setting == running_open:
        return ("Eingeschaltet: Das Programm ist im Netz erreichbar." if setting else "Ausgeschaltet: Das Programm ist nur auf diesem Rechner erreichbar."), False
    return ("Eingeschaltet. Das gilt nach einem Neustart des Programms." if setting else "Ausgeschaltet. Das gilt nach einem Neustart des Programms."), True
