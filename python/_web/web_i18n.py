# Datei-Version: 1.16 (2026-12-28) - web_i18n.py
# ----------------------------------------------------------------------------------------------
# Name:           web_i18n.py
# Path:           _web/web_i18n.py
# Version:        1.16
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.16  2026-12-28  Issue 451: die Prüfung liest auch die Formulare in _web/forms und alle tr-Texte aus headless und proggen. Zeilen mit '# v1.16'
#   1.15  2026-12-28  Version 6.93: der Katalog steht in csv/Languages.csv (Zeilen mit dem Typ 'Web'), Web_Languages.csv entfällt. Neu catalog_rows(); write_catalog lässt die übrigen Zeilen stehen. Zeilen mit '# v1.15'
#   1.00  2026-10-23  Neu: Mehrsprachigkeit der Web-Oberflaeche: Katalog csv/Web_Languages.csv, Uebersetzung der Texte beim Aufbau der Seite, Auszug der Texte und Pruefung der Abdeckung, Testsprache
#   1.01  2026-10-23  Auszug erkennt tr('... {name}', name=...) als Text; f-Strings ohne Woerter oder nur mit neutralen Woertern (webMobaLedLib, Max, Min) werden nicht gemeldet
#   1.02  2026-10-26  Auszug erkennt die Texte der Optionen in PARAM_OVERRIDES und PARAM_ADDITIONS (Programm Einstellungen)
#   1.03  2026-10-26  tr() schlaegt, wenn ein Text nicht im Katalog steht, in der Tabelle Languages des Excel-Programms nach (Formulare, Optionen, Meldungen); Fehlt dort die Sprache oder steht ToDo: English
#   1.04  2026-10-26  catalog_text: Uebersetzung nur aus dem Katalog (fuer M09.Get_Language_Str, wenn die Tabelle Languages keine hat)
#   1.05  2026-10-26  Uebersetzung wird mit den Leerzeichen des Textes eingesetzt; vor einem Satzzeichen entfaellt das vordere Leerzeichen (_fit)
#   1.06  2026-10-26  tr(): gewaehlte Sprache zuerst im Katalog, dann in der Tabelle Languages, erst danach English (ein englischer Katalogtext verdraengte vorher eine vorhandene niederlaendische Uebersetzung der Tabelle)
#   1.07  2026-10-28  use_language: feste Seiten (Programm beendet, Raspberry Pi faehrt herunter) in der Sprache des Programms, auch wenn es schon beendet ist
#   1.08  2026-11-05  Neu description_text(): Beschreibungstext einer Seite (MacroDef) von Wagenruecklaeufen befreien und uebersetzen (Programm Einstellungen, Farb Test, Servo, Sound, DCC Keyboard, Z21)
#   1.09  2026-11-09  Die Auswahlfelder (ui.select) uebersetzen auch ihre Eintraege (Standardansicht Tabelle/Grafik/Beides, Kompaktes Layout: Aus/Ein/Automatisch); der gespeicherte Wert bleibt der urspruengliche Text; die Liste der Sprachen bleibt unuebersetzt
#   1.10  2026-11-10  ui.item_label wird uebersetzt (Eintraege der Kontextmenues der Tabelle und des Patterngenerators standen vorher deutsch)
#   1.12  2026-12-17  Version 6.39: Mouseover-Texte (element.tooltip('...')) wurden nie uebersetzt: nicegui hat kein Attribut Element, der Ersatz griff nicht. Jetzt nicegui.element.Element und alle
#                     Elemente mit eigener tooltip-Methode (ui.select); Auszug: die Namen der Menues in MENU (ein Wort, zum Beispiel Werkzeuge) werden mit eingesammelt
#   1.11  2026-11-10  tr_ctx(text, context): Uebersetzung fuer gleiche deutsche Woerter mit verschiedener Bedeutung (Katalogeintrag 'Text [Kontext]', sonst wie tr); Deutsch bleibt unveraendert
#   1.13  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.14  2026-12-25  Version 6.75 (Issue 234): Auszug liest auch die Bereiche der Hauptseite in _web/main/ (Menue, Reiter). Zeilen mit '# v1.14'
# ----------------------------------------------------------------------------------------------
"""Mehrsprachige Web-Oberflaeche (Konzept siehe HOC_intern.md, Version 2.14, im Release-Stand 6.61).

Die Texte stehen im Programm auf Deutsch (der deutsche Text ist der Schluessel, wie in der Tabelle Languages des Excel-Programms). Die Uebersetzungen stehen in
csv/Languages.csv  in den Zeilen mit dem Typ 'Web' (Spalten Type;Param;Deutsch;...; die Sprachen wie die Sprachnummern von M09.Get_ExcelLanguage: 0 Deutsch, 1 English, 2 Nederlands, 3 Francais, 4 Italiano, 5 Espanol, 6 Dansk).
Die uebrigen Zeilen der Datei sind die Tabelle Languages des Programm Generators (M09.Get_Language_Str); der Patterngenerator hat csv/PA_Languages.csv.

Aufbau:
  tr(text, **werte)         uebersetzt einen Text in die eingestellte Sprache; fehlt die Uebersetzung, gilt English, sonst der deutsche Text. Mit werte wird {name} ersetzt.
  install(ui)               uebersetzt die Texte der gebauten Elemente selbsttaetig (label, button, tab, checkbox, ... , notify, tooltip), ohne dass jede Stelle geaendert werden muss.
                            Texte mit eingesetzten Werten (f-Strings) muessen mit tr("... {name}", name=...) umgestellt werden.
  language_changed()        Zwischenspeicher leeren (nach einem Sprachwechsel)
  reload_all_clients()      die Seite in allen Browsern neu laden (nach einem Sprachwechsel)
  extract() / coverage()    Texte aus dem Quelltext einsammeln und mit dem Katalog vergleichen (Aufruf: python _web/web_i18n.py extract | check)
Testsprache: MLL_TEST_LANGUAGE=1 setzt jeden uebersetzten Text in Klammern (⟦Text⟧): Was ohne Klammern erscheint, laeuft nicht durch tr().
"""
from __future__ import annotations

