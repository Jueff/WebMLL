# Datei-Version: 1.00 (2026-12-25) - settings.py
# ----------------------------------------------------------------------------------------------
# Name:           settings.py
# Path:           _web/main/settings.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu (Version 6.75, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Einstellungen: Seiten und Fenster der Programm Einstellungen, der Regelseite Tabelle faerben und der
ARDUINO Einstellungen, gespeicherte Einstellungen in der Oberflaeche wirksam machen, Zeilenfarben anwenden.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import json
import logging

from nicegui import ui

from _web import web_access                            # Passwort fuer den Zugriff aus dem Netz (auf der Seite Programm Einstellungen)
from _web import web_dialogs
from _web import web_i18n
from _web import web_layout
from _web import web_params
from _web import web_sim_ui
from _web.web_js import font_css, font_scales, theme_js
from _web.web_logic import theme_choice, theme_value
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Settings:
    """Einstellungen der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.settings_pages = {}                                # Reiter -> (Seite, Titel der Rueckfrage, Text der Rueckfrage)
        self.settings_containers = {}
        self.settings_defs = {}                 # Reiter -> (Makro der Seite, save_cb, after_cb, Zusatz, Titel und Text der Rueckfrage) (build)

    def build(self):
        """Behaelter der Einstellungsseiten anlegen"""
        # ---- Einstellungsseiten (aus MacroDef/MacroParamDef erzeugt): Programm, ProgGenerator, ARDUINO
        web_access.HOOKS["restart"] = self.page.update.restart_program                # der Schalter Zugriff aus dem Netz startet das Programm neu  # v1.77  # v6.69

        ask_settings = ("Die Einstellungen wurden verändert. Sollen die geänderten Einstellungen gesichert werden?")
        self.settings_defs = {                                  # Reiter -> (Makro der Seite, save_cb, after_cb, Zusatz, Titel und Text der Rueckfrage)
            "config": ("ConfigurationPage", self.on_settings_save, self.after_settings_save, web_access.WebAccess, "Sie verlassen die Einstellungen", ask_settings),
            "progcfg": ("ProgGenConfigPage", None, self.after_progcfg_save, None, "Sie verlassen die Einstellungen", ask_settings),  # v3.88
            "arduinocfg": ("ARDUINOConfigPage", None, None, web_params.ArduinoPaths, "Sie verlassen die ARDUINO Einstellungen",
                           "Die ARDUINO Einstellungen wurden verändert. Sollen die geänderten ARDUINO Einstellungen gesichert werden?")}
        for tab in self.settings_defs:
            container = ui.column().classes("w-full").style("flex: 1 1 0; min-height: 0; overflow: auto; flex-wrap: nowrap")
            container.set_visibility(False)
            self.settings_containers[tab] = container

    async def open_settings_window(self, macro, group=None, extra=None, on_save=None, after_save=None, buttons=None, width=900):  # v4.56
        """Einstellungen als Fenster: Inhalt scrollt, die Knoepfe unten bleiben sichtbar.
        buttons: [(Text, Nacharbeit)]; ohne Angabe Abbrechen (A) und Speichern (S). Rueckgabe: True (gespeichert), False (abgebrochen) oder "pg" (Knopf mit Nacharbeit: danach in den Programm Generator)"""  # v4.56
        with ui.dialog().props("persistent") as dlg, ui.card().classes("max-w-full").style(f"width: {width}px; max-height: 96vh; display: flex; flex-direction: column; flex-wrap: nowrap"):  # v4.56
            with ui.column().classes("w-full").style("overflow-y: auto; flex: 1 1 auto; min-height: 0; flex-wrap: nowrap"):  # v4.56
                cfg_page = web_params.build_settings_page(self.page.ctrl, macro, on_save=on_save, after_save=after_save, extra=extra, embedded=True, group=group)  # v4.56
            with ui.row().classes("justify-end w-full").style("flex: 0 0 auto"):  # v4.56
                ui.button("Abbrechen (A)", on_click=lambda: dlg.submit(False)).props("flat data-key=A").classes("mll-cancel")  # v4.56
                if buttons:  # v4.56
                    for text, follow_up in buttons:  # v4.56
                        ui.button(text, on_click=lambda f=follow_up: (cfg_page.save(f), dlg.submit("pg"))).props("color=primary no-caps")  # v4.56
                else:  # v4.56
                    ui.button("Speichern (S)", on_click=lambda: (cfg_page.save(), dlg.submit(True))).props("color=primary data-key=S").classes("mll-default")  # v4.56
        result = await dlg  # v4.56
        web_dialogs.safe_delete(dlg)  # v4.56
        return result  # v4.56

    async def open_settings_group(self, group):  # v4.56
        """Menue Einstellungen: eine Gruppe der Programm Einstellungen als Fenster (vorher die lange Seite)"""  # v4.56
        await self.open_settings_window("ConfigurationPage", group=group, extra=web_access.WebAccess(self.page.ctrl), on_save=self.on_settings_save, after_save=self.after_settings_save)  # v4.56

    async def open_progcfg(self):  # v4.56
        """Menue Tabelle, Tabelle faerben ...: Regelseite als Fenster; nach dem Faerben in den Programm Generator"""  # v4.56
        result = await self.open_settings_window("ProgGenConfigPage", buttons=[(tr("Speichern und aktuelle Seite färben"), self.after_progcfg_save),  # v4.56
                                                                         (tr("Speichern und ALLE Seiten färben"), self.after_progcfg_save_all)], width=1000)  # v4.56
        if result == "pg":  # v4.56
            self.page.tabs.set_value("pg")  # v4.56

    async def open_arduino_settings(self):  # v4.52
        """Fenster ARDUINO-IDE Einstellungen (vorher Reiter ARDUINO Einstellungen) mit Speichern und Abbrechen; oeffnet ueber dem Optionenfenster"""  # v4.52
        await self.open_settings_window("ARDUINOConfigPage", extra=web_params.ArduinoPaths(self.page.ctrl))  # v4.56

    async def open_extensions(self):  # v4.51
        """Fenster Erweiterungen (vorher Reiter im Optionenfenster)"""  # v4.51  # v4.53
        from _web.forms import options as _wfo  # v4.53
        await _wfo.open_extensions_window()  # v4.53: eigenes Fenster, Haken sofort wirksam, Schliessen

    def on_settings_save(self, values):                      # ConfigurationPage.save_config (vor dem Sichern)
        try:
            if "maxLEDcount" in values:  # v4.56
                self.page.ctrl.set_maxLEDcnt(int(values["maxLEDcount"]))  # v4.56
        except (TypeError, ValueError):
            logger.debug("maxLEDcount nicht numerisch: %r", values.get("maxLEDcount"))

    def after_settings_save(self, values):                   # nach dem Sichern: Einstellungen in der Oberflaeche wirksam machen
        import proggen.M09_Language as M09
        try:                                           # Sprachwechsel: Zwischenspeicher leeren und die Seite in allen Browsern neu aufbauen (alle Texte in der neuen Sprache)  # v2.14
            lang_now = int(M09.Get_ExcelLanguage())  # v2.14
        except Exception:                              # noqa: BLE001  # v2.14
            lang_now = self.page.lang_active["value"]  # v2.14
        if lang_now != self.page.lang_active["value"]:  # v2.14
            logger.info("Sprache gewechselt: %s -> %s", self.page.lang_active["value"], lang_now)  # v2.14
            self.page.lang_active["value"] = lang_now  # v2.14
            M09.Language_Changed()  # v2.14
            if web_i18n is not None:  # v2.14
                web_i18n.language_changed()  # v2.14
                web_i18n.reload_all_clients()  # v2.14
            return  # v2.14
        self.page.ctrl.show_hiddentables = str(self.page.ctrl.getConfigData("ShowHiddentables")).lower() in ("1", "true")
        self.page.toolbar.b_cols.set_visibility(self.page.ctrl.show_hiddentables)                              # Knopf Alle Spalten nur mit "versteckte Tabellen anzeigen"  # v2.77  # v6.74
        if not self.page.ctrl.show_hiddentables and self.page.state.get("all_cols"):                   # Einstellung aus, Knopf war gedrueckt: wieder nur die Spalten bis Q (die Tabelle wird unten neu aufgebaut)  # v2.77
            self.page.state["all_cols"] = False  # v2.77
            self.page.toolbar.cols_label.set_text("Alle\nSpalten")  # v2.77  # v6.74
            self.page.toolbar.cols_tip.set_text("Auch die Spalten hinter Q anzeigen (zum Beispiel die LED-Zahlen der Kanäle 1 bis 9 in Zeile 1)")  # v2.77  # v6.74
        try:  # v3.91: Gruppe Simulatoreinstellungen nur im Experten Modus
            self.settings_pages["config"][0].panel.apply_beginner()  # v3.91
        except Exception:                              # noqa: BLE001  # v3.91
            logger.debug("Gruppen des Anfaenger Modus nicht nachgefuehrt", exc_info=True)  # v3.91
        self.page.tab_pages.apply_optional_tabs()                          # DM Servo Einstellungen anzeigen: Reiter ein- oder ausblenden, ohne Neustart  # v1.96
        web_sim_ui.apply_visibility()                             # Option Simulator anzeigen: Auswahl ein- oder ausblenden  # v3.56
        self.page.toolbar.apply_beginner_buttons()                       # Anfaenger Modus: Knopf Zeilen Faerben  # v2.96  # v6.74
        self.page.sheet_tabs.rebuild_sheet_tabs()                           # versteckte Tabellen als Reiter ein-/ausblenden  # v6.71
        scales = font_scales(self.page.ctrl)
        ui.run_javascript("let s=document.getElementById('mll-fonts'); if(!s){s=document.createElement('style'); "
                          "s.id='mll-fonts'; document.head.appendChild(s);} s.textContent=%s; window.mllGridScale=%.3f;"
                          % (json.dumps(font_css(self.page.ctrl)), scales["grid"]))
        ui.run_javascript(theme_js(theme_value(self.page.ctrl), theme_choice(self.page.ctrl) != "hell", theme_choice(self.page.ctrl) == "dunkeltabelle"))  # v4.47: Klasse mll-contrast; Dark/Light-Wert setzt weiter das Element (siehe 4.45)
        self.page.dark_mode_el.value = theme_value(self.page.ctrl)  # v4.45: Darstellung der Oberflaeche (Hell, Dunkel, Wie System)
        self.page.toolbar.apply_icon_size()                              # Groesse der Symbole der Funktionsknoepfe (PGIconSize)  # v6.74
        ui.run_javascript(web_layout.apply_js(web_layout.get_mode(self.page.ctrl)))          # kompaktes Layout (Programm Einstellungen, Darstellung)
        self.page.table.update_dbl(self.page.state["ws"], force=True)            # Doppelklick auf Name und Beleuchtung (Programm Einstellungen, Bedienung der Tabelle)  # v6.74
        self.page.table.show(self.page.state["ws"])                              # Zeilenhoehen und Symbole der Tabelle neu  # v6.74
        if self.page.state.get("colorcheck") is not None:
            self.page.state["colorcheck"].update_correction()    # LED-Korrektur im Farbtest (falls die Seite schon aufgebaut ist)

    def color_sheets(self, all_sheets):                      # v3.88: Zeilenfarben anwenden: aktuelles Blatt oder alle Datenblaetter
        import proggen.M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        try:  # v3.88
            current = self.page.state["ws"]  # v3.88
            targets = [current]  # v3.88
            if all_sheets:  # v3.88
                targets = [w for w in self.page.state["sheets"].values() if M28.Is_Data_Sheet(w)]  # v3.88
            n_rules = len(self.page.ctrl.getConfigData("RowFormatInput") or {})  # v3.88
            for w in targets:  # v3.88
                try:  # v3.88
                    w.Activate()                       # wie run_command: aktives Blatt setzen, sonst faerbt apply_formatting ein anderes Blatt  # v3.88
                    X02.ActiveCell()  # v3.88
                    self.page.generator.RowFormat_Button_click()  # v3.88
                except Exception:                      # noqa: BLE001  # v3.88
                    logger.exception("Zeilenfarben anwenden fehlgeschlagen: Blatt %s", w.Name)  # v3.88
            current.Activate()  # v3.88
            X02.ActiveCell()  # v3.88
            logger.info("Zeilenfarben angewandt: %s Blatt/Blaetter, %s Bedingungen", len(targets), n_rules)  # v3.88
            self.page.table.show(current)  # v3.88  # v6.74
        except Exception as exc:                       # noqa: BLE001  # v3.88
            logger.exception("Zeilenfarben anwenden fehlgeschlagen")  # v3.88
            ui.notify("Zeilenfarben konnten nicht angewandt werden: %s" % exc, type="negative")  # v3.88

    def after_progcfg_save(self, values):                    # v3.88: Speichern und aktuelle Seite faerben
        self.page.toolbar.apply_beginner_buttons()                       # Haken Zeilen Faerben Button verstecken  # v3.92  # v6.74
        self.color_sheets(False)  # v3.88

    def after_progcfg_save_all(self, values):                # v3.88: Speichern und ALLE Seiten faerben
        self.page.toolbar.apply_beginner_buttons()                       # v3.92  # v6.74
        self.color_sheets(True)  # v3.88

    def build_settings(self, tab):                           # Inhalt einer Einstellungsseite (aus MacroDef/MacroParamDef)
        macro, save_cb, after_cb, extra_cls, ask_title, ask_text = self.settings_defs[tab]
        with self.settings_containers[tab]:
            if macro in self.page.ctrl.MacroDef.data:
                cfg_page = web_params.build_settings_page(self.page.ctrl, macro, on_save=save_cb, after_save=after_cb,  # v3.88
                                                          extra=extra_cls(self.page.ctrl) if extra_cls else None,  # v3.88
                                                          save_buttons=([(tr("Speichern und aktuelle Seite färben"), self.after_progcfg_save),  # v3.88
                                                                         (tr("Speichern und ALLE Seiten färben"), self.after_progcfg_save_all)] if tab == "progcfg" else None))  # v3.88
                self.settings_pages[tab] = (cfg_page, ask_title, ask_text)
            else:
                ui.label(tr('Die Seite {macro} ist in MacroDef nicht definiert.', macro=macro)).classes("text-grey-7")  # v2.16
