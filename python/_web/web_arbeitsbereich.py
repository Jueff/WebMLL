# Datei-Version: 1.00 (2026-12-12) - web_arbeitsbereich.py
# ----------------------------------------------------------------------------------------------
# Name:           web_arbeitsbereich.py
# Path:           _web/web_arbeitsbereich.py
# Version:        1.00
# Last Update:    2026-12-12
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-12  Neu: Menue Datei -> Arbeitsbereich (Wechseln, Neu, Duplizieren, Umbenennen, Loeschen, Exportieren, Importieren).
#                     Die Logik steht in arbeitsbereich.py, hier nur die Fenster
# ----------------------------------------------------------------------------------------------
"""Fenster fuer die MLL-Arbeitsbereiche (Menue Datei -> Arbeitsbereich).

install() bekommt vom Hauptprogramm:
    table_prefix  Namensanfang der Tabellen-Dateien (userdata.flat(ctrl.tempworkbookFilname))
    version       Version des Programms (fuer die Angaben in der .MLL_WAF)
    snapshot      Funktion(Ordner): schreibt den aktuellen Stand aller Arbeitsmappen in den Ordner (fuer Duplizieren und Exportieren)
    restart       async Funktion: speichert und startet das Programm neu (restart_program)
"""
from __future__ import annotations

import logging
import os
import shutil
import tempfile

from nicegui import run, ui

import arbeitsbereich as AB
from _web.web_i18n import tr

logger = logging.getLogger(__name__)

_cfg: dict = {"table_prefix": "", "version": "", "snapshot": None, "restart": None}


def install(table_prefix: str, version: str, snapshot, restart) -> None:
    _cfg.update(table_prefix=table_prefix, version=version, snapshot=snapshot, restart=restart)


def menu_entries() -> list:
    """Eintraege des Untermenues Datei -> Arbeitsbereich"""
    return [(tr("Wechseln …"), switch_area),
            (tr("Neu …"), new_area),
            (tr("Duplizieren …"), duplicate_area),
            (tr("Umbenennen …"), rename_area),
            (tr("Löschen …"), delete_area),
            None,
            (tr("Exportieren …"), export_area),
            (tr("Importieren …"), import_area)]


def header_text() -> str:
    """Text fuer die Kopfzeile: leer, solange es nur den Bereich Standard gibt"""
    rows = AB.list_areas()
    if len(rows) <= 1 and AB.is_standard(AB.current_name()):
        return ""
    return tr("Arbeitsbereich: {name}", name=AB.current_name())


# ---------------------------------------------------------------------------------------------- Hilfen
def _safe_delete(dlg) -> None:
    try:
        from _web.web_dialogs import safe_delete
        safe_delete(dlg)
    except Exception:                                  # noqa: BLE001
        pass


def _status(row: dict) -> str:
    if row["current"] and row["next"]:
        return tr("aktiv")
    if row["current"]:
        return tr("aktiv, bis zum Neustart")
    if row["next"]:
        return tr("ab dem nächsten Start")
    return ""


async def _pick(title: str, text: str, button: str, allow=lambda row: True, preselect: str | None = None) -> str | None:
    """Fenster mit der Liste der Bereiche; Rueckgabe: gewaehlter Name oder None"""
    rows = [{"name": r["name"], "description": r["description"], "created": r["created"], "status": _status(r)}
            for r in AB.list_areas() if allow(r)]
    if not rows:
        ui.notify(tr("Es gibt keinen passenden Arbeitsbereich."), type="warning")
        return None
    columns = [{"name": "name", "label": tr("Name"), "field": "name", "align": "left"},
               {"name": "description", "label": tr("Beschreibung"), "field": "description", "align": "left"},
               {"name": "created", "label": tr("Angelegt"), "field": "created", "align": "left"},
               {"name": "status", "label": tr("Status"), "field": "status", "align": "left"}]
    with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[720px] max-w-full"):
        ui.label(title).classes("text-h6")
        if text:
            ui.label(text).classes("text-body2")
        table = ui.table(columns=columns, rows=rows, row_key="name", selection="single").classes("w-full").props("dense")
        pre = [r for r in rows if r["name"] == preselect] or ([rows[0]] if len(rows) == 1 else [])
        if pre:
            table.selected = pre
        table.on("rowDblclick", lambda e: dlg.submit(e.args[1]["name"]) if len(e.args) > 1 else None)
        with ui.row().classes("justify-end w-full"):
            ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
            ui.button(button, on_click=lambda: dlg.submit(table.selected[0]["name"] if table.selected else None)).classes("mll-default")
    choice = await dlg
    _safe_delete(dlg)
    return choice


