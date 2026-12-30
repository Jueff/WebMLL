# Datei-Version: 1.07 (2026-12-30) - quit.py
# ----------------------------------------------------------------------------------------------
# Name:           quit.py
# Path:           _web/main/quit.py
# Version:        1.07
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.07  2026-12-30  Issue 532 (3.10): nach dem Speichern wird der Stand vor dem Wiederherstellen verworfen. Zeilen mit '# v1.07'
#   1.06  2026-12-30  Nach dem Beenden schließt sich das Fenster der App, im Browser gibt es den Knopf „Diese Seite schließen“. Zeilen mit '# v1.06'
#   1.05  2026-12-30  Issue 531 (2.9): Herunterfahren und Neustart des Raspberry Pi erkennen auch Vorgänge in anderen Browserfenstern. Zeilen mit '# v1.05'
#   1.04  2026-12-28  Issues 423 und 445: Rückfrage, wenn beim Beenden noch ein Vorgang läuft. Trennen und Speichern laufen neben der Oberfläche. Zeilen mit '# v1.04'
#   1.03  2026-12-28  Issue 452: Text im Dialog „Programm beenden?“ ohne „Tk-Version“. Zeilen mit '# v1.03'
#   1.02  2026-12-28  Issue 416: nach einem gescheiterten Speichern fragt das nächste Beenden. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.74 (Issue 234): Tabelle, Spalten, Auswahl und Befehle ueber die neuen Bereiche. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Beenden: Programm beenden, Raspberry Pi herunterfahren oder neu starten.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import logging
import shutil
import subprocess

from nicegui import app as nicegui_app, context, run, ui

from _web import web_dialogs
from _web.main.saving import _AUTOSAVE  # v1.04
from _web.web_shared_jobs import SHARED_JOBS  # v1.04
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


def systemctl_path() -> str:
    return shutil.which("systemctl") or "/usr/bin/systemctl"


