# Datei-Version: 1.00 (2026-12-15) - web_platform_params.py
# ----------------------------------------------------------------------------------------------
# Name:           web_platform_params.py
# Path:           _web/web_platform_params.py
# Version:        1.00
# Last Update:    2026-12-15
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-15  Neu: Reiter Plattform Parameter (nur Anzeige, nur mit der Einstellung ShowPlatformParams): die Tabelle csv/Platform_Parameters.csv mit einer Spalte je Plattform; die Plattformen kommen aus der Kopfzeile
# ----------------------------------------------------------------------------------------------
"""Reiter "Plattform Parameter": zeigt die Tabelle csv/Platform_Parameters.csv (Parametername, Kommentar und je eine Spalte je Plattform). Nur Anzeige, für Entwickler.

Die Datei wird hier direkt mit dem csv-Modul gelesen (UTF-8 mit BOM, Trennzeichen ';', mehrzeilige Kommentare in Anführungszeichen), nicht über das geladene Blatt:
Das Blatt Platform_Parameters lädt mlpyproggen/Prog_Generator.py nur mit den Spalten A bis E (Name, Kommentar und drei Plattformen). Die Plattformspalten ergeben sich aus der
Kopfzeile (die Zeile, deren erste Zelle "Settings Name" heißt): Jede Zelle ab der dritten mit einem Namen ist eine Plattform. Eine neue Plattform erscheint deshalb ohne Codeänderung
als neue Spalte.

Die Ansicht zeigt den Wert, den das Programm liest:
  * Eine Zelle, die mit "=" beginnt, verweist auf einen anderen Parameter derselben Plattform (M30.Get_Platform_String): Die Ansicht zeigt den aufgelösten Wert und nennt den Verweis.
  * Fehlt eine Zeile oder ist die Zelle leer und gibt es für den Parameter einen Rückfall in serial_transport.PLATFORM_FALLBACK (Sendeparameter), gilt der Rückfall: die Ansicht zeigt ihn
    und kennzeichnet ihn. Hat der Programmstand keine Tabelle PLATFORM_FALLBACK, gibt es keine Rückfälle.
  * Leere Zellen ohne Rückfall bleiben leer.
  * Die Zeile "Parent" (Elternplattform) ist kein Parameter: Sie steht getrennt über der Tabelle, ihre Zellen werden unverändert gezeigt.
"""
from __future__ import annotations

import csv
import html
import logging
import os
from dataclasses import dataclass, field

try:
    from _web.web_i18n import tr
except ImportError:                                   # ältere Installation ohne web_i18n.py: Texte bleiben deutsch
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger(__name__)

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
CSV_FILE = os.path.join(PROJECT, "csv", "Platform_Parameters.csv")   # dieselbe Datei, die das Programm als Blatt Platform_Parameters lädt (Programmordner)

HEADER_NAME = "Settings Name"             # erste Zelle der Kopfzeile
FIRST_PLATFORM_COL = 2                    # Spalten: 0 Name, 1 Kommentar, ab 2 je Plattform
PARENT_ROW = "Parent"                     # Zeile mit der Elternplattform (kein Parameter)
PLATFORM_COL_EM = 15                      # Breite jeder Plattformspalte (alle gleich)
SETTING_PARAM = "ShowPlatformParams"      # Einstellung in den Programm Einstellungen (Vorgabe aus)


@dataclass
class Row:
    name: str
    comment: str = ""
    values: dict = field(default_factory=dict)      # Plattform -> Text, den das Programm liest (aufgelöst, mit Rückfall)
    fallback: dict = field(default_factory=dict)    # Plattform -> True, wenn der Wert aus PLATFORM_FALLBACK kommt
    refs: dict = field(default_factory=dict)        # Plattform -> Name des Parameters, auf den die Zelle mit "=" verweist
    raw: dict = field(default_factory=dict)         # Plattform -> Zelle der Datei, unverändert


@dataclass
class Table:
    platforms: list
    rows: list                                       # Parameter in der Reihenfolge der Datei, Rückfall-Zeilen am Ende
    parent: Row | None = None                        # Zeile "Parent", falls es sie gibt
    path: str = ""
    title: str = ""                                  # erste Zelle der ersten Zeile (Überschrift der Tabelle)
    error: str = ""                                  # nicht lesbar: Meldung (Tabelle dann leer)


def read_rows(path: str = CSV_FILE) -> list:
    """Alle Zeilen der Datei als Listen von Zellen (UTF-8 mit oder ohne BOM, Trennzeichen ';', Zeilenumbrüche in Anführungszeichen bleiben im Feld)"""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle, delimiter=";"))