async def _ask_name(title: str, value: str, current: str | None = None) -> str | None:
    from _web.web_sheet_tabs import ask_name

    def check(text):
        error = AB.validate_name(text, current=current)
        return str(text or "").strip(), (tr(error) if error else "")
    return await ask_name(ui, title, tr("Name des Arbeitsbereichs"), value, check)


async def _confirm(title: str, text: str, ok: str, negative: bool = False) -> bool:
    with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
        ui.label(title).classes("text-h6")
        ui.label(text).classes("text-body2").style("white-space:pre-line")
        with ui.row().classes("justify-end w-full"):
            ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(False)).props("flat").classes("mll-cancel")
            ui.button(ok, on_click=lambda: dlg.submit(True)).props("color=negative" if negative else "").classes("mll-default")
    result = await dlg
    _safe_delete(dlg)
    return bool(result)


async def _activate(name: str) -> None:
    """Bereich fuer den naechsten Start eintragen und das Programm neu starten"""
    try:
        AB.set_active(name)
    except (OSError, ValueError) as ex:
        ui.notify(tr(str(ex)), type="negative")
        return
    ui.notify(tr("Wechsel zum Arbeitsbereich {name}: Das Programm speichert und startet neu.", name=name), type="info")
    if _cfg["restart"] is not None:
        await _cfg["restart"]()


async def _offer_switch(name: str) -> None:
    if await _confirm(tr("Arbeitsbereich wechseln?"),
                      tr("Jetzt in den Arbeitsbereich {name} wechseln? Das Programm speichert den aktuellen Bereich und startet neu.", name=name),
                      tr("Wechseln und neu starten")):
        await _activate(name)


def _snapshot_current(target: str) -> None:
    """Aktuellen Stand des laufenden Bereichs nach target schreiben (Pattern-Bilder und Tabellenabgleich als Dateien, Tabellen aus dem Speicher)"""
    src = AB.current_dir()
    for rel in AB.area_files(src, _cfg["table_prefix"]):
        if rel == AB.INFO_FILE:
            continue
        dst = os.path.join(target, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(src, rel), dst)
    if _cfg["snapshot"] is not None:
        _cfg["snapshot"](target)


# ---------------------------------------------------------------------------------------------- Menuepunkte
async def switch_area() -> None:
    name = await _pick(tr("Arbeitsbereich wechseln"),
                       tr("Das Programm speichert den aktuellen Bereich und startet neu. Das gilt für alle Browser, die mit dem Programm verbunden sind."),
                       tr("Wechseln und neu starten"), allow=lambda r: not (r["current"] and r["next"]))
    if name:
        await _activate(name)


async def new_area() -> None:
    name = await _ask_name(tr("Neuer Arbeitsbereich"), "")
    if not name:
        return
    try:
        name = await run.io_bound(AB.create, name, None, _cfg["table_prefix"])
    except (OSError, ValueError) as ex:
        logger.exception("Arbeitsbereich anlegen")
        ui.notify(tr(str(ex)), type="negative")
        return
    ui.notify(tr("Arbeitsbereich {name} angelegt (leer).", name=name), type="positive")
    await _offer_switch(name)