import ast
import csv
import io
import logging
import os
import contextlib  # v1.07
import contextvars  # v1.07
import re
import sys

logger = logging.getLogger(__name__)
_LANG_OVERRIDE: contextvars.ContextVar = contextvars.ContextVar("mll_language", default=None)       # Sprache fuer feste Seiten (zum Beispiel "Programm beendet"), wenn das Programm schon beendet ist  # v1.07

LANGUAGE_NAMES = ("Deutsch", "English", "Nederlands", "Francais", "Italiano", "Espanol", "Dansk")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
# CATALOG_FILE = os.path.join(PROJECT, "csv", "Web_Languages.csv")  # v1.15 (entfallen)
CATALOG_FILE = os.path.join(PROJECT, "csv", "Languages.csv")  # v1.15
CATALOG_TYPE = "Web"                                                  # Kennzeichen in der Spalte Type: Text der Web-Oberfläche  # v1.15
LANG_COL = 2                                                          # Spalte Deutsch, davor Type und Param  # v1.15
TEST_MARK = ("⟦", "⟧")

_state = {"catalog": None, "mtime": None, "path": None, "sheet": None}  # v1.03
_installed = {"done": False, "originals": []}


# --------------------------------------------------------------------------- Katalog
def _read_file(path: str) -> list:  # v1.15
    """Alle nicht leeren Zeilen der Datei (Type;Param;Deutsch;English;...), Zeilenumbrüche als \\n"""
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    return [row for row in csv.reader(io.StringIO(text, newline=""), delimiter=";") if row]


def catalog_rows(path: str = "") -> list:  # v1.15
    """Die Texte der Web-Oberfläche in der Reihenfolge der Datei: [[Deutsch, English, Nederlands, ...], ...]"""
    return [row[LANG_COL:] for row in _read_file(path or CATALOG_FILE) if row[0] == CATALOG_TYPE and len(row) > LANG_COL]


