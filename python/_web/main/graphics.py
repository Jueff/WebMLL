# Datei-Version: 1.03 (2026-12-27) - graphics.py
# ----------------------------------------------------------------------------------------------
# Name:           graphics.py
# Path:           _web/main/graphics.py
# Version:        1.03
# Last Update:    2026-12-27
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-27  Issue 356: Temp-Ordner beim Speichern der Anlagenansicht ueber headless_tempdir, er wird beim Beenden geloescht. Zeilen mit '# v1.03'
#   1.02  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.73 (Issue 234): Zeilenbefehle und Mini-Farbtest ueber den Bereich Bearbeiten (editing.py). Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.71, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Grafik: Umschalter Tabelle, Grafik, Beides, die Ketten mit dem Makrobaum, die Anlagenansicht (Bild, Positionen, Rueckgaengig,
speichern und laden) und die Rueckfrage nach ausgeschalteten Erweiterungen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import logging
import os
import time

from nicegui import run, ui

from _web import web_dialogs
from _web import web_graph
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Graphics:
    """Grafik der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.graph_state = {"view": {}, "key": None, "guard": False}           # Ansicht je Blatt (Name -> Tabelle, Grafik oder Beides)  # v2.29
        self.graph_lock = asyncio.Lock()          # Klick, Klick, Doppelklick kommen kurz hintereinander: nacheinander bearbeiten  # v2.31
        self.tree_state = {"items": None, "loading": False}                    # Makros aus Lib_Macros fuer den Baum der Grafik (einmal geladen)  # v2.32
        self.ext_asked = set()                    # Erweiterungen, nach denen in dieser Sitzung schon gefragt wurde  # v3.98
        self.graph_panel = None                   # Flaeche der Grafik (build)

    def build(self):
        """Flaeche der Grafik an der aktuellen Stelle der Seite anlegen"""
        self.graph_panel = web_graph.GraphPanel(ui, self.on_graph_hit, self.on_tree_hit, self.on_tree_filter, self.on_graph_drop, self.on_graph_cmd, self.on_graph_layout, self.on_graph_image)  # v2.47
        self.graph_panel.set_visible(False)  # v2.29

    def select_row(self, ws_, r):  # v2.31
        """Ganze Zeile markieren (wie ein Klick auf die Zeilennummer): in der Tabelle des Blatts und im Grid"""  # v2.31
        ws_.tksheet.set_selection(rows={r}, cells={(r, 0)}, current=(r, 0), type_="row")  # v2.31
        try:  # v2.31
            self.page.grid.run_row_method(str(r), "setSelected", True, True)  # v2.31
        except Exception:                                  # noqa: BLE001  # v2.31
            logger.debug("Zeile im Grid nicht markiert", exc_info=True)  # v2.31

    async def on_graph_hit(self, row, dbl, shift=False):  # v2.43
        """Knoten angeklickt: ganze Zeile markieren (die Tabelle springt dorthin). Doppelklick: Makroauswahl wie beim Klick auf das Symbol.
        Der Doppelklick wartet, bis die Klicks davor fertig sind (state["busy"]): sonst wurde er verworfen und der Dialog oeffnete sich nicht."""
        async with self.graph_lock:  # v2.31
            ws_ = self.page.state["ws"]  # v2.31
            if ws_ is None:  # v2.31
                return  # v2.31
            if dbl:  # v2.31
                for _ in range(30):  # v2.31
                    if not self.page.state["busy"]:  # v2.31
                        break  # v2.31
                    await asyncio.sleep(0.1)  # v2.31
            if self.page.state["busy"]:  # v2.31
                return  # v2.31
            ic = self.page.columns.icon_column(ws_)  # v2.31  # v1.02
            col = ic if ic is not None else 0  # v2.31
            if dbl:  # v2.31
                ws_.tksheet.set_selection(cells={(row, col)}, current=(row, col))      # die Makroauswahl liest die aktive Zelle (wie der Klick auf das Symbol)  # v2.31
            else:  # v2.31
                self.select_row(ws_, row)  # v2.31
            try:  # v2.31
                self.page.table.focus_cell(ws_.tksheet, row, col)            # die Tabelle springt zur Zeile (set_selection loest on_select nicht aus)  # v2.31  # v1.02
            except Exception:                              # noqa: BLE001  # v2.31
                logger.debug("Tabelle nicht auf die Zeile gesetzt", exc_info=True)  # v2.31
            await self.page.selection.fire_selection_event(ws_)  # v2.31  # v1.02
            self.graph_panel.select(row)  # v2.31
            if dbl:  # v2.31
                from _web.forms import macro_tree  # v2.43
                from headless import headless_graph_ops as graph_ops  # v2.43
                if shift:                                    # Umschalt-Doppelklick: gleich der Dialog mit den Parametern des vorhandenen Makros (ohne die Makroauswahl)  # v2.43
                    try:  # v2.43
                        known = await self.page.run_in_worker(lambda: graph_ops.macro_of_row(ws_, row))  # v2.43
                    except Exception:                        # noqa: BLE001  # v2.43
                        logger.debug("Makro der Zeile nicht ermittelt", exc_info=True)  # v2.43
                        known = None  # v2.43
                    if known:  # v2.43
                        macro_tree.force_result(f"{known[0]},{known[1]}")  # v2.43
                try:  # v2.43
                    await self.page.selection.open_macro_dialog(ws_)  # v2.43  # v1.02
                finally:  # v2.43
                    macro_tree.clear_forced()  # v2.43
                if self.page.state["ws"] is ws_:  # v2.31
                    self.select_row(ws_, row)                     # danach wieder die ganze Zeile  # v2.31
                    self.graph_panel.select(row)  # v2.31

    async def load_tree(self):  # v2.32
        """Makrobaum der Grafik fuellen (die Daten kommen aus dem Blatt Lib_Macros und werden im Worker-Thread gelesen)"""  # v2.32
        from _web.forms import macro_tree  # v2.32
        try:  # v2.32
            # Nicht run_in_worker: load_tree laeuft als Hintergrundaufgabe (angestossen beim Aufbau der Seite), und run_in_worker braucht den Kontext der Seite
            # (context.client: "The current slot cannot be determined"). collect_macro_rows liest nur das Blatt Lib_Macros und braucht keinen.
            items, _info = await asyncio.get_running_loop().run_in_executor(None, macro_tree.collect_macro_rows)  # v2.33
            self.tree_state["items"] = items  # v2.32
            self.graph_panel.set_tree(macro_tree.graph_tree_nodes(items, self.graph_panel.filter_text), bool(self.graph_panel.filter_text.strip()))  # v2.32
        except Exception:                                  # noqa: BLE001  # v2.32
            logger.exception("Makrobaum der Grafik nicht geladen")  # v2.32
        finally:  # v2.32
            self.tree_state["loading"] = False  # v2.32

    async def open_guided_dialog(self, ws):  # v2.35
        """Wie der Knopf Dialog der Werkzeugleiste (F00.Dialog_Button_Click -> M03.Dialog_Guided_Input): die gefuehrte Eingabe ab der aktiven Zelle"""  # v2.35
        import ExcelAPI.XLA_Application as X02
        import proggen.F00_mainbuttons as F00_dlg  # v2.35

        def work():  # v2.35
            ws.Activate()  # v2.35
            try:  # v2.35
                X02.ActiveCell()  # v2.35
                F00_dlg.Dialog_Button_Click()  # v2.35
            except SystemExit:  # v2.35
                raise RuntimeError("Der Dialog wurde mit EndProg beendet") from None  # v2.35
        try:  # v2.35
            await self.page.run_in_worker(work)  # v2.35
        except Exception as ex:                      # noqa: BLE001  # v2.35
            logger.exception("Dialog fehlgeschlagen")  # v2.35
            ui.notify(tr('Makroauswahl: {ex}', ex=ex), type="negative")  # v2.35
        self.page.table.show(ws)  # v2.35  # v1.02

    def on_tree_filter(self, text):  # v2.32
        if self.tree_state["items"] is None:  # v2.32
            return  # v2.32
        from _web.forms import macro_tree  # v2.32
        self.graph_panel.set_tree(macro_tree.graph_tree_nodes(self.tree_state["items"], text), bool(str(text or "").strip()))  # v2.32

    async def wait_not_busy(self):  # v2.36
        """Klicks und Ablegen kommen kurz hintereinander: kurz warten, bis der Befehl davor (state busy) fertig ist"""  # v2.36
        for _ in range(30):  # v2.36
            if not self.page.state["busy"]:  # v2.36
                break  # v2.36
            await asyncio.sleep(0.1)  # v2.36
        return not self.page.state["busy"]  # v2.36

    async def place_macro(self, macro, lib_row, mode, channel, index, plant_pos=None):  # v2.40
        """Eine neue Zeile an der Stelle index mit dem LED Kanal channel einfuegen und den Dialog fuer das Makro starten (unter graph_lock aufrufen).
        mode 'params' (Doppelklick, +, Ablegen): danach nur der Dialog mit den Parametern (das Makro ist gewaehlt).
        mode 'full' (Knopf Dialog, Ablegen mit Umschalt-Taste): das Makro steht als Text ('House(') in der Zeile, die Zelle in Spalte D ist aktiv und die GEFUEHRTE Eingabe
        des Dialogknopfs laeuft (Adresse, Typ, Testtasten, Beschreibung, ... Makroauswahl mit dem Makro vorgewaehlt, Parameter), wie von Hand.
        Abbrechen legt in beiden Faellen keine Zeile an."""
        from _web.forms import macro_tree  # v2.36
        from headless import headless_graph_ops as graph_ops  # v2.36
        ws_ = self.page.state["ws"]  # v2.36
        if ws_ is None:  # v2.36
            return  # v2.36
        ic = self.page.columns.icon_column(ws_)  # v2.36  # v1.02
        col = ic if ic is not None else 0  # v2.36
        full = (mode == "full")  # v2.36
        placeholder = ""  # v2.36
        if full:                                         # Text, mit dem die Makroauswahl das Makro vorwaehlt (Spalte "Find Name for detection", zum Beispiel "House(")  # v2.36
            placeholder = next((it.get("find_name", "") for it in (self.tree_state["items"] or []) if it["row"] == lib_row), "") or (macro + "(")  # v2.36
        sel_col = graph_ops.guided_start_column(ws_) if full else col                        # voller Dialog: wie von Hand die Zelle in Spalte D aktivieren, dort beginnt die gefuehrte Eingabe  # v2.36

        def insert():  # v2.36
            r = graph_ops.insert_macro_row(ws_, index, channel)  # v2.36
            if full:  # v2.36
                graph_ops.set_config_text(ws_, r, placeholder)  # v2.36
            ws_.tksheet.set_selection(cells={(r, sel_col)}, current=(r, sel_col))             # die Dialoge lesen die aktive Zelle  # v2.36
            return r  # v2.36
        try:  # v2.36
            new_r = await self.page.run_in_worker(insert)  # v2.36
        except Exception as ex:                      # noqa: BLE001  # v2.36
            logger.exception("Zeile fuer das Makro nicht eingefuegt")  # v2.36
            ui.notify(tr('Fehler beim Einfügen der Zeilen: {ex}', ex=ex), type="negative")  # v2.36
            self.page.table.show(ws_)  # v2.36  # v1.02
            return  # v2.36
        if not full:  # v2.36
            macro_tree.force_result(f"{macro},{lib_row}")             # das Makro ist schon gewaehlt: kein Baum, gleich die Parameter  # v2.36
        try:  # v2.36
            await self.page.selection.fire_selection_event(ws_)  # v2.36  # v1.02
            if full:  # v2.36
                await self.open_guided_dialog(ws_)  # v2.36
            else:  # v2.36
                await self.page.selection.open_macro_dialog(ws_)  # v2.36  # v1.02
        finally:  # v2.36
            macro_tree.clear_forced()  # v2.36
        if self.page.state["ws"] is ws_ and graph_ops.is_unused_row(ws_, new_r, placeholder):         # abgebrochen (leer oder nur der vorgemerkte Text): die neue Zeile wieder entfernen  # v2.36
            try:  # v2.36
                await self.page.run_in_worker(lambda: graph_ops.remove_row(ws_, new_r))  # v2.36
            except Exception:                      # noqa: BLE001  # v2.36
                logger.exception("Leere Zeile nicht entfernt")  # v2.36
            self.page.table.show(ws_)  # v2.36  # v1.02
        elif self.page.state["ws"] is ws_:  # v2.36
            if plant_pos is not None:                        # aus der Anlagenansicht abgelegt: das neue Kaestchen steht an der Ablagestelle  # v2.40
                from headless import headless_graph_layout as GL  # v2.40
                try:  # v2.40
                    layout = self.graph_layout_of(ws_)  # v2.40
                    cache = self.graph_state.setdefault("pos", {}).setdefault(ws_.Name, {})  # v2.40
                    cache[ws_.tksheet.row_id(new_r)] = GL.clamp(float(plant_pos[0]), float(plant_pos[1]), layout)  # v2.40
                    self.layout_changed(ws_)  # v2.40
                    self.refresh_graph(ws_, True)  # v2.40
                except (TypeError, ValueError):  # v2.40
                    logger.debug("Ablagestelle unbrauchbar: %r", plant_pos)  # v2.40
            self.select_row(ws_, new_r)  # v2.36
            self.graph_follow(new_r)  # v2.36

    async def on_tree_hit(self, macro, lib_row, dbl, mode="params"):  # v2.34
        """Doppelklick, + oder Dialog auf ein Makro im Baum: eine neue Zeile ans Ende der Kette des markierten Knotens (sonst der ersten Kette)."""  # v2.36
        if not dbl:  # v2.32
            return  # v2.32
        from headless import headless_graph_ops as graph_ops  # v2.32
        async with self.graph_lock:  # v2.32
            ws_ = self.page.state["ws"]  # v2.32
            if ws_ is None or not await self.wait_not_busy():  # v2.36
                return  # v2.32
            model = self.graph_state.get("model") or {"chains": [], "other": []}  # v2.32
            channel = graph_ops.target_channel(model, self.selected_row(ws_))  # v2.32
            index = graph_ops.insertion_index(model, channel, self.page.editing.first_data_row0())  # v2.32  # v1.01
            await self.place_macro(macro, lib_row, mode, channel, index)  # v2.36

    async def on_graph_drop(self, macro, lib_row, target, shift):  # v2.37
        """Makro aus dem Baum auf die Grafik gezogen und abgelegt: die Stelle (vor oder hinter einem Kaestchen, Ende einer Kette, neue Kette, Spalte Ohne LEDs) bestimmt
        Zeile und LED Kanal (headless_graph_ops.drop_position). Danach laeuft wie beim Knopf Dialog der GANZE Dialog (gefuehrte Eingabe); mit der Umschalt-Taste nur der
        Dialog mit den Parametern."""
        from headless import headless_graph_ops as graph_ops  # v2.36
        async with self.graph_lock:  # v2.36
            ws_ = self.page.state["ws"]  # v2.36
            if ws_ is None or not await self.wait_not_busy():  # v2.36
                return  # v2.36
            model = self.graph_state.get("model") or {"chains": [], "other": []}  # v2.36
            if (target or {}).get("kind") == "plant":        # auf die Flaeche der Anlagenansicht: wie das +, das Kaestchen steht danach an der Ablagestelle  # v2.40
                channel = graph_ops.target_channel(model, self.selected_row(ws_))  # v2.40
                index = graph_ops.insertion_index(model, channel, self.page.editing.first_data_row0())  # v2.40  # v1.01
                await self.place_macro(macro, lib_row, "params" if shift else "full", channel, index, plant_pos=(target.get("x"), target.get("y")))  # v2.40
                return  # v2.40
            index, channel = graph_ops.drop_position(model, target, self.page.editing.first_data_row0())  # v2.36  # v1.01
            await self.place_macro(macro, lib_row, "params" if shift else "full", channel, index)  # v2.37

    async def confirm_delete(self, row, name, count=1):  # v2.45
        """Rueckfrage vor dem Loeschen einer Zeile: die Grafik darf nichts ungefragt zerstoeren"""  # v2.38
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[440px] max-w-full"):  # v2.38
            ui.label(tr("{n} Zeilen löschen?", n=count) if count > 1 else tr("Zeile {zeile} löschen?", zeile=row + 1)).classes("text-h6")  # v2.45
            ui.label(tr("Die gewählten Makros werden aus der Tabelle entfernt.") if count > 1 else tr("Das Makro „{name}“ wird aus der Tabelle entfernt.", name=name))  # v2.45
            with ui.row().classes("justify-end w-full"):  # v2.38
                ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(False)).props("flat")  # v2.38
                ui.button(tr("Löschen"), on_click=lambda: dlg.submit(True)).props("color=negative")  # v2.38
        dlg.open()  # v2.38
        answer = await dlg  # v2.38
        dlg.delete()  # v2.38
        return bool(answer)  # v2.38

    async def offer_extensions(self):  # v3.98
        """Rueckfrage, wenn eine Tabelle eine ausgeschaltete Erweiterung (MLX) benutzt: Jetzt aktivieren? Sonst fehlen die Zeilen stumm."""  # v3.98
        import headless.headless_extensions as HE  # v3.98
        try:  # v3.98
            texts = []  # v3.98
            for sheet in self.page.wb.sheets:  # v3.98
                for row in (getattr(getattr(sheet, "tksheet", None), "_data", None) or []):  # v3.98
                    texts.extend(v for v in row if isinstance(v, str) and "EX." in v)  # v3.98
            hits = [e for e in HE.find_disabled_used(texts) if e["id"] not in self.ext_asked]  # v3.98
        except Exception:                                                  # noqa: BLE001  # v3.98
            logger.debug("Pruefung der Erweiterungen fehlgeschlagen", exc_info=True)  # v3.98
            return False  # v3.98
        changed = False  # v3.98
        for e in hits:  # v3.98
            self.ext_asked.add(e["id"])  # v3.98
            with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[480px] max-w-full"):  # v3.98
                ui.label(tr("Erweiterung einschalten?")).classes("text-h6")  # v3.98
                ui.label(tr("Die Datei benutzt die Erweiterung {name}, sie ist ausgeschaltet. Ohne sie fehlen die zugehörigen Zeilen in der erzeugten Datei. Jetzt einschalten?", name=e["name"])).style("white-space: pre-line")  # v3.98
                with ui.row().classes("justify-end w-full"):  # v3.98
                    ui.button(tr("Nein"), on_click=lambda: dlg.submit(False)).props("flat")  # v3.98
                    ui.button(tr("Einschalten"), on_click=lambda: dlg.submit(True)).props("color=primary")  # v3.98
            dlg.open()  # v3.98
            answer = await dlg  # v3.98
            dlg.delete()  # v3.98
            if not answer:  # v3.98
                continue  # v3.98
            try:  # v3.98
                if HE.status(e) == "missing":  # v3.98
                    await run.io_bound(HE.download, e)  # v3.98
                HE.set_enabled(e["id"], True)  # v3.98
                changed = True  # v3.98
            except HE.ExtensionError as ex:  # v3.98
                ui.notify(tr("Die Erweiterung {name} konnte nicht geladen werden: {fehler}", name=e["id"], fehler=ex), type="negative")  # v3.98
        if changed:  # v3.98
            import proggen.M38_Extensions as M38  # v3.98
            await self.page.run_in_worker(lambda: M38.Load_Extensions())  # v3.98
        return changed  # v3.98

    def KETTE_TEXT(self):  # v3.21
        return tr("Verschieben nicht möglich: Eine Zeile ohne LEDs gehört zur nachfolgenden Zeile mit LEDs und würde dabei in eine andere Kette wechseln.")  # v3.21

    async def on_graph_cmd(self, cmd, row, target):  # v2.38
        """Befehle aus der Grafik: move (ein Kaestchen wurde gezogen: NUR innerhalb der eigenen Kette, headless_graph_ops.plan_move), delete (Papierkorb oder Entf, mit Rueckfrage),
        up und down (Kontextmenue, Nachbar in der Kette), dialog (Kontextmenue: wie der Doppelklick)."""
        import proggen.M25_Columns as M25
        from headless import headless_graph_ops as graph_ops  # v2.38
        from headless import headless_graph  # v2.38
        if cmd == "dialog":  # v2.38
            await self.on_graph_hit(row, True)  # v2.38
            return  # v2.38
        if cmd == "minicolor":  # v4.83: Mini-Farbtest (F3 / Kontextmenue) wie in der Tabelle; kein graph_lock, der Dialog bleibt offen
            if self.page.state["ws"] is not None and not self.page.state["busy"] and row is not None and int(row) >= self.page.editing.first_data_row0():  # v4.83  # v1.01
                await self.page.editing.mini_color_cells([(int(row), int(M25.Config__Col) - 1)])  # v4.83  # v1.01
            return  # v4.83
        async with self.graph_lock:  # v2.38
            ws_ = self.page.state["ws"]  # v2.38
            if ws_ is None or not await self.wait_not_busy():  # v2.38
                return  # v2.38
            model = self.graph_state.get("model") or {"chains": [], "other": []}  # v2.38
            if cmd == "undo":                                # Strg+Z in der Anlagenansicht  # v2.45
                await self.layout_undo(ws_)  # v2.45
                return  # v2.45
            if cmd in ("place_many", "align"):               # mehrere Kaestchen gemeinsam verschoben oder ausgerichtet (nur Positionen)  # v2.45
                from headless import headless_graph_layout as GL  # v2.45
                layout = self.graph_layout_of(ws_)  # v2.45
                cache = self.graph_state.setdefault("pos", {}).setdefault(ws_.Name, {})  # v2.45
                by_row = {n["row"]: n for n in GL.model_nodes(model)}  # v2.45
                t_ = target or {}  # v2.45
                if cmd == "place_many":  # v2.45
                    moves = {}  # v2.45
                    for it in (t_.get("items") or []):  # v2.45
                        try:  # v2.45
                            r_, x_, y_ = int(it["row"]), float(it["x"]), float(it["y"])  # v2.45
                        except (KeyError, TypeError, ValueError):  # v2.45
                            continue  # v2.45
                        if r_ in by_row:  # v2.45
                            moves[by_row[r_]["id"]] = GL.snap_pos(x_, y_, layout)  # v2.45
                    if not moves:  # v2.45
                        return  # v2.45
                    self.lundo_push(ws_, tr("Verschieben von {n} Kästchen", n=len(moves)))  # v2.45
                else:  # v2.45
                    ids = [by_row[r_]["id"] for r_ in (t_.get("rows") or []) if isinstance(r_, int) and r_ in by_row]  # v2.45
                    moves = GL.align_positions(cache, ids, str(t_.get("mode", "")), layout)  # v2.45
                    if len(ids) < 2 or not moves or all(cache.get(i_) == moves[i_] for i_ in moves):  # v2.45
                        return  # v2.45
                    self.lundo_push(ws_, tr("Ausrichten von {n} Kästchen", n=len(ids)))  # v2.45
                cache.update(moves)  # v2.45
                layout["nodes"] = GL.collect_positions(cache, model)  # v2.45
                self.layout_changed(ws_)  # v2.45
                self.refresh_graph(ws_, True)  # v2.45
                return  # v2.45
            node = headless_graph.find_node(model, row)  # v2.38
            if node is None:  # v2.38
                return  # v2.38
            if cmd == "place":                               # Anlagenansicht: Kaestchen frei auf dem Bild verschoben (nur die Position, die Tabelle bleibt)  # v2.40
                from headless import headless_graph_layout as GL  # v2.40
                try:  # v2.40
                    x, y = float((target or {})["x"]), float((target or {})["y"])  # v2.40
                except (KeyError, TypeError, ValueError):  # v2.40
                    return  # v2.40
                layout = self.graph_layout_of(ws_)  # v2.40
                cache = self.graph_state.setdefault("pos", {}).setdefault(ws_.Name, {})  # v2.40
                self.lundo_push(ws_, tr("Verschieben von „{name}“", name=node.get("label") or node.get("makro") or ""))  # v2.45
                new_pos = GL.snap_pos(x, y, layout)  # v2.45
                cache[node["id"]] = new_pos  # v2.45
                layout["nodes"] = GL.collect_positions(cache, model)  # v2.40
                self.layout_changed(ws_)  # v2.40
                if round(new_pos[0]) != round(x) or round(new_pos[1]) != round(y):  # v2.45
                    self.refresh_graph(ws_, True)                 # Raster oder Rand: das Kaestchen springt an die endgueltige Stelle  # v2.45
                else:  # v2.45
                    self.plant_controls(ws_)                      # nur der Knopf Rueckgaengig  # v2.45
                return  # v2.40
            if cmd == "move_mixed":                          # markierte Kaestchen aus verschiedenen Ketten: nicht gezogen, nur eine Meldung  # v2.60
                ui.notify(tr("Die markierten Kästchen liegen in verschiedenen Ketten und lassen sich nicht gemeinsam verschieben."), type="warning")  # v2.60
                return  # v2.60
            rows_move = [r_ for r_ in ((target or {}).get("rows") or []) if isinstance(r_, int)] if cmd == "move" else []  # v2.60
            if cmd == "move" and len(rows_move) > 1:         # mehrere markierte Kaestchen einer Kette gemeinsam verschieben  # v2.60
                plan, why = graph_ops.plan_move_many(model, rows_move, target or {})  # v2.60
                if plan is None:  # v2.60
                    if why == "gemischt":  # v2.60
                        ui.notify(tr("Die markierten Kästchen liegen in verschiedenen Ketten und lassen sich nicht gemeinsam verschieben."), type="warning")  # v2.60
                    elif why == "kette":  # v3.21
                        ui.notify(self.KETTE_TEXT(), type="warning")  # v3.21
                    return  # v2.60
                try:  # v2.60
                    snap_g = await self.page.run_in_worker(lambda: self.page.editing.sheet_snapshot(ws_))  # v6.12  # v1.01
                    await self.page.run_in_worker(lambda: graph_ops.move_many(ws_, plan, lambda: headless_graph.build_model(ws_, all_rows=self.graph_all_rows(ws_))))  # v3.21
                    await self.page.run_in_worker(lambda: self.page.editing.sheet_record(ws_, snap_g, tr("Zeilen verschoben")))  # v6.12  # v1.01
                except Exception as ex:                      # noqa: BLE001  # v2.60
                    logger.exception("Zeilen nicht verschoben")  # v2.60
                    ui.notify(tr('Fehler beim Verschieben: {ex}', ex=ex), type="negative")  # v2.60
                    self.page.table.show(ws_)  # v2.60  # v1.02
                    return  # v2.60
                self.page.table.show(ws_)  # v2.60  # v1.02
                first_node = next((n for c in (self.graph_state.get("model") or {}).get("chains", []) for n in c["nodes"] if n["id"] == plan["ids"][0]), None)  # v2.60
                if first_node is not None and self.page.state["ws"] is ws_:  # v2.60
                    self.select_row(ws_, first_node["row"])  # v2.60
                    self.graph_follow(first_node["row"])  # v2.60
                return  # v2.60
            if cmd in ("up", "down"):  # v2.38
                target = graph_ops.neighbour_target(model, row, cmd)  # v2.38
                if target is None:  # v2.38
                    return                                   # am Rand der Kette  # v2.38
                cmd = "move"  # v2.38
            if cmd == "move":  # v2.38
                move_to, why = graph_ops.plan_move_ex(model, row, target or {})  # v3.21
                if move_to is None:  # v2.38
                    if why == "kette":  # v3.21: in 'Alle Zeilen' wuerde eine Zeile in eine andere Kette wechseln
                        ui.notify(self.KETTE_TEXT(), type="warning")  # v3.21
                    return                                   # nichts zu tun oder nicht erlaubt (andere Kette): die Grafik laesst es gar nicht zu  # v2.38
                try:  # v2.38
                    snap_g = await self.page.run_in_worker(lambda: self.page.editing.sheet_snapshot(ws_))  # v6.12  # v1.01
                    await self.page.run_in_worker(lambda: graph_ops.move_row(ws_, row, move_to))  # v2.38
                    await self.page.run_in_worker(lambda: self.page.editing.sheet_record(ws_, snap_g, tr("Zeilen verschoben")))  # v6.12  # v1.01
                except Exception as ex:                      # noqa: BLE001  # v2.38
                    logger.exception("Zeile nicht verschoben")  # v2.38
                    ui.notify(tr('Fehler beim Verschieben: {ex}', ex=ex), type="negative")  # v2.38
                    self.page.table.show(ws_)  # v2.38  # v1.02
                    return  # v2.38
                self.page.table.show(ws_)  # v2.38  # v1.02
                new_node = next((n for c in (self.graph_state.get("model") or {}).get("chains", []) for n in c["nodes"] if n["id"] == node["id"]), None)  # v2.38
                if new_node is not None and self.page.state["ws"] is ws_:  # v2.38
                    self.select_row(ws_, new_node["row"])  # v2.38
                    self.graph_follow(new_node["row"])  # v2.38
            elif cmd == "delete":  # v2.38
                rows_ = [r_ for r_ in ((target or {}).get("rows") or []) if isinstance(r_, int) and headless_graph.find_node(model, r_) is not None]  # v2.45
                if len(rows_) < 2:  # v2.45
                    rows_ = [row]  # v2.45
                if not await self.confirm_delete(row, node.get("label") or node.get("makro") or "", count=len(rows_)):  # v2.45
                    return  # v2.38
                try:  # v2.38
                    snap_g = await self.page.run_in_worker(lambda: self.page.editing.sheet_snapshot(ws_))  # v6.12  # v1.01
                    await self.page.run_in_worker(lambda: [graph_ops.delete_row(ws_, r_) for r_ in sorted(rows_, reverse=True)])             # von unten nach oben: die Zeilennummern darueber bleiben gueltig  # v2.45
                except Exception as ex:                      # noqa: BLE001  # v2.38
                    logger.exception("Zeile nicht geloescht")  # v2.38
                    ui.notify(tr('Fehler beim Löschen: {ex}', ex=ex), type="negative")  # v2.38
                else:  # v6.12
                    await self.page.run_in_worker(lambda: self.page.editing.sheet_record(ws_, snap_g, tr("Zeilen gelöscht")))  # v6.12  # v1.01
                self.page.table.show(ws_)  # v2.38  # v1.02

    def on_anchor(self, e):
        """Ankerzeile aus dem Browser (beim Klick/Tastendruck in der Tabelle): erste sichtbare Zeile und Versatz"""
        a = e.args if isinstance(e.args, dict) else {}
        try:
            self.page.state["anchor"] = {"idx": int(a["idx"]), "off": float(a.get("off", 0) or 0), "sheet": str(a.get("sheet", "")),
                               "mono": time.monotonic()}
        except (KeyError, TypeError, ValueError):
            self.page.state["anchor"] = None

    def graph_view_for(self, ws) -> str:  # v2.29
        """Ansicht des Blatts: die gewaehlte, sonst die Standardansicht aus den Programm Einstellungen; Blaetter ohne Daten: Tabelle"""  # v2.29
        import proggen.M28_Diverse as M28
        try:  # v2.29
            if not M28.Is_Data_Sheet(ws):  # v2.29
                return "Tabelle"  # v2.29
        except Exception:                                  # noqa: BLE001  # v2.29
            return "Tabelle"  # v2.29
        return self.graph_state["view"].get(ws.Name) or web_graph.normalize_view(self.page.ctrl.getConfigData(web_graph.CONFIG_KEY))  # v2.29

    def selected_row(self, ws):  # v2.29
        try:  # v2.29
            sh = ws.tksheet  # v2.29
            cur = sh.get_currently_selected()  # v2.29
            return int(sh.displayed_row_to_data(cur.row)) if cur is not None and cur.row is not None else None  # v2.29
        except Exception:                                  # noqa: BLE001  # v2.29
            return None  # v2.29

    def graph_follow(self, r):  # v2.30
        """Knoten der Zeile r (0-basiert) in der Grafik markieren, wenn die Grafik sichtbar ist"""  # v2.30
        try:  # v2.30
            ws_ = self.page.state["ws"]  # v2.30
            if ws_ is not None and web_graph.show_graph(self.graph_view_for(ws_)):  # v2.30
                self.graph_panel.select(int(r))  # v2.30
        except Exception:                                  # noqa: BLE001  # v2.30
            logger.debug("Auswahl in der Grafik nicht gesetzt", exc_info=True)  # v2.30

    def apply_graph_view(self, ws):  # v2.29
        """Umschalter und die beiden Flaechen (Grafik oben, Tabelle unten) an die Ansicht des Blatts anpassen"""  # v2.29
        import proggen.M28_Diverse as M28
        view = self.graph_view_for(ws)  # v2.29
        try:  # v2.29
            data_sheet = bool(M28.Is_Data_Sheet(ws))  # v2.29
        except Exception:                                  # noqa: BLE001  # v2.29
            data_sheet = False  # v2.29
        self.page.view_toggle.set_visibility(data_sheet)  # v2.29
        self.page.find_row.set_visibility(data_sheet)  # v3.28
        if self.page.view_toggle.value != view:  # v2.29
            self.graph_state["guard"] = True  # v2.29
            try:  # v2.29
                self.page.view_toggle.set_value(view)  # v2.29
            finally:  # v2.29
                self.graph_state["guard"] = False  # v2.29
        self.page.grid_wrap.set_visibility(web_graph.show_table(view))  # v2.29
        self.graph_panel.set_visible(web_graph.show_graph(view), both=web_graph.show_graph(view) and web_graph.show_table(view))     # Beides: Trennlinie zwischen Grafik und Tabelle  # v2.60

    def graph_layout_of(self, ws):  # v2.40
        """Layout der Anlagenansicht des Blatts (Modus, Bild, Positionen); wird mit der Arbeitsmappe gesichert"""  # v2.40
        from headless import headless_graph_layout as GL  # v2.40
        return GL.get_layout(ws)  # v2.40

    def graph_all_rows(self, ws):  # v3.21
        """Gilt 'Alle Zeilen' fuer dieses Blatt? Nur in der Ansicht Ketten (die Anlage zeigt die Zeilen frei auf dem Bild)"""  # v3.21
        layout = self.graph_layout_of(ws)  # v3.21
        return bool(layout.get("all_rows")) and layout["mode"] == "chains"  # v3.21

    def layout_changed(self, ws):  # v2.40
        ws.view_layout_ver = getattr(ws, "view_layout_ver", 0) + 1            # fuer die automatische Sicherung (workbook_signature)  # v2.40

    def plant_data_for(self, ws, model):  # v2.40
        """Daten der Anlagenansicht: gespeicherte Positionen an die Zeilen binden, fehlende automatisch setzen, das Layout des Blatts auf dem Stand der Tabelle halten"""  # v2.40
        from headless import headless_graph_layout as GL  # v2.40
        layout = GL.get_layout(ws)  # v2.40
        if layout["mode"] != "plant":  # v2.40
            return None  # v2.40
        cache = self.graph_state.setdefault("pos", {})  # v2.40
        pos = cache.get(ws.Name)  # v2.40
        if pos is None:  # v2.40
            pos = GL.bind_positions(layout, model)  # v2.40
        full = GL.auto_place(model, pos, layout)  # v2.40
        cache[ws.Name] = full  # v2.40
        saved = GL.collect_positions(full, model)  # v2.40
        if saved != layout["nodes"]:  # v2.40
            layout["nodes"] = saved  # v2.40
            self.layout_changed(ws)  # v2.40
        return web_graph.plant_data(layout, full, model)  # v2.40

    async def ask_upload(self, title, accept):  # v2.40
        """Dialog zum Hochladen einer Datei (Bild, Anlagenansicht); Rueckgabe (Name, Bytes) oder None"""  # v2.40
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):  # v2.40
            ui.label(title).classes("text-h6")  # v2.40

            async def on_up(e):  # v2.40
                name, data = await web_dialogs._read_upload(e)  # v2.40
                dlg.submit((name, bytes(data) if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8")))  # v2.40
            ui.upload(on_upload=on_up, auto_upload=True, max_files=1, label=tr("Datei hierher ziehen oder zum Auswählen klicken")).classes("w-full").props(f'accept="{accept}"')  # v2.40
            with ui.row().classes("justify-end w-full"):  # v2.40
                ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(None)).props("flat")  # v2.40
        dlg.open()  # v2.40
        answer = await dlg  # v2.40
        web_dialogs.safe_delete(dlg)  # v2.40
        return answer  # v2.40

    def plant_controls(self, ws):  # v2.45
        """Kopfzeile der Anlagenansicht: Ansicht, Bild, Groesse, Raster und die letzte rueckgaengig zu machende Aenderung"""  # v2.45
        layout = self.graph_layout_of(ws)  # v2.45
        self.graph_panel.set_plant_controls(layout["mode"], bool(layout["image"]), layout["size"] if layout["mode"] == "plant" else layout["chain_size"], layout["snap"], self.lundo_label(ws), layout["all_rows"], layout["vt"], layout["vt_side"])  # v3.21  # v3.46

    def lundo_stack(self, ws):  # v2.45
        """Journal fuer Rueckgaengig: nur Positionen, Ausrichten und Groesse der Anlagenansicht (je Blatt), keine Aenderungen an der Tabelle"""  # v2.45
        return self.graph_state.setdefault("lundo", {}).setdefault(ws.Name, [])  # v2.45

    def lundo_push(self, ws, label):  # v2.45
        """Den Stand VOR einer Aenderung merken (alle Positionen und die Groesse; sie sind klein), hoechstens 30 Schritte"""  # v2.45
        stack = self.lundo_stack(ws)  # v2.45
        stack.append({"label": label, "size": self.graph_layout_of(ws)["size"], "chain_size": self.graph_layout_of(ws)["chain_size"], "pos": dict(self.graph_state.setdefault("pos", {}).get(ws.Name) or {})})  # v2.60
        del stack[:-30]  # v2.45

    def lundo_label(self, ws):  # v2.45
        stack = self.lundo_stack(ws)  # v2.45
        return stack[-1]["label"] if stack else None  # v2.45

    async def layout_undo(self, ws_):  # v2.45
        """Knopf Rueckgaengig oder Strg+Z in der Anlagenansicht: Positionen und Groesse auf den Stand vor der letzten Aenderung"""  # v2.45
        stack = self.lundo_stack(ws_)  # v2.45
        if not stack:  # v2.45
            ui.notify(tr("Es gibt nichts rückgängig zu machen."), type="info")  # v2.45
            return  # v2.45
        entry = stack.pop()  # v2.45
        layout = self.graph_layout_of(ws_)  # v2.45
        layout["size"] = entry["size"]  # v2.45
        layout["chain_size"] = entry.get("chain_size", layout["chain_size"])  # v2.60
        self.graph_state.setdefault("pos", {})[ws_.Name] = dict(entry["pos"])  # v2.45
        self.layout_changed(ws_)  # v2.45
        self.refresh_graph(ws_, True)  # v2.45
        ui.notify(tr("Rückgängig: {aktion}", aktion=entry["label"]), type="positive")  # v2.45

    async def on_graph_image(self, args):  # v2.47
        """Ein Hintergrundbild wurde im Browser gewaehlt, dort verkleinert und hochgeladen (web_graph.UPLOAD_ROUTE): args {token, name} oder {error, name}.
        Pillow braucht es dafuer nicht (es gibt es nicht fuer alle Systeme)."""
        from headless import headless_graph_layout as GL  # v2.47
        ws_ = self.page.state["ws"]  # v2.47
        if ws_ is None:  # v2.47
            return  # v2.47
        err = args.get("error")  # v2.47
        if err:  # v2.47
            texts = {"too_big": tr("Das Bild ist zu groß (mehr als 15 MB)."), "empty": tr("Die Datei ist leer."), "network": tr("Das Bild konnte nicht zum Programm übertragen werden.")}  # v2.47
            ui.notify(texts.get(err) or (err if " " in str(err) else tr("Die Datei ist kein Bild, das das Programm lesen kann (PNG, JPG, GIF oder WebP).")), type="negative")  # v2.47
            return  # v2.47
        image = web_graph.take_pending_image(args.get("token"))  # v2.47
        if image is None:  # v2.47
            ui.notify(tr("Das Bild konnte nicht zum Programm übertragen werden."), type="negative")  # v2.47
            return  # v2.47
        layout = GL.get_layout(ws_)  # v2.47
        layout["image"], layout["mode"] = image, "plant"  # v2.47
        pos = self.graph_state.setdefault("pos", {}).get(ws_.Name) or {}  # v2.47
        self.graph_state["pos"][ws_.Name] = {k: GL.clamp(x, y, layout) for k, (x, y) in pos.items()}     # innerhalb der neuen Flaeche halten  # v2.47
        self.layout_changed(ws_)  # v2.47
        self.refresh_graph(ws_, True)  # v2.47
        ui.notify(tr("Bild geladen: {name}", name=args.get("name") or ""), type="positive")  # v2.47

    async def on_graph_layout(self, action, value=None):  # v2.40
        """Kopfzeile der Grafik: Ansicht Ketten oder Anlage, Bild laden, Bild entfernen"""  # v2.40
        from headless import headless_graph_layout as GL  # v2.40
        ws_ = self.page.state["ws"]  # v2.40
        if ws_ is None:  # v2.40
            return  # v2.40
        layout = GL.get_layout(ws_)  # v2.40
        if action == "mode":  # v2.40
            if value in GL.MODES and value != layout["mode"]:  # v2.40
                layout["mode"] = value  # v2.40
                self.layout_changed(ws_)  # v2.40
                self.refresh_graph(ws_, True)  # v2.40
        elif action == "size":                               # Schieber in der Kopfzeile: Groesse der Kaestchen  # v2.45
            if isinstance(value, (list, tuple)) and value:  # v2.45
                value = value[0]  # v2.45
            if layout["mode"] == "chains":                    # Ansicht Ketten: eigene Groesse der Kaestchen (je Blatt), getrennt von der Anlage  # v2.60
                chain_size = GL.clamp_chain_size(value)  # v2.60
                if chain_size != layout["chain_size"]:  # v2.60
                    self.lundo_push(ws_, tr("Größe der Kästchen ändern"))  # v2.60
                    layout["chain_size"] = chain_size  # v2.60
                    self.layout_changed(ws_)  # v2.60
                    self.refresh_graph(ws_, True)  # v2.60
                return  # v2.60
            size = GL.clamp_size(value)  # v2.45
            if size != layout["size"]:  # v2.45
                self.lundo_push(ws_, tr("Größe der Kästchen ändern"))  # v2.45
                layout["size"] = size  # v2.45
                cache = self.graph_state.setdefault("pos", {}).get(ws_.Name)  # v2.45
                if cache:  # v2.45
                    self.graph_state["pos"][ws_.Name] = {k: GL.clamp(x, y, layout) for k, (x, y) in cache.items()}  # v2.45
                self.layout_changed(ws_)  # v2.45
                self.refresh_graph(ws_, True)  # v2.45
        elif action == "snap":                               # Raster: Positionen rasten beim Loslassen ein (halbe Kaestchengroesse)  # v2.45
            layout["snap"] = bool(value)  # v2.45
            self.layout_changed(ws_)  # v2.45
        elif action == "all_rows":                           # Ansicht Ketten: alle aktiven Zeilen zeigen, auch die ohne LEDs (je Blatt, mit der Arbeitsmappe gesichert)  # v3.21
            if bool(value) != layout["all_rows"]:  # v3.21
                layout["all_rows"] = bool(value)  # v3.21
                self.layout_changed(ws_)  # v3.21
                self.refresh_graph(ws_, True)  # v3.21
        elif action in ("vt", "vt_side"):                    # Verteiler zeigen / Stecker nebeneinander (je Blatt, mit der Arbeitsmappe gesichert)  # v3.46
            if bool(value) != layout[action]:  # v3.46
                layout[action] = bool(value)  # v3.46
                self.layout_changed(ws_)  # v3.46
                self.plant_controls(ws_)  # v3.46: Schalter Stecker nebeneinander nur mit Verteiler
                self.refresh_graph(ws_, True)  # v3.46
        elif action == "undo":  # v2.45
            await self.layout_undo(ws_)  # v2.45
        elif action == "image_remove":  # v2.40
            layout["image"] = None  # v2.40
            self.layout_changed(ws_)  # v2.40
            self.refresh_graph(ws_, True)  # v2.40
        elif action == "image_load":  # v2.40
            got = await self.ask_upload(tr("Hintergrundbild laden"), "image/png,image/jpeg,image/gif,image/webp,.png,.jpg,.jpeg,.gif,.webp")  # v2.40
            if got is None:  # v2.40
                return  # v2.40
            try:  # v2.40
                image = await run.io_bound(GL.process_image, got[1])               # verkleinern kann bei grossen Bildern dauern  # v2.40
            except ValueError as ex:  # v2.40
                ui.notify(tr(str(ex)), type="negative")  # v2.40
                return  # v2.40
            layout["image"], layout["mode"] = image, "plant"  # v2.40
            pos = self.graph_state.setdefault("pos", {}).get(ws_.Name) or {}  # v2.40
            self.graph_state["pos"][ws_.Name] = {k: GL.clamp(x, y, layout) for k, (x, y) in pos.items()}     # innerhalb der neuen Flaeche halten  # v2.40
            self.layout_changed(ws_)  # v2.40
            self.refresh_graph(ws_, True)  # v2.40
            ui.notify(tr("Bild geladen: {name}", name=got[0]), type="positive")  # v2.40

    async def layout_export(self):  # v2.40
        """Menue Datei: die Anlagenansicht (Bild und Positionen) als Datei .MLL_view herunterladen"""  # v2.40
        import proggen.M28_Diverse as M28
        from headless import headless_graph_layout as GL, headless_tempdir  # v1.03
        ws_ = self.page.state["ws"]  # v2.40
        if ws_ is None or not M28.Is_Data_Sheet(ws_):  # v2.40
            ui.notify(tr("Bitte zuerst ein Datenblatt wählen."), type="warning")  # v2.40
            return  # v2.40
        layout = GL.get_layout(ws_)  # v2.40
        if not layout["image"] and not layout["nodes"]:  # v2.40
            ui.notify(tr("Es gibt noch keine Anlagenansicht (Bild oder Positionen) zum Speichern."), type="warning")  # v2.40
            return  # v2.40
        name = f"{ws_.Name}.MLL_view"  # v2.40
        path = os.path.join(headless_tempdir.new_folder("mll_view_"), name)  # v1.03
        with open(path, "w", encoding="utf-8") as fh:  # v2.40
            fh.write(GL.export_json(layout))  # v2.40
        self.page.offer_download(path, name)  # v2.40

    async def layout_import(self):  # v2.40
        """Menue Datei: eine Anlagenansicht (.MLL_view) laden: ersetzt Bild und Positionen des aktuellen Blatts"""  # v2.40
        import proggen.M28_Diverse as M28
        from headless import headless_graph_layout as GL  # v2.40
        ws_ = self.page.state["ws"]  # v2.40
        if ws_ is None or not M28.Is_Data_Sheet(ws_):  # v2.40
            ui.notify(tr("Bitte zuerst ein Datenblatt wählen."), type="warning")  # v2.40
            return  # v2.40
        got = await self.ask_upload(tr("Anlagenansicht laden"), ".MLL_view,.json")  # v2.40
        if got is None:  # v2.40
            return  # v2.40
        try:  # v2.40
            layout = GL.import_json(got[1].decode("utf-8", errors="replace"))  # v2.40
        except ValueError as ex:  # v2.40
            ui.notify(tr(str(ex)), type="negative")  # v2.40
            return  # v2.40
        ws_.view_layout = layout  # v2.40
        self.graph_state.setdefault("pos", {})[ws_.Name] = None                       # die Positionen werden an die Zeilen dieses Blatts gebunden  # v2.40
        self.graph_state["view"][ws_.Name] = "Grafik"  # v2.40
        self.layout_changed(ws_)  # v2.40
        self.apply_graph_view(ws_)  # v2.40
        self.refresh_graph(ws_, True)  # v2.40
        ui.notify(tr("Anlagenansicht geladen: {name}", name=got[0]), type="positive")  # v2.40

    def refresh_graph(self, ws, force=False):  # v2.29
        """Ketten neu berechnen und zeichnen (nur wenn die Grafik sichtbar ist und sich das Blatt geaendert hat)"""  # v2.29
        import proggen.M09_Language as M09
        if not web_graph.show_graph(self.graph_view_for(ws)):  # v2.29
            return  # v2.29
        key = (ws.Name, ws.tksheet.version)  # v2.29
        if not force and self.graph_state["key"] == key:  # v2.29
            return  # v2.29
        from headless import headless_graph  # v2.29
        model = headless_graph.build_model(ws, self.page.collect_icons(ws), M09.Get_Display_Cells(ws), icon_large=self.page.icon_large_url, tests=self.page.graph_test_buttons(ws), all_rows=self.graph_all_rows(ws))  # v3.21
        self.graph_state["key"] = key  # v2.29
        self.graph_state["model"] = model                       # fuer die Operationen (Makro anhaengen)  # v2.32
        layout = self.graph_layout_of(ws)  # v2.40
        self.plant_controls(ws)  # v2.45
        model["vt_on"], model["vt_side"] = bool(layout.get("vt", True)), bool(layout.get("vt_side", True))  # v3.46
        self.graph_panel.update(model, self.selected_row(ws), self.plant_data_for(ws, model), layout["chain_size"])  # v2.60
        if self.tree_state["items"] is None and not self.tree_state["loading"]:  # v2.32
            self.tree_state["loading"] = True  # v2.32
            try:  # v2.32
                asyncio.ensure_future(self.load_tree())  # v2.32
            except RuntimeError:                           # noqa: BLE001  keine laufende Ereignisschleife: beim naechsten Mal  # v2.32
                self.tree_state["loading"] = False  # v2.32

    def set_view(self, value):  # v2.29
        import proggen.M28_Diverse as M28
        if self.graph_state["guard"]:  # v2.29
            return  # v2.29
        ws = self.page.state["ws"]  # v2.29
        try:  # v2.29
            if ws is None or not M28.Is_Data_Sheet(ws):  # v2.29
                return  # v2.29
        except Exception:                                  # noqa: BLE001  # v2.29
            return  # v2.29
        self.graph_state["view"][ws.Name] = web_graph.normalize_view(value)  # v2.29
        self.graph_state["key"] = None  # v2.29
        self.apply_graph_view(ws)  # v2.29
        self.refresh_graph(ws, True)  # v2.29
