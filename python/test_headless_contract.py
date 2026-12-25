# Datei-Version: 1.03 (2026-12-24) - test_headless_contract.py
# ----------------------------------------------------------------------------------------------
# Name:           test_headless_contract.py
# Path:           test_headless_contract.py
# Version:        1.03
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-10-13  Vertragstest HeadlessSheet gegen tksheet 7.0.6
#   1.02  2026-12-14  Bekannte Abweichung (move_rows mit nicht zusammenhaengenden Zeilen [0,2,4] nach 2, dokumentiert in ExcelAPI/headless_sheet.py) gilt als erwartet; Rueckgabewert 1 nur bei neuen Abweichungen (Issue 168)
#   1.03  2026-12-24  Version 6.66 (Issue 241, Schritt D): nur noch der Selbsttest; der Vergleich mit tksheet (Tk) entfällt
# ----------------------------------------------------------------------------------------------
"""Selbsttest des Blattes ohne Fenster (ExcelAPI/headless_sheet.py).

  python test_headless_contract.py

Fuehrt die Operationen der Excel-Schicht auf HeadlessSheet aus, zeigt die Ergebnisse und prueft die wichtigsten.
"""
from __future__ import annotations

from ExcelAPI.headless_sheet import HeadlessSheet

DATA = [[f"r{r}c{c}" for c in range(3)] for r in range(4)]


def fresh(factory):
    return factory([row[:] for row in DATA])


# Jede Operation: (Name, Funktion(sheet) -> beobachtbares Ergebnis)
OPS = [
    ("Größe", lambda s: (s.get_total_rows(), s.get_total_columns())),
    ("get_data(1,1)", lambda s: s.get_data(1, 1)),
    ("get_data(0,0,2,2) [Ende exkl.]", lambda s: s.get_data(0, 0, 2, 2)),
    ("get_data(span(None,1)) Spalte", lambda s: s.get_data(s.span(None, 1))),
    ("get_data(span(1,1)) Zelle", lambda s: s.get_data(s.span(1, 1))),
    ("get_data(span(2)) Zeile", lambda s: s.get_data(s.span(2))),
    ("get_data(span('')) alles", lambda s: s.get_data(s.span(""))),
    ("get_data(0,0,1,3) eine Zeile", lambda s: s.get_data(0, 0, 1, 3)),
    ("get_data(0,0,3,1) eine Spalte", lambda s: s.get_data(0, 0, 3, 1)),
    ("get_data(0,0,1,1) eine Zelle", lambda s: s.get_data(0, 0, 1, 1)),
    ("1-Spalten-Tabelle get_data(span(''))", lambda s: (setattr(s, "data", [["a"], ["b"]]), s.get_data(s.span("")))[1]),
    ("1-Zeilen-Tabelle get_data(span(''))", lambda s: (setattr(s, "data", [["a", "b"]]), s.get_data(s.span("")))[1]),
    ("get_data(span('A1:B2'))", lambda s: s.get_data(s.span("A1:B2"))),
    ("span(1,1).data = 'x'", lambda s: (setattr(s.span(1, 1), "data", "x"), s.get_data(s.span("")))[1]),
    ("span(0,0,2,2).clear()", lambda s: (s.span(0, 0, 2, 2).clear(), s.get_data(s.span("")))[1]),
    ("insert_rows(rows=2, idx=1)", lambda s: (s.insert_rows(rows=2, idx=1), s.get_data(s.span("")))[1]),
    ("insert_rows(1) am Ende", lambda s: (s.insert_rows(1), s.get_total_rows())[1]),
    ("del_rows(0)", lambda s: (s.del_rows(0), s.get_data(s.span("")))[1]),
    ("del_rows([0,2])", lambda s: (s.del_rows([0, 2]), s.get_data(s.span("")))[1]),
    ("move_rows(to=3,[0,1])", lambda s: (s.move_rows(move_to=3, to_move=[0, 1], move_data=True), s.get_data(s.span("")))[1]),
    ("move_rows(to=0,[2])", lambda s: (s.move_rows(move_to=0, to_move=[2], move_data=True), s.get_data(s.span("")))[1]),
    ("hide_rows(1) -> displayed_rows", lambda s: (s.hide_rows(1), list(s.displayed_rows))[1]),
    ("displayed_rows ohne Hide", lambda s: list(s.displayed_rows)),
    ("highlight((1,1)) -> bg", lambda s: (s.highlight((1, 1), bg="red"), {k: v.bg for k, v in s.get_highlighted_cells().items()})[1]),
    ("highlight(2) Zeile -> bg", lambda s: (s.highlight(2, bg="blue"), {k: v.bg for k, v in s.get_highlighted_rows().items()})[1]),
    ("row_height default", lambda s: s.row_height(row=0)),
    ("get_row_heights(canvas)", lambda s: s.get_row_heights(canvas_positions=True)),
    ("data = neu", lambda s: (setattr(s, "data", [["a", "b"], ["c", "d"]]), s.get_data(s.span("")))[1]),
    ("set_data('A1') Block", lambda s: (s.set_data("A1", data=[["p", "q"]], emit_event=False, redraw=False), s.get_data(s.span("")))[1]),
    ("reset()", lambda s: (s.reset(), s.get_total_rows())[1]),
]


def run_ops(factory, label):
    out = {}
    for name, op in OPS:
        s = fresh(factory)
        try:
            out[name] = op(s)
        except BaseException as e:               # noqa: BLE001
            out[name] = f"FEHLER {type(e).__name__}: {e}"
    return out


def part1():
    print("== Selbsttest HeadlessSheet ==")
    res = run_ops(lambda d: HeadlessSheet(data=d), "headless")
    for name, r in res.items():
        print(f"  {name:36s} -> {r}")
    s = HeadlessSheet(data=[["a", "b"], ["c", "d"]])
    assert s.get_data(1, 0) == "c"
    s.span(2, 1).data = "z"                      # Auto-Erweiterung
    assert s.get_total_rows() == 3 and s.get_data(2, 1) == "z"
    s.hide_rows(1)
    assert s.displayed_rows == [0, 2]
    print("Selbsttest ok\n")


if __name__ == "__main__":
    part1()