def load_catalog(path: str = "", force: bool = False) -> dict:
    """Katalog lesen: {deutscher Text: [Deutsch, English, Nederlands, ...]}. Wird neu gelesen, wenn die Datei sich aendert."""
    path = path or CATALOG_FILE
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        _state.update(catalog={}, mtime=None, path=path)
        return _state["catalog"]
    if not force and _state["catalog"] is not None and _state["mtime"] == mtime and _state["path"] == path:
        return _state["catalog"]
    # with open(path, "rb") as fh:  # v1.15 (entfallen)
        # raw = fh.read()  # v1.15 (entfallen)
    # text = raw.decode("utf-8-sig", errors="replace")  # v1.15 (entfallen)
    # delimiter = ";" if text.split("\n", 1)[0].count(";") >= text.split("\n", 1)[0].count(",") else ","  # v1.15 (entfallen)
    # catalog: dict = {}  # v1.15 (entfallen)
    # for index, row in enumerate(csv.reader(io.StringIO(text), delimiter=delimiter)):  # v1.15 (entfallen)
        # if index == 0 or not row or not row[0].strip():  # v1.15 (entfallen)
            # continue                                                  # Kopfzeile und leere Zeilen  # v1.15 (entfallen)
        # key = row[0].replace("\r\n", "\n")  # v1.15 (entfallen)
        # catalog[key] = [cell.replace("\r\n", "\n") for cell in row] + [""] * (len(LANGUAGE_NAMES) - len(row))  # v1.15 (entfallen)
    catalog = {row[0]: row + [""] * (len(LANGUAGE_NAMES) - len(row)) for row in catalog_rows(path) if row[0].strip()}  # v1.15
    _state.update(catalog=catalog, mtime=mtime, path=path)
    return catalog


@contextlib.contextmanager  # v1.07
def use_language(number):  # v1.07
    """Fuer den Block (und diese Anfrage) die Sprache number (0 bis 6) benutzen statt der eingestellten; ungueltig: die eingestellte. Die festen Seiten
    (Programm beendet, Raspberry Pi faehrt herunter) rufen sich nach dem Beenden auf: die Sprache wird dann in der Adresse mitgegeben."""
    valid = isinstance(number, int) and 0 <= number < len(LANGUAGE_NAMES)  # v1.07
    token = _LANG_OVERRIDE.set(number if valid else None)  # v1.07
    try:  # v1.07
        yield (number if valid else current_language())  # v1.07
    finally:  # v1.07
        _LANG_OVERRIDE.reset(token)  # v1.07


def current_language() -> int:
    """Nummer der eingestellten Sprache wie M09.Get_ExcelLanguage (0 Deutsch, 1 English, ...); 99 = Testsprache (MLL_TEST_LANGUAGE=1)"""
    if os.environ.get("MLL_TEST_LANGUAGE") == "1":
        return 99
    override = _LANG_OVERRIDE.get()  # v1.07
    if override is not None:  # v1.07
        return override  # v1.07
    try:
        import proggen.M09_Language as M09
        return int(M09.Get_ExcelLanguage())
    except Exception:                                                  # noqa: BLE001  ohne geladene Arbeitsmappe: Deutsch
        return 0


def tr(text, **values):
    """Text in die eingestellte Sprache uebersetzen. Fehlt die Uebersetzung: English, sonst der deutsche Text. Mit values wird {name} ersetzt."""
    if not isinstance(text, str) or not text.strip():
        return text
    lang = current_language()
    out = text
    if lang == 99:
        out = TEST_MARK[0] + text + TEST_MARK[1]
    elif lang != 0:
        stripped = text.strip()
        row = load_catalog().get(text) or load_catalog().get(stripped)
        srow = sheet_index().get(_norm(text))  # v1.06
        # Reihenfolge: gewaehlte Sprache im Katalog, gewaehlte Sprache in der Tabelle Languages, dann dasselbe fuer English (vorher stand ein englischer Katalogtext vor
        # einer vorhandenen niederlaendischen Uebersetzung der Tabelle: gemischte Sprachen)
        for column in ((lang, 1) if lang != 1 else (1,)):  # v1.06
            chosen = row[column].strip() if row and column < len(row) else ""  # v1.06
            if not chosen and srow and column < len(srow):  # v1.06
                chosen = srow[column].strip()  # v1.06
                if chosen.lower().startswith("todo"):  # v1.06
                    chosen = ""  # v1.06
            if chosen:
                out = _fit(text, stripped, chosen)                     # fuehrende und folgende Leerzeichen bleiben  # v1.05
                break  # v1.06
    return out.format(**values) if values else out


def tr_ctx(text, context, **values):  # v1.11
    """Wie tr, aber fuer ein deutsches Wort, das je nach Stelle etwas anderes bedeutet (Einfuegen: aus der Zwischenablage einfuegen oder einen Raum einfuegen).
    Der Katalog enthaelt dann je Bedeutung einen Eintrag: 'Einfuegen' (Standard) und 'Einfuegen [Raum]' (Kontext Raum). Fehlt der Eintrag mit Kontext, gilt tr(text).
    Auf Deutsch (und ohne Eintrag) bleibt der Text unveraendert; der Kontext wird nie angezeigt."""  # v1.11
    key = "%s [%s]" % (text, context)  # v1.11
    if tr(key) != key:                                 # es gibt einen Eintrag mit Kontext (ohne Werte geprueft: sonst wuerde tr den Platzhalter im Schluessel ersetzen und 'unterschiedlich' melden)  # v1.11
        return tr(key, **values)  # v1.11
    return tr(text, **values)  # v1.11


