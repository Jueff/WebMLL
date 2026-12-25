# Datei-Version: 1.02 (2026-12-24) - pattern_select.py
# ----------------------------------------------------------------------------------------------
# Name:           pattern_select.py
# Path:           _web/forms/pattern_select.py
# Version:        1.02
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-24  Aus web_form_select.py und headless_pattgen.py zusammengeführt: Dialog und Formular in einer Datei, HeadlessPresenters und install() entfallen (Version 6.65, Issue 241, Schritt C)
#   1.01  2026-10-18  params_dialog: Parameter eingeben (Goto Aktivierung: Counter, RandomTime ...)
#   1.00  2026-10-18  neu: Dialoge des Patterngenerators im Browser: Auswahl aus einer Liste und Eingabe einer Nummer (RGB Modul Nr)
# ----------------------------------------------------------------------------------------------
"""Auswahlliste des Timeline Editors (Spezial Mode, Goto Aktivierung; D00.Select_from_Sheet_Form) und Eingabe der LED Nummer (RGB Modul Nr).

Die Makros rufen Show_Form und led_address_dialog im Worker-Thread auf und warten, bis der Anwender geantwortet hat.
"""
from __future__ import annotations

import logging

import ExcelAPI.XLA_Application as X02
from _web import web_dialogs as wd
from vb2py.vbfunctions import VBMissingArgument

logger = logging.getLogger(__name__)


async def select_dialog(req: dict):
    """Liste mit Name und Kurzbeschreibung, darunter Beschreibung und Details des gewaehlten Eintrags. Antwort:
    {"action": "select" | "delete" | "abort", "rows": [Zeile]}"""
    from nicegui import ui
    entries = req.get("entries") or []
    state = {"expert": bool(req.get("expert_checked")), "sel": None, "labels": {}}
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[700px] max-w-full gap-2"):
            ui.label(req.get("title") or "Auswahl").classes("text-h6")
            if req.get("head"):
                ui.label(req["head"]).classes("text-subtitle2 text-bold")
            if req.get("description"):
                ui.label(req["description"]).classes("text-caption text-grey-8").style("white-space: pre-wrap")
            if req.get("expert_caption"):
                ui.checkbox(req["expert_caption"], value=state["expert"], on_change=lambda e: on_expert(bool(e.value)))
            box = ui.column().classes("w-full gap-0").style("max-height: 240px; overflow-y: auto; border: 1px solid #bbb; border-radius: 4px")
            ui.label("Beschreibung").classes("text-caption text-grey-7")
            middle = ui.label("").classes("w-full").style("white-space: pre-wrap; min-height: 3em; max-height: 160px; overflow-y: auto")
            lower = ui.label("").classes("text-caption text-grey-8 w-full").style("white-space: pre-wrap")
            with ui.row().classes("justify-between items-center w-full"):
                count = ui.label("Ausgewählt: 0").classes("text-caption")
                with ui.row().classes("gap-2"):
                    ui.button("Abbrechen", on_click=lambda: dlg.submit({"action": "abort", "rows": []})).props("flat").classes("mll-cancel")
                    if req.get("delete_button"):
                        ui.button("Löschen", on_click=lambda: dlg.submit({"action": "delete", "rows": []})).props("outline color=negative")
                    ok = ui.button("Auswahl", on_click=lambda: submit()).classes("mll-default")
                    ok.set_enabled(False)

        def submit():
            if state["sel"] is not None:
                dlg.submit({"action": "select", "rows": [state["sel"]]})

        def choose(entry, double=False):
            state["sel"] = entry["row"]
            for row, label in state["labels"].items():
                label.classes(add="bg-blue-2" if row == entry["row"] else "", remove="" if row == entry["row"] else "bg-blue-2")
            middle.set_text(entry.get("middle") or entry.get("short") or "")
            lower.set_text(entry.get("lower") or "")
            count.set_text("Ausgewählt: 1")
            ok.set_enabled(True)
            if double:
                submit()

        def fill():
            box.clear()
            state["labels"] = {}
            state["sel"] = None
            with box:
                for entry in entries:
                    if entry.get("expert") and not state["expert"]:
                        continue
                    text = entry["name"] + (" : " + entry["short"] if entry.get("short") else "")
                    label = ui.label(text).classes("w-full px-2 py-1 cursor-pointer").style("white-space: nowrap; overflow: hidden; text-overflow: ellipsis")
                    label.on("click", lambda e=entry: choose(e))
                    label.on("dblclick", lambda e=entry: choose(e, True))
                    state["labels"][entry["row"]] = label
            middle.set_text("")
            lower.set_text("")
            count.set_text("Ausgewählt: 0")
            ok.set_enabled(False)

        def on_expert(value):
            state["expert"] = value
            fill()
        fill()
        result = await dlg
        wd.safe_delete(dlg)
    return result


