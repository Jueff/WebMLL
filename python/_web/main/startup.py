# Datei-Version: 1.03 (2026-12-31) - startup.py
# ----------------------------------------------------------------------------------------------
# Name:           startup.py
# Path:           _web/main/startup.py
# Version:        1.03
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-31  Startseite: die gewählte LichtMaschine wird im Blatt gespeichert (vorher galt eine MoLLi als Pico Zero). Zeilen mit '# v1.03'
#   1.02  2026-12-30  Issue 530: Kachel Uno stellt den Uno ein. Zeilen mit '# v1.02'
#   1.01  2026-12-27  Solange die Frage „Wiederherstellen“ offen ist, warten Verbinden, Prüfungen, Startseite und Erweiterungen: sie liefen bisher mit dem
#                     alten Stand, bevor der Anwender gewählt hatte; das Zwischenspeichern überschrieb dabei die angebotene Sicherung. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.75, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Startablauf: Zwischenspeichern im Takt, Wiederherstellen, Meldungen vom Start, automatisch verbinden, fehlende
Erweiterungen, Startseite fuer Einsteiger.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import logging

from nicegui import run, ui

from _web import web_dialogs, web_tabs
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

_RECOVERY = {"checked": False, "open": False, "owner": None}  # v1.01: open: der Anwender hat noch nicht gewählt, ob er den gesicherten Stand laden will; owner: Fenster mit der Frage
_STARTPAGE = {"done": False, "open": False}  # v5.23: die Startseite wird einmal je Programmlauf gezeigt
_AUTOCONNECT = {"done": False}  # v4.14: Verbinden beim Start nur einmal je Programmlauf (nicht bei jedem neuen Browserfenster)