def description_text(text, fallback=""):  # v1.08
    """Beschreibungstext einer Seite aus MacroDef (\\r entfernen, mehr als eine Leerzeile zu einer, Leerraum am Rand weg) in der eingestellten Sprache.
    Der Katalog enthaelt den bereinigten Text (mit seinen Zeilenumbruechen: zum Beispiel zeigt der Reiter Servo Einstellungen 2 zugeklappt nur die erste Zeile)."""  # v1.08
    cleaned = re.sub(r"\n{3,}", "\n\n", str(text or fallback or "").replace("\r", "")).strip()  # v1.08
    return tr(cleaned) if cleaned else cleaned  # v1.08


def catalog_text(text: str, lang: int = -1):  # v1.04
    """Uebersetzung eines Textes nur aus dem Katalog der Web-Oberflaeche (Sprache lang, sonst English); None, wenn es keine gibt oder die Sprache Deutsch ist.
    Gebraucht von M09.Get_Language_Str: Fehlt ein Text in der Tabelle Languages, wird hier nachgeschlagen (Texte, die es im Excel-Programm nicht gibt)."""
    lang = current_language() if lang < 0 else lang  # v1.04
    if lang in (0, 99) or not isinstance(text, str) or not text.strip():  # v1.04
        return None  # v1.04
    stripped = text.strip()  # v1.04
    row = load_catalog().get(text) or load_catalog().get(stripped)  # v1.04
    if not row:  # v1.04
        return None  # v1.04
    for column in (lang, 1):  # v1.04
        chosen = row[column].strip() if column < len(row) else ""  # v1.04
        if chosen:  # v1.04
            return _fit(text, stripped, chosen)  # v1.05
    return None  # v1.04


def _fit(text: str, stripped: str, chosen: str) -> str:  # v1.05
    """Die Uebersetzung an die Stelle des Textes setzen: Leerzeichen vorn und hinten bleiben, nur vor einem Satzzeichen (? ! . , ; : )) entfaellt das vordere (zum Beispiel ' werden?' -> '?')"""  # v1.05
    if text == stripped:  # v1.05
        return chosen  # v1.05
    lead = text[:len(text) - len(text.lstrip())]  # v1.05
    trail = text[len(text.rstrip()):]  # v1.05
    if chosen[:1] in ".,;:!?)":  # v1.05
        lead = ""  # v1.05
    return lead + chosen + trail  # v1.05


def _norm(text) -> str:  # v1.03
    return re.sub(r"\s+", " ", str(text)).strip().lower()  # v1.03


def sheet_index() -> dict:  # v1.03
    """Die Tabelle Languages des Excel-Programms als {normierter deutscher Text: [Deutsch, English, Nederlands, ...]} (nur Zeilen mit Text; ohne den Anteil nach dem Kennzeichen §).
    Dort sind die Texte der Formulare (Optionen, Verteiler und Stecker Nummer ...) und der Meldungen schon uebersetzt; der Katalog der Web-Oberflaeche geht vor."""
    if _state["sheet"] is None:  # v1.03
        index = {}  # v1.03
        try:  # v1.03
            import mlpyproggen.Prog_Generator as PG  # v1.03
            import proggen.M02_Public as M02  # v1.03
            for row in PG.ThisWorkbook.Sheets(M02.LANGUAGES_SH).tksheet.data[2:]:  # v1.03
                if len(row) > 3 and row[2] is not None and str(row[2]).strip():  # v1.03
                    index.setdefault(_norm(str(row[2]).split("§")[0]), [str(x).split("§")[0] if x is not None else "" for x in row[2:2 + len(LANGUAGE_NAMES)]])  # v1.03
        except Exception:                                              # noqa: BLE001  ohne geladene Arbeitsmappe: nur der Katalog  # v1.03
            logger.debug("web_i18n: Tabelle Languages nicht verfuegbar", exc_info=True)  # v1.03
            return {}  # v1.03
        _state["sheet"] = index  # v1.03
    return _state["sheet"]  # v1.03


