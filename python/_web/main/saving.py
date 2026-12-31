# Datei-Version: 1.09 (2026-12-30) - saving.py
# ----------------------------------------------------------------------------------------------
# Name:           saving.py
# Path:           _web/main/saving.py
# Version:        1.09
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.09  2026-12-30  Issue 532: Strg+S meldet Fehler bei den Einstellungen, „Wiederherstellen“ hebt die Muster-Datei auf. Issue 537 (8.3): Strg+Z und Strg+Y nur im Programm Generator. Zeilen mit '# v1.09'
#   1.08  2026-12-30  Issues 523, 524: Einstellungen übernehmen fragt, ob auch Erweiterungen übernommen werden. Zeilen mit '# v1.08'
#   1.07  2026-12-28  Issue 435: OTA-Passwörter kommen nur mit Haken in die ZIP. Issue 434: nicht abgeholte Dateien verfallen. Zeilen mit '# v1.07'
#   1.06  2026-12-28  Issues 416, 417 und 419: Strg+S und Zwischensicherung mit den Mustern des Timeline Editors, nach einem Ladefehler fragt das Beenden. Zeilen mit '# v1.06'
#   1.05  2026-12-25  Version 6.75 (Issue 234): area_snapshot (Stand der Arbeitsmappen fuer einen Arbeitsbereich) aus build_page() uebernommen
#   1.04  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.04'
#   1.03  2026-12-25  Version 6.73 (Issue 234): Rueckgaengig und Wiederholen ueber den Bereich Bearbeiten (editing.py). Zeilen mit '# v1.03'
#   1.02  2026-12-25  Version 6.70 (Issue 234): Verbindung und Hochladen ueber die Bereiche self.page.connection und self.page.upload. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.69 (Issue 234): Neustart ueber den Bereich Update (self.page.update.restart_program)
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Speichern: Strg+S, Zwischenspeichern und Wiederherstellen, inkrementelles Speichern, Sicherungsdatei oeffnen,
Einstellungen sichern und uebernehmen, PGF-Datei auf die Tabelle ziehen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import json
import logging
import os
import re
import shutil
import time

from nicegui import run, ui

import userdata
from _web import web_dialogs
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

# Zwischenspeichern der Tabellen. Eigene Datei neben der normalen Sicherung (<temp>_<Name>.json), damit
# "Beenden ohne Speichern" den alten Stand behaelt. Nach einem Absturz wird beim Start angeboten, diesen Stand
# wiederherzustellen. Die Sicherung wird beim normalen Beenden geloescht.
# Zwischenspeichern: gemeinsamer Zustand ueber alle Browserfenster
_AUTOSAVE = {"sig_seen": None, "sig_saved": None, "changed_at": 0.0, "saved_at": 0.0, "running": False,
             "sig_clean": None}  # v6.22: sig_clean = Signatur des geladenen bzw. zuletzt dauerhaft gespeicherten Stands (None: noch nicht festgehalten, False: nach dem Wiederherstellen nie unveraendert, bis gespeichert wird)
AUTOSAVE_IDLE = 3.0          # Sekunden Ruhe nach der letzten Aenderung
AUTOSAVE_INTERVAL = 30.0     # frueheste Zeit zwischen zwei Sicherungen
OTHER_WORKBOOKS = ("PatternWorkbook",)  # v1.06: Mappen neben der des Programm Generators, die erst später geladen werden
BEFORE_RESTORE = ".vor_wiederherstellen.json"      # gespeicherter Stand der Muster-Datei, solange der wiederhergestellte nicht dauerhaft gespeichert ist  # v1.09
INCR_KEY = "IncrementalSave"  # Konfiguration: {Workbook-Datei: {"dir": Ordner, "base": Basisname}}

# Per Drag and Drop auf die Tabelle gezogene Dateien: Kennung -> Pfad (mll_drop in webmobaledlib.py legt sie ab, on_drop laedt sie)
_DROPPED: dict = {}
DROP_SECONDS = 120.0  # so lange bleibt eine abgelegte Datei liegen, wenn der Browser sie nicht abholt  # v1.07


def discard_dropped(token):  # v1.07
    """Abgelegte Datei verwerfen, die nicht geladen wurde"""  # v1.07
    path = _DROPPED.pop(token, None)  # v1.07
    if path:  # v1.07
        shutil.rmtree(os.path.dirname(path), ignore_errors=True)  # v1.07


