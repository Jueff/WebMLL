# Datei-Version: 1.03 (2026-12-31) - fast_paths.py
# ----------------------------------------------------------------------------------------------
# Name:           fast_paths.py
# Path:           fast_paths.py
# Version:        1.03
# Last Update:    2026-12-31
# Author:         Harold Linke
# Licence:        LGPL V2.1
# ----------------------------------------------------------------------------------------------
# History: 1.01 2026-11-16 Makrosuche: Eintraege mit '// ' (// Next_LED(, // Reserve LEDs( usw.) werden gefunden, bisher wurde das Praefix vor der Suche entfernt (Tabelle reparieren setzte alle auf Muster Pattern_Configurator)
#          1.02 2026-12-11 Makrosuche: Makros ohne Parameter, deren Text nicht zum Suchnamen passt (// Use_DMX512(), ESP32-Erweiterung #ifdef ESP32 ...), werden ueber den ganzen Text
#                          (Suchname oder Makro-Spalte) gefunden; bisher wechselte das Symbol nach Tabelle neu berechnen/reparieren auf Muster Pattern_Configurator oder verschwand
#          1.03 2026-12-31 Version 7.31: Baustellenlicht 3-15x (ConstrWarnLight12 in der Tabelle, ConstrWarnLight in Lib_Macros) wird gefunden. Zeilen mit '# v1.03'
"""Beschleunigung einzelner, oft aufgerufener Funktionen des uebersetzten VBA-Codes (nur Python-Seite).

Der uebersetzte Code bleibt unveraendert (er wird mit dem VBA-Master verglichen); hier werden zur Laufzeit
Funktionen durch gleichwertige, schnellere ersetzt:

  M09_Select_Macro.Find_Macro_in_Lib_Macros_Sheet
      Original: durchsucht bei jedem Aufruf Zeile fuer Zeile das Blatt Lib_Macros (ca. 400 Zeilen, je Zeile ein
      Range-Objekt). Beim Laden einer PGF-Datei wird sie pro Zeile mehrfach aufgerufen (im Profil ca. 30 s).
      Hier: Nachschlagetabelle {Wert der Spalte SM_FindN_COL: erste Zeile}, neu aufgebaut, sobald sich das Blatt aendert.
"""
from __future__ import annotations

import logging

from headless.headless_macro_edit import library_name  # v1.03

logger = logging.getLogger(__name__)


def normalize_macro_name(p_str, keep_prefix: bool = False) -> str:  # v1.01
    """Aufbereitung des Suchbegriffs wie im Original."""
    p_str = str(p_str)
    p_str = p_str.replace("HouseT(", "House(")
    p_str = p_str.replace("// Activation: Binary ", "")
    p_str = p_str.replace("// Activation: N_Buttons ", "")
    p_str = p_str.replace("\n", " ")
    if "(" in p_str:
        p_str = p_str.split("(")[0] + "("
        if p_str[:3] == "// " and not keep_prefix:  # v1.01
            p_str = p_str[3:]
        p_str = library_name(p_str[:-1]) + "("  # v1.03
    return p_str


def _full_text(v) -> str:  # v1.02
    """Ganzer Makrotext zum Vergleich: Zeilenenden vereinheitlicht, Leerraum am Rand und am Zeilenende entfernt"""  # v1.02
    lines = str(v).replace("\r\n", "\n").replace("\r", "\n").split("\n")  # v1.02
    return "\n".join(line.rstrip() for line in lines).strip()  # v1.02


# def make_fast_find(get_sheet, first_row: int, find_col: int, last_used_row_in):  # v1.02 (entfallen)
def make_fast_find(get_sheet, first_row: int, find_col: int, last_used_row_in, macro_col: int = 0):  # v1.02
    """Erzeugt Find_Macro_in_Lib_Macros_Sheet(p_str). get_sheet() liefert das Blatt Lib_Macros."""
    # cache: dict = {"key": None, "map": {}}  # v1.02 (entfallen)
    cache: dict = {"key": None, "map": {}, "full": {}}  # v1.02

    def build(sheet):
        tks = sheet.tksheet
        last = int(last_used_row_in(sheet))
        mapping: dict[str, int] = {}
        for row in range(first_row, last + 1):                   # wie r.Rows: Zeilen first_row..last
            v = tks.get_data(row - 1, find_col - 1)
            v = "" if v is None else str(v)
            if v != "":
                mapping.setdefault(v, row)                        # die erste passende Zeile gewinnt
        full: dict[str, int] = {}  # v1.02: ganzer Text von Suchname und Makro-Spalte (fuer Makros ohne Parameter)
        for row in range(first_row, last + 1):  # v1.02
            for col in (find_col, macro_col):  # v1.02
                if col <= 0:  # v1.02
                    continue  # v1.02
                v = tks.get_data(row - 1, col - 1)  # v1.02
                v = "" if v is None else _full_text(v)  # v1.02
                if v != "":  # v1.02
                    full.setdefault(v, row)  # v1.02
        cache["full"] = full  # v1.02
        return mapping

    def find(p_str):
        sheet = get_sheet()
        key = (id(sheet.tksheet), sheet.tksheet.version)
        if cache["key"] != key:
            cache["map"] = build(sheet)
            cache["key"] = key
        row = cache["map"].get(normalize_macro_name(p_str, True), 0)  # v1.01  zuerst mit '// ' (Eintraege wie '// Next_LED(' in Lib_Macros)
        if row == 0:  # v1.01
            row = cache["map"].get(normalize_macro_name(p_str), 0)  # wie bisher: ohne '// '
        if row == 0:  # v1.02: ganzer Text (// Use_DMX512(), #ifdef ESP32 ...)
            row = cache["full"].get(_full_text(p_str), 0)  # v1.02
        return row

    return find


def install():
    import mlpyproggen.Prog_Generator as PG
    import proggen.M02_Public as M02
    import proggen.M09_Select_Macro as M09SM
    import proggen.M30_Tools as M30
    M09SM.Find_Macro_in_Lib_Macros_Sheet = make_fast_find(
        # lambda: PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH), M02.SM_DIALOGDATA_ROW1, M02.SM_FindN_COL, M30.LastUsedRowIn)  # v1.02 (entfallen)
        lambda: PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH), M02.SM_DIALOGDATA_ROW1, M02.SM_FindN_COL, M30.LastUsedRowIn, M02.SM_Macro_COL)  # v1.02
    logger.info("Find_Macro_in_Lib_Macros_Sheet: schnelle Suche installiert")