def language_changed() -> None:
    """Nach einem Sprachwechsel: Katalog neu lesen"""
    _state.update(catalog=None, mtime=None, sheet=None)  # v1.03


# --------------------------------------------------------------------------- Umstellung der Elemente
# Klasse -> (Nummern der Positionsargumente, Namen der Schluesselwoerter), die einen Text enthalten
ELEMENT_TEXTS = {
    "label": ((0,), ("text",)), "button": ((0,), ("text",)), "checkbox": ((0,), ("text",)), "switch": ((0,), ("text",)), "expansion": ((0,), ("text", "caption")),
    "menu_item": ((0,), ("text",)), "link": ((0,), ("text",)), "badge": ((0,), ("text",)), "chip": ((0,), ("text",)), "tab": ((), ("label",)),
    "input": ((0,), ("label", "placeholder")), "number": ((0,), ("label", "placeholder")), "textarea": ((0,), ("label", "placeholder")),
    "select": ((), ("label",)), "tooltip": ((0,), ("text",)),
    "item_label": ((0,), ("text",)),  # v1.10: Eintraege der Kontextmenues (menu_row) und Kuerzel
}


LANGUAGE_LIST_ENTRIES = {"Auto", "Deutsch", "English"}  # v1.09: die Liste der Sprachen (Programm Einstellungen) bleibt unuebersetzt, damit man seine Sprache findet (nicht LANGUAGE_NAMES: das ist die Liste der Sprachen fuer use_language)


def _translate_options(options):  # v1.09
    """Eintraege eines Auswahlfelds uebersetzen: bei einem Woerterbuch {Wert: Text} der Text, bei einer Liste von Texten wird daraus {Text: uebersetzter Text} (der Wert bleibt der urspruengliche Text)"""  # v1.09
    try:  # v1.09
        if isinstance(options, dict):  # v1.09
            return {k: (tr(v) if isinstance(v, str) else v) for k, v in options.items()}  # v1.09
        if isinstance(options, (list, tuple)) and options and all(isinstance(o, str) for o in options):  # v1.09
            if LANGUAGE_LIST_ENTRIES & set(options):  # v1.09
                return options  # v1.09
            translated = [tr(o) for o in options]  # v1.09
            if translated != list(options):  # v1.09
                return dict(zip(options, translated))  # v1.09
    except Exception:                                  # noqa: BLE001  # v1.09
        logger.debug("web_i18n: Eintraege nicht uebersetzt", exc_info=True)  # v1.09
    return options  # v1.09


def _subclass(cls, positions, keywords):
    class Translated(cls):                                              # type: ignore[misc, valid-type]
        def __init__(self, *args, **kwargs):
            args = list(args)
            for pos in positions:
                if pos < len(args) and isinstance(args[pos], str):
                    args[pos] = tr(args[pos])
            for key in keywords:
                if isinstance(kwargs.get(key), str):
                    kwargs[key] = tr(kwargs[key])
            if cls.__name__ == "Select":  # v1.09: die Eintraege des Auswahlfelds (erstes Positionsargument oder options=)
                if args:  # v1.09
                    args[0] = _translate_options(args[0])  # v1.09
                elif "options" in kwargs:  # v1.09
                    kwargs["options"] = _translate_options(kwargs["options"])  # v1.09
            super().__init__(*args, **kwargs)

        if hasattr(cls, "set_text"):
            def set_text(self, text):
                super().set_text(tr(text) if isinstance(text, str) else text)

    Translated.__name__ = cls.__name__
    Translated.__qualname__ = cls.__qualname__
    Translated.__module__ = cls.__module__
    return Translated


def _tooltip_owners(ui) -> list:  # v1.12
    """Die Klassen, deren Methode tooltip(text) den Mouseover-Text anlegt: nicegui.element.Element und jede Klasse von ui.*, die tooltip selbst festlegt (zum Beispiel Select)"""  # v1.12
    owners = []  # v1.12
    try:  # v1.12
        from nicegui.element import Element  # v1.12
        owners.append(Element)  # v1.12
    except Exception:                                                  # noqa: BLE001  # v1.12
        logger.debug("web_i18n: nicegui.element.Element nicht gefunden", exc_info=True)  # v1.12
    for name in dir(ui):  # v1.12
        cls = getattr(ui, name, None)  # v1.12
        if isinstance(cls, type):  # v1.12
            for base in cls.__mro__:  # v1.12
                if "tooltip" in vars(base) and callable(vars(base)["tooltip"]) and base not in owners and base.__module__.startswith("nicegui"):  # v1.12
                    owners.append(base)  # v1.12
    return owners  # v1.12