class Saving:
    """Speichern der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    def main_workbook_file(self):
        return self.page.wb.workbookfilename or os.path.join(self.page.ctrl.data_dir, userdata.flat(self.page.ctrl.tempworkbookFilname) + "_" + self.page.wb.Name + ".json")

    def autosave_path(self):
        return os.path.splitext(self.main_workbook_file())[0] + ".autosave.json"

    def workbook_signature(self):
        # return tuple((id(s), s.tksheet.version, ...) for s in list(self.page.wb.sheets))  # v1.06 (entfallen, unten um die übrigen Mappen ergänzt)
        return tuple((id(s), s.tksheet.version, len(getattr(s, "shapelist", []) or []), getattr(s, "view_layout_ver", 0), s.Name, getattr(s, "tab_color", ""), tuple(sorted((getattr(s, "esp32_options", None) or {}).items())), tuple(sorted((getattr(s, "esp32_wlan", None) or {}).items()))) for s in list(self.page.wb.sheets)) + self.changed_in_others()  # v6.35: auch die WLAN/OTA-Einstellungen (Issue 191)  # v1.06

    # ------------------------------------------------------------------ Mappe des Timeline Editors (v1.06, Issue 419)
    # Sie wird erst mit dem Reiter geladen. Verglichen wird der Inhalt: Anzeigen und Neuberechnen erhöhen die Version der Blätter auch ohne Änderung.
    def other_workbooks(self) -> list:
        """Geladene Arbeitsmappen außer der des Programm Generators"""
        import ExcelAPI.XLA_Application as P01
        return [w for w in list(P01.Workbooks.getlist()) if w is not self.page.wb]     # getlist: der Iterator von Workbooks ist nicht für mehrere Threads gedacht

    def workbook_file(self, name):
        return os.path.join(self.page.ctrl.data_dir, userdata.flat(self.page.ctrl.tempworkbookFilname) + "_" + name + ".json")

    @staticmethod
    def contents(w) -> tuple:
        """Inhalt der Blätter einer Mappe: (Name, Prüfsumme) je Blatt, in der Reihenfolge der Reiter"""
        result = []
        for s in list(w.sheets):
            if not (s.Datasheet or s.Configsheet):
                continue
            cached = getattr(s, "_saved_data_sum", None)
            version = s.tksheet.version
            if cached is None or cached[0] != version:
                cached = s._saved_data_sum = (version, hash(json.dumps(s.tksheet.get_data(s.tksheet.span("")), default=str)))
            rest = (getattr(s, "persistent_controls_dict", None), getattr(s, "tab_color", ""), getattr(s, "user_hidden", False))
            result.append((s.Name, cached[1], hash(json.dumps(rest, default=str))))
        return tuple(result)

    def remember_loaded(self, w):
        """Der Stand nach dem Laden ist der Bezug für „geändert“ (nur beim ersten Mal, nicht für jedes Browserfenster)"""
        if getattr(w, "saved_contents", None) is None:
            w.saved_contents = self.contents(w)

    def changed_in_others(self) -> tuple:
        """Leer, solange die übrigen Mappen den gespeicherten Stand haben"""
        result = ()
        for w in self.other_workbooks():
            now = self.contents(w)
            if getattr(w, "saved_contents", None) not in (None, now):
                result += ((w.Name, now),)
        return result

    def save_others(self, suffix):
        """Geänderte übrige Mappen neben ihre Hauptdatei schreiben (suffix ".autosave.json" oder ".discarded.json"). Ist eine Mappe unverändert, ist ihre Sicherung veraltet."""
        for w in self.other_workbooks():
            path = os.path.splitext(self.workbook_file(w.Name))[0] + suffix
            if getattr(w, "saved_contents", None) not in (None, self.contents(w)):
                w.Save(filename=path)
            elif os.path.exists(path):
                os.remove(path)

    def side_files(self, suffix) -> list:
        """Vorhandene Sicherungen der übrigen Mappen: [(Name der Mappe, Pfad)]. Auch ohne geladene Mappe, zum Beispiel nach einem Absturz."""
        found = []
        for name in OTHER_WORKBOOKS:
            path = os.path.splitext(self.workbook_file(name))[0] + suffix
            if os.path.exists(path):
                found.append((name, path))
        return found

    def restore_others(self, suffix):
        """Sicherungen der übrigen Mappen übernehmen: in die geladene Mappe, sonst als Hauptdatei, die der Reiter dann lädt"""
        for name, path in self.side_files(suffix):
            w = next((x for x in self.other_workbooks() if x.Name == name), None)
            if w is not None:
                w.Load(filename=path)
            else:
                # os.replace(path, self.workbook_file(name))  # v1.09 (entfallen)
                main = self.workbook_file(name)  # v1.09
                if os.path.exists(main):  # v1.09
                    if os.path.exists(self.before_restore(name)):      # zweimal wiederhergestellt: der gespeicherte Stand liegt schon dort  # v1.09
                        os.remove(main)  # v1.09
                    else:  # v1.09
                        os.replace(main, self.before_restore(name))  # v1.09
                os.replace(path, main)  # v1.09

    def before_restore(self, name):  # v1.09
        """Hauptdatei einer Mappe, wie sie vor dem Wiederherstellen war. Sie bleibt liegen, bis dauerhaft gespeichert wird (Issue 532, 3.10)"""  # v1.09
        return os.path.splitext(self.workbook_file(name))[0] + BEFORE_RESTORE  # v1.09

    def forget_before_restore(self):  # v1.09
        """Dauerhaft gespeichert: der Stand vor dem Wiederherstellen wird nicht mehr gebraucht"""  # v1.09
        for _name, path in self.side_files(BEFORE_RESTORE):  # v1.09
            try:  # v1.09
                os.remove(path)  # v1.09
            except OSError:  # v1.09
                logger.debug("%s nicht loeschbar", path, exc_info=True)  # v1.09

    def back_before_restore(self):  # v1.09
        """Beenden ohne Speichern: der gespeicherte Stand gilt wieder, der wiederhergestellte wird als verworfener Stand aufgehoben"""  # v1.09
        for name, path in self.side_files(BEFORE_RESTORE):  # v1.09
            main = self.workbook_file(name)  # v1.09
            discarded = os.path.splitext(main)[0] + ".discarded.json"  # v1.09
            if os.path.exists(main) and not os.path.exists(discarded):  # v1.09
                os.replace(main, discarded)  # v1.09
            os.replace(path, main)  # v1.09

    def mark_unsaved(self):
        """Beim Beenden fragen, auch wenn seit dem Laden nichts geändert wurde"""
        _AUTOSAVE["sig_clean"] = False

    def nothing_to_save(self) -> bool:  # v6.22
        """Beenden: Seit dem Laden bzw. dem letzten dauerhaften Speichern (Strg+S) wurde an den Tabellen nichts geaendert und es laeuft kein Vorgang: dann entfaellt die Rueckfrage.
        Bezug ist nicht die Zwischensicherung (autosave): sonst wuerden Aenderungen, die nur zwischengesichert sind, ohne Frage dauerhaft gespeichert und es gaebe kein 'Beenden ohne Speichern' mehr.
        Solange der Stand noch nicht festgehalten ist (kurz nach dem Start, vor dem ersten Durchlauf von autosave_tick), nach dem Wiederherstellen einer Sicherung oder wenn etwas laeuft, gilt das nicht: es wird wie bisher gefragt."""  # v6.22
        try:  # v6.22
            clean = _AUTOSAVE["sig_clean"]  # v6.22
            if getattr(getattr(self.page, "wb", None), "load_error", ""):  # v1.06 (Issue 417): die Tabellen ließen sich nicht laden: die leeren nicht ohne Frage speichern
                return False  # v1.06
            if not isinstance(clean, tuple) or self.page.state["busy"] or _AUTOSAVE["running"]:  # v6.22
                return False  # v6.22
            if self.side_files(BEFORE_RESTORE):      # Muster wiederhergestellt, aber noch nicht dauerhaft gespeichert  # v1.09
                return False  # v1.09
            return self.workbook_signature() == clean  # v6.22
        except Exception:                                  # noqa: BLE001  (Blatt wird gerade neu aufgebaut: lieber fragen)  # v6.22
            return False  # v6.22

    def save_now(self):
        self.page.table.sync_all_sheets()  # v1.04
        path = self.autosave_path()
        # tmp = path + ".tmp"  # v1.06 (entfallen: Save schreibt selbst zuerst in eine Hilfsdatei)
        # self.page.wb.Save(filename=tmp)  # v1.06 (entfallen)
        # os.replace(tmp, path)  # v1.06 (entfallen)
        # _AUTOSAVE["sig_saved"] = self.workbook_signature()  # v1.06 (entfallen)
        signature = self.workbook_signature()  # v1.06: vor dem Schreiben, eine Änderung währenddessen gilt als ungesichert
        self.save_others(".autosave.json")  # v1.06 (Issue 419)
        self.page.wb.Save(filename=path)  # v1.06
        _AUTOSAVE["saved_at"] = time.monotonic()
        _AUTOSAVE["sig_saved"] = signature  # v1.06
        self.page.autosave_label.set_text(tr("Zwischengespeichert") + " " + time.strftime("%H:%M:%S"))  # v3.03
        self.page.autosave_label.set_visibility(True)  # v4.16

    def discarded_path(self):  # v4.02
        return os.path.splitext(self.main_workbook_file())[0] + ".discarded.json"

    def remove_discarded(self):  # v4.02
        try:
            if os.path.exists(self.discarded_path()):
                os.remove(self.discarded_path())
            for _name, path in self.side_files(".discarded.json"):  # v1.06
                os.remove(path)  # v1.06
        except OSError:
            logger.debug("Verworfener Stand nicht loeschbar", exc_info=True)

    def keep_discarded_state(self):  # v4.02
        """Beenden ohne Speichern: ungesicherte Aenderungen als 'verworfener Stand' aufheben (wird beim naechsten Start einmal angeboten)."""
        try:
            changed = self.workbook_signature() != _AUTOSAVE["sig_saved"] and _AUTOSAVE["sig_saved"] is not None
            if changed:
                self.page.table.sync_all_sheets()  # v1.04
                # tmp = self.discarded_path() + ".tmp"  # v1.06 (entfallen)
                # self.page.wb.Save(filename=tmp)  # v1.06 (entfallen)
                # os.replace(tmp, self.discarded_path())  # v1.06 (entfallen)
                self.save_others(".discarded.json")  # v1.06
                self.page.wb.Save(filename=self.discarded_path())  # v1.06
                logger.info("Verworfener Stand gesichert: %s", self.discarded_path())
            elif os.path.exists(self.autosave_path()):
                for name, path in self.side_files(".autosave.json"):  # v1.06
                    os.replace(path, os.path.splitext(self.workbook_file(name))[0] + ".discarded.json")  # v1.06
                os.replace(self.autosave_path(), self.discarded_path())      # Zwischensicherung ist der letzte Stand
                logger.info("Zwischensicherung als verworfener Stand aufgehoben")
        # except Exception:                                          # noqa: BLE001  # v1.09 (entfallen)
            # logger.exception("Verworfener Stand nicht gesichert")  # v1.09 (entfallen)
            self.back_before_restore()  # v1.09
        except Exception:                                          # noqa: BLE001  # v1.09
            logger.exception("Verworfener Stand nicht gesichert")  # v1.09

    def remove_autosave(self):
        try:
            if os.path.exists(self.autosave_path()):
                os.remove(self.autosave_path())
            for _name, path in self.side_files(".autosave.json"):  # v1.06
                os.remove(path)  # v1.06
        except OSError:
            logger.debug("Sicherung nicht loeschbar", exc_info=True)

    async def autosave_tick(self):
        if self.page.state["busy"] or _AUTOSAVE["running"]:
            return
        try:
            sig, now = self.workbook_signature(), time.monotonic()
        except Exception:                                      # noqa: BLE001  (Blatt wird gerade neu aufgebaut)
            return
        if sig != _AUTOSAVE["sig_seen"]:
            _AUTOSAVE["sig_seen"], _AUTOSAVE["changed_at"] = sig, now
        if _AUTOSAVE["sig_clean"] is None:  # v6.22
            _AUTOSAVE["sig_clean"] = sig  # v6.22: der geladene Stand ist der Bezug fuer 'nichts geaendert' beim Beenden
        if _AUTOSAVE["sig_saved"] is None:
            _AUTOSAVE["sig_saved"] = sig                       # erster Durchlauf: der geladene Stand gilt als gesichert
            return
        if sig == _AUTOSAVE["sig_saved"]:
            return                                             # nichts Neues
        if now - _AUTOSAVE["changed_at"] < AUTOSAVE_IDLE or now - _AUTOSAVE["saved_at"] < AUTOSAVE_INTERVAL:
            return                                             # der Anwender arbeitet noch / zu frueh nach der letzten Sicherung
        _AUTOSAVE["running"] = self.page.state["busy"] = True            # waehrend des Sicherns keine Befehle annehmen
        try:
            await run.io_bound(self.save_now)
        except Exception:                                      # noqa: BLE001
            logger.exception("Zwischenspeichern fehlgeschlagen")
        finally:
            _AUTOSAVE["running"] = self.page.state["busy"] = False

    async def permanent_save(self, _=None):  # v4.38 (Issue 49): Strg+S wie im Excel-Programm: dauerhaft in die Hauptdatei, nicht nur in die Zwischensicherung
        if self.page.state["busy"]:
            ui.notify(tr("Es läuft noch ein Vorgang - bitte warten."), type="warning")
            return
        _AUTOSAVE["running"] = self.page.state["busy"] = True
        try:
            zza_view = self.page.zugziel_state.get('view') if self.page.tabs.value == 'zugziel' else None  # v6.47
            if zza_view is not None:  # v6.47
                if zza_view.building:  # v6.47
                    ui.notify(tr('Es läuft noch ein Vorgang. Bitte warten.'), type='warning')  # v6.47
                    return  # v6.47
                if not await zza_view.save():return  # v6.47
            def work():
                self.page.table.sync_all_sheets()  # v1.04
                # self.page.ctrl.SaveConfigData()  # v1.09 (entfallen)
                # self.page.ctrl.SaveParamData()  # v1.09 (entfallen)
                # path = self.main_workbook_file()  # v1.09 (entfallen)
                path = self.main_workbook_file()  # v1.09
                # tmp = path + ".tmp"  # v1.06 (entfallen)
                # self.page.wb.Save(filename=tmp)  # v1.06 (entfallen)
                # os.replace(tmp, path)  # v1.06 (entfallen)
                for w in self.other_workbooks():  # v1.06 (Issue 419): auch die Muster des Timeline Editors
                    now = self.contents(w)  # v1.06
                    w.Save(filename=self.workbook_file(w.Name))  # v1.06
                    w.saved_contents, w.load_error = now, ""  # v1.06
                self.page.wb.Save(filename=path)  # v1.06
                self.page.wb.load_error = ""  # v1.06
                _AUTOSAVE["sig_saved"] = self.workbook_signature()
                _AUTOSAVE["sig_clean"] = _AUTOSAVE["sig_saved"]  # v6.22: dauerhaft gespeichert: Bezug fuer 'nichts geaendert' beim Beenden
                _AUTOSAVE["saved_at"] = time.monotonic()
                self.remove_autosave()                    # die Zwischensicherung ist jetzt veraltet
                self.remove_discarded()
                self.forget_before_restore()  # v1.09
                self.page.ctrl.SaveConfigData(strict=True)    # nach den Tabellen: ein Fehler hier darf sie nicht aufhalten  # v1.09
                self.page.ctrl.SaveParamData(strict=True)  # v1.09
            await run.io_bound(work)
            self.page.autosave_label.set_text(tr("Gespeichert") + " " + time.strftime("%H:%M:%S"))
            self.page.autosave_label.set_visibility(True)
            ui.notify(tr("Gespeichert"), type="positive")
        except Exception as ex:                      # noqa: BLE001
            logger.exception("Speichern fehlgeschlagen")
            ui.notify(tr("Fehler beim Speichern: {ex}", ex=ex), type="negative")
        finally:
            _AUTOSAVE["running"] = self.page.state["busy"] = False

    async def on_hotkey(self, e):  # v4.38 (Issue 49)
        op = (getattr(e, "args", None) or {}).get("op")
        if op in ("undo", "redo") and self.page.tabs.value != "pg":    # sonst ändert die Taste unbemerkt die Tabelle  # v1.09
            return  # v1.09
        if op == "undo":
            await self.page.editing.op_undo_redo(False)  # v1.03
        elif op == "redo":
            await self.page.editing.op_undo_redo(True)  # v1.03
        elif op == "save":
            await self.permanent_save()
        elif op == "transfer":  # v5.73: F5 = Knopf Setup uebertragen, nur im Reiter Programm Generator
            if self.page.tabs.value != "pg":  # v5.73
                return  # v5.73
            if self.page.state["busy"]:  # v5.73
                ui.notify(tr("Es läuft noch ein Vorgang - bitte warten."), type="warning")  # v5.73
                return  # v5.73
            await self.page.upload.transfer_setup()  # v5.73  # v1.02

    async def autosave_manual(self):
        if self.page.state["busy"]:
            ui.notify("Es läuft noch ein Vorgang - bitte warten.", type="warning")
            return
        _AUTOSAVE["running"] = self.page.state["busy"] = True
        try:
            await run.io_bound(self.save_now)
            ui.notify("Zwischengespeichert.", type="positive")
        except Exception as ex:                                # noqa: BLE001
            logger.exception("Zwischenspeichern fehlgeschlagen")
            ui.notify(tr('Zwischenspeichern fehlgeschlagen: {ex}', ex=ex), type="negative")  # v2.16
        finally:
            _AUTOSAVE["running"] = self.page.state["busy"] = False

    def ask_discarded_enabled(self) -> bool:  # v6.03
        """Einstellung AskDiscardedOnStart (Allgemeine Einstellungen): nach Beenden ohne Speichern beim Start fragen, Vorgabe an"""
        try:  # v6.03
            text = str(self.page.ctrl.getConfigData("AskDiscardedOnStart") or "").strip().lower()  # v6.03
        except Exception:  # noqa: BLE001  # v6.03
            return True  # v6.03
        return text == "" or text in ("1", "true", "ja", "yes", "an", "ein", "on")  # v6.03

    async def offer_discarded(self):  # v4.02
        """Einmaliges Angebot: beim letzten Beenden ohne Speichern verworfene Aenderungen wiederherstellen."""
        # path = self.discarded_path()  # v1.09 (entfallen)
        # if not os.path.exists(path):  # v1.09 (entfallen)
            # return  # v1.09 (entfallen)
        path = self.discarded_path()  # v1.09
        found = [p for p in [path] + [p for _name, p in self.side_files(".discarded.json")] if os.path.exists(p)]  # v1.09
        if not found:  # v1.09
            return  # v1.09
        if not self.ask_discarded_enabled():  # v6.03: Abfrage abgeschaltet: die Sicherungskopie wird verworfen
            self.remove_discarded()  # v6.03
            return  # v6.03
        # when = time.strftime("%d.%m.%Y %H:%M:%S", time.localtime(os.path.getmtime(path)))  # v1.09 (entfallen)
        when = time.strftime("%d.%m.%Y %H:%M:%S", time.localtime(max(os.path.getmtime(p) for p in found)))  # v1.09
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label(tr("Sicherungskopie gefunden")).classes("text-h6")  # v6.03
            ui.label(tr("Die letzte Sitzung wurde mit „Beenden ohne Speichern“ beendet ({when}). Eine Sicherungskopie dieser Daten ist noch vorhanden. Möchtest du sie doch wieder laden?", when=when))  # v6.03
            with ui.row().classes("justify-end w-full"):
                ui.button("Nein (N)", on_click=lambda: dlg.submit("no")).props("flat data-key=N").classes("mll-cancel")
                ui.button("Wiederherstellen (W)", on_click=lambda: dlg.submit("restore")).props("color=primary data-key=W").classes("mll-default")
        choice = await dlg
        web_dialogs.safe_delete(dlg)
        logger.info("Verworfener Stand vom %s: Auswahl %s", when, choice)
        if choice == "restore":
            # await self.page.commands.run_command(lambda: self.page.wb.Load(filename=path), "Wiederherstellen", live=False)()  # v1.04  # v1.06 (entfallen)
            # await self.page.commands.run_command(lambda: (self.restore_others(".discarded.json"), self.page.wb.Load(filename=path)), "Wiederherstellen", live=False)()  # v1.06  # v1.09 (entfallen)
            def restore_discarded():  # v1.09
                self.restore_others(".discarded.json")  # v1.09
                if path in found:  # v1.09
                    self.page.wb.Load(filename=path)  # v1.09
            await self.page.commands.run_command(restore_discarded, "Wiederherstellen", live=False)()  # v1.09
            if self.page.wb.load_error:  # v1.06: nicht lesbar: die Datei behalten
                return  # v1.06
            _AUTOSAVE["sig_saved"] = None
            _AUTOSAVE["sig_clean"] = False  # v6.22: der wiederhergestellte Stand weicht von der Datei ab: beim Beenden fragen
        self.remove_discarded()                                         # nur einmal anbieten

    async def offer_recovery(self):
        import proggen.M25_Columns as M25
        path = self.autosave_path()
        # if not os.path.exists(path):  # v1.06 (entfallen)
        side = self.side_files(".autosave.json")  # v1.06
        if not os.path.exists(path) and not side:  # v1.06
            await self.offer_discarded()  # v4.02
            return
        self.remove_discarded()  # v4.02: nach einem Absturz gilt der neuere Zwischenstand
        main = self.main_workbook_file()
        # if os.path.exists(main) and os.path.getmtime(main) >= os.path.getmtime(path):  # v1.06 (entfallen)
        #     self.remove_autosave()  # v1.06 (entfallen)
        #     return  # v1.06 (entfallen)
        newer = []  # v1.06: Sicherungen, die neuer sind als ihre Hauptdatei
        for saved, backup in [(main, path)] + [(self.workbook_file(name), p) for name, p in side]:  # v1.06
            if not os.path.exists(backup):  # v1.06
                continue  # v1.06
            if os.path.exists(saved) and os.path.getmtime(saved) >= os.path.getmtime(backup):  # v1.06
                try:  # v1.06
                    os.remove(backup)                                  # veraltet: die normale Sicherung ist neuer  # v1.06
                except OSError:  # v1.06
                    logger.debug("Sicherung nicht loeschbar", exc_info=True)  # v1.06
            else:  # v1.06
                newer.append(backup)  # v1.06
        if not newer:  # v1.06
            return  # v1.06
        when = time.strftime("%d.%m.%Y %H:%M:%S", time.localtime(max(os.path.getmtime(p) for p in newer)))  # v1.06
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label(tr("Gesicherter Stand gefunden")).classes("text-h6")  # v6.03
            ui.label(tr("Die letzte Sitzung wurde nicht mit „Beenden“ geschlossen (zum Beispiel Absturz, Stromausfall oder geschlossenes Browserfenster). Eine automatische Sicherung vom {when} ist neuer als der gespeicherte Stand. Möchtest du sie laden? Mit „Verwerfen“ bleibt der gespeicherte Stand.", when=when))  # v6.03
            with ui.row().classes("justify-end w-full"):
                ui.button("Verwerfen (V)", on_click=lambda: dlg.submit("discard")).props("flat data-key=V").classes("mll-cancel")
                ui.button("Wiederherstellen (W)", on_click=lambda: dlg.submit("restore")).props("color=primary data-key=W").classes("mll-default")
        choice = await dlg
        web_dialogs.safe_delete(dlg)
        logger.info("Zwischengespeicherter Stand vom %s: Auswahl %s", when, choice)  # v3.70
        if choice == "restore":
            # await self.page.commands.run_command(lambda: self.page.wb.Load(filename=path), "Wiederherstellen", live=False)()  # v1.04  # v1.06 (entfallen)
            def restore():  # v1.06
                self.restore_others(".autosave.json")  # v1.06 (Issue 419)
                if path in newer:  # v1.06
                    self.page.wb.Load(filename=path)  # v1.06
            await self.page.commands.run_command(restore, "Wiederherstellen", live=False)()  # v1.06
            await self.page.connection.connection_after_restore()  # v1.02  # v5.42: Board oder Anschluss im wiederhergestellten Blatt koennen andere sein
        else:
            self.remove_autosave()
            M25.Col_from_Sheet = ''  # v3.70: Spaltennummern des aktiven Blatts neu einlesen
            _AUTOSAVE["sig_saved"] = None  # v3.70
            try:  # v4.11 (Issue 16): aktives Blatt der Makro-Schicht neu setzen
                self.page.state["ws"].Activate()  # v4.11
            except Exception:  # noqa: BLE001  # v4.11
                logger.debug("Activate nach Verwerfen fehlgeschlagen", exc_info=True)  # v4.11

    # ------------------------------------------------------------------ Inkrementelles Speichern (v4.15, Issue 21)
    def incr_config(self) -> dict:  # v4.15
        try:  # v4.15
            raw = self.page.ctrl.getConfigData(INCR_KEY)  # v4.15
            data = raw if isinstance(raw, dict) else json.loads(str(raw or "{}"))  # v4.15
            return dict(data.get(self.main_workbook_file(), {}))  # v4.15
        except Exception:                                  # noqa: BLE001  # v4.15
            return {}  # v4.15

    def incr_config_save(self, cfg: dict):  # v4.15
        try:  # v4.15
            raw = self.page.ctrl.getConfigData(INCR_KEY)  # v4.15
            data = raw if isinstance(raw, dict) else json.loads(str(raw or "{}"))  # v4.15
        except Exception:                                  # noqa: BLE001  # v4.15
            data = {}  # v4.15
        data[self.main_workbook_file()] = cfg  # v4.15
        self.page.ctrl.setConfigData(INCR_KEY, json.dumps(data, ensure_ascii=False))  # v4.15

    def incr_default_target(self) -> dict:  # v4.15
        base = os.path.splitext(os.path.basename(self.main_workbook_file()))[0]  # v4.15
        return {"dir": os.path.join(self.page.ctrl.data_dir, "Sicherungen"), "base": base}  # v4.15

    def incr_files(self, folder: str, base: str | None = None) -> list:  # v4.15
        """Sicherungsdateien <Name>_<Nummer>.json im Ordner: [(Nummer, Pfad, Name)], mit base nur dieses Namens"""  # v4.15
        rx = re.compile(r"^(?P<b>.+)_(?P<n>\d{4,}|\d{4}\.\d{2}\.\d{2}_\d{2}\.\d{2}\.\d{2}(?:_\d+)?)\.json$", re.IGNORECASE)  # v4.50: Nummer (alt) oder Datum und Uhrzeit
        res = []  # v4.15
        try:  # v4.15
            for name in os.listdir(folder):  # v4.15
                m = rx.match(name)  # v4.15
                if m and (base is None or m.group("b") == base):  # v4.15
                    res.append((int(m.group("n")) if m.group("n").isdigit() else 0, os.path.join(folder, name), name))  # v4.50: Datum und Uhrzeit: Nummer 0
        except OSError:  # v4.15
            pass  # v4.15
        return res  # v4.15

    async def ask_incr_target(self, cfg: dict):  # v4.15
        """Ordner und Basisname der Sicherungsdateien erfragen. Ergebnis {"dir", "base"} oder None (Abbrechen)."""  # v4.15
        cur = {**self.incr_default_target(), **{k: v for k, v in cfg.items() if v}}  # v4.15
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[640px] max-w-full"):  # v4.15
            ui.label(tr("Sicherungsort für das inkrementelle Speichern")).classes("text-h6")  # v4.15
            ui.label(tr("An den Namen werden bei jedem Speichern Datum und Uhrzeit angehängt, zum Beispiel MobaLedLib_2026.11.20_20.05.03.json. Der Ordner liegt auf dem Rechner, auf dem das Programm läuft."))  # v4.50  (v4.15: vierstellige Nummer)
            folder_in = ui.input(tr("Ordner"), value=cur["dir"]).classes("w-full")  # v4.15
            base_in = ui.input(tr("Name der Sicherungsdatei (ohne Datum und Uhrzeit)"), value=cur["base"]).classes("w-full")  # v4.15
            with ui.row().classes("justify-end w-full"):  # v4.15
                ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(None)).props("flat data-key=A").classes("mll-cancel")  # v4.15
                ui.button("OK (O)", on_click=lambda: dlg.submit((folder_in.value, base_in.value))).props("color=primary data-key=O").classes("mll-default")  # v4.15
        choice = await dlg  # v4.15
        web_dialogs.safe_delete(dlg)  # v4.15
        if not choice:  # v4.15
            return None  # v4.15
        folder = str(choice[0] or "").strip()  # v4.15
        base = re.sub(r'[\\/:*?"<>|]', "_", str(choice[1] or "").strip())  # v4.15
        if not folder or not base:  # v4.15
            ui.notify(tr("Ordner und Name dürfen nicht leer sein."), type="warning")  # v4.15
            return None  # v4.15
        return {"dir": folder, "base": base}  # v4.15

    async def change_incr_target(self):  # v4.15
        new = await self.ask_incr_target(self.incr_config())  # v4.15
        if new:  # v4.15
            self.incr_config_save(new)  # v4.15
            ui.notify(tr("Sicherungsort gespeichert: {ordner}", ordner=new["dir"]), type="positive")  # v4.15

    async def incremental_save(self):  # v4.15
        """Tastenkombination (Programm Einstellungen) oder Menue Datei: das komplette Workbook als <Name>_<Jahr.Monat.Tag_Std.Min.Sek>.json sichern (bis 4.49: Nummer)"""  # v4.15  # v4.50
        if self.page.state["busy"]:  # v4.15
            ui.notify(tr("Es läuft noch ein Vorgang - bitte warten."), type="warning")  # v4.15
            return  # v4.15
        cfg = self.incr_config()  # v4.15
        if not cfg.get("dir") or not cfg.get("base"):  # v4.15: erstes Speichern: nach Ort und Namen fragen
            cfg = await self.ask_incr_target(cfg)  # v4.15
            if not cfg:  # v4.15
                return  # v4.15
            self.incr_config_save(cfg)  # v4.15
        folder, base = cfg["dir"], cfg["base"]  # v4.15
        try:  # v4.15
            os.makedirs(folder, exist_ok=True)  # v4.15
        except OSError as ex:  # v4.15
            ui.notify(tr("Der Ordner kann nicht angelegt werden: {fehler}", fehler=ex), type="negative")  # v4.15
            return  # v4.15
        path = os.path.join(folder, "%s_%s.json" % (base, time.strftime("%Y.%m.%d_%H.%M.%S")))  # v4.50: MobaLedLib_2026.11.20_20.05.03.json
        _k = 1  # v4.50
        while os.path.exists(path):  # v4.50: zweimal in derselben Sekunde: _2, _3 ...
            _k += 1  # v4.50
            path = os.path.join(folder, "%s_%s_%d.json" % (base, time.strftime("%Y.%m.%d_%H.%M.%S"), _k))  # v4.50
        await self.page.commands.run_command(lambda: (self.page.table.sync_all_sheets(), self.page.wb.Save(filename=path)), "Inkrementell speichern", live=False)()  # v4.15  # v1.04
        if os.path.exists(path):  # v4.15
            ui.notify(tr("Gesichert: {datei}", datei=os.path.basename(path)), type="positive")  # v4.15
            logger.info("Inkrementell gespeichert: %s", path)  # v4.15
        else:  # v4.15
            ui.notify(tr("Das Speichern ist fehlgeschlagen. Siehe Protokoll."), type="negative")  # v4.15

    def settings_table_prefix(self):  # v4.24: Namensanfang der Tabellen-Sicherungen im Datenordner
        return userdata.flat(self.page.ctrl.tempworkbookFilname)  # v4.24

    async def export_settings(self):  # v4.24
        """Datei -> Einstellungen sichern: ZIP mit den Einstellungen des Anwenders zum Speichern anbieten (Issue 29)"""  # v4.24
        from _web import web_settings_transfer as wst  # v4.24
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[620px] max-w-full"):  # v4.24
            ui.label(tr("Einstellungen sichern")).classes("text-h6")  # v4.24
            # ui.label(tr("Sichert die Programm Einstellungen, Farbtest und Palette, die Erweiterungen und die ESP32 OTA Daten in einer ZIP-Datei, zum Beispiel um sie auf einem anderen PC zu übernehmen. Passwort, Zugriff aus dem Netz, USB-Anschluss und Protokolle gehören zum PC und sind nicht enthalten.")).classes("text-caption")  # v4.24  # v1.07 (entfallen)
            ui.label(tr("Sichert die Programm Einstellungen, Farbtest und Palette, die Erweiterungen und die ESP32 OTA Daten in einer ZIP-Datei, zum Beispiel um sie auf einem anderen PC zu übernehmen. Das Passwort der Oberfläche, der Zugriff aus dem Netz, der USB-Anschluss und die Protokolle gehören zum PC und sind nicht enthalten.")).classes("text-caption")  # v4.24  # v1.07
            ui.label(tr("Die Tabellen sind nicht enthalten: Sie kommen mit Datei → ProgrammGenerator-Workbook speichern als und von Datei lesen auf den anderen PC.")).classes("text-caption")  # v4.24

            passwords_cb = ui.checkbox(tr("OTA-Passwörter der LichtMaschinen mitnehmen (im Klartext in der ZIP-Datei)"), value=False)  # v1.07
            ui.label(tr("Ohne Haken bleiben Passwörter, die es auf dem anderen PC schon gibt, erhalten. Neue müssen dort einmal eingetragen werden.")).classes("text-caption")  # v1.07

            def make():  # v4.24
                try:  # v4.24
                    try:  # v4.24
                        self.page.table.sync_all_sheets()  # v4.24: Tabellen vor dem Sichern in den Datenordner schreiben  # v1.04
                        if self.page.state.get("colorcheck") is not None:  # v4.24
                            self.page.state["colorcheck"].save_config()  # v4.24
                        self.page.ctrl.SaveConfigData()  # v4.24: Konfiguration in den Datenordner schreiben
                    except Exception:  # noqa: BLE001  # v4.24
                        logger.debug("Einstellungen vor dem Sichern nicht geschrieben", exc_info=True)  # v4.24
                    # data, files = wst.export_zip(userdata.data_dir(), self.page.version, self.settings_table_prefix(), False)  # v4.24 (Tabellen nur ueber das Workbook: die Sicherung im Datenordner entsteht erst beim Beenden)  # v1.07 (entfallen)
                    data, files = wst.export_zip(userdata.data_dir(), self.page.version, self.settings_table_prefix(), False, with_passwords=bool(passwords_cb.value))  # v4.24 (Tabellen nur ueber das Workbook: die Sicherung im Datenordner entsteht erst beim Beenden)  # v1.07
                except Exception as ex:  # noqa: BLE001  # v4.24
                    logger.exception("Einstellungen sichern")  # v4.24
                    ui.notify(str(ex), type="negative")  # v4.24
                    return  # v4.24
                name = "webMobaLedLib_Einstellungen_%s.zip" % time.strftime("%Y-%m-%d_%H%M")  # v4.24
                ui.download(data, name)  # v4.24
                ui.notify(tr("Einstellungen gesichert: {anzahl} Dateien in {name}", anzahl=len(files), name=name), type="positive")  # v4.24
                dlg.close()  # v4.24
            with ui.row().classes("justify-end w-full"):  # v4.24
                ui.button("Abbrechen (A)", on_click=dlg.close).props("flat data-key=A").classes("mll-cancel")  # v4.24
                ui.button(tr("ZIP-Datei erstellen"), on_click=make).classes("mll-default")  # v4.24
        dlg.open()  # v4.24

    async def import_settings(self):  # v4.24
        """Datei -> Einstellungen uebernehmen: ZIP waehlen, pruefen, fuer den naechsten Start bereitlegen und neu starten (Issue 29)"""  # v4.24
        from _web import web_settings_transfer as wst  # v4.24
        box = {"data": None, "info": None}  # v4.24
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[640px] max-w-full"):  # v4.24
            ui.label(tr("Einstellungen übernehmen")).classes("text-h6")  # v4.24
            info_label = ui.label("").classes("text-body2")  # v4.24
            tables_cb = ui.checkbox(tr("Tabellen aus der ZIP-Datei ebenfalls übernehmen (ersetzt die Tabellen dieses PCs)"), value=False)  # v4.24
            tables_cb.set_visibility(False)  # v4.24
            ext_cb = ui.checkbox("", value=False)  # v1.08
            ext_cb.set_visibility(False)  # v1.08
            hint = ui.label(tr("Die vorhandenen Einstellungen werden vorher gesichert. USB-Anschluss und Fensterlage dieses PCs bleiben. Das Programm wird danach neu gestartet.")).classes("text-caption")  # v4.24
            hint.set_visibility(False)  # v4.24

            async def on_up(e):  # v4.24
                try:  # v4.24
                    _name, data = await web_dialogs._read_upload(e)  # v4.24
                    data = bytes(data) if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8")  # v4.24
                    info = wst.inspect_zip(data, self.settings_table_prefix())  # v4.24
                except ValueError as ex:  # v4.24
                    ui.notify(str(ex), type="negative")  # v4.24
                    return  # v4.24
                box["data"], box["info"] = data, info  # v4.24
                info_label.set_text(tr("Gesichert am {datum} auf {rechner} mit MobaLedLib Studio {version}, {anzahl} Dateien.",  # v4.24  # v5.09
                                       datum=info.get("date", "?"), rechner=info.get("computer", "?"), version=info.get("version", "?"), anzahl=info.get("count", 0)))  # v4.24
                tables_cb.set_visibility(bool(info.get("tables")))  # v4.24
                ext_cb.set_text(tr("Auch diese Erweiterungen übernehmen (fremder Code für die LichtMaschine, nur aus vertrauenswürdiger Quelle): {namen}", namen=", ".join(info.get("extensions", []))))  # v1.08
                ext_cb.set_value(False)  # v1.08
                ext_cb.set_visibility(bool(info.get("extensions")))  # v1.08
                hint.set_visibility(True)  # v4.24
                go_btn.enable()  # v4.24
            ui.upload(on_upload=on_up, auto_upload=True, max_files=1, label=tr("ZIP-Datei der Einstellungen hierher ziehen oder zum Auswählen klicken")).classes("w-full").props('accept=".zip"')  # v4.24

            async def go():  # v4.24
                if not box["data"]:  # v4.24
                    return  # v4.24
                try:  # v4.24
                    # count = await run.io_bound(wst.stage_import, box["data"], userdata.data_dir(), bool(tables_cb.value))  # v4.24  # v1.08 (entfallen)
                    count = await run.io_bound(wst.stage_import, box["data"], userdata.data_dir(), bool(tables_cb.value), self.settings_table_prefix(), bool(ext_cb.value))  # v4.24  # v1.08
                except Exception as ex:  # noqa: BLE001  # v4.24
                    logger.exception("Einstellungen uebernehmen")  # v4.24
                    ui.notify(str(ex), type="negative")  # v4.24
                    return  # v4.24
                dlg.close()  # v4.24
                ui.notify(tr("Die Einstellungen sind bereit: {anzahl} Dateien. Das Programm wird neu gestartet.", anzahl=count), type="positive")  # v4.24
                await self.page.update.restart_program()  # v4.24  # v1.01
            with ui.row().classes("justify-end w-full"):  # v4.24
                ui.button("Abbrechen (A)", on_click=dlg.close).props("flat data-key=A").classes("mll-cancel")  # v4.24
                go_btn = ui.button(tr("Übernehmen und neu starten"), on_click=go).classes("mll-default")  # v4.24
                go_btn.disable()  # v4.24
        dlg.open()  # v4.24

    async def open_backup(self):  # v4.15
        """Datei -> Sicherungsdatei oeffnen: Liste der Sicherungen im Ordner (neueste zuerst), eine auswaehlen und als Workbook lesen"""  # v4.15
        cur = {**self.incr_default_target(), **{k: v for k, v in self.incr_config().items() if v}}  # v4.15
        columns = [{"name": "name", "label": tr("Datei"), "field": "name", "align": "left"},  # v4.15
                   {"name": "time", "label": tr("Zeitpunkt"), "field": "time", "align": "left"},  # v4.15
                   {"name": "size", "label": tr("Größe"), "field": "size", "align": "right"}]  # v4.15
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[760px] max-w-full"):  # v4.15
            ui.label(tr("Sicherungsdatei öffnen")).classes("text-h6")  # v4.15
            with ui.row().classes("w-full items-end no-wrap"):  # v4.15
                folder_in = ui.input(tr("Ordner"), value=cur["dir"]).classes("grow")  # v4.15
                ui.button(tr("Anzeigen"), on_click=lambda: refresh()).props("flat")  # v4.15
            table = ui.table(columns=columns, rows=[], row_key="path", selection="single").classes("w-full").props("dense")  # v4.15
            ui.label(tr("Das aktuelle Workbook wird durch die gewählte Sicherung ersetzt. Ungesicherte Änderungen gehen verloren.")).classes("text-caption")  # v4.15

            def refresh():  # v4.15
                rows = []  # v4.15
                for _n, path, name in self.incr_files(str(folder_in.value or "").strip()):  # v4.15
                    try:  # v4.15
                        st = os.stat(path)  # v4.15
                    except OSError:  # v4.15
                        continue  # v4.15
                    rows.append({"name": name, "path": path, "mtime": st.st_mtime,  # v4.15
                                 "time": time.strftime("%d.%m.%Y %H:%M:%S", time.localtime(st.st_mtime)), "size": "%d KB" % max(1, st.st_size // 1024)})  # v4.15
                rows.sort(key=lambda r: r["mtime"], reverse=True)  # v4.15
                table.rows = rows[:300]  # v4.15
                table.selected.clear()  # v4.15
                table.update()  # v4.15
            table.on("rowDblclick", lambda e: dlg.submit(e.args[1]["path"]) if len(e.args) > 1 else None)  # v4.15
            folder_in.on("keydown.enter", lambda: refresh())  # v4.15
            with ui.row().classes("justify-end w-full"):  # v4.15
                ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(None)).props("flat data-key=A").classes("mll-cancel")  # v4.15
                ui.button("Öffnen (Ö)", on_click=lambda: dlg.submit(table.selected[0]["path"] if table.selected else None)).props("color=primary data-key=Ö").classes("mll-default")  # v4.15
        refresh()  # v4.15
        choice = await dlg  # v4.15
        web_dialogs.safe_delete(dlg)  # v4.15
        if not choice:  # v4.15
            return  # v4.15
        logger.info("Sicherungsdatei oeffnen: %s", choice)  # v4.15
        await self.page.commands.run_command(lambda: self.page.wb.Load(filename=choice), "Sicherungsdatei öffnen", live=False)()  # v4.15  # v1.04
        _AUTOSAVE["sig_saved"] = None  # v4.15
        _AUTOSAVE["sig_clean"] = False  # v6.22: die Sicherungsdatei weicht von der Hauptdatei ab: beim Beenden fragen
        try:  # v4.15: der gewaehlte Ordner wird der Sicherungsordner
            cfg = self.incr_config()  # v4.15
            cfg.setdefault("base", self.incr_default_target()["base"])  # v4.15
            cfg["dir"] = os.path.dirname(choice)  # v4.15
            self.incr_config_save(cfg)  # v4.15
        except Exception:                                  # noqa: BLE001  # v4.15
            logger.debug("Sicherungsordner nicht gemerkt", exc_info=True)  # v4.15

    async def on_drop(self, e):
        """Eine MLL_PGF-Datei wurde auf die Tabelle gezogen: nach Rueckfrage wie "PGF-Datei lesen" laden"""
        import proggen.M18_Save_Load as M18
        a = e.args if isinstance(e.args, dict) else {}
        name = str(a.get("name", "?"))
        if a.get("error") == "type":
            ui.notify(tr("'{name}' ist keine MLL_PGF-Datei (*.MLL_pgf).", name=name), type="warning")  # v2.16
            return
        if a.get("error"):
            ui.notify(tr("Die Datei '{name}' konnte nicht übertragen werden: {meldung}", name=name, meldung=a.get('msg', '')), type="negative")  # v2.16
            return
        path = _DROPPED.pop(a.get("token"), None)
        if not path or not os.path.exists(path):
            ui.notify("Die Datei wurde nicht gefunden. Bitte noch einmal ziehen.", type="warning")
            return
        folder = os.path.dirname(path)
        try:
            if self.page.state["busy"]:
                ui.notify("Es läuft noch ein Vorgang - bitte warten.", type="warning")
                return
            extra = tr('\n\nEs wurde nur die erste von {anzahl} Dateien übernommen.', anzahl=a['count']) if int(a.get("count") or 1) > 1 else ""  # v2.20
            with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[560px] max-w-full"):
                ui.label("PGF-Datei laden").classes("text-h6")
                ui.label(tr("Die Datei '{name}' laden?{extra}", name=name, extra=extra)).style("white-space: pre-line")  # v2.16
                with ui.row().classes("justify-end w-full"):
                    ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(False)).props("flat data-key=A").classes("mll-cancel")
                    ui.button("Laden (J)", on_click=lambda: dlg.submit(True)).props("color=primary data-key=J").classes("mll-default")
            answer = await dlg
            web_dialogs.safe_delete(dlg)
            if answer:
                await self.page.commands.run_command(lambda: M18.Read_PGF(path), f"PGF laden: {name}", live=False)()  # v1.04
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def area_snapshot(self, target: str):  # v6.24: aktueller Stand aller Arbeitsmappen in den Ordner target (Duplizieren, Exportieren eines Arbeitsbereichs)
        import ExcelAPI.XLA_Application as P01  # v6.24
        self.page.table.sync_all_sheets()  # v6.24  # v6.74
        for w in list(P01.Workbooks):  # v6.24
            w.Save(filename=os.path.join(target, userdata.flat(self.page.ctrl.tempworkbookFilname) + "_" + w.Name + ".json"))  # v6.24
