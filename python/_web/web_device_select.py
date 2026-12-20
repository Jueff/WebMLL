# Datei-Version: 1.00 (2026-12-21)
# Name: web_device_select.py | Version: 1.00 | Author: Jürgen Winkler
# Path: _web/web_device_select.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-21 Geräteauswahl als generischer Dialog (aus web_form_comport._comport_async_new herausgelöst): ohne Blätter, Build-Optionen und LichtMaschinen-Form; die Quelle liefert Zeilen und entscheidet bei OK. Gruppenkopf aus 'group' (Geräte anderer Plattform), Typabfrage über 'hw', Bild und Text folgen der Liste, confirm_dialog (Sicherheitsabfrage 'Anderes MobaLedLib Gerät verwenden?') auch ohne Liste nutzbar.
"""Generischer Dialog zur Auswahl eines USB-Geräts: Liste links, Bild rechts, Abfragen für Typ und Sicherheit.

Der Dialog kennt weder Blätter noch Build-Optionen. Die Quelle (eine Form-Klasse oder ein Adapter)
liefert die Zeilen und führt aus, was bei OK geschieht. Quellen sind heute:
  - LichtMaschine: web_form_comport.WebSelectComPort (Blatt, Build-Optionen, Chip-Prüfung)
  - Zugzielanzeiger: web_zugziel_port.ZzaPortForm (nur Liste, speichert nichts)

Protokoll der Quelle:
  _rows                    Zeilen {"typ", "shown", "dev", "desc", "usb", "offline", "block_hint"}, optional "group" (Gruppenkopf, sonst "typ") und "hw" (Hardware für die Typabfrage, sonst "typ")
  _sel_dev                 gewählter Anschluss oder None
  _show_unknown            Vorgabe für 'Unbekannte Ports anzeigen'
  _ui                      vom Dialog gesetzt (dict mit 'render_list'), sonst None
  isInitialised            vom Dialog gesetzt
  _row(dev)                Zeile zu einem Anschluss oder None
  _is_selectable(row)      bool
  _info_text(dev)          Text in der Zeile ('' für nichts)
  _info_version(dev)       Version in der Spalte ('' für nichts)
  _compute_new()           Liste neu aufbauen (bei jeder Auswahl)
  _update_blocked_status() Hinweis zum gesperrten Anschluss aktualisieren
  _board_view()            {"text", "red_hint", "image"} für Text und Bild rechts
  _keep_unknown()          True: ein unbekannter Anschluss bleibt unbekannt (nur Firmware-Auswahl)
  _default_group()         Gruppe, die ein unbekannter Anschluss sonst bekommt
  _needs_confirm(row)      True: Sicherheitsabfrage vor OK
  _is_other_type(row)      True: Typabfrage vor OK
  _type_options(dev)       [(key, Name, Haupttyp)] für die Typabfrage
  _set_type(key, main)     Typ übernehmen; False bricht OK ab
  _group_of_main(main)     Gruppe der Zeile nach dem Typwechsel
  async _before_accept(row) letzte Schritte vor dem Schließen (Blatt speichern, Prüfungen)
"""
from __future__ import annotations

import logging

from _web import web_dialogs as wd

logger = logging.getLogger(__name__)


async def confirm_dialog(client, title, text, yes_text, no_text):  # v1.00
    """Sicherheitsabfrage für ein anderes Gerät (Warnsymbol, Ja/Nein); True = trotzdem verwenden. Gilt für die Geräteauswahl und für Übertragungen ohne Liste (WLAN)."""
    from nicegui import ui
    with client:
        with ui.dialog().props("persistent") as d, ui.card().classes("max-w-[560px]"):
            ui.label(title).classes("text-h6")
            with ui.row().classes("items-start no-wrap gap-3"):
                ui.icon("warning").classes("text-orange-8 text-h4")
                ui.label(text).style("white-space: pre-line")
            with ui.row().classes("justify-end w-full"):
                ui.button(yes_text, on_click=lambda: d.submit(True)).props("outline")
                ui.button(no_text, on_click=lambda: d.submit(False)).classes("mll-default mll-cancel")
        result = await d
        wd.safe_delete(d)
    return bool(result)


