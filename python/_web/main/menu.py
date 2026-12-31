# Datei-Version: 1.01 (2026-12-31) - menu.py
# ----------------------------------------------------------------------------------------------
# Name:           menu.py
# Path:           _web/main/menu.py
# Version:        1.01
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-31  Hilfe: Als App installieren. Zeilen mit '# v7.28'
#   1.00  2026-12-25  Neu (Version 6.75, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Menue: Menueleiste (Datei, Tabelle, Einstellungen, Werkzeuge, Hilfe) mit den Befehlen, die nur im Menue stehen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import logging

from nicegui import ui

import userdata
from _web import web_arbeitsbereich
from _web import web_dialogs
from _web import web_esp32_ota
from _web import web_toolbar
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")


class Menu:
    """Menue der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page
        self.menu_elems = {}                                    # Menueeintraege mit Schluessel (progcfg, sim): im Anfaenger Modus ausgeblendet  # v4.51

    def build(self, slot, shutdown_allowed):
        """Menueleiste in slot anlegen. shutdown_allowed: Eintraege zum Herunterfahren und Neustarten (Raspberry Pi)"""
        import proggen.M18_Save_Load as M18
        import proggen.M08_ARDUINO as ota_arduino
        import proggen.M28_Diverse as ota_options
        MENU = {
            "Datei": [
                ("Speichern (Strg+S)", self.page.saving.permanent_save),  # v4.38 (Issue 49)  # v6.68
                ("Jetzt zwischenspeichern", self.page.saving.autosave_manual),  # v6.68
                None,
                ("Arbeitsbereich", web_arbeitsbereich.menu_entries()),  # v6.24: Untermenue
                None,  # v6.24
                ("ProgrammGenerator-Workbook von Datei lesen", self.page.commands.run_command(lambda: self.page.wb.Load(), "Workbook lesen", live=False)),  # v6.74
                ("ProgrammGenerator-Workbook speichern als", self.page.commands.run_command(lambda: (self.page.table.sync_all_sheets(), self.page.wb.Save()), "Workbook speichern")),  # v6.74
                ("Inkrementell speichern", self.page.saving.incremental_save),  # v4.15  # v4.17 (ohne Tastenkombination: sie ist einstellbar)  # v6.68
                ("Sicherungsdatei öffnen …", self.page.saving.open_backup),  # v4.15  # v6.68
                ("Sicherungsort ändern …", self.page.saving.change_incr_target),  # v4.15  # v6.68
                None,
                ("ProgrammGenerator: PGF-Datei lesen", self.page.commands.run_command(lambda: M18.Load_Data_from_File(), "PGF lesen", live=False)),  # v6.74
                ("ProgrammGenerator: PGF-Datei speichern", self.page.commands.run_command(lambda: M18.Save_Data_to_File(), "PGF speichern")),  # v6.74
                ("Importieren v. altem Programm …", self.page.commands.run_command(lambda: __import__("proggen.F00_mainbuttons", fromlist=["x"]).UserForm_Options._web_import_info(), "Importieren v. altem Programm", live=False)),  # v4.54 (vorher Reiter Dateien in den Optionen)  # v6.74
                ("ProgrammGenerator: Anlagenansicht laden ...", self.page.graphics.layout_import),  # v2.40  # v6.71
                ("ProgrammGenerator: Anlagenansicht speichern ...", self.page.graphics.layout_export),  # v2.40  # v6.71
                ("Tabelle drucken …", self.page.printing.open_print_dialog),  # v4.62  # v6.69
                None,
                ("Beenden ...", self.page.quit.quit_program),  # v6.68
            ],
            "Tabelle": [
                ("Tabelle färben …", self.page.settings.open_progcfg, "progcfg"),  # v4.51: die Regelseite (vorher Reiter Tabelle Faerben)
                ("Tabelle neu berechnen", self.page.commands.run_command(self.page.table.recalc_table, "Tabelle neu berechnen")),  # v2.11  # v6.74
                ("Tabelle reparieren (Symbole und Testtasten neu aufbauen) ...", self.page.commands.run_command(self.page.table.repair_table, "Tabelle reparieren")),  # v2.11  # v6.74
            ],
            "Einstellungen": [  # v4.51 (Vorschlag Michael): die Seiten Programm Einstellungen als Menueeintraege
                ("Allgemein", lambda: self.page.settings.open_settings_group("Allgemeine Einstellungen")),  # v4.51
                ("Programm Generator", lambda: self.page.settings.open_settings_group("Programm Generator")),  # v4.51
                ("Farb Test", lambda: self.page.settings.open_settings_group("Farb Test Einstellungen")),  # v4.51
                ("Simulator", lambda: self.page.settings.open_settings_group("Simulatoreinstellungen"), "sim"),  # v4.51: nur im Experten Modus
                ("Netzzugriff", lambda: self.page.settings.open_settings_group("Zugriff aus dem Netz")),  # v4.51
                ("Spezial", lambda: self.page.settings.open_settings_group("Spezialeinstellungen")),  # v4.51
                ("Erweiterungen …", self.page.settings.open_extensions),  # v4.51: Schritt 2 verschiebt die Erweiterungen hierher, bis dahin das Optionenfenster auf dem Reiter Erweiterungen
                None,  # v4.51
                ("Einstellungen sichern …", self.page.saving.export_settings),  # v4.24  # v4.51 (aus dem Menue Datei)  # v6.68
                ("Einstellungen übernehmen …", self.page.saving.import_settings),  # v4.24  # v4.51 (aus dem Menue Datei)  # v6.68
            ],
            "Werkzeuge": [  # v5.49 (Issue 75, Juergen): Datenuebertragung, Firmware und Wartung stehen nicht mehr in den Einstellungen und Hardware Optionen; im Anfaenger Modus ausgeblendet
                ("Zugzielanzeiger anzeigen", self.toggle_zugziel, "zugziel_toggle"),  # v6.47
                ("Datenübertragung", lambda: __import__("_web.web_table_sync", fromlist=["open_dialog"]).open_dialog(on_changed=self.page.table.refresh_after_transfer)),  # v4.89 (Pull Request 57)  # v5.49 (aus dem Menue Einstellungen)  # v6.74
                ("Firmware installieren …", self.open_firmware_install),  # v5.49
                ("ESP32-Firmware über WLAN hochladen …", lambda: web_esp32_ota.open_dialog(pio=ota_arduino.Find_PIO() if ota_options.Is_PlatformIO() else None)),  # v5.49 (auch im Reiter WLAN (OTA))
                ("Liste der USB Geräte …", lambda: __import__("_web.web_usb_list", fromlist=["open_dialog"]).open_dialog()),  # v5.70: Daten fuer die Regeln detectionRules (csv/Lichtmaschinen_prop.json)
                None,  # v5.49
                ("Wartung …", self.open_maintenance),  # v5.49: Entwicklungsumgebung (PlatformIO, ARDUINO-IDE), Zwischenspeicher, Update der Bibliotheken
            ],
            "Hilfe": [
                ("Hilfe öffnen", self.page.commands.run_command(self.open_help, "Hilfe")),  # v6.74
                ("Als App installieren …", self.page.app_install.start),  # v7.28
                ("Logfile anzeigen", self.page.update.show_logfile),  # v6.69
                ("Update MobaLedLib Studio ...", self.page.update.update_program),  # v5.09  # v6.69
                ("Update Testversion ...", self.page.update.update_test_program),  # v2.59  # v6.69
                ("Über ...", self.page.commands.run_command(self.about, "Über")),  # v6.74
            ],
        }
        if shutdown_allowed:
            MENU["Datei"] += [None, ("Raspberry Pi herunterfahren ...", lambda: self.page.quit.power_action(False)),  # v6.68
                              ("Raspberry Pi neu starten ...", lambda: self.page.quit.power_action(True))]  # v6.68
        with slot:
            for title, items in MENU.items():
                with ui.button(tr(title)).props("flat no-caps dense").classes("q-px-sm") as menu_button:  # v5.49
                    if title == "Werkzeuge":  # v5.49: das ganze Menue im Anfaenger Modus ausblenden (apply_optional_tabs)
                        self.menu_elems["werkzeuge"] = menu_button  # v5.49
                    menu_button.on("mousedown", js_handler=web_toolbar.NO_FOCUS_JS)  # v6.33: Issue 187: der Menueknopf nimmt beim Mausklick keinen Fokus an
                    with ui.menu().props("no-refocus").on("hide", js_handler="() => { if (window.mllRefocusLater) window.mllRefocusLater(); }"):  # v6.33: Issue 187: beim Schliessen (Klick in die Tabelle) bekommt der Menueknopf den Fokus nicht zurueck (sonst oeffnete die Leertaste das Menue wieder), sondern die zuletzt benutzte Zelle
                        for entry in items:
                            if entry is None:
                                ui.separator()
                            elif isinstance(entry[1], (list, tuple)):  # v6.24: Untermenue (Datei -> Arbeitsbereich)
                                with ui.menu_item(entry[0], auto_close=False):  # v6.24
                                    with ui.item_section().props("side"):  # v6.24
                                        ui.icon("keyboard_arrow_right")  # v6.24
                                    with ui.menu().props('anchor="top end" self="top start" auto-close no-refocus'):  # v6.24, v6.33
                                        for sub in entry[1]:  # v6.24
                                            if sub is None:  # v6.24
                                                ui.separator()  # v6.24
                                            else:  # v6.24
                                                ui.menu_item(sub[0], on_click=sub[1])  # v6.24
                            else:
                                mi = ui.menu_item(entry[0], on_click=entry[1])  # v4.51
                                if len(entry) > 2:  # v4.51: Eintrag mit Schluessel (progcfg, sim): im Anfaenger Modus ausgeblendet
                                    self.menu_elems[entry[2]] = mi  # v4.51
            ui.space()
            self.page.status_label.move(slot)  # v4.74: Meldung des Programms links neben Zwischengespeichert
            self.page.autosave_label.move(slot)
        self.page.tab_pages.apply_optional_tabs()                              # Menueeintraege Tabelle faerben und Simulator im Anfaenger Modus ausblenden  # v4.51

    def help_url(self):
        import proggen.M20_PageEvents_a_Functions as _M20h; return _M20h.HELP_WIKI_URL  # v5.12

    def open_help(self):
        import ExcelAPI.XLA_Application as X02
        url = self.help_url()
        if url:
            web_dialogs.web_shell(f'start "{url}"')
        else:
            X02.MsgBox("Es ist keine Hilfeseite eingetragen.", 64, "Hilfe")

    def about(self):
        import ExcelAPI.XLA_Application as X02
        import arbeitsbereich  # v6.24
        X02.MsgBox("MobaLedLib Studio by Harold\n\nVersion " + str(self.page.ctrl.ProgVersion) + tr('\nWeb-Oberfläche:') + " " + self.page.version + tr('\n\nDatenordner (Konfiguration, Sicherungen, Protokolle):\n') + userdata.data_dir()  # v6.24
                   + "\n\n" + tr("Arbeitsbereich: {name}", name=arbeitsbereich.current_name()) + "\n" + self.page.ctrl.data_dir, 64, "About")  # v6.24

    async def open_firmware_install(self):  # v5.49 (Issue 75)
        """Menue Werkzeuge, Firmware installieren …: das Fenster mit dem Reiter Firmware Installation der Hardware Optionen"""  # v5.49
        await self.page.commands.run_command(lambda: __import__("proggen.F00_mainbuttons", fromlist=["x"]).UserForm_Options.Show(view="firmware"), "Firmware installieren")()  # v5.49  # v6.74

    async def open_maintenance(self):  # v5.49 (Issue 75)
        """Menue Werkzeuge, Wartung …: Entwicklungsumgebung (PlatformIO oder ARDUINO-IDE) und Update der Bibliotheken, vorher Reiter der Hardware Optionen"""  # v5.49
        await self.page.commands.run_command(lambda: __import__("proggen.F00_mainbuttons", fromlist=["x"]).UserForm_Options.Show(view="wartung"), "Wartung")()  # v5.49  # v6.74

    def toggle_zugziel(self):  # v6.47
        from _web import web_tabs  # v6.47
        self.page.ctrl.setConfigData('ShowZugzielanzeiger', '0' if web_tabs.is_enabled(self.page.ctrl.getConfigData('ShowZugzielanzeiger')) else '1')  # v6.47
        self.page.ctrl.SaveConfigData()  # v6.47
        self.page.tab_pages.apply_optional_tabs()  # v6.47