def sudo_allows(action: str) -> bool:
    """Darf dieser Benutzer "sudo systemctl <action>" ohne Passwort ausfuehren? (sudo -n -l prueft nur, fuehrt nichts aus)"""
    try:
        return subprocess.run(["sudo", "-n", "-l", systemctl_path(), action], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _current_language_number() -> int:  # v2.46
    """Nummer der eingestellten Sprache (0 Deutsch, 1 English ...); 0, wenn sie sich nicht ermitteln laesst"""  # v2.46
    try:  # v2.46
        from _web import web_i18n  # v2.46
        n = web_i18n.current_language()  # v2.46
        return n if isinstance(n, int) and 0 <= n < 7 else 0  # v2.46
    except Exception:                                  # noqa: BLE001  # v2.46
        return 0  # v2.46


def safe_shutdown(ctrl):  # v3.24
    """Programm beenden: vorher jede offene serielle Verbindung schliessen und einen Waechter starten, der den Prozess nach einer Frist hart beendet, falls er haengen bleibt
    (Rueckmeldung des Excel-Entwicklers: Nach Beenden blieb manchmal die serielle Schnittstelle verbunden, der Serverprozess lebte weiter, der COM Port war gesperrt)."""  # v3.24
    try:  # v3.24
        from headless import headless_shutdown  # v3.24
        import mlpyproggen.Prog_Generator as _PG_exit  # v3.24
        headless_shutdown.force_close_serial(ctrl, getattr(_PG_exit, "global_controller", None))  # v3.24
        headless_shutdown.start_exit_watchdog()  # v3.24
    except Exception:                                      # noqa: BLE001  # v3.24
        logger.debug("Beenden: Absicherung nicht gestartet", exc_info=True)  # v3.24
    nicegui_app.shutdown()  # v3.24


class Quit:
    """Beenden der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    # def close_session(self, save: bool) -> bool:  # v1.04 (entfallen)
    async def may_interrupt(self) -> bool:  # v1.04
        """Läuft noch ein Vorgang (auch in einem anderen Browserfenster), beendet das Programm ihn nur nach ausdrücklicher Bestätigung"""  # v1.04
        for _ in range(50):  # v1.04: eine laufende Zwischensicherung dauert nur kurz, dafür keine Frage
            if not _AUTOSAVE["running"]:  # v1.04
                break  # v1.04
            await asyncio.sleep(0.1)  # v1.04
        if not (self.page.state["busy"] or SHARED_JOBS["transfer"] or SHARED_JOBS.get("flash")):  # v1.04
            return True  # v1.04
        with ui.dialog() as dlg, ui.card().classes("w-[520px] max-w-full"):  # v1.04
            ui.label("Es läuft noch ein Vorgang").classes("text-h6")  # v1.04
            ui.label("Zum Beispiel wird gerade ein Programm übersetzt oder hochgeladen. Wird das Hochladen unterbrochen, startet die LichtMaschine eventuell nicht mehr und muss neu programmiert werden.")  # v1.04
            with ui.row().classes("justify-end w-full"):  # v1.04
                ui.button("Trotzdem beenden (T)", on_click=lambda: dlg.submit(True)).props("color=negative outline data-key=T")  # v1.04
                ui.button("Warten (W)", on_click=lambda: dlg.submit(False)).props("color=primary data-key=W").classes("mll-default mll-cancel")  # v1.04
        answer = await dlg  # v1.04
        web_dialogs.safe_delete(dlg)  # v1.04
        if answer:  # v1.04
            logger.warning("Beenden trotz laufendem Vorgang bestätigt")  # v1.04
        return bool(answer)  # v1.04

    async def close_session(self, save: bool) -> bool:  # v1.04
        """Programm ordentlich abschliessen (Shapes nachfuehren, Seiteneinstellungen sichern, Arduino trennen, Workbook speichern,
        Zwischensicherung loeschen). False bei einem Fehler (dann wurde nichts beendet). Trennen und Schreiben laufen im Worker, die Oberfläche antwortet weiter."""  # v1.04
        note = ui.notification(tr("Das Programm wird beendet …"), spinner=True, timeout=None)  # v1.04
        SHARED_JOBS["n"] += 1  # so lange keine Befehle annehmen  # v1.04
        try:
            try:  # v1.87
                from _web import web_servotest  # v1.87
                # web_servotest.stop_all(wait=True)  # Servo Test: Wert 0 und Direktmodus beenden, bevor die Verbindung zum Arduino getrennt wird  # v1.87  # v1.04 (entfallen)
                web_servotest.stop_all()  # Servo Test: Wert 0 und Direktmodus beenden, bevor die Verbindung zum Arduino getrennt wird  # v1.87  # v1.04
                from _web import web_servotest2  # v1.91
                # web_servotest2.stop_all(wait=True)  # Servo Test 2: Direktmodus beenden  # v1.91  # v1.04 (entfallen)
                web_servotest2.stop_all()  # Servo Test 2: Direktmodus beenden  # v1.91  # v1.04
                from _web import web_soundtest as _sound_page  # v1.95
                # _sound_page.stop_all(wait=True)  # Sound Test: laufenden Impuls beenden, Direktmodus beenden  # v1.95  # v1.04 (entfallen)
                _sound_page.stop_all()  # Sound Test: laufenden Impuls beenden, Direktmodus beenden  # v1.95  # v1.04
                from _web import web_z21 as _z21_page  # v2.05
                _z21_page.stop_all()  # Z21 Simulator: UDP-Socket schliessen  # v2.05
            except Exception:                      # noqa: BLE001  # v1.87
                logger.debug("Servo Test nicht gestoppt", exc_info=True)  # v1.87
            await run.io_bound(self._save_and_disconnect, save)  # v1.04
        except Exception as ex:                  # noqa: BLE001
            logger.exception("Beenden: Speichern fehlgeschlagen")
            self.page.saving.mark_unsaved()  # v1.02: beim nächsten Versuch fragen, damit „Beenden ohne Speichern“ möglich ist
            ui.notify(tr('Fehler beim Speichern: {ex}', ex=ex), type="negative")  # v2.16
            return False
        finally:  # v1.04
            SHARED_JOBS["n"] = max(0, SHARED_JOBS["n"] - 1)  # v1.04
            note.dismiss()  # v1.04
        self.page.saving.remove_autosave()                          # normal beendet: die Zwischensicherung wird nicht mehr gebraucht
        return True

    def _save_and_disconnect(self, save):  # v1.04
        """Der langsame Teil von close_session, im Worker-Thread"""
        try:  # v1.04
            self.page.ctrl._wait_sent(3.0)  # v1.04: letzte Nachrichten der Testseiten
        except Exception:                      # noqa: BLE001  # v1.04
            logger.debug("Letzte Nachrichten nicht abgewartet", exc_info=True)  # v1.04
        if save:
            self.page.table.sync_all_sheets()                  # Top_val/TopLeftCell_Row der Shapes zur Zeile passend speichern  # v1.01
            try:
                if self.page.state.get("colorcheck") is not None:     # nur wenn die Seite Farb Test aufgebaut wurde (sie entsteht beim ersten Oeffnen)
                    self.page.state["colorcheck"].save_config()      # letzte Farbe, LED, Palette der Seite Farb Test
            except Exception:                  # noqa: BLE001
                logger.debug("Farbtest-Einstellungen nicht gesichert", exc_info=True)
        if not save:
            self.page.saving.keep_discarded_state()  # v4.02: verworfene Aenderungen aufheben (Angebot beim naechsten Start)
        self.page.ctrl.shutdown_program(save=save)
        if save:  # v1.07
            self.page.saving.forget_before_restore()  # v1.07

    async def power_action(self, reboot: bool):
        """Raspberry Pi herunterfahren oder neu starten: erst Programm ordentlich beenden (mit oder ohne Speichern), dann
        "sudo systemctl poweroff|reboot". Vorher wird geprueft, dass sudo das ohne Passwort erlaubt, damit das Programm nicht beendet
        wird und der Rechner dann doch weiterlaeuft."""
        action, what = ("reboot", "neu starten") if reboot else ("poweroff", "herunterfahren")
        # if self.page.state["busy"]:  # v1.05 (entfallen)
            # ui.notify("Es läuft noch ein Vorgang - bitte warten.", type="warning")  # v1.05 (entfallen)
            # return  # v1.05 (entfallen)
        if not await self.may_interrupt():  # v1.05
            return  # v1.05
        if not await run.io_bound(sudo_allows, action):
            ui.notify(tr("Der Raspberry Pi kann nicht {what}: Dem Dienstbenutzer fehlt die sudo-Regel für 'systemctl {action}'. Abhilfe: im Ordner pi 'sudo bash install_pi.sh --no-check' ausführen.", what=what, action=action), type="negative", timeout=15000)  # v2.16
            return
        unchanged = self.page.saving.nothing_to_save()  # v6.22: seit dem Laden bzw. dem letzten dauerhaften Speichern nichts geaendert: keine Frage nach dem Speichern (gesichert wird trotzdem), nur die Bestaetigung
        with ui.dialog() as dlg, ui.card().classes("w-[560px] max-w-full"):
            ui.label(tr('Raspberry Pi {what}?', what=what)).classes("text-h6")  # v2.16
            ui.label((tr('Das Programm wird beendet. Mit "Speichern" werden vorher die Tabellen und die Konfiguration gesichert. ') if not unchanged else "")  # v2.20  # v6.22
                     + (tr('Danach startet der Raspberry Pi neu.') if reboot else  # v2.20
                        tr('Danach fährt der Raspberry Pi herunter. Erst wenn die grüne LED nicht mehr blinkt, darf der Strom getrennt werden.')))  # v2.20
            with ui.row().classes("justify-end w-full"):
                ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(None)).props("flat data-key=A").classes("mll-cancel")
                if not unchanged:  # v6.22
                    ui.button("Ohne Speichern (O)", on_click=lambda: dlg.submit("nosave")).props("color=negative outline data-key=O")  # v6.22 (eingerueckt)
                ui.button(tr('Speichern und {what} (S)', what=what), on_click=lambda: dlg.submit("save")).props(  # v2.16
                    "color=primary data-key=S").classes("mll-default")
        choice = await dlg
        web_dialogs.safe_delete(dlg)
        if choice is None:
            return
        _power_lang = _current_language_number()                                  # v5.66: vor dem Schliessen merken (danach liefert das Programm Deutsch)
        if not await self.close_session(choice == "save"):  # v1.04
            return
        logger.info("Raspberry Pi wird %s (%s)", what, "mit Speichern" if choice == "save" else "ohne Speichern")
        ui.navigate.to(f"/heruntergefahren?reboot={1 if reboot else 0}&lang={_current_language_number()}")  # v2.46
        self.notify_other_clients("reboot" if reboot else "poweroff", choice == "save", _power_lang)            # v5.66: die anderen Browser
        await asyncio.sleep(2.5)                                              # Zeit, die Abschlussseite auszuliefern
        subprocess.Popen(["sudo", "-n", systemctl_path(), action])

    def notify_other_clients(self, kind, saved, lang):  # v5.66
        """Beenden: Meldung mit Knopf Neu verbinden an alle anderen Browser (der eigene wechselt auf /beendet bzw. /heruntergefahren)"""  # v5.66
        try:  # v5.66
            from _web import web_shutdown_notice  # v5.66
            web_shutdown_notice.broadcast(kind, saved, skip=context.client, lang=lang)  # v5.66
        except Exception:                                  # noqa: BLE001  eine Meldung darf das Beenden nie verhindern  # v5.66
            logger.debug("Beenden: andere Browser nicht benachrichtigt", exc_info=True)  # v5.66

    async def quit_program(self):
        if not await self.may_interrupt():  # v1.04: vor der Frage nach dem Speichern
            return  # v1.04
        if self.page.saving.nothing_to_save():  # v6.22: nichts geaendert: keine Rueckfrage, es wird wie bei 'Speichern und beenden' gesichert (die Einstellungen, zum Beispiel der Anschluss der LichtMaschine, gehen nicht verloren)
            logger.info("Beenden: seit dem letzten Sichern nichts geaendert, keine Rueckfrage")  # v6.22
            await self.finish_quit("save")  # v6.22
            return  # v6.22
        with ui.dialog() as dlg, ui.card():
            ui.label("Programm beenden?").classes("text-h6")
            # ui.label("Beim Speichern werden die Tabellen und die Konfiguration wie beim Beenden der "  # v1.03 (entfallen)
                     # "Tk-Version gesichert.")  # v1.03 (entfallen)
            ui.label("Beim Speichern werden die Tabellen, die Muster und die Einstellungen gesichert.")  # v1.03
            with ui.row():
                ui.button("Speichern und beenden (S)", on_click=lambda: dlg.submit("save")).props(
                    "color=primary data-key=S").classes("mll-default")
                ui.button("Beenden ohne Speichern (O)", on_click=lambda: dlg.submit("nosave")).props(
                    "color=negative outline data-key=O")
                ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(None)).props("flat data-key=A").classes("mll-cancel")
        choice = await dlg
        try:
            web_dialogs.safe_delete(dlg)
        except Exception:                                  # noqa: BLE001  (die Seite wurde inzwischen neu geladen: der Dialog ist schon weg)
            logger.debug("Beenden-Dialog nicht entfernt", exc_info=True)
        if choice is None:
            return
        await self.finish_quit(choice)  # v6.22

    async def finish_quit(self, choice):  # v6.22: Beenden nach der Wahl im Dialog oder ohne Rueckfrage (unveraenderter Stand)
        zugziel_view = self.page.zugziel_state.get('view')  # v6.47
        if zugziel_view is not None:  # v6.47
            if zugziel_view.building:  # v6.47
                ui.notify(tr('Es läuft noch ein Vorgang. Bitte warten.'), type='warning')  # v6.47
                return  # v6.47
            if choice == 'save' and not await zugziel_view.save():  # v6.47
                return  # v6.47
        _close_lang = _current_language_number()                      # vor dem Schliessen merken: danach liefert das Programm Deutsch  # v2.46
        if not await self.close_session(choice == "save"):  # v1.04
            return
        logger.info("Programm wird beendet (%s)", "mit Speichern" if choice == "save" else "ohne Speichern")
        try:
            # ui.navigate.to(f"/beendet?saved={1 if choice == 'save' else 0}&lang={_close_lang}")     # Abschlussseite statt Abfrage-Fenster  # v2.46  # v1.06 (entfallen)
            # Abschlussseite an die Stelle der Oberfläche setzen: Ein Fenster ohne Vorgeschichte darf sich selbst schließen (mll_js/close_page.js)  # v1.06
            ui.run_javascript(f"location.replace('/beendet?saved={1 if choice == 'save' else 0}&lang={_close_lang}')")  # v1.06
            self.notify_other_clients("quit", choice == "save", _close_lang)                                      # v5.66: die anderen Browser: Meldung mit Knopf Neu verbinden
            await asyncio.sleep(2.0)                                              # Zeit, die Seite auszuliefern
        except Exception:                                  # noqa: BLE001  (Seite nicht mehr da: trotzdem beenden)
            logger.debug("Abschlussseite nicht gezeigt", exc_info=True)
        safe_shutdown(self.page.ctrl)  # v3.24