def _wrap_tooltip(owner) -> None:  # v1.12
    """owner.tooltip(text) uebersetzt den Text vor dem Anlegen (einmal je Klasse)"""  # v1.12
    original = vars(owner).get("tooltip")  # v1.12
    if original is None or getattr(original, "_mll_translated", False):  # v1.12
        return  # v1.12

    def tooltip(self, text, *args, **kwargs):  # v1.12
        return original(self, tr(text) if isinstance(text, str) else text, *args, **kwargs)  # v1.12
    tooltip._mll_translated = True  # v1.12
    tooltip.__doc__ = original.__doc__  # v1.12
    _installed["originals"].append((owner, "tooltip", original))  # v1.12
    owner.tooltip = tooltip  # v1.12


def install(ui) -> bool:
    """Die Texte der Elemente von nicegui.ui werden beim Aufbau uebersetzt (einmal aufrufen, vor dem Aufbau der Seiten). Rueckgabe: True, wenn jetzt installiert."""
    if _installed["done"]:
        return False
    for name, (positions, keywords) in ELEMENT_TEXTS.items():
        cls = getattr(ui, name, None)
        if isinstance(cls, type):
            try:
                new = _subclass(cls, positions, keywords)
            except TypeError:                                           # Klasse laesst sich nicht ableiten: unveraendert lassen
                logger.debug("web_i18n: %s nicht abgeleitet", name, exc_info=True)
                continue
            _installed["originals"].append((ui, name, cls))
            setattr(ui, name, new)
    notify = getattr(ui, "notify", None)
    if callable(notify):
        def translated_notify(message="", *args, **kwargs):
            return notify(tr(message) if isinstance(message, str) else message, *args, **kwargs)
        _installed["originals"].append((ui, "notify", notify))
        ui.notify = translated_notify
    # element = getattr(sys.modules.get("nicegui"), "Element", None)  # v1.12 (entfallen: nicegui hat kein Attribut Element, die Mouseover-Texte blieben deutsch)
    # if element is not None and callable(getattr(element, "tooltip", None)):  # v1.12 (entfallen)
    #     original = element.tooltip  # v1.12 (entfallen)
    #     def tooltip(self, text):  # v1.12 (entfallen)
    #         return original(self, tr(text) if isinstance(text, str) else text)  # v1.12 (entfallen)
    #     _installed["originals"].append((element, "tooltip", original))  # v1.12 (entfallen)
    #     element.tooltip = tooltip  # v1.12 (entfallen)
    for owner in _tooltip_owners(ui):  # v1.12: Element und jede Klasse mit eigener tooltip-Methode (ui.select)
        _wrap_tooltip(owner)  # v1.12
    _installed["done"] = True
    return True


def uninstall() -> None:
    """Fuer Pruefungen: die urspruenglichen Elemente wieder einsetzen"""
    for owner, name, original in reversed(_installed["originals"]):
        setattr(owner, name, original)
    _installed["originals"].clear()
    _installed["done"] = False


def reload_all_clients() -> None:
    """Die Seite in allen Browsern neu laden (nach einem Sprachwechsel; baut alle Texte in der neuen Sprache auf)"""
    try:
        from nicegui import Client
        clients = list(Client.instances.values())
    except Exception:                                                  # noqa: BLE001
        logger.warning("web_i18n: Browser konnten nicht benachrichtigt werden", exc_info=True)
        return
    for client in clients:
        try:
            client.run_javascript("location.reload()")
        except Exception:                                              # noqa: BLE001
            logger.debug("web_i18n: Seite nicht neu geladen", exc_info=True)


# --------------------------------------------------------------------------- Auszug und Abdeckung
TEXT_CALLS = {"label", "button", "checkbox", "switch", "expansion", "menu_item", "link", "badge", "chip", "tab", "input", "number", "textarea", "select", "tooltip", "notify", "tr"}  # v1.01
NEUTRAL_WORDS = {"webmobaledlib", "max", "min"}                       # f-Strings, die nur solche Woerter enthalten, brauchen keine Uebersetzung  # v1.01
TEXT_KEYWORDS = {"text", "label", "message", "placeholder", "caption"}
GERMAN_HINT = re.compile(r"[äöüÄÖÜß]|\b(der|die|das|und|nicht|mit|wird|werden|für|fuer|bitte|Datei|Fehler|Sie|ist|ein|eine|zum|zur|im|auf|aus|an|von|nach|kein|keine)\b")