async def number_dialog(req: dict):
    """Eingabe einer ganzen Zahl mit - und + (Ersatz fuer Select_LED_Address ohne Modul). Antwort: die Zahl oder None"""
    from nicegui import ui
    low, high = int(req.get("minimum", 0)), int(req.get("maximum", 255))
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[420px] max-w-full gap-2"):
            ui.label(req.get("title") or "Nummer").classes("text-h6")
            if req.get("text"):
                ui.label(req["text"]).classes("text-caption text-grey-8").style("white-space: pre-wrap")
            with ui.row().classes("items-center gap-2"):
                ui.button("\u2212", on_click=lambda: step(-1)).props("outline dense")
                number = ui.number(value=int(req.get("value", low)), min=low, max=high, step=1, precision=0).props("autofocus outlined dense").classes("w-28")
                ui.button("+", on_click=lambda: step(1)).props("outline dense")
                ui.label(f"Max: {high}").classes("text-caption text-grey-7")
            with ui.row().classes("justify-end w-full"):
                ui.button("Abbrechen", on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
                ui.button("OK", on_click=lambda: ok()).classes("mll-default")

        def step(delta):
            value = int(number.value or 0) + delta
            number.set_value(max(low, min(high, value)))

        def ok():
            if number.value is not None:
                dlg.submit(max(low, min(high, int(number.value))))
        number.on("keydown.enter", lambda: ok())
        result = await dlg
        wd.safe_delete(dlg)
    return result


class CSelect_from_Sheet_Form:
    """Eine Liste aus einem Blatt der Arbeitsmappe zur Auswahl anbieten. Rückgabe: '' (abgebrochen), 'DELETE' oder 'Name,Zeile' (mehrere durch
    Leerzeichen getrennt)."""

    @staticmethod
    def _checks():
        import pattgen.M14_Select_GotoAct as M14        # erst beim Aufruf: M14 importiert D00_Forms
        return M14

    def Show_Form(self, ListDataSh, Dialog_Titel, Head_Label_Txt, Description_Label_Txt, oCheck_Param_Func=VBMissingArgument,
                  oExpert_CheckBox=VBMissingArgument, oExpert_CheckBox_Checked=VBMissingArgument, oDelete_Button=VBMissingArgument,
                  oExp_Mode_COL=0, oLowerWin_COL=0, oName_Dat_COL=4, oShortDescCOL=5, oMiddleWinCOL=0, oDialog_Dat_ROW1=4):

        def given(value):
            return value is not VBMissingArgument and value not in ("", None, False)
        check = getattr(self._checks(), str(oCheck_Param_Func), None) if given(oCheck_Param_Func) else None      # zum Beispiel Check_Param_Goto
        sheet = X02.Sheets(ListDataSh)
        last = sheet.get_LastUsedRow()
        entries = []
        for r in range(int(oDialog_Dat_ROW1), last + 1):
            name = str(sheet.Cells(r, oName_Dat_COL)).strip()
            if name == "" and str(sheet.Cells(r + 1, oName_Dat_COL)).strip() == "" and str(sheet.Cells(r + 2, oName_Dat_COL)).strip() == "":
                break                                                                   # wie Add_Filtered: drei leere Namen beenden die Liste
            if name == "":
                continue
            if check is not None:
                try:
                    if not check(r):
                        continue
                except TypeError:                                   # Optionales Argument (zum Beispiel ExpOutCnt) ohne Wert: alle Eintraege zeigen
                    pass
            entries.append({
                "row": r, "name": name,
                "short": str(sheet.Cells(r, oShortDescCOL)).strip(),
                "middle": str(sheet.Cells(r, oMiddleWinCOL)).replace("|", "\n").strip() if oMiddleWinCOL > 0 else "",
                "lower": " ".join(str(sheet.Cells(r, oLowerWin_COL)).split()) if oLowerWin_COL > 0 else "",
                "expert": oExp_Mode_COL > 0 and str(sheet.Cells(r, oExp_Mode_COL)).strip() != ""})
        request = {"title": str(Dialog_Titel), "head": str(Head_Label_Txt), "description": str(Description_Label_Txt), "entries": entries,
                   "expert_caption": str(oExpert_CheckBox) if given(oExpert_CheckBox) else "", "expert_checked": bool(given(oExpert_CheckBox_Checked)),
                   "delete_button": bool(given(oDelete_Button))}
        result = wd.call_in_loop(select_dialog, request, default=None)
        if not result or result.get("action") == "abort":
            return ""
        if result.get("action") == "delete":
            return "DELETE"
        names = {e["row"]: e["name"] for e in entries}
        return " ".join(f"{names[row]},{row}" for row in result.get("rows", []) if row in names)


def led_address_dialog():
    """Nummer der RGB LED am Modul eingeben. Rückgabe: Nummer oder -1 bei Abbruch"""
    try:
        start = int(float(str(X02.RangeDict["RGB_Modul_Nr"].Value) or 0))
    except (TypeError, ValueError):
        start = 0
    result = wd.call_in_loop(number_dialog, {"title": "RGB Modul Nr", "text": "Nummer der RGB LED am Modul (0 ist die erste LED).", "value": start, "minimum": 0, "maximum": 255}, default=None)
    return -1 if result is None else int(result)