def _cell(row, col) -> str:
    return row[col] if col < len(row) else ""


def format_fallback(value) -> str:
    """Wert aus PLATFORM_FALLBACK wie in der Tabelle: true/false klein, sonst die Zahl oder der Text"""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def fallback_table() -> dict:
    """serial_transport.PLATFORM_FALLBACK (Plattform -> {Parameter: Wert}); leer, wenn der Programmstand sie nicht hat oder serial_transport nicht lesbar ist"""
    try:
        import serial_transport
        table = getattr(serial_transport, "PLATFORM_FALLBACK", None)
    except Exception:                                  # noqa: BLE001
        logger.debug("serial_transport nicht lesbar: keine Rückfälle", exc_info=True)
        return {}
    return table if isinstance(table, dict) else {}


def _resolve(text: str, platform: str, by_name: dict, depth: int = 0):
    """Wert einer Zelle wie M30.Get_Platform_String: eine Zelle "=Name" gilt als Verweis auf den Parameter Name derselben Plattform. Ergebnis: (Wert, Name des ersten Verweises oder '')"""
    if not text.startswith("="):
        return text, ""
    if depth > 10:                                     # Schleife (A verweist auf B, B auf A): kein Wert
        return "", text[1:]
    target = text[1:]
    inner = by_name.get(target)
    if inner is None:
        return "", target
    value, _ = _resolve(inner.get(platform, ""), platform, by_name, depth + 1)
    return value, target


def load(path: str = CSV_FILE, fallbacks=None) -> Table:
    """Liest die Tabelle. fallbacks: Rückfalltabelle (Plattform -> {Parameter: Wert}); ohne Angabe serial_transport.PLATFORM_FALLBACK."""
    table = Table(platforms=[], rows=[], path=path)
    try:
        lines = read_rows(path)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        table.error = f"{type(exc).__name__}: {exc}"
        logger.warning("Platform_Parameters nicht lesbar: %s", table.error)
        return table
    header_index = next((i for i, line in enumerate(lines) if _cell(line, 0).strip() == HEADER_NAME), None)
    if header_index is None:
        table.error = tr('Die Kopfzeile "{name}" fehlt in der Datei.', name=HEADER_NAME)
        return table
    table.title = _cell(lines[0], 0).strip() if header_index > 0 else ""
    header = lines[header_index]
    columns = [(col, header[col].strip()) for col in range(FIRST_PLATFORM_COL, len(header)) if header[col].strip()]   # Plattformen aus der Kopfzeile, nicht fest
    table.platforms = [name for _, name in columns]
    cells = {}                                       # Parametername -> {Plattform: Zelle}; die erste Zeile mit einem Namen gilt (wie Range.Find)
    comments = {}
    order = []
    for line in lines[header_index + 1:]:
        name = _cell(line, 0).strip()
        if not name or name in cells:
            continue
        cells[name] = {platform: _cell(line, col) for col, platform in columns}
        comments[name] = _cell(line, 1)
        order.append(name)
    fallbacks = fallback_table() if fallbacks is None else fallbacks
    for name in order:
        row = Row(name=name, comment=comments[name], raw=dict(cells[name]))
        if name == PARENT_ROW:                       # Elternplattform: keine Auflösung, keine Rückfälle
            row.values = dict(cells[name])
            table.parent = row
            continue
        for platform in table.platforms:
            value, ref = _resolve(cells[name][platform], platform, cells)
            if ref:
                row.refs[platform] = ref
            if value.strip() == "" and name in fallbacks.get(platform, {}):
                value = format_fallback(fallbacks[platform][name])     # das Programm liest den Rückfall (leere Zelle)
                row.fallback[platform] = True
            row.values[platform] = value
        table.rows.append(row)
    for platform in table.platforms:                  # Parameter ohne Zeile in der Tabelle, aber mit Rückfall
        for name, value in fallbacks.get(platform, {}).items():
            if name in cells:
                continue
            row = next((r for r in table.rows if r.name == name), None)
            if row is None:
                row = Row(name=name, comment="", values={p: "" for p in table.platforms}, raw={p: "" for p in table.platforms})
                table.rows.append(row)
            row.values[platform] = format_fallback(value)
            row.fallback[platform] = True
    return table


def cell_text(row: Row, platform: str) -> str:
    """Text der Zelle für die Anzeige: Wert, bei einem Verweis mit dem Namen, bei einem Rückfall mit Kennzeichnung"""
    text = row.values.get(platform, "")
    if row.fallback.get(platform):
        return f"{text}  {tr('(Rückfall)')}"
    ref = row.refs.get(platform)
    if ref:
        return f"{text}  " + tr("(Verweis auf {name})", name=ref)
    return text