class Startup:
    """Startablauf der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.client = None  # v1.01

    def build(self):
        """Zeitgeber fuer den Start anmelden"""
        self.client = ui.context.client  # v1.01
        ui.timer(5.0, self.autosave_tick)  # v6.68  # v1.01
        if not _RECOVERY["checked"]:
            _RECOVERY["checked"] = True
            _RECOVERY.update(open=True, owner=self.client)  # v1.01: schon jetzt, die folgenden Zeitgeber warten darauf
            ui.timer(0.8, self.offer_recovery, once=True)  # v6.68  # v1.01
        elif _RECOVERY["open"]:  # v1.01: die Frage steht noch in einem anderen Fenster
            ui.timer(0.5, self.take_over_recovery, once=True)  # v1.01

        ui.timer(1.5, self.run_startup_tasks, once=True)  # v1.79

        if not _AUTOCONNECT["done"]:  # v4.14: einmal je Programmlauf, parallel zum Laden der Tabellen
            _AUTOCONNECT["done"] = True  # v4.14
            ui.timer(2.0, self.startup_autoconnect, once=True)  # v4.14  # v6.70  # v1.01
        ui.timer(3.0, self.startup_extensions, once=True)  # v3.98: die geöffnete Datei benutzt eine ausgeschaltete Erweiterung?
        if not _STARTPAGE["done"]:  # v5.23: Startseite fuer Einsteiger, einmal je Programmlauf
            _STARTPAGE["done"] = True  # v5.23
            ui.timer(1.0, self.startup_startpage, once=True)  # v5.23

    async def autosave_tick(self):  # v1.01
        if not _RECOVERY["open"]:  # sonst überschriebe der ungewählte Stand die Sicherung, nach der gefragt wird
            await self.page.saving.autosave_tick()

    async def offer_recovery(self):  # v1.01
        """Frage nach dem gesicherten Stand stellen. Bis zur Antwort (und dem Laden) bleibt _RECOVERY["open"] gesetzt."""
        client = ui.context.client

        def closed():  # Fenster ohne Wahl geschlossen: das nächste Fenster fragt wieder, die Abläufe vom Start laufen dann dort
            if _RECOVERY["open"] and _RECOVERY["owner"] is client:
                _RECOVERY.update(checked=False, open=False)
                _AUTOCONNECT["done"] = _STARTPAGE["done"] = False
        client.on_delete(closed)
        try:
            await self.page.saving.offer_recovery()
        finally:
            if not web_dialogs.page_gone(client):
                _RECOVERY["open"] = False

    async def take_over_recovery(self):  # v1.01
        """Wird das Fenster mit der Frage neu geladen oder geschlossen, stellt dieses Fenster sie noch einmal. Beim Neuladen baut sich die neue Seite auf,
        bevor die alte getrennt ist: deshalb wird gewartet, statt nur beim Aufbau zu prüfen."""
        while _RECOVERY["open"] and not web_dialogs.page_gone(self.client):
            if not _RECOVERY["owner"].has_socket_connection:
                _RECOVERY["owner"] = self.client
                ui.timer(0, self.startup_autoconnect, once=True)  # die Abläufe des alten Fensters enden mit ihm (recovery_decided)
                ui.timer(0, self.startup_startpage, once=True)
                await self.offer_recovery()
                return
            await asyncio.sleep(0.5)

    async def recovery_decided(self) -> bool:  # v1.01
        """Wartet, bis der Anwender über den gesicherten Stand entschieden hat. False: dieses Fenster gibt es nicht mehr, nichts weiter tun."""
        while _RECOVERY["open"] and not web_dialogs.page_gone(self.client):
            await asyncio.sleep(0.2)
        return not web_dialogs.page_gone(self.client) and self.client.has_socket_connection  # ein getrenntes Fenster führt nichts mehr aus

    async def startup_autoconnect(self):  # v1.01
        if await self.recovery_decided():
            await self.page.connection.startup_autoconnect()

    async def run_startup_tasks(self):  # v1.79
        """Fragen und Meldungen vom Start des Programms (es war noch kein Browser da) jetzt zeigen und die zurueckgestellte Pruefung der ARDUINO Bibliotheken ausfuehren"""  # v1.79
        if not await self.recovery_decided():  # v1.01
            return  # v1.01
        from headless import headless_startup as startup  # v1.79
        pending, messages = startup.take_pending(), startup.take_messages()  # v1.79
        if not pending and not messages:  # v1.79
            return  # v1.79

        def work():  # v1.79
            import ExcelAPI.XLA_Application as xla  # v1.79
            if messages:  # v1.79
                xla.MsgBox(startup.message_text(messages), 64, "Meldungen beim Start des Programms")  # v1.79
            for name, func in pending:  # v1.79
                try:  # v1.79
                    func()  # v1.79
                except Exception:                                  # noqa: BLE001  # v1.79
                    logger.exception("%s ist fehlgeschlagen", name)  # v1.79
        weblog = getattr(self.page.ctrl, "weblog", None)  # v1.93
        if weblog is not None:  # v1.93
            weblog.last_result = None                  # Ergebnis des Log-Fensters fuer diesen Lauf neu bestimmen  # v1.93
        await self.page.run_in_worker(work)  # v1.79  # v6.74
        if weblog is not None:  # v1.93
            weblog.close_later_if_ok()                 # wie nach jedem Befehl: das Fenster der Installation nach Erfolg nach 10 s schliessen  # v1.93
        self.page.update.update_lib_version()                           # die Pruefung der Bibliotheken beim Start ist fertig: Version der MobaLedLib lesen  # v2.02
        self.page.table.show(self.page.state["ws"])  # v1.79  # v6.74

    async def startup_extensions(self):  # v3.98
        waited = _RECOVERY["open"]  # v1.01
        if not await self.recovery_decided():  # v1.01
            return  # v1.01
        if waited:  # v1.01: wie beim normalen Start: die Startseite geht zuerst auf
            await asyncio.sleep(2)  # v1.01
        for _ in range(7200):  # v5.23: solange die Startseite offen ist, kommt die Frage nach den Erweiterungen nicht dazwischen
            if not _STARTPAGE["open"]:  # v5.23
                break  # v5.23
            await asyncio.sleep(0.5)  # v5.23
        if await self.page.graphics.offer_extensions():  # v3.98  # v6.71
            self.page.table.show(self.page.state["ws"])  # v3.98  # v6.74

    async def start_with_choice(self, central, machine):  # v5.23: Knopf Anfangen der Startseite
        """Tabellen anderer Zentralen verbergen, die Tabelle der Zentrale oeffnen, Startprogramm der LichtMaschine laden, Board einstellen"""  # v5.23  # v5.74
        import proggen.M02_Public as M02
        import proggen.M18_Save_Load as M18
        from _web import web_startpage as SP  # v5.23
        page_ids = {}  # v5.23
        for w_ in self.page.wb.sheets:  # v5.23
            if getattr(w_, "Visible", True) is False:  # v5.23
                continue  # v5.23
            try:  # v5.23
                page_ids[w_.Name] = str(w_.Cells(M02.SH_VARS_ROW, M02.PAGE_ID_COL)).strip()  # v5.23
            except Exception:                              # noqa: BLE001  # v5.23
                logger.debug("Kennung der Tabelle %s nicht gelesen", w_.Name, exc_info=True)  # v5.23
        hide, show_, target = SP.plan_sheets(page_ids, central)  # v5.23
        target_ws = None  # v5.23
        for w_ in self.page.wb.sheets:  # v5.23
            if w_.Name in hide:  # v5.23
                w_.user_hidden = True  # v5.23
            elif w_.Name in show_:  # v5.23
                w_.user_hidden = False  # v5.23
                if w_.Name == target:  # v5.23
                    target_ws = w_  # v5.23
        if target_ws is None:  # v5.23
            ui.notify(tr("Die Tabelle der gewählten Zentrale wurde nicht gefunden."), type="warning")  # v5.23
            return  # v5.23
        self.page.table.activate(target_ws)  # v5.23  # v6.74
        self.page.sheet_tabs.rebuild_sheet_tabs()  # v5.23  # v6.71
        program = SP.program_file(self.page.here, machine, central)  # v5.23
        logger.info("Startseite: Zentrale %s, LichtMaschine %s, Tabelle %s, Startprogramm %s", central, machine, target, program or "-")  # v5.23  # v5.74

        def work():  # v5.23
            import proggen.M28_Diverse as _M28  # v5.23
            if program:  # v5.23
                M18.Read_PGF(program, True)  # v5.23: in die aktive Tabelle
            board_kind = SP.board_of(machine)  # v5.34: Board aus csv/Lichtmaschinen_prop.json (Nano, ESP32, Pico)
            if board_kind == "ESP32":  # v5.34
                board = M02.BOARD_ESP32  # v5.23
            elif board_kind == "Pico":  # v5.34
                board = M02.BOARD_PICO  # v5.23
            elif board_kind == "Uno":  # v1.02
                board = M02.BOARD_UNO_NORM  # v1.02
            else:  # v5.23: Nano: einen schon eingestellten Nano behalten (Bootloader), sonst Nano mit neuem Bootloader
                board = None if str(_M28.Get_Old_Board(True)).startswith("--board arduino:avr:nano") else M02.BOARD_NANO_NEW  # v5.23
            if board:  # v5.23
                _M28.Change_Board_Typ(True, board)  # v5.23
        await self.page.commands.run_command(work, tr("Startseite: Tabelle vorbereiten"), live=False)()  # v5.23  # v6.74
        from _web.forms.options import store_sheet_device  # v1.03
        store_sheet_device(target_ws, machine)  # v1.03: nach dem Laden des Startprogramms, sonst überschreibt es die Wahl
        self.page.table.show(self.page.state["ws"])  # v5.23  # v6.74

    async def startup_startpage(self):  # v5.23
        """Startseite fuer Einsteiger (Einstellung ShowStartPage, Vorgabe an)"""  # v5.23
        from _web import web_startpage as SP  # v5.23
        if not SP.is_enabled(self.page.ctrl):  # v5.23
            return  # v5.23
        if not await self.recovery_decided():  # v1.01
            return  # v1.01
        for _ in range(50):  # v5.23
            if not self.page.state["busy"]:  # v5.23
                break  # v5.23
            await asyncio.sleep(0.1)  # v5.23

        async def sp_detect():  # v5.23
            own_port, other_port = self.page.connection._stored_ports()  # v5.23  # v6.70
            all_found = []  # v5.93
            found = await run.io_bound(self.page.connection._search_lichtmaschine, own_port, other_port, "", all_found)  # v5.23  # v5.93: auch die Liste aller gefundenen Geraete  # v6.70
            if not found:  # v5.23
                return None, "", ["%s (%s)" % (dev, typ) for dev, typ in all_found]  # v5.93: bei mehreren Geraeten nennt die Startseite sie
            return SP.machine_for_port_type(found[1]), found[0]  # v5.23
        _STARTPAGE["open"] = True  # v5.23
        try:  # v5.23
            res = await SP.show_start_page(self.page.here, tr, detect=sp_detect, beginner=web_tabs.is_beginner_mode(self.page.ctrl))  # v5.23
        except Exception:                                  # noqa: BLE001  # v5.23
            logger.exception("Startseite fehlgeschlagen")  # v5.23
            res = None  # v5.23
        finally:  # v5.23
            _STARTPAGE["open"] = False  # v5.23
        if not res:  # v5.23
            return  # v5.23
        if res.get("hide"):  # v5.23
            SP.save_hide(self.page.ctrl)  # v5.23
        if res.get("excel"):  # v5.99 (Issue 107): Umsteiger von der Excel-Version
            try:  # v5.99
                self.page.ctrl.setConfigData(web_tabs.BEGINNER_PARAM, "0")  # v5.99: Anfaenger-Modus aus
                self.page.ctrl.SaveConfigData()  # v5.99
            except Exception:                              # noqa: BLE001  # v5.99
                logger.warning("Anfaenger-Modus nicht ausgeschaltet", exc_info=True)  # v5.99
            logger.info("Startseite: Umsteiger von Excel, Daten uebernehmen")  # v5.99
            await self.page.commands.run_command(lambda: __import__("proggen.F00_mainbuttons", fromlist=["x"]).UserForm_Options._web_import_info(), tr("Importieren v. altem Programm"), live=False)()  # v5.99: wie Menue Datei, Importieren v. altem Programm  # v6.74
            ui.navigate.reload()                           # v5.99: ohne Anfaenger-Modus sind wieder alle Reiter und Funktionen da
            return  # v5.99
        if res.get("go") and res.get("central") and res.get("machine"):  # v5.23
            await self.start_with_choice(res["central"], res["machine"])  # v5.23
