# Datei-Version: 1.01 (2026-12-30) - pattern_params.py
# ----------------------------------------------------------------------------------------------
# Name:           pattern_params.py
# Path:           _web/forms/pattern_params.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-30  Issue 530: Dezimalkomma in einer Zeit wird als Punkt in das Makro geschrieben. Zeilen mit '# v1.01'
#   1.00  2026-12-24  Neu: aus web_form_select.py (params_dialog) und headless_pattgen.py (HeadlessUserFormOther, check_param_value) (Version 6.65, Issue 241, Schritt C)
# ----------------------------------------------------------------------------------------------
"""Parameter der Goto Aktivierung im Timeline Editor eingeben (Counter, RandomTime ...; Aufruf aus M14_Select_GotoAct.Proc_General)."""
from __future__ import annotations

import ExcelAPI.XLA_Application as X02
import pattgen.M01_Public_Constants_a_Var as M01
from _web import web_dialogs as wd
from _web.web_i18n import tr


async def params_dialog(req: dict):
    """Parameter eines Makros eingeben (Goto Aktivierung: Counter, RandomTime ...): je Parameter ein Feld mit Beschriftung und Hinweis. Die Pruefung macht
    req["validate"](Werte), eine Liste mit Fehlertext oder None je Parameter. Antwort: Liste der Werte oder None"""
    from nicegui import ui
    fields = []
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[620px] max-w-full gap-2"):
            ui.label(req.get("title") or "Parameter").classes("text-h6")
            if req.get("description"):
                ui.label(req["description"]).classes("text-caption text-grey-8").style("white-space: pre-wrap")
            for p in req.get("params") or []:
                field = ui.input(label=p.get("label") or p.get("name"), value=p.get("default") or "").props("outlined dense").classes("w-full")
                field.on("keydown.enter", lambda: ok())
                fields.append(field)
                if p.get("hint"):
                    ui.label(p["hint"]).classes("text-caption text-grey-7").style("white-space: pre-wrap")
            error = ui.label("").classes("text-negative").style("white-space: pre-wrap")
            with ui.row().classes("justify-end w-full"):
                ui.button("Abbrechen", on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
                ui.button("OK", on_click=lambda: ok()).classes("mll-default")

        def ok():
            values = [str(f.value or "").strip() for f in fields]
            messages = [m for m in req["validate"](values) if m]
            if messages:
                error.set_text("\n".join(messages))
                return
            dlg.submit(values)
        result = await dlg
        wd.safe_delete(dlg)
    return result


TIME_UNITS = {"Min": 60000, "Sek": 1000, "sek": 1000, "Sec": 1000, "sec": 1000, "Ms": 1, "ms": 1}      # wie Userform_Other.Check_Time_String


def _number(text):
    try:
        return int(float(str(text).replace(",", ".")))
    except (TypeError, ValueError):
        return None


def check_param_value(meta, text):
    """Pruefung eines Parameterwerts wie Userform_Other.Check_Time_String und Check_Limit_to_MinMax des Programmgenerators.
    Zeit: Zahl in ms oder 'Zahl Einheit' (Min, Sek, sek, Sec, sec, Ms, ms) innerhalb Min und Max. Rueckgabe: Fehlertext oder None"""
    text = str(text).strip()
    if text == "":
        return tr("Der Parameter '{parameter}' darf nicht leer sein.", parameter=meta['name'])
    if meta["type"] != "Time":
        return None
    low, high = meta["min"], meta["max"]
    hint = tr("Der Parameter '{parameter}' ist ungültig.\nBitte eine Zeit zwischen {low} ms und {high} ms eingeben, zum Beispiel 30 Sek, 5 Min oder 500 ms.", parameter=meta['name'], low=low, high=high)
    parts = text.split(" ")
    if len(parts) == 1 and _number(parts[0]) is not None:
        value = _number(parts[0])
    elif len(parts) == 2 and _number(parts[0]) is not None and parts[1] in TIME_UNITS:
        value = float(parts[0].replace(",", ".")) * TIME_UNITS[parts[1]]
    else:
        return hint
    if (low is not None and value < low) or (high is not None and value > high):
        return hint
    return None


class UserForm_Other:
    """Parameter eines Makros eingeben (M14_Select_GotoAct.Proc_General). Die Beschreibung der Parameter steht in der Tabelle Par_Description, das
    Ergebnis in UserForm_Res (leer bei Abbruch)."""

    def __init__(self):
        self.UserForm_Res = ""

    def meta(self, name):
        sheet = X02.Sheets(M01.PAR_DESCRIPTION_SH)
        for r in range(2, sheet.get_LastUsedRow() + 1):
            if str(sheet.Cells(r, 1)).strip() == name:
                return {"name": name, "type": str(sheet.Cells(r, 3)).strip(), "min": _number(str(sheet.Cells(r, 4))), "max": _number(str(sheet.Cells(r, 5))),
                        "default": str(sheet.Cells(r, 6)).strip(), "label": str(sheet.Cells(r, 7)).strip() or name, "hint": str(sheet.Cells(r, 8)).strip()}
        return {"name": name, "type": "", "min": None, "max": None, "default": "", "label": name, "hint": ""}

    def Show_UserForm_Other(self, Par, Name, Description, *args, **kwargs):
        self.UserForm_Res = ""
        metas = [self.meta(p.strip()) for p in str(Par).split(",") if p.strip()]
        request = {"title": str(Name), "description": str(Description), "params": metas,
                   "validate": lambda values: [check_param_value(m, v) for m, v in zip(metas, values)]}
        values = wd.call_in_loop(params_dialog, request, default=None)
        if values is None:
            return
        values = [str(v).replace(",", ".") if m["type"] == "Time" else v for m, v in zip(metas, values)]      # sonst wird aus „1,5 Sek“ ein weiterer Parameter  # v1.01
        self.UserForm_Res = str(Name) + "(" + ", ".join(str(v).strip() for v in values) + ")"