async def duplicate_area() -> None:
    cur = AB.current_name()
    name = await _ask_name(tr("Arbeitsbereich {name} duplizieren", name=cur), AB.suggest_name(tr("{name} Kopie", name=cur)))
    if not name:
        return

    def work():
        created = AB.create(name, None, _cfg["table_prefix"])
        try:
            _snapshot_current(AB.folder(created))
        except Exception:
            shutil.rmtree(AB.folder(created), ignore_errors=True)
            raise
        return created
    try:
        name = await run.io_bound(work)
    except (OSError, ValueError) as ex:
        logger.exception("Arbeitsbereich duplizieren")
        ui.notify(tr(str(ex)), type="negative")
        return
    ui.notify(tr("Arbeitsbereich {name} angelegt (Kopie von {quelle}).", name=name, quelle=cur), type="positive")
    await _offer_switch(name)


async def rename_area() -> None:
    old = await _pick(tr("Arbeitsbereich umbenennen"), tr("Standard und der aktive Bereich können nicht umbenannt werden."),
                      tr("Umbenennen …"), allow=lambda r: not AB.is_standard(r["name"]) and not r["current"] and not r["next"])
    if not old:
        return
    new = await _ask_name(tr("Arbeitsbereich {name} umbenennen", name=old), old, current=old)
    if not new or new == old:
        return
    try:
        new = await run.io_bound(AB.rename, old, new)
    except (OSError, ValueError) as ex:
        logger.exception("Arbeitsbereich umbenennen")
        ui.notify(tr(str(ex)), type="negative")
        return
    ui.notify(tr("Arbeitsbereich {alt} heißt jetzt {neu}.", alt=old, neu=new), type="positive")


async def delete_area() -> None:
    name = await _pick(tr("Arbeitsbereich löschen"), tr("Standard und der aktive Bereich können nicht gelöscht werden."),
                       tr("Löschen …"), allow=lambda r: not AB.is_standard(r["name"]) and not r["current"] and not r["next"])
    if not name:
        return
    if not await _confirm(tr("Arbeitsbereich {name} löschen?", name=name),
                          tr("Alle Tabellen, Bilder und Sicherungen dieses Bereichs werden gelöscht. Vorher wird eine Sicherung im Ordner Arbeitsbereiche/_geloescht angelegt; sie lässt sich mit Importieren wiederherstellen."),
                          tr("Löschen"), negative=True):
        return
    try:
        backup = await run.io_bound(AB.delete, name, _cfg["table_prefix"], _cfg["version"])
    except (OSError, ValueError) as ex:
        logger.exception("Arbeitsbereich loeschen")
        ui.notify(tr(str(ex)), type="negative")
        return
    ui.notify(tr("Arbeitsbereich {name} gelöscht. Sicherung: {datei}", name=name, datei=backup), type="positive", timeout=15000, close_button="OK")


async def export_area() -> None:
    cur = AB.current_name()
    with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[620px] max-w-full"):
        ui.label(tr("Arbeitsbereich exportieren")).classes("text-h6")
        ui.label(tr("Speichert die Anlagendaten eines Arbeitsbereichs (Tabellen, Bilder des Pattern Configurators) in einer Datei mit der Endung .MLL_WAF, zum Beispiel zum Sichern oder für einen anderen PC. Die Programm Einstellungen sind nicht enthalten.")).classes("text-caption")
        options = [r["name"] for r in AB.list_areas()]
        sel = ui.select(options, value=cur, label=tr("Arbeitsbereich")).classes("w-full")
        backups_cb = ui.checkbox(tr("Sicherungen (Inkrementell speichern) mitnehmen"), value=False)
        with ui.row().classes("justify-end w-full"):
            ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
            ui.button(tr("Datei erstellen"), on_click=lambda: dlg.submit((sel.value, bool(backups_cb.value)))).classes("mll-default")
    choice = await dlg
    _safe_delete(dlg)
    if not choice or not choice[0]:
        return
    name, with_backups = choice

    def work():
        if str(name).casefold() == cur.casefold():         # laufender Bereich: aktueller Stand aus dem Speicher
            with tempfile.TemporaryDirectory(prefix="mll_waf_") as tmp:
                if with_backups:
                    backup_dir = os.path.join(AB.current_dir(), AB.BACKUP_DIR)
                    if os.path.isdir(backup_dir):
                        shutil.copytree(backup_dir, os.path.join(tmp, AB.BACKUP_DIR))
                _snapshot_current(tmp)
                return AB.export_zip(name, _cfg["table_prefix"], _cfg["version"], with_backups, source_dir=tmp)
        return AB.export_zip(name, _cfg["table_prefix"], _cfg["version"], with_backups)
    try:
        data, files = await run.io_bound(work)
    except (OSError, ValueError) as ex:
        logger.exception("Arbeitsbereich exportieren")
        ui.notify(tr(str(ex)), type="negative")
        return
    filename = AB.export_filename(name)
    ui.download(data, filename)
    ui.notify(tr("Arbeitsbereich {name} exportiert: {anzahl} Dateien in {datei}", name=name, anzahl=len(files), datei=filename), type="positive")