class ForcedKey(str):
    """Text eines tr(...)-Aufrufs: gehoert immer in den Katalog (auch wenn er mit {Wert} beginnt oder klein geschrieben ist)"""


def _call_name(node: ast.Call) -> str:
    func = node.func
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return ""


def extract_file(path: str):
    """(Schluessel, f-Strings) einer Quelldatei: feste Texte der Aufrufe von ui.label, ui.button, ... und der Menues; f-Strings getrennt (muessen mit tr(...) umgestellt werden)"""
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except (OSError, SyntaxError):
        return [], []
    keys, fstrings = [], []

    def add(node, force=False):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            text = node.value
            if re.search(r"[A-Za-zÄÖÜäöüß]{2,}", text) and (force or not text.startswith(("http", "/", "#", ".", "<", "{"))):
                keys.append(ForcedKey(text) if force else text)
        elif isinstance(node, ast.JoinedStr):
            words = re.findall(r"[A-Za-zÄÖÜäöüß]{2,}", "".join(v.value for v in node.values if isinstance(v, ast.Constant)))  # v1.01
            if any(w.lower() not in NEUTRAL_WORDS for w in words):               # ohne Woerter (nur Werte) oder nur neutrale Woerter: nichts zu uebersetzen  # v1.01
                fstrings.append((getattr(node, "lineno", 0), ast.unparse(node)[:120]))  # v1.01

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _call_name(node) in TEXT_CALLS:
            name = _call_name(node)
            positions = ELEMENT_TEXTS.get(name, ((0,), ()))[0] if name not in ("notify", "tr") else (0,)  # v1.01
            for pos in positions:
                if pos < len(node.args):
                    add(node.args[pos], force=(name == "tr"))
            for kw in node.keywords:
                if kw.arg in TEXT_KEYWORDS and name != "tr":                   # bei tr(...) sind die Schluesselwoerter die Werte, nicht Texte  # v1.01
                    add(kw.value)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("PARAM_OVERRIDES", "PARAM_ADDITIONS") for t in node.targets):  # v1.02
            for sub in ast.walk(node.value):                                      # Texte der Optionen in den Programm Einstellungen (Input Text, Hint): nur deutsche Texte  # v1.02
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and GERMAN_HINT.search(sub.value):  # v1.02
                    add(sub)  # v1.02
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("MENU", "MENUS", "TAB_TITLES", "MENU_TITLES") for t in node.targets):
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and GERMAN_HINT.search(sub.value) or (isinstance(sub, ast.Constant) and isinstance(sub.value, str) and sub.value[:1].isupper() and " " in sub.value):
                    add(sub)
            for sub in ast.walk(node.value):  # v1.12: die Namen der Menues (Schluessel, ein Wort wie Werkzeuge) fehlten im Auszug
                if isinstance(sub, ast.Dict):  # v1.12
                    for key in sub.keys:  # v1.12
                        if isinstance(key, ast.Constant) and isinstance(key.value, str) and key.value[:1].isupper():  # v1.12
                            add(key)  # v1.12
    return keys, fstrings


def extract(project: str = ""):
    """Alle Texte der Web-Oberflaeche: ({Schluessel}, [(Datei, Zeile, f-String)])"""
    project = project or PROJECT
    keys, fstrings = set(), []
    files = [os.path.join(project, "webmobaledlib.py")] + [os.path.join(project, "_web", f) for f in sorted(os.listdir(os.path.join(project, "_web"))) if f.endswith(".py") and f != "web_i18n.py"]
    # main_dir = os.path.join(project, "_web", "main")  # v1.14: Bereiche der Hauptseite (Menue, Reiter ...)  # v1.16 (entfallen)
    # if os.path.isdir(main_dir):  # v1.14  # v1.16 (entfallen)
        # files += [os.path.join(main_dir, f) for f in sorted(os.listdir(main_dir)) if f.endswith(".py")]  # v1.14  # v1.16 (entfallen)
    for sub in ("main", "forms"):  # v1.16
        folder = os.path.join(project, "_web", sub)  # v1.16
        if os.path.isdir(folder):  # v1.16
            files += [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.endswith(".py")]  # v1.16
    for sub in ("headless", "proggen"):  # dort ist nur tr(...) ein Text der Web-Oberfläche, der übersetzte VBA-Code benutzt M09  # v1.16
        folder = os.path.join(project, sub)  # v1.16
        for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():  # v1.16
            if f.endswith(".py"):  # v1.16
                keys.update(str(k) for k in extract_file(os.path.join(folder, f))[0] if isinstance(k, ForcedKey))  # v1.16
    for path in files:
        found, fs = extract_file(path)
        keys.update(str(k) for k in found if isinstance(k, ForcedKey) or GERMAN_HINT.search(k) or k[:1].isupper())
        fstrings += [(os.path.relpath(path, project).replace(os.sep, "/"), line, text) for line, text in fs]
    return keys, fstrings


