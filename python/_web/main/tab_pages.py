# Datei-Version: 1.04 (2026-12-30) - tab_pages.py
# ----------------------------------------------------------------------------------------------
# Name:           tab_pages.py
# Path:           _web/main/tab_pages.py
# Version:        1.04
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-30  Issue 534: Zugzielanzeiger mit beschädigter Datei: Hinweis mit Pfad, Sicherung verwenden. Zeilen mit '# v1.04'
#   1.03  2026-12-30  Issue 531: Testseiten arbeiten nach einem kurzen Abriss der Verbindung zum Browser weiter. Zeilen mit '# v1.03'
#   1.02  2026-12-28  Die Umschaltung der Registerkarte durch Makros geht an das bediente Fenster (web_active_window). Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issues 417 und 419: Bezugsstand der Muster, Meldung bei unlesbaren Mustern. Zeilen mit '# v7.03'
#   1.00  2026-12-25  Neu (Version 6.75, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Reiter: Behaelter der Reiter anlegen, Seiten beim ersten Oeffnen aufbauen, Wechsel des Reiters
(on_tab), Reiter mit Option ein- und ausblenden, Reiter aus der Adresse (/Farbtest) oder aus einem Makro oeffnen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import logging
import os  # v1.04
import time

from nicegui import context, ui

import userdata  # v1.04

from _web import web_dcckeyboard
from _web import web_active_window  # v1.02
from _web import web_dialogs
from _web import web_serial_page
from _web import web_servotest
from _web import web_servotest2
from _web import web_soundtest
from _web import web_tabs
from _web.web_js import font_scales
from _web.web_logic import TOOLBAR_ICON_PX, connect_device_label, icon_scale, monitor_left_for_sheet, translate_connect_status
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

_PATT = {"page": None}                                   # v1.39  Seite des Patterngenerators (wird beim ersten Oeffnen des Reiters angelegt)