async def select_device(source, spec):  # v1.00
    """Zeigt den Dialog und liefert den Rückgabewert: 3 = OK, 2 = Abbrechen."""
    from nicegui import ui
    client = spec.get("client") or wd._bridge["client"]  # v1.00: Seite der Quelle, sonst die Brücke der LichtMaschine
    with client:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-full"):
            ui.label(spec["title"]).classes("text-h6")
            # ---- oberer Bereich: Liste links, Bild rechts
            with ui.row().classes("no-wrap w-full items-start"):
                with ui.column().classes("gap-2").style("flex: 3 1 0; min-width: 0"):  # v1.00: Liste 3 Teile, Bild 1 Teil (vorher grow)
                    text_lbl = ui.label(spec["text"]).style("white-space: pre-line")
                    text_lbl.set_visibility(bool(spec["text"]))
                    status = ui.label("").classes("text-grey-8").style("white-space: pre-line")
                    status.set_visibility(False)
                    error = ui.label("").classes("text-red-8 text-bold").style("white-space: pre-line")
                    error.set_visibility(False)
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.label(spec["list_title"]).classes("text-subtitle2")
                        chk = ui.checkbox(spec["unknown_text"], value=False)
                        chk.set_visibility(spec.get("unknown_box", True))
                    list_box = ui.column().classes("w-full gap-0 border rounded").style("max-height: 520px; overflow-y: auto")
                    if spec["hint"]:
                        ui.label(spec["hint"]).classes("text-caption").style("white-space: pre-line")
                # with ui.column().classes("items-end gap-2").style("min-width: 200px"):  # v1.00 (entfallen)
                with ui.column().classes("items-start gap-2").style("flex: 1 1 0; min-width: 200px"):  # v1.00: rechte Spalte nimmt den freien Platz, Inhalt links oben
                    red_lbl = ui.label(spec["red_hint"] or "").classes("text-red-8").style("white-space: pre-line")
                    red_lbl.set_visibility(bool(spec["red_hint"]))
                    # with ui.element("div").classes("w-48 shrink-0").style("height: 9rem"):  # v1.00 (entfallen)
                    #     img = ui.image(spec["image"] or "").props("fit=contain").classes("w-full h-full")  # v1.00 (entfallen)
                    img = ui.image(spec["image"] or "").props("fit=contain position='0% 0%'").style("width: 100%")  # v1.00: volle Breite, Höhe nach Seitenverhältnis, links oben
                    img.set_visibility(bool(spec["image"]))

            sig = [None]
            selected_el = [None]
            nav_on = [True]  # Pfeiltasten wirken nur, solange keine weitere Abfrage offen ist

            def render_list():
                rows, sel = source._rows, source._sel_dev
                s = (tuple((r["typ"], r.get("shown"), r["dev"], r["offline"], source._info_text(r["dev"]), source._info_version(r["dev"])) for r in rows), sel)
                if s == sig[0]:
                    return
                sig[0] = s
                refresh_view()  # v1.00: Bild, Text und Hinweis zur aktuellen Auswahl, auch wenn sie sich erst nach der Geräteabfrage ändert
                selected_el[0] = None
                list_box.clear()
                with list_box:
                    if not rows:
                        ui.label(spec["none_text"]).classes("text-grey-7 q-pa-sm")
                        return
                    grid = "display:grid;grid-template-columns:24px 160px 80px 90px minmax(0,1fr);column-gap:8px;align-items:center;width:100%"  # v1.00: Typ 160 px statt 90 px
                    with ui.element("div").classes("px-2 text-caption text-grey-7").style(grid):
                        ui.label("")
                        ui.label(spec["col_type"])
                        ui.label(spec["col_port"])
                        ui.label(spec["col_version"])
                        ui.label(spec["col_name"])
                    last = None
                    for r in rows:
                        grp = r.get("group", r["typ"])  # v1.00: Gruppenkopf, zum Beispiel 'Fremd' für Geräte anderer Plattform
                        if grp != last:
                            last = grp
                            ui.label(spec["groups"].get(last, last)).classes("w-full px-2 py-1 text-bold bg-grey-2")
                        selected = r["dev"] == sel
                        row = ui.element("div").classes("px-2 py-1 cursor-pointer" + (" bg-blue-1" if selected else "")).style(grid)
                        row.on("click", lambda dev=r["dev"]: on_select(dev))
                        if selected:
                            selected_el[0] = row
                        with row:
                            ui.icon("block" if not source._is_selectable(r) else ("radio_button_checked" if selected else "radio_button_unchecked")).classes("text-grey-6" if not source._is_selectable(r) else "text-primary")
                            ui.label(r.get("shown") or spec["types"].get(r["typ"], r["typ"])).style("white-space:nowrap")  # v1.00  # v1.00: kein Umbruch mehr, die Spalte ist breit genug
                            ui.label(r["dev"]).classes("text-bold")
                            ui.label(source._info_version(r["dev"]))
                            with ui.row().classes("items-center no-wrap gap-2 min-w-0"):
                                if r["offline"]:
                                    ui.badge(spec["offline_text"]).props("color=grey-7")
                                else:
                                    ui.label(r["desc"]).classes("text-caption text-grey-7")
                                    if r.get("block_hint"):
                                        ui.label(r["block_hint"]).classes("text-caption text-negative")

            view_sig = [None]  # v1.00: zuletzt gezeigter Stand (Text, Hinweis, Bild), nur Änderungen setzen

            def refresh_view():  # Bild, Text und roter Hinweis zur aktuellen Auswahl
                try:
                    view = source._board_view()
                    key = (view["text"], view["red_hint"], view["image"])  # v1.00
                    if key == view_sig[0]:  # v1.00
                        return  # v1.00
                    view_sig[0] = key  # v1.00
                    text_lbl.set_text(view["text"])
                    text_lbl.set_visibility(bool(view["text"]))
                    red_lbl.set_text(view["red_hint"])
                    red_lbl.set_visibility(bool(view["red_hint"]))
                    img.set_source(view["image"])
                    img.set_visibility(bool(view["image"]))
                except Exception:  # noqa: BLE001
                    logger.exception("Geräteauswahl: Anzeige nicht aktualisiert")

            def on_select(dev):
                row = source._row(dev)
                if row and not source._is_selectable(row):
                    render_list()
                    return
                source._sel_dev = dev
                source._sel_user = True  # eigene Wahl des Anwenders
                refresh_view()
                source._compute_new()  # Ident und Blinken folgen sofort der Auswahl
                render_list()
                source._update_blocked_status()

            def on_unknown(e):
                source._show_unknown = bool(e.value)
                source._compute_new()
                render_list()

            async def ask_dialog(build, card_class=""):  # gemeinsamer Rahmen der Abfragen (persistent, Pfeiltasten aus)
                nav_on[0] = False
                with client:
                    with ui.dialog().props("persistent") as d, ui.card().classes(card_class):
                        build(d)
                    result = await d
                    wd.safe_delete(d)
                nav_on[0] = True
                return result

            async def ask_type(dev, default="Classic", options=None):  # Typ eines Anschlusses abfragen; None = Abbruch
                def build(d):
                    ui.label(spec["ask_text"].replace("%1", dev)).style("white-space: pre-line")
                    opts = list(options or [])
                    dflt = next((k for k, _n, m in opts if m == default), opts[0][0] if opts else None)
                    radio = ui.radio({k: n for k, n, _m in opts}, value=dflt)
                    with ui.row().classes("justify-end w-full"):
                        ui.button("OK", on_click=lambda: d.submit(radio.value)).classes("mll-default")
                        ui.button(spec["no_text"], on_click=lambda: d.submit(None)).props("outline").classes("mll-cancel")
                return await ask_dialog(build)

            async def confirm_other(row):  # Sicherheitsabfrage für ein anderes Gerät; True = trotzdem verwenden
                typ_ = row.get("shown") or spec["types"].get(row["typ"], row["typ"])
                nav_on[0] = False  # Pfeiltasten aus, solange die Abfrage offen ist
                try:
                    return await confirm_dialog(client, spec["confirm_title"], spec["confirm_text"].replace("%1", row["dev"]).replace("%2", typ_),
                                                spec["yes_text"], spec["no_text_confirm"])  # v1.00
                finally:
                    nav_on[0] = True

            async def on_ok():
                if not source._sel_dev:  # kein Gerät gewählt: wie Abbrechen
                    dlg.submit(2)
                    return
                row = source._row(source._sel_dev)
                if row and row["typ"] == "unbekannt" and not source._keep_unknown():
                    row["typ"] = source._default_group()  # ein unbekannter Anschluss gilt als Gerät der Gruppe der Quelle
                if source._needs_confirm(row):  # Nein lässt den Dialog offen
                    if not await confirm_other(row):
                        return
                if source._is_other_type(row):  # als welcher Typ soll es verwendet werden? Abbrechen: zurück zur Liste
                    opts_ = source._type_options(row["dev"])
                    key_ = await ask_type(row["dev"], row.get("hw") or row["typ"], opts_)  # v1.00: hw = Hardware des Geräts
                    if key_ is None:
                        return
                    main_ = next(m for k, _n, m in opts_ if k == key_)
                    if not source._set_type(key_, main_):  # Umstellung fehlgeschlagen: Dialog bleibt offen
                        return
                    row["typ"] = source._group_of_main(main_)
                await source._before_accept(row)
                dlg.submit(3)

            chk.on_value_change(on_unknown)

            def on_key(e):  # Pfeil rauf/runter wählt das vorige/nächste Gerät (nicht wählbare Zeilen werden übersprungen)
                if not nav_on[0] or not e.action.keydown:
                    return
                step = -1 if e.key.arrow_up else (1 if e.key.arrow_down else 0)
                if not step:
                    return
                devs_ = [r["dev"] for r in source._rows if source._is_selectable(r)]
                if not devs_:
                    return
                cur = source._sel_dev
                i = devs_.index(cur) if cur in devs_ else (-1 if step > 0 else len(devs_))
                new = devs_[max(0, min(len(devs_) - 1, i + step))]
                if new != cur:
                    on_select(new)
                el = selected_el[0]
                if el is not None:
                    try:
                        el.run_method("scrollIntoView", {"block": "nearest"})
                    except Exception:  # noqa: BLE001
                        logger.debug("Auswahl nicht in den sichtbaren Bereich geschoben", exc_info=True)

            ui.keyboard(on_key=on_key, ignore=["select", "textarea"])  # Teil des Dialogs, wird mit ihm gelöscht
            with ui.row().classes("justify-end w-full"):
                for n, text in spec["buttons"]:
                    if n == 3:
                        ui.button(text, on_click=on_ok).classes("mll-default")
                    else:
                        ui.button(text, on_click=lambda n=n: dlg.submit(n)).props("outline").classes("mll-cancel" if n == 2 else "")

            render_list()
            source._ui = {"loop": wd._bridge["loop"], "status": status, "error": error, "select": None, "render_list": render_list}
            source.isInitialised = True
        res = await dlg
        source.isInitialised = False
        source._ui = None
        wd.safe_delete(dlg)
    return res
