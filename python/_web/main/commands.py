# Datei-Version: 1.02 (2026-12-26) - commands.py
# ----------------------------------------------------------------------------------------------
# Name:           commands.py
# Path:           _web/main/commands.py
# Version:        1.02
# Last Update:    2026-12-26
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-26  Issue 333: Diagnose nach 25 s über web_logging.start_hang_dump statt faulthandler.dump_traceback_later (stürzte ab, weil der C-Thread die Aufrufe ohne GIL las). Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.75 (Issue 234): Version der MobaLedLib ueber den Bereich Update. Zeile mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.74, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Befehle: einen Befehl der Werkzeugleiste oder des Menues ausfuehren (run_command), mit Rueckgaengig fuer Zeilenbefehle,
Meldung bei Fehlern und Diagnose, wenn er haengt.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import cProfile
import inspect
import io
import logging
import os
import pstats
import time

from nicegui import ui

import userdata
from _web import web_log as web_log_titles
from _web import web_logging  # v1.02
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Commands:
    """Befehle der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.F00_insert = None                  # Zeilen einfuegen, loeschen, duplizieren und Optionen: werden in run_command erkannt (build)
        self.F00_delete = None
        self.F00_copy = None
        self.F00_options = None
        self.row_command_labels = {}            # Zeilenbefehle mit Rueckgaengig: Funktion -> Name im Verlauf (build)

    def build(self):
        """Befehle, die run_command erkennt (erst hier: nach dem Laden der Excel-Schicht)"""
        import proggen.F00_mainbuttons as F00_insert_mod  # v4.85
        self.F00_insert = F00_insert_mod.Insert_Button_Click  # v4.85: wird in run_command erkannt
        self.F00_delete = F00_insert_mod.Del_Button_Click  # v4.86
        self.F00_copy = F00_insert_mod.Copy_Button_Click  # v4.87
        self.F00_options = F00_insert_mod.Options_Button_Click  # v4.91
        F00_clear = F00_insert_mod.ClearSheet_Button_Click  # v6.12
        self.row_command_labels = {self.F00_insert: "Zeilen eingefügt", self.F00_delete: "Zeilen gelöscht", self.F00_copy: "Zeilen dupliziert", F00_clear: "Tabelle gelöscht"}  # v6.12: Zeilenbefehle mit Rueckgaengig

    def hang_watch_start(self, label):  # v4.30
        """Diagnose: steht der Vorgang nach 25 s noch, schreibt faulthandler den Stand aller Threads an hang_dump.txt im Datenordner."""
        try:
            # import faulthandler  # v1.02 (entfallen)
            path = os.path.join(userdata.data_dir(), "hang_dump.txt")
            if os.path.isfile(path) and os.path.getsize(path) > 1000000:
                os.remove(path)
            # dump = open(path, "a", encoding="utf-8")  # v1.02 (entfallen)
            header = "\n===== %s: Befehl '%s' (nach 25 s noch aktiv) =====\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), label)  # v1.02
            # dump.flush()  # v1.02 (entfallen)
            # faulthandler.dump_traceback_later(25, repeat=False, file=dump)  # v1.02 (entfallen)
            # return dump  # v1.02 (entfallen)
            return web_logging.start_hang_dump(path, header, append=True)  # v1.02
        except Exception:  # noqa: BLE001
            logger.debug("hang_dump.txt nicht angelegt", exc_info=True)
            return None

    def hang_watch_stop(self, dump):  # v4.30
        try:
            # import faulthandler  # v1.02 (entfallen)
            # faulthandler.cancel_dump_traceback_later()  # v1.02 (entfallen)
            # if dump is not None:  # v1.02 (entfallen)
            #     dump.close()  # v1.02 (entfallen)
            web_logging.stop_hang_dump(dump)  # v1.02
        except Exception:  # noqa: BLE001
            pass

    def after_row_command(self, ws, first_new0, count: int) -> None:  # v6.13
        """Nach Zeilen loeschen und Zeilen duplizieren (Werkzeugleiste): Start LedNr aller Zeilen neu berechnen; bei Duplizieren (first_new0 = erste Kopie, 0-basiert)
        die Testtasten der Kopien anlegen. Bisher blieben die alten LED-Nummern stehen, und die Kopie hatte keine Testtaste."""  # v6.13
        import proggen.M20_PageEvents_a_Functions as M20
        import proggen.M25_Columns as M25
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        if not M28.Is_Data_Sheet(ws):  # v6.13
            return  # v6.13
        old_events = X02.Application.EnableEvents  # v6.13
        X02.Application.EnableEvents = False  # v6.13
        try:  # v6.13
            ws.Activate()  # v6.13
            M25.Make_sure_that_Col_Variables_match(ws)  # v6.13
            if first_new0 is not None:  # v6.13
                for row in range(int(first_new0) + 1, int(first_new0) + 1 + int(count)):  # v6.13
                    start = X02.Cells(row, M25.Start_V_Col)  # v6.13
                    if start != "":  # v6.13
                        M20.Update_TestButtons(row, X02.val(start))  # v6.13
                    else:  # v6.13
                        M20.Update_TestButtons(row)  # v6.13
            M20.Update_Start_LedNr()  # v6.13
            self.page.sync_shapes(ws)  # v6.13
        except Exception:                          # noqa: BLE001  # v6.13
            logger.exception("Start LedNr/Testtasten nach dem Zeilenbefehl nicht aktualisiert")  # v6.13
        finally:  # v6.13
            X02.Application.EnableEvents = old_events  # v6.13

    def run_command(self, func, label, live=True):
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        async def handler():
            if self.page.state["busy"]:
                ui.notify("Es laeuft noch ein Vorgang - bitte warten.", type="warning")
                return
            self.page.state["live"] = live
            weblog = getattr(self.page.ctrl, "weblog", None)
            if weblog is not None:
                weblog.last_result = None              # Ergebnis des Log-Fensters fuer diesen Befehl neu bestimmen
                weblog.set_title(web_log_titles.DEFAULT_TITLE)    # Installationen setzen ihren eigenen Titel (execute_shell_cmd)
            ws = self.page.state["ws"]
            sh = ws.tksheet
            insert_at = None  # v4.85
            copy_count = 1  # v6.13
            if func is self.F00_insert or func is self.F00_delete or func is self.F00_copy:  # v4.85: Zeile einfuegen: die eingefuegte Zeile soll danach markiert sein  # v4.86: auch Zeilen loeschen (die Zeile an dieser Stelle, damit mehrfaches Loeschen geht)
                try:  # v4.85
                    sel_rows_ = sorted(sh.get_selected_rows(get_cells_as_rows=True))  # v4.85
                    insert_at = min(int(sh.displayed_row_to_data(x)) for x in sel_rows_) if sel_rows_ else self.page.graphics.selected_row(ws)  # v4.85  # v6.71
                    if func is self.F00_copy and insert_at is not None:  # v4.87: die Kopie steht unter den markierten Zeilen: die erste kopierte Zeile markieren
                        insert_at += max(len(sel_rows_), 1)  # v4.87
                        copy_count = max(len(sel_rows_), 1)  # v6.13: Anzahl der Kopien (Testtasten anlegen)
                except Exception:                  # noqa: BLE001  # v4.85
                    insert_at = self.page.graphics.selected_row(ws)  # v4.85  # v6.71
            if func is self.F00_insert or func is self.F00_delete or func is self.F00_copy:  # v5.50 (Issue 77): die Zeilen 1 und 2 der Datenblaetter sind geschuetzt
                try:  # v5.50
                    sel_all_ = [int(sh.displayed_row_to_data(x)) for x in sh.get_selected_rows(get_cells_as_rows=True)]  # v5.50
                    protected_ = M28.Is_Data_Sheet(ws) and (not sel_all_ or min(sel_all_) < self.page.editing.first_data_row0())  # v5.50: ohne Auswahl und in den Kopfzeilen  # v6.73
                except Exception:                  # noqa: BLE001  # v5.50
                    protected_ = False  # v5.50
                if protected_:  # v5.50
                    ui.notify(tr("Die Zeilen 1 und 2 sind geschützt und können nicht eingefügt, gelöscht oder kopiert werden. Bitte zuerst eine Zeile ab Zeile 3 markieren."), type="warning")  # v5.50
                    return  # v5.50
            logger.info("Befehl '%s' auf Blatt %s: Auswahl Zeilen=%s Zellen=%s aktuell=%s", label, ws.Name,
                        sorted(sh.get_selected_rows()), sorted(sh.get_selected_cells()),
                        sh.get_currently_selected())

            row_snap: dict = {}  # v6.12

            def work():
                ws.Activate()
                try:
                    self.page.sync_shapes(ws)                # Bindung und Positionen vor dem Befehl auf den aktuellen Stand
                except Exception:                  # noqa: BLE001
                    logger.debug("sync_shapes (vorher) fehlgeschlagen", exc_info=True)
                if func in self.row_command_labels:  # v6.12: Stand vor dem Zeilenbefehl (Rueckgaengig)
                    try:  # v6.12
                        row_snap["before"] = self.page.editing.sheet_snapshot(ws)  # v6.12  # v6.73
                    except Exception:              # noqa: BLE001  # v6.12
                        logger.exception("Stand vor dem Befehl nicht gesichert")  # v6.12
                try:
                    ac = X02.ActiveCell()          # setzt die globale Selection aus der aktuellen Auswahl
                    logger.info("Aktive Zelle vor dem Befehl: Zeile=%s Spalte=%s | Selection.Row=%s",
                                ac.Row, ac.Column, getattr(X02.Selection, "Row", None))
                except Exception:                  # noqa: BLE001
                    logger.debug("ActiveCell() vor dem Befehl fehlgeschlagen", exc_info=True)
                profiler = cProfile.Profile() if os.environ.get("MLL_PROFILE") == "1" else None
                if profiler:
                    profiler.enable()
                hang_dump = self.hang_watch_start(label)  # v4.30
                try:
                    if any(p.default is p.empty and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
                           for p in inspect.signature(func).parameters.values()):
                        func(None)              # Tk uebergibt bei manchen Handlern ein Event
                    else:
                        func()
                except SystemExit:              # M30.EndProg() ruft sys.exit(0): darf den Server nicht beenden
                    raise RuntimeError("Das Makro wurde mit EndProg beendet (siehe Meldungen davor)") from None
                finally:
                    self.hang_watch_stop(hang_dump)  # v4.30
                    try:
                        self.page.sync_shapes(ws)         # geaenderte Zeilen -> Shapes nachfuehren, geloeschte Zeilen -> Shapes entfernen
                    except Exception:           # noqa: BLE001
                        logger.debug("sync_shapes (nachher) fehlgeschlagen", exc_info=True)
                    if profiler:                # Fehlersuche: MLL_PROFILE=1 schreibt die teuersten Funktionen ins Log
                        profiler.disable()
                        out = io.StringIO()
                        pstats.Stats(profiler, stream=out).sort_stats("cumulative").print_stats(40)
                        logger.info("PROFIL fuer '%s':\n%s", label, out.getvalue())
            failed = False
            try:
                await self.page.run_in_worker(work)
                if (func is self.F00_delete or func is self.F00_copy) and ws in self.page.wb.sheets:  # v6.13: Start LedNr und Testtasten der Kopien wie nach einer Eingabe
                    await self.page.run_in_worker(lambda: self.after_row_command(ws, insert_at if func is self.F00_copy else None, copy_count))  # v6.13
                if row_snap.get("before") is not None and ws in self.page.wb.sheets:  # v6.12: Seite entfernt (Tabelle loeschen, Ja): kein Schritt
                    await self.page.run_in_worker(lambda: self.page.editing.sheet_record(ws, row_snap["before"], tr(self.row_command_labels[func])))  # v6.12  # v6.73
            except Exception as ex:             # noqa: BLE001
                failed = True
                logger.exception("Befehl '%s' fehlgeschlagen", label)
                ui.notify(tr('{befehl}: Fehler {typ}: {ex}\nEinzelheiten im Protokoll (Hilfe → Logfile anzeigen).', befehl=label.replace(chr(13), ' ').replace(chr(10), ' '), typ=type(ex).__name__, ex=ex), type="negative", multi_line=True, timeout=0, close_button="OK")  # v2.16
            if weblog is not None:
                if failed:
                    weblog.close_later_if_ok(on_error=True)  # Log-Fenster nach Fehlern nach der Einstellung bei Fehler schliessen
                else:
                    weblog.close_later_if_ok()      # Log-Fenster (z. B. Bibliotheken installieren) nach Erfolg nach der Einstellung schliessen
            self.page.selection.dismiss_move_note()
            if getattr(self.page.state["ws"], "Flag_move", False):
                self.page.state["move_note"] = ui.notification("Zeilen verschieben: Bitte die Zielzeile anklicken. Mit Esc abbrechen.",
                                                     type="info", timeout=None, close_button="OK")
            self.page.update.update_lib_version()                       # Version der MobaLedLib neu lesen (zum Beispiel nach der Installation der Bibliotheken)  # v2.02  # v1.01
            # Blattliste kann sich geaendert haben (Neue/Loesche Tabelle)
            self.page.table.load_sheet_dict()
            self.page.table.hook_selection()
            current = X02.ActiveSheet if getattr(X02, "ActiveSheet", None) in self.page.wb.sheets else self.page.state["ws"]
            if (func is self.F00_options or label.replace(chr(10), " ").replace(chr(13), " ").strip() == "Optionen") and ws in self.page.wb.sheets:  # v4.91 (Issue 59): die Optionen (Board wechseln, Erkennen) lassen das Blatt aktiv, das offen war (die Schleife ueber alle Blaetter darf den Reiter nicht umschalten)
                current = ws  # v4.91
                try:  # v4.91
                    ws.Activate()  # v4.91
                except Exception:                  # noqa: BLE001  # v4.91
                    logger.debug("Blatt nach den Optionen nicht aktiviert", exc_info=True)  # v4.91
            if current not in self.page.wb.sheets:
                current = self.page.wb.sheets[0]
            self.page.state["ws"] = current
            self.page.sheet_tabs.rebuild_sheet_tabs()  # v6.71
            self.page.table.show(current)
            if insert_at is not None and not failed and current is ws:  # v4.85: die eingefuegte Zeile als aktuelle Zeile markieren
                try:  # v4.85
                    if func is self.F00_delete:  # v4.86: nach dem Loeschen nicht hinter die letzte Zeile und nicht in den Kopf
                        insert_at = max(min(int(insert_at), len(current.tksheet.data) - 1), self.page.editing.first_data_row0())  # v4.86  # v6.73
                    self.page.graphics.select_row(current, int(insert_at))  # v4.85  # v6.71
                    self.page.graphics.graph_follow(int(insert_at))  # v4.85  # v6.71
                    await self.page.selection.fire_selection_event(current)  # v4.85
                except Exception:                  # noqa: BLE001  # v4.85
                    logger.debug("Eingefuegte Zeile nicht markiert", exc_info=True)  # v4.85
            if await self.page.graphics.offer_extensions():                   # v3.98: eine Datei (zum Beispiel per Laden) benutzt eine ausgeschaltete Erweiterung  # v6.71
                self.page.table.show(current)  # v3.98
        return handler

    async def run_exclusive_job(self, work):  # v6.60: für Zugzielanzeiger und Sicherungsverteiler PRO
        if self.page.state['busy'] or self.page.upload.minimal_state['running']:  # v6.47  # v6.70
            raise ValueError(tr('Es läuft noch ein Vorgang. Bitte warten.'))  # v6.47
        return await self.page.run_in_worker(work)  # v6.47: gemeinsamer Studio-Worker sperrt weitere Vorgänge.