def table_html(table: Table) -> str:
    """Die Tabelle als HTML (alle Texte maskiert): Parent-Zeile zuerst, Rückfälle kursiv"""
    def esc(text):
        return html.escape(str(text))

    def head():
        cols = "".join(f"<th style=\"width: {PLATFORM_COL_EM}em\">{esc(p)}</th>" for p in table.platforms)
        return f"<thead><tr><th>{esc(tr('Parameter'))}</th><th>{esc(tr('Kommentar'))}</th>{cols}</tr></thead>"

    def line(row, parent=False):
        cls = ' class="mll-pp-parent"' if parent else ""
        cells = []
        for platform in table.platforms:
            text = row.values.get(platform, "") if parent else cell_text(row, platform)
            style = ' class="mll-pp-fb"' if row.fallback.get(platform) else ""
            cells.append(f"<td{style}>{esc(text)}</td>")
        return f"<tr{cls}><td class=\"mll-pp-name\">{esc(row.name)}</td><td class=\"mll-pp-comment\">{esc(row.comment)}</td>{''.join(cells)}</tr>"

    body = ""
    if table.parent is not None:
        body += line(table.parent, parent=True)
    body += "".join(line(row) for row in table.rows)
    width = 11 + 20 + PLATFORM_COL_EM * len(table.platforms)
    return f"<table class=\"mll-pp\" style=\"width: {width}em\">{head()}<tbody>{body}</tbody></table>"


CSS = """
.mll-pp { border-collapse: collapse; font-size: 0.85rem; table-layout: fixed; }
.mll-pp th:nth-child(1) { width: 11em; }
.mll-pp th:nth-child(2) { width: 20em; }
.mll-pp th, .mll-pp td { border: 1px solid rgba(128, 128, 128, 0.5); padding: 3px 8px; vertical-align: top; text-align: left; }
.mll-pp th { position: sticky; top: 0; z-index: 1; background: linear-gradient(rgba(128, 128, 128, 0.25), rgba(128, 128, 128, 0.25)), #ffffff; }   /* deckend, sonst scheint der Text beim Scrollen durch */
.body--dark .mll-pp th { background: linear-gradient(rgba(128, 128, 128, 0.25), rgba(128, 128, 128, 0.25)), #121212; }
.mll-pp td { white-space: pre-wrap; word-break: break-word; }
.mll-pp td.mll-pp-name { font-family: monospace; font-weight: bold; overflow-wrap: anywhere; }
.mll-pp td.mll-pp-comment { opacity: 0.8; }
.mll-pp td.mll-pp-fb { font-style: italic; background: rgba(255, 193, 7, 0.18); }
.mll-pp tr.mll-pp-parent td { font-style: italic; background: rgba(33, 150, 243, 0.15); }
"""


def build(ctrl=None, is_active=None):
    """Baut die Seite in den aktuellen Container: Hinweis, Suchfeld, Tabelle. Nur Anzeige."""
    from nicegui import ui

    ui.add_head_html("<style>" + CSS + "</style>")
    state = {"table": None}
    with ui.column().classes("w-full gap-2"):
        ui.label(tr("Plattform Parameter")).classes("text-h6")
        ui.label(tr("Nur Anzeige für Entwickler: die Tabelle csv/Platform_Parameters.csv, eine Spalte je Plattform. Änderungen an der Datei gehen beim Update verloren.")).classes("text-caption")
        info = ui.label("").classes("text-caption")
        with ui.row().classes("items-center gap-2"):
            search = ui.input(placeholder=tr("Parameter suchen")).props("dense outlined clearable").style("width: 220px")
            ui.button(tr("Neu lesen"), icon="refresh", on_click=lambda: refresh()).props("flat dense no-caps")
        content = ui.html("", sanitize=False).classes("w-full")

    def refresh(_=None):
        table = load()
        state["table"] = table
        if table.error:
            info.set_text(tr("Die Datei {path} ist nicht lesbar: {error}", path=table.path, error=table.error))
            content.set_content("")
            return
        info.set_text(tr("Datei: {path}. Plattformen: {platforms}. Kursiv und gelb: Wert aus dem Rückfall des Programms (Zelle leer oder Zeile fehlt).", path=table.path, platforms=", ".join(table.platforms)))
        needle = (search.value or "").strip().lower()
        shown = table if not needle else Table(table.platforms, [r for r in table.rows if needle in r.name.lower() or needle in r.comment.lower()], table.parent, table.path)
        content.set_content(table_html(shown))

    search.on_value_change(refresh)
    refresh()
    return state