async def import_area() -> None:
    from _web import web_dialogs
    box = {"data": None, "info": None}
    with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[640px] max-w-full"):
        ui.label(tr("Arbeitsbereich importieren")).classes("text-h6")
        ui.label(tr("Legt aus einer Datei .MLL_WAF einen neuen Arbeitsbereich an. Vorhandene Bereiche werden nicht verändert.")).classes("text-caption")
        info_label = ui.label("").classes("text-body2")
        name_in = ui.input(tr("Name des Arbeitsbereichs")).classes("w-full")
        name_in.set_visibility(False)
        error = ui.label("").classes("text-negative text-caption")
        switch_cb = ui.checkbox(tr("Danach in diesen Arbeitsbereich wechseln (Neustart)"), value=True)
        switch_cb.set_visibility(False)

        async def on_up(e):
            try:
                _name, data = await web_dialogs._read_upload(e)
                data = bytes(data) if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8")
                info = AB.inspect_zip(data)
            except ValueError as ex:
                ui.notify(tr(str(ex)), type="negative")
                return
            box["data"], box["info"] = data, info
            info_label.set_text(tr("Arbeitsbereich {name}, exportiert am {datum} auf {rechner} mit MobaLedLib Studio {version}, {anzahl} Dateien.",
                                   name=info.get("name", "?"), datum=info.get("date", "?"), rechner=info.get("computer", "?"),
                                   version=info.get("version", "?"), anzahl=info.get("count", 0)))
            name_in.set_value(AB.suggest_name(str(info.get("name") or "Import")))
            name_in.set_visibility(True)
            switch_cb.set_visibility(True)
            go_btn.enable()
        ui.upload(on_upload=on_up, auto_upload=True, max_files=1,
                  label=tr("Datei .MLL_WAF hierher ziehen oder zum Auswählen klicken")).classes("w-full").props('accept=".MLL_WAF,.mll_waf,.zip"')

        def go():
            msg = AB.validate_name(name_in.value)
            if msg:
                error.set_text(tr(msg))
                return
            dlg.submit((str(name_in.value).strip(), bool(switch_cb.value)))
        with ui.row().classes("justify-end w-full"):
            ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")
            go_btn = ui.button(tr("Importieren"), on_click=go).classes("mll-default")
            go_btn.disable()
    choice = await dlg
    _safe_delete(dlg)
    if not choice or not box["data"]:
        return
    name, switch = choice
    try:
        name = await run.io_bound(AB.import_zip, box["data"], name, _cfg["table_prefix"])
    except (OSError, ValueError) as ex:
        logger.exception("Arbeitsbereich importieren")
        ui.notify(tr(str(ex)), type="negative")
        return
    ui.notify(tr("Arbeitsbereich {name} importiert.", name=name), type="positive")
    if switch:
        await _activate(name)