class TabPages:
    """Reiter der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.optional_tabs = {}                 # Reiter mit Option: Schluessel -> Reiter (build_page)
        self.patt_state = {"view": None}  # v1.39
        self.built = set()
        self.tab_state = {"cur": "pg"}
        self.pg_container = None                # Karten der Reiter (pg: build_page, sonst build)
        self.farb_container = None
        self.servo_container = None
        self.servo2_container = None
        self.sound_container = None
        self.dcc_container = None
        self.z21_container = None
        self.platform_container = None
        self.patt_container = None
        self.mon_container = None
        self.zugziel_container = None
        self.sv_container = None

    def build(self, mark, lazy):
        """Karten der Reiter anlegen. mark: Zeitmarke ins Protokoll; lazy: Seiten erst beim ersten Oeffnen aufbauen (MLL_LAZY_TABS)"""
        # ---- Karte Serial Monitor
        self.mon_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")
        with self.mon_container:
            web_serial_page.build(self.page.ctrl, self.page.commands.run_command, {"toggle": self.page.connection.connect_from_header, "status": self._serial_status, "sheet_port": lambda: self.page.connection._stored_ports()[0],  # v6.70  # v6.74
                                                      "texts": (tr("Verbinden"), tr("Trennen"))})  # v5.52  # v5.53: der Knopf heisst nur Verbinden
        self.mon_container.set_visibility(False)
        mark("Serial Monitor")

        # ---- Zugzielanzeiger: eigener ESP32, gemeinsame Studio-Laufzeit und PlatformIO.  # v6.47
        self.zugziel_container = ui.column().classes('w-full').style('flex:1 1 0;min-height:0;overflow:hidden;flex-wrap:nowrap')  # v6.47
        self.zugziel_container.set_visibility(False)  # v6.47
        self.page.zugziel_state = {'view': None}  # v6.47

        # ---- Sicherungsverteiler PRO: Nano (ATMEGA) mit ACS712 und Display; Werkzeugleiste, Geräteauswahl und Build wie der Programm Generator  # v6.60
        self.sv_container = ui.column().classes('w-full').style('flex:1 1 0;min-height:0;overflow:hidden;flex-wrap:nowrap')  # v6.60
        self.sv_container.set_visibility(False)  # v6.60

        # ---- Karte Patterngenerator (Version 1.39): wird erst beim ersten Oeffnen aufgebaut, die Arbeitsmappe gibt es nur einmal
        self.patt_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: hidden; flex-wrap: nowrap")  # v1.39
        self.patt_container.set_visibility(False)  # v1.39

        self.page.settings.build()

        mark("Einstellungsseiten (Behaelter)")

        # ---- Karte Farb Test
        self.farb_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")
        self.farb_container.set_visibility(False)

        # ---- Karte Servo Test 1 (wie der Farb Test: Direktmodus zum Arduino)
        self.servo_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")  # v1.83
        self.servo_container.set_visibility(False)  # v1.83

        # ---- Karte Servo Test 2 (Direct Mode Servos: direkte Steuerung)
        self.servo2_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")  # v1.91
        self.servo2_container.set_visibility(False)  # v1.91

        # ---- Karte Sound Test (Direktmodus zum Arduino) und DCC Keyboard (Kommandos @ AAA CC 01)
        self.sound_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")  # v1.95
        self.sound_container.set_visibility(False)  # v1.95
        self.dcc_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")  # v1.95
        self.dcc_container.set_visibility(False)  # v1.95
        self.z21_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")  # v2.05
        self.z21_container.set_visibility(False)  # v2.05

        self.platform_container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")  # v6.36
        self.platform_container.set_visibility(False)  # v6.36

        if not lazy:                                  # MLL_LAZY_TABS=0: alles gleich aufbauen
            for tab_name in (*self.page.settings.settings_defs, "farb", "servo1", "servo2", "sound", "dcc", "z21", "platform"):  # v2.05  # v6.36
                self.ensure_built(tab_name)

        self.page.tabs.on_value_change(self.on_tab)

        # self.page.ctrl.web_show_page = self.web_show_page  # v1.02 (entfallen)
        self.page.ctrl.web_show_page = web_active_window.hook(context.client, "show_page", self.web_show_page)  # v1.02

    def open_start_tab(self, start_tab, fullscreen):
        """Reiter der Adresse oeffnen (start_tab), gleich im Vollbild (fullscreen)"""
        if start_tab != "pg" and not web_tabs.tab_enabled(start_tab, self.page.ctrl):                       # Adresse eines ausgeschalteten Reiters (/ServoTest2)  # v1.96
            if start_tab in web_tabs.BEGINNER_HIDDEN_TABS and web_tabs.is_beginner_mode(self.page.ctrl):  # v2.96
                ui.notify(tr('Der Reiter {reiter} gibt es im Anfänger Modus nicht. Umschalten: Programm Einstellungen, Allgemeine Einstellungen, Haken "Anfänger Modus" entfernen.', reiter=web_tabs.TAB_TITLES.get(start_tab, start_tab)), type="warning")  # v2.96
            elif start_tab == "platform":  # v6.36
                ui.notify(tr('Der Reiter {reiter} ist ausgeschaltet. Einschalten: Programm Einstellungen, Spezialeinstellungen, "Plattform Parameter anzeigen (Entwickler)".', reiter=web_tabs.TAB_TITLES.get(start_tab, start_tab)), type="warning")  # v6.36
            else:  # v2.96
                ui.notify(tr('Der Reiter {reiter} ist ausgeschaltet. Einschalten: Programm Einstellungen, "DM Servo Einstellungen anzeigen".', reiter=web_tabs.TAB_TITLES.get(start_tab, start_tab)), type="warning")  # v2.16
        elif start_tab != "pg":                                 # Adresse eines Reiters (zum Beispiel /Farbtest): wie ein Klick auf den Reiter  # v1.96
            self.page.tabs.set_value(start_tab)  # v1.82
        if fullscreen:                                        # Knopf und Beschriftung nach dem Aufbau der Seite angleichen  # v1.82
            ui.timer(0.6, lambda: ui.run_javascript("if (window.mllFull) window.mllSetFull(true)"), once=True)  # v1.82

    def apply_optional_tabs(self):  # v1.96
        """Reiter mit Option ein- oder ausblenden; ist der ausgeblendete gerade offen, zurueck zum Programm Generator"""  # v1.96
        from _web import web_tabs  # v1.96
        for key_, item_ in self.page.menu.menu_elems.items():  # v4.51: Menueeintraege Tabelle faerben und Simulator im Anfaenger Modus ausblenden
            item_.set_visibility(web_tabs.tab_enabled("progcfg", self.page.ctrl) if key_ == "progcfg" else not web_tabs.is_beginner_mode(self.page.ctrl))  # v4.51
        if self.page.tabs.value == "progcfg" and not web_tabs.tab_enabled("progcfg", self.page.ctrl):  # v4.51: Anfaenger Modus eingeschaltet, Regelseite offen: zurueck zum Programm Generator
            self.page.tabs.set_value("pg")  # v4.51
        for tab_key, element in self.optional_tabs.items():  # v1.96
            on = web_tabs.tab_enabled(tab_key, self.page.ctrl)  # v1.96
            element.set_visibility(on)  # v1.96
            if not on and self.page.tabs.value == tab_key:  # v1.96
                self.page.tabs.set_value("pg")  # v1.96
        toggle = self.page.menu.menu_elems.get('zugziel_toggle')  # v6.47
        if toggle is not None:  # v6.47
            toggle.default_slot.children[0].set_text(tr('Zugzielanzeiger ausblenden') if web_tabs.tab_enabled('zugziel', self.page.ctrl) else tr('Zugzielanzeiger anzeigen'))  # v6.47

    def _serial_status(self):  # v5.52: derselbe Text und dieselbe Farbe wie neben dem zentralen Verbindungsknopf (refresh_status)
        try:
            _open = bool(self.page.ctrl.is_connection_open())
        except Exception:                                  # noqa: BLE001
            _open = False
        try:
            _sheet = self.page.connection._stored_ports()[0]  # v6.70
        except Exception:                                  # noqa: BLE001
            _sheet = ""
        return (translate_connect_status(getattr(self.page.ctrl, "connectstatus_text", ""), connect_device_label(self.page.ctrl, _open, _sheet)),
                str(getattr(self.page.ctrl, "connectstatus_fg", "")).lower())

    def build_zugziel(self):  # v6.47
        from _web import web_zugziel  # v6.47
        with self.zugziel_container:  # v6.47
            # self.page.zugziel_state['view'] = web_zugziel.build(self.page.ctrl, job_runner=self.page.commands.run_exclusive_job, on_back=lambda: self.page.tabs.set_value('pg'))  # v6.47  # v1.04 (entfallen)
            try:  # v1.04
                self.page.zugziel_state['view'] = web_zugziel.build(self.page.ctrl, job_runner=self.page.commands.run_exclusive_job, on_back=lambda: self.page.tabs.set_value('pg'))  # v1.04
            except (OSError, ValueError, TypeError) as error:  # v1.04
                logger.exception("Der Zugzielanzeiger konnte nicht aufgebaut werden")  # v1.04
                self.zugziel_damaged(error)  # v1.04

    def zugziel_damaged(self, error):  # v1.04
        """Statt eines leeren Reiters: sagen, welche Datei nicht lesbar ist, und die Sicherung anbieten (Issue 534, 5.10)"""  # v1.04
        from headless import headless_zugziel_stations as stations  # v1.04
        self.built.discard("zugziel")                               # beim nächsten Öffnen des Reiters neu versuchen  # v1.04
        self.zugziel_container.clear()  # v1.04
        found = stations.find_damaged(os.path.join(userdata.data_dir(), "Zugzielanzeiger"))  # v1.04

        def again():  # v1.04
            self.zugziel_container.clear()  # v1.04
            self.ensure_built("zugziel")  # v1.04

        def restore():  # v1.04
            try:  # v1.04
                kept = stations.use_backup(*found)  # v1.04
            except OSError as ex:  # v1.04
                ui.notify(str(ex), type="negative")  # v1.04
                return  # v1.04
            if kept:  # v1.04
                ui.notify(tr("Die beschädigte Datei wurde aufgehoben als {datei}", datei=kept), type="info")  # v1.04
            again()  # v1.04

        with self.zugziel_container, ui.column().classes("p-4 gap-2"):  # v1.04
            ui.label(tr("Der Zugzielanzeiger konnte nicht geöffnet werden.")).classes("text-negative")  # v1.04
            if found is None:  # v1.04
                ui.label(tr(str(error)))  # v1.04
            else:  # v1.04
                ui.label(tr("Diese Datei ist beschädigt oder nicht lesbar: {datei}", datei=str(found[0]))).style("word-break: break-all")  # v1.04
                if found[1] is None:  # v1.04
                    ui.label(tr("Es gibt keine lesbare Sicherung (.bak) dazu."))  # v1.04
                else:  # v1.04
                    ui.button(tr("Letzte Sicherung verwenden"), on_click=restore).classes("mll-default")  # v1.04
            ui.button(tr("Noch einmal versuchen"), on_click=again).props("outline no-caps")  # v1.04

    def build_sicherungsverteiler(self):  # v6.60
        import proggen.M09_Language as M09
        from _web import web_sicherungsverteiler  # v6.60
        with self.sv_container:  # v6.60
            self.page.sv_state['view'] = web_sicherungsverteiler.build(self.page.ctrl, job_runner=self.page.commands.run_exclusive_job, get_px=lambda: int(round(TOOLBAR_ICON_PX * icon_scale(self.page.ctrl))), get_str=M09.Get_Language_Str, after=self.page.toolbar.refocus_table)  # v6.60  # v6.74

    def build_patt(self):  # v1.39
        """Arbeitsmappe des Patterngenerators oeffnen (einmal je Programmlauf, dauert einige Sekunden) und die Tabelle anzeigen"""
        with self.patt_container:  # v1.39
            try:  # v1.39
                from headless.headless_pattgen import HeadlessPatternGeneratorPage  # v1.39  erst hier: nach dem Laden der Excel-Schicht
                from _web import web_file_problems, web_timeline  # v6.28  # v7.03
                if _PATT["page"] is None:  # v1.39
                    _PATT["page"] = HeadlessPatternGeneratorPage(self.page.ctrl)  # v1.39
                self.patt_state["view"] = web_timeline.build(self.page.ctrl, _PATT["page"], lambda: font_scales(self.page.ctrl)["grid"], offer_download=self.page.offer_download)  # v1.60  # v6.28  # v6.74
                self.patt_state["view"].mux_to_generator = lambda: self.page.tabs.set_value("pg")  # v6.42
                self.page.saving.remember_loaded(_PATT["page"].workbook)  # v7.03: Bezug für „geändert“
                for text in web_file_problems.take_texts():  # v7.03: Muster nicht lesbar
                    ui.notify(text, type="negative", timeout=0, close_button="OK", multi_line=True)  # v7.03
            except Exception:  # noqa: BLE001  # v1.39
                logger.exception("Der Timeline Editor konnte nicht aufgebaut werden")  # v3.43  # v1.39
                ui.label("Der Timeline Editor konnte nicht aufgebaut werden. Einzelheiten stehen im Protokoll (Hilfe \u2192 Logfile anzeigen).").classes("text-negative")  # v1.39

    def build_farb(self):                                  # das Farbrad zu berechnen dauert auf langsamen Rechnern mehrere Sekunden
        from _web import web_colorcheck
        with self.farb_container:
            self.page.state["colorcheck"] = web_colorcheck.build(self.page.ctrl, goto_generator=lambda: self.page.tabs.set_value("pg"),
                                                       is_active=lambda: self.page.tabs.value == "farb", run_command=self.page.commands.run_command)  # v6.74

    def _follow_browser(self, client, name):  # v1.03
        """Testseite mit Direktmodus: Ist der Browser weg (geschlossen, neu geladen, WLAN kurz weg), Wert 0 senden und den Direktmodus beenden.
        Kommt dasselbe Fenster wieder und der Reiter ist noch offen, geht es weiter (Issue 531, 2.8)."""  # v1.03
        gone = {"yes": False}  # v1.03

        def closed(*_):  # v1.03
            if getattr(client, "has_socket_connection", False):          # die neue Verbindung stand schon, bevor das Ende der alten bemerkt wurde  # v1.03
                return  # v1.03
            gone["yes"] = True  # v1.03
            self.page.state[name].page_closed()  # v1.03

        def back(*_):  # v1.03
            if not gone["yes"]:  # v1.03
                return  # v1.03
            gone["yes"] = False  # v1.03
            if self.page.tabs.value == name:  # v1.03
                self.page.state[name].on_connected()  # v1.03

        client.on_disconnect(closed)  # v1.03
        client.on_connect(back)  # v1.03

    def build_servo(self):  # v1.83
        with self.servo_container:  # v1.83
            self.page.state["servo1"] = web_servotest.build(self.page.ctrl, is_active=lambda: self.page.tabs.value == "servo1", connect=self.page.connection.connect_arduino)      # Taste Verbinden: wie der Menuepunkt ARDUINO -> Verbinden  # v1.86  # v6.70
            # context.client.on_disconnect(lambda *_: self.page.state["servo1"].page_closed())         # Browser zu, neu geladen oder Verbindung weg: Wert 0 senden, nichts haengen lassen  # v1.87  # v1.03 (entfallen)
            self._follow_browser(context.client, "servo1")  # v1.03

    def build_servo2(self):  # v1.91
        with self.servo2_container:  # v1.91
            self.page.state["servo2"] = web_servotest2.build(self.page.ctrl, is_active=lambda: self.page.tabs.value == "servo2")  # v1.91
            # context.client.on_disconnect(lambda *_: self.page.state["servo2"].page_closed())         # Browser zu, neu geladen oder Verbindung weg: Direktmodus beenden  # v1.91  # v1.03 (entfallen)
            self._follow_browser(context.client, "servo2")  # v1.03

    def build_sound(self):  # v1.95
        with self.sound_container:  # v1.95
            self.page.state["sound"] = web_soundtest.build(self.page.ctrl, is_active=lambda: self.page.tabs.value == "sound", connect=self.page.connection.connect_arduino)       # Taste Verbinden: wie der Menuepunkt ARDUINO -> Verbinden  # v1.95  # v6.70
            # context.client.on_disconnect(lambda *_: self.page.state["sound"].page_closed())          # Browser zu, neu geladen oder Verbindung weg: Impuls beenden, Direktmodus beenden  # v1.95  # v1.03 (entfallen)
            self._follow_browser(context.client, "sound")  # v1.03

    def build_dcc(self):  # v1.95
        with self.dcc_container:  # v1.95
            self.page.state["dcc"] = web_dcckeyboard.build(self.page.ctrl, is_active=lambda: self.page.tabs.value == "dcc")  # v1.95

    def build_z21(self):  # v2.05
        from _web import web_z21
        with self.z21_container:  # v2.05
            self.page.state["z21"] = web_z21.build(self.page.ctrl, is_active=lambda: self.page.tabs.value == "z21")            # der Simulator selbst gehoert dem Programm und laeuft beim Wechsel des Reiters weiter  # v2.05

    def build_platform(self):  # v6.36
        from _web import web_platform_params  # v6.36
        with self.platform_container:  # v6.36
            self.page.state["platform"] = web_platform_params.build(self.page.ctrl, is_active=lambda: self.page.tabs.value == "platform")  # v6.36

    def ensure_built(self, tab_name):
        """Seite beim ersten Oeffnen aufbauen (Einstellungsseiten, Farb Test, Servo Test 1 und 2); die Behaelter sind schon da"""  # v1.91
        if tab_name in self.built or not (tab_name in ("farb", "patt", "servo1", "servo2", "sound", "dcc", "z21", "platform", "zugziel", "sicherungsverteiler") or tab_name in self.page.settings.settings_defs):  # v2.05  # v6.09: patt2  # v6.28  # v6.36  # v6.47  # v6.60
            return
        self.built.add(tab_name)
        t_tab = time.monotonic()
        if tab_name == "farb":
            self.build_farb()
        elif tab_name == "servo1":  # v1.83
            self.build_servo()  # v1.83
        elif tab_name == "servo2":  # v1.91
            self.build_servo2()  # v1.91
        elif tab_name == "sound":  # v1.95
            self.build_sound()  # v1.95
        elif tab_name == "dcc":  # v1.95
            self.build_dcc()  # v1.95
        elif tab_name == "z21":  # v2.05
            self.build_z21()  # v2.05
        elif tab_name == "zugziel":  # v6.47
            self.build_zugziel()  # v6.47
        elif tab_name == "sicherungsverteiler":  # v6.60
            self.build_sicherungsverteiler()  # v6.60
        elif tab_name == "platform":  # v6.36
            self.build_platform()  # v6.36
        elif tab_name == "patt":  # v1.39
            self.build_patt()  # v1.39
        else:
            self.page.settings.build_settings(tab_name)
        logger.info("Seite '%s' aufgebaut in %.1f s", tab_name, time.monotonic() - t_tab)

    async def on_tab(self, e):
        if self.tab_state.pop("skip", False):                       # programmgesteuertes Zuruecksetzen des Reiters
            return
        old_tab, new_tab = self.tab_state["cur"], e.value
        if old_tab == 'zugziel' and new_tab != old_tab and self.page.zugziel_state['view'] is not None:  # v6.47
            if not await self.page.zugziel_state['view'].save():  # v6.47
                self.tab_state['skip'] = True  # v6.47
                self.page.tabs.set_value(old_tab)  # v6.47
                return  # v6.47
        if new_tab == 'zugziel' and not web_tabs.tab_enabled('zugziel', self.page.ctrl):  # v6.47
            self.page.tabs.set_value('pg')  # v6.47
            return  # v6.47
        if new_tab == 'sicherungsverteiler' and not web_tabs.tab_enabled('sicherungsverteiler', self.page.ctrl):  # v6.60
            self.page.tabs.set_value('pg')  # v6.60
            return  # v6.60
        entry = self.page.settings.settings_pages.get(old_tab)
        if entry is not None and new_tab != old_tab and entry[0].changed():
            cfg_page, ask_title, ask_text = entry
            with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[520px] max-w-full"):
                ui.label(ask_title).classes("text-h6")
                ui.label(ask_text)
                with ui.row().classes("justify-end w-full"):
                    ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(None)).props("flat data-key=A").classes("mll-cancel")
                    ui.button("Nein (N)", on_click=lambda: dlg.submit(False)).props("outline data-key=N")
                    ui.button("Ja (J)", on_click=lambda: dlg.submit(True)).props("color=primary data-key=J").classes("mll-default")
            answer = await dlg
            web_dialogs.safe_delete(dlg)
            if answer is None:                                   # zurueck zur Einstellungsseite
                self.tab_state["skip"] = True
                self.page.tabs.set_value(old_tab)
                return
            if answer:
                cfg_page.save()
        if new_tab not in self.built and (new_tab in ("farb", "patt", "servo1", "servo2", "sound", "dcc", "z21", "platform", "zugziel", "sicherungsverteiler") or new_tab in self.page.settings.settings_defs):  # v2.05  # v6.09: patt2  # v6.28  # v6.36  # v6.47  # v6.60
            ui.notify("Die Seite wird aufgebaut ...", timeout=4000)
            await asyncio.sleep(0.15)                          # die Meldung noch senden, bevor der Aufbau den Server blockiert
        self.ensure_built(new_tab)
        self.tab_state["cur"] = new_tab
        self.pg_container.set_visibility(new_tab == "pg")
        self.farb_container.set_visibility(new_tab == "farb")
        self.servo_container.set_visibility(new_tab == "servo1")  # v1.83
        self.servo2_container.set_visibility(new_tab == "servo2")  # v1.91
        self.sound_container.set_visibility(new_tab == "sound")  # v1.95
        self.dcc_container.set_visibility(new_tab == "dcc")  # v1.95
        self.z21_container.set_visibility(new_tab == "z21")  # v2.05
        self.platform_container.set_visibility(new_tab == "platform")  # v6.36
        self.patt_container.set_visibility(new_tab == "patt")  # v1.39
        if new_tab == "patt" and old_tab != "patt" and self.patt_state["view"] is not None:  # v1.39
            self.patt_state["view"].refresh()  # v1.39  Tabelle und Blattreiter auffrischen
        self.mon_container.set_visibility(new_tab == "mon")
        self.zugziel_container.set_visibility(new_tab == "zugziel")  # v6.47
        self.sv_container.set_visibility(new_tab == "sicherungsverteiler")  # v6.60
        for tab_name, container in self.page.settings.settings_containers.items():
            container.set_visibility(new_tab == tab_name)
        if old_tab == "farb" and new_tab != "farb":
            self.page.state["colorcheck"].tab_unselected()           # Direktmodus beenden, LEDs aus
            if new_tab == "pg":
                self.page.ctrl.checkcolor_callback = None            # ohne "Palette uebergeben" verlassen: der Rueckruf ist ueberholt
        if old_tab == "servo1" and new_tab != "servo1" and self.page.state.get("servo1") is not None:  # v1.83
            self.page.state["servo1"].tab_unselected()               # gedrueckte Tasten loslassen, Programmieren abbrechen, Direktmodus beenden  # v1.83
        if old_tab == "servo2" and new_tab != "servo2" and self.page.state.get("servo2") is not None:  # v1.91
            self.page.state["servo2"].tab_unselected()               # ENTER loslassen, Direktmodus beenden  # v1.91
        if old_tab == "sound" and new_tab != "sound" and self.page.state.get("sound") is not None:  # v1.95
            self.page.state["sound"].tab_unselected()                # laufenden Impuls beenden, Direktmodus beenden  # v1.95
        if old_tab == "dcc" and new_tab != "dcc" and self.page.state.get("dcc") is not None:  # v1.95
            self.page.state["dcc"].tab_unselected()  # v1.95
        if monitor_left_for_sheet(old_tab, new_tab):  # v5.60, v5.62: der Serielle Monitor ist der Direktmodus und kann mit einem anderen Anschluss verbunden sein: zurueck in den EFFECT Mode mit dem Anschluss des Blatts (nichts, wenn schon richtig verbunden); vor dem Start des Direktmodus der Seite
            try:  # v5.62
                await self.page.connection.sync_connection_to_sheet(self.page.state["ws"], force=bool(getattr(self.page.ctrl, "monitor_connected", False)), restart=False)  # v5.61, v5.62  # v6.70
            except Exception:                              # noqa: BLE001  # v5.62
                logger.warning("Verbindung beim Verlassen des Seriellen Monitors nicht umgestellt", exc_info=True)  # v5.62
        if new_tab in ("farb", "servo1", "servo2", "sound") and old_tab != new_tab and not self.page.state["busy"]:  # v3.25: Seiten mit Direktmodus verbinden selbst
            try:  # v3.25
                if self.page.ctrl.is_connection_open():  # v5.38: Verbindung da: Merker fuer den fehlgeschlagenen Versuch loeschen
                    self.page.state["auto_connect_failed"] = False  # v5.38
                elif self.page.state.get("auto_connect_failed"):  # v5.38: der Versuch ist schon einmal gescheitert und gemeldet worden: nicht bei jedem Reiterwechsel erneut (Testtasten und Menue Verbinden versuchen es weiter)
                    logger.info("Automatisches Verbinden beim Oeffnen des Reiters %s uebersprungen (frueherer Versuch gescheitert)", new_tab)  # v5.38
                else:  # v5.38
                    await self.page.connection._connect_command()  # v3.25: ohne after_connect: tab_selected startet den Direktmodus gleich danach  # v6.70
                    self.page.state["auto_connect_failed"] = not self.page.ctrl.is_connection_open()  # v5.38: gescheitert: die Meldung kam einmal
            except Exception:                              # noqa: BLE001  # v3.25
                logger.warning("Automatisches Verbinden beim Oeffnen des Reiters %s fehlgeschlagen", new_tab, exc_info=True)  # v3.25
        if new_tab == "farb" and old_tab != "farb":
            self.page.state["colorcheck"].tab_selected(coltab=self.page.ctrl.coltab if old_tab == "pg" else None)
        if new_tab == "servo1" and old_tab != "servo1" and self.page.state.get("servo1") is not None:  # v1.83
            self.page.state["servo1"].tab_selected()                 # Direktmodus starten  # v1.83
        if new_tab == "servo2" and old_tab != "servo2" and self.page.state.get("servo2") is not None:  # v1.91
            self.page.state["servo2"].tab_selected()                 # Direktmodus starten, Zeitgeber an  # v1.91
        if new_tab == "sound" and old_tab != "sound" and self.page.state.get("sound") is not None:  # v1.95
            self.page.state["sound"].tab_selected()                  # Direktmodus starten  # v1.95
        if new_tab == "dcc" and old_tab != "dcc" and self.page.state.get("dcc") is not None:  # v1.95
            self.page.state["dcc"].tab_selected()  # v1.95
        if new_tab == "z21" and old_tab != "z21" and self.page.state.get("z21") is not None:  # v2.05
            self.page.state["z21"].tab_selected()                    # Status und Protokollfenster auffrischen  # v2.05
        if new_tab in self.page.settings.settings_pages:
            self.page.settings.settings_pages[new_tab][0].mark_saved()            # store_old_config (tabselected)

    def web_show_page(self, name):
        """Aufruf aus dem Hintergrund-Thread (Makro, z. B. M60.Open_MobaLedCheckColors): Registerkarte umschalten."""
        target = {"ColorCheckPage": "farb", "ProgGeneratorPage": "pg"}.get(name)
        if target:
            self.page.loop.call_soon_threadsafe(lambda: self.page.tabs.set_value(target))