def coverage(catalog: dict | None = None, project: str = "") -> dict:
    """Abdeckung je Sprache: {Sprache: (uebersetzt, gesamt)} fuer die Texte, die im Quelltext vorkommen; dazu die Schluessel ohne Eintrag (missing) und ueberzaehlige Eintraege (unused)"""
    catalog = load_catalog() if catalog is None else catalog
    keys, fstrings = extract(project or PROJECT)
    result = {"keys": len(keys), "fstrings": len(fstrings), "missing": sorted(k for k in keys if k not in catalog and k.strip() not in catalog), "unused": sorted(k for k in catalog if k not in keys)}
    for index, name in enumerate(LANGUAGE_NAMES[1:], 1):
        done = sum(1 for k in keys if (catalog.get(k) or catalog.get(k.strip()) or [""] * 7)[index].strip())
        result[name] = (done, len(keys))
    return result


def write_catalog(catalog: dict, path: str = "") -> None:
    """Katalog in die Datei schreiben (UTF-8 mit Kennzeichen, Trennzeichen ;), sortiert nach dem deutschen Text. Die Zeilen der Tabelle Languages (alle anderen Typen) bleiben davor stehen."""
    path = path or CATALOG_FILE
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # tmp = path + ".tmp"  # v1.15 (entfallen)
    others = [row for row in _read_file(path) if row[0] != CATALOG_TYPE] if os.path.isfile(path) else []  # v1.15
    tmp = path + ".tmp"  # v1.15
    with open(tmp, "w", encoding="utf-8-sig", newline="") as fh:
        # writer = csv.writer(fh, delimiter=";", lineterminator="\r\n")  # v1.15 (entfallen)
        writer = csv.writer(fh, delimiter=";", lineterminator="\n")  # wie die Umbrüche in den Zellen  # v1.15
        # writer.writerow(LANGUAGE_NAMES)  # v1.15 (entfallen)
        writer.writerows(others)  # v1.15
        for key in sorted(catalog, key=lambda k: k.lower()):
            row = list(catalog[key]) + [""] * (len(LANGUAGE_NAMES) - len(catalog[key]))
            row[0] = key
            # writer.writerow(row[:len(LANGUAGE_NAMES)])  # v1.15 (entfallen)
            writer.writerow([CATALOG_TYPE, ""] + row[:len(LANGUAGE_NAMES)])  # v1.15
    os.replace(tmp, path)


def main(argv) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    command = argv[1] if len(argv) > 1 else "check"
    if command == "extract":                                          # neue Texte in den Katalog aufnehmen (vorhandene Uebersetzungen bleiben)
        catalog = dict(load_catalog(force=True)); keys, fstrings = extract(); new = [k for k in keys if k not in catalog and k.strip() not in catalog]
        for key in new:
            catalog[key] = [key] + [""] * (len(LANGUAGE_NAMES) - 1)
        write_catalog(catalog)
        print(f"{len(new)} neue Texte aufgenommen, {len(catalog)} im Katalog ({CATALOG_FILE}); {len(fstrings)} f-Strings muessen mit tr(...) umgestellt werden.")
        return 0
    if command == "fstrings":
        for path, line, text in extract()[1]:
            print(f"{path}:{line}: {text}")
        return 0
    cov = coverage()
    print(f"Texte im Quelltext: {cov['keys']} (dazu {cov['fstrings']} f-Strings), im Katalog: {len(load_catalog())}")
    for name in LANGUAGE_NAMES[1:]:
        done, total = cov[name]
        print(f"  {name:12s} {done:4d} von {total} uebersetzt ({100 * done // max(total, 1)} %)")
    if cov["missing"]:
        print(f"  {len(cov['missing'])} Texte fehlen im Katalog (python _web/web_i18n.py extract)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
