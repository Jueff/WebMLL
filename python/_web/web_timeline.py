# Datei-Version: 1.16 (2026-12-22) - web_timeline.py
# Name: web_timeline.py
# Path: _web/web_timeline.py
# Version: 1.16
# Last Update: 2026-12-22
# Author: moosbewohner, Harold Linke
# Licence: LGPL V2.1
# History of Change:
#   1.16 2026-12-22 moosbewohner: Von Main und Hilfsseiten aus die Auswahl anderer löschbarer Timelines öffnen; Schutz unverändert.
#   1.15 2026-12-17 moosbewohner (Pull Request 216, Version 6.42): Knopf Multiplexer öffnet den Multiplexer-Editor; Multiplexer-Code aus aktuellen Timeline-Einstellungen statt gespeichertem Ergebnis erzeugen, deaktivierte Goto-Reste ignorieren, aktives Blatt erhalten. Zeilen mit '# v1.15'
#   1.14 2026-12-17 Harold Linke: Version 6.39: Die Standardbeschreibung der Blätter („Mit diesem Blatt kann die Konfiguration …“, steht deutsch in den .MLL_pcf-Dateien) erscheint in der Sprache der Oberfläche (Übersetzungen aus csv/PA_Languages.csv); gespeichert wird sie nur, wenn man sie ändert.
#   1.13 2026-12-13 Nach Übertragen/Abrufen zum regulären Timeline-Reiter zurückkehren.
#   1.12 2026-12-11 moosbewohner: Bild-Kontextmenü mit Verschiebung um eine Spalte ergänzen.
#   1.11 2026-12-10 moosbewohner: Neue Timeline mit Auswahl leer/Kopie/Abbrechen. Mehrere Timelines mit Auswahl und abschließender Bestätigung löschen. Export alte Version als zweite Dateiformat-Auswahl für Excel. Produktname in der Exportauswahl/Meldung vereinheitlicht. Abrufen mit Ersetzen/Neues Blatt und expliziter Zielauswahl. Neue Importblätter initialisieren und Blattversion nach Neuladen synchronisieren. Timeline abrufen: nach abgeschlossener Zeilenauswahl das importierte Blatt laden. Spezialmodus-Kopfknopf auf Anwenderwunsch ausblenden. Neue Einzelicons für Timeline übertragen und abrufen verwenden. Neue Anwendericons, Beispiele statt Optionen und Spezialmodus zurück in der Kopfzeile. Goto-Kopfknopf entfernen, Spezialmodule unter Optionen erreichbar. Dateiimport und aktueller/ausgewählter Timeline-Export direkt in der Werkzeugleiste. v38-Aktivierungsfehler vor Simulation und Übertragen abweisen. Spezialmodule und originale Goto-Parameterdialoge an Timeline angebunden.
#   1.10 2026-12-06 moosbewohner: Anbindung auf Original 6.13 im vorgesehenen Timeline-Editor2-Reiter; NiceGUI 4.
#   1.09 2026-12-04 moosbewohner: Reiter-Kontextmenü und expliziter Beschreibungseditor.
#   1.08 2026-12-04 moosbewohner: Originale Blattreiter unten; Blattanzeige folgt wieder ShowHiddentables.
#   1.07 2026-12-04 moosbewohner: Bilddarstellung proportional auf Schrittspaltenbreite skalieren; Quelldaten erhalten.
#   1.06 2026-12-04 moosbewohner: Hilfsblätter unabhängig von ShowHiddentables ausblenden; ungültige Auswahl abfangen.
#   1.05 2026-12-04 moosbewohner: Einfüge-Icon ohne Text unter Spalte 2 bzw. hinter dem letzten Bild.
#   1.04 2026-12-04 moosbewohner: Neue Bilder rechts anfügen; Kontextmenü zum Löschen und Ersetzen.
#   1.03 2026-12-04 moosbewohner: Gelieferte Timeline-Symbole als unveränderte Bilddatei, linker/rechter Ausschnitt.
#   1.02 2026-12-04 moosbewohner: Test-Werkzeugleiste mit sechs Timeline-Aktionen und ursprünglicher Bedienung.
#   1.01 2026-12-04 moosbewohner: Bilder wie bisher unter Spalten 2, 4, 6 usw. verankert; gemeinsamer horizontaler Bildlauf.
#   1.00 2026-12-04 moosbewohner: Timeline v37 an die originale Pattern-Arbeitsmappe angebunden.
from copy import deepcopy  # v1.00
from functools import partial  # v1.04
from pathlib import Path  # v1.02
from _web import web_toolbar  # v1.02
from _web import web_dialogs  # v1.04
from _web.timeline_modules import TimelineModulesMixin  # v1.11
from _web.timeline_tabs import TimelineTabsMixin  # v1.09
# from _web.timeline_pictures import insert_picture, delete_picture  # v1.04  # v1.12 (entfallen)
from _web.timeline_pictures import insert_picture, delete_picture, picture_columns, move_picture  # v1.12
import logging  # v1.00
from nicegui import ui  # v1.00
from _web import web_pattgen  # v1.00
from _web.timeline_editor import TimelineEditor  # v1.00
from _web.timeline_editor import GotoActivation  # v1.15
from _web.timeline_bridge import read_pattern, write_pattern, fingerprint  # v1.00
from _web.web_i18n import tr  # v1.00
from _web import web_i18n  # v1.14
import csv  # v1.14
import os  # v1.14
import re  # v1.14

_STD_DESC = {"rows": None}  # v1.14: Zeile der Standardbeschreibung aus csv/PA_Languages.csv (Spalte 2 Deutsch, 3 English, 4 Nederlands, 5 Francais, 6 Italiano, 7 Espanol, 8 Dansk)


def _norm_desc(text):  # v1.14
    """Text fuer den Vergleich: ohne Format ({Attrib}), Leerraum, Zeilenumbrueche und Anfuehrungszeichen (die Blaetter haben 'Min' statt "Min" und andere Umbrueche)"""  # v1.14
    return re.sub(r"[\s|\"'„“”]", "", str(text or "").split("{Attrib}")[0])  # v1.14


def shown_description(text):  # v1.14
    """Die Standardbeschreibung eines Blatts (deutsch in den .MLL_pcf-Dateien) in der Sprache der Oberflaeche; jeder andere Text bleibt, wie er ist"""  # v1.14
    if _STD_DESC["rows"] is None:  # v1.14
        _STD_DESC["rows"] = []  # v1.14
        try:  # v1.14
            path = os.path.join(web_i18n.PROJECT, "csv", "PA_Languages.csv")  # v1.14
            with open(path, encoding="utf-8-sig", newline="") as fh:  # v1.14
                _STD_DESC["rows"] = [r for r in csv.reader(fh, delimiter=";") if len(r) > 3 and r[1] == "Mit diesem Blatt kann die Konfiguration"]  # v1.14
        except OSError:  # v1.14
            logger.debug("PA_Languages.csv nicht gelesen", exc_info=True)  # v1.14
    lang = web_i18n.current_language()  # v1.14
    if not text or not _STD_DESC["rows"] or not 0 < lang < 7:  # v1.14: Deutsch und Testsprache: unveraendert
        return text  # v1.14
    row = _STD_DESC["rows"][0]  # v1.14
    if _norm_desc(text) != _norm_desc(row[2]):  # v1.14
        return text  # v1.14
    chosen = (row[2 + lang] if len(row) > 2 + lang else "").strip() or row[3].strip()  # v1.14: ohne Uebersetzung English
    return chosen.split("{Attrib}")[0].replace("\r", "").replace("|", "\n").rstrip() or text  # v1.14

logger=logging.getLogger(__name__)  # v1.00

# def picture_layout(shapes, prefix=312, step_width=66):  # v1.01  # v1.12 (entfallen)
def picture_layout(shapes, prefix=312, step_width=66, columns=None):  # v1.12
#     """Bilder nach ihrer gespeicherten Reihenfolge unter Spalten 2, 4, 6 usw.; Größen bleiben erhalten."""  # v1.01  # v1.07 (entfallen)
    """Bilder unter Spalten 2, 4, 6 usw. auf Spaltenbreite skalieren; Quelldaten bleiben erhalten."""  # v1.07
    pictures=sorted((dict(p) for p in shapes if p.get('kind')=='pic'),key=lambda p:p.get('x',0))  # v1.01
    for index,picture in enumerate(pictures):  # v1.01
        picture['h']=picture['h']*step_width/picture['w']  # v1.07
        picture['w']=step_width  # v1.07
#         picture['x']=prefix+step_width*(1.5+2*index)-picture['w']/2  # v1.01  # v1.04 (entfallen)
        anchor=prefix+step_width*(1.5+2*index)-picture['w']/2  # v1.04
        picture['x']=max(anchor,pictures[index-1]['x']+pictures[index-1]['w']+24) if index else anchor  # v1.04
        if columns and picture.get('url') in columns:picture['x']=prefix+step_width*(columns[picture['url']]-1)  # v1.12
        picture['y']=0  # v1.01
    return pictures  # v1.01

TIMELINE_TOOLS = (  # v1.02
#     ('Timeline übertragen','','upload','positive','on_export'),  # v1.02  # v1.03 (entfallen)
#     ('Timeline übertragen','Buttons_TL.png','','','on_export'),  # v1.11  # v1.11 (entfallen)
    ('Timeline übertragen','Timeline_send.png','','','on_export'),  # v1.11
#     ('Timeline abrufen','','download','negative','import_pattern'),  # v1.02  # v1.03 (entfallen)
#     ('Timeline abrufen','Buttons_TL.png','','','import_pattern'),  # v1.11  # v1.11 (entfallen)
    ('Timeline abrufen','Timeline_retrieve.png','','','import_pattern'),  # v1.11
#     ('Timeline simulieren','Btn_Simulate.png','','','on_test'),  # v1.11  # v1.11 (entfallen)
    ('Timeline simulieren','Timeline_simulate.png','','','on_test'),  # v1.11
#     ('Timeline löschen','Btn_Delete_Table.png','','','on_delete_timeline'),  # v1.11  # v1.11 (entfallen)
    ('Timeline löschen','Timeline_delete.png','','','on_delete_timeline'),  # v1.11
#     ('Neue Timeline','Btn_New_Table.png','','','on_new_sheet'),  # v1.11  # v1.11 (entfallen)
    ('Neue Timeline','Timeline_new.png','','','on_new_sheet'),  # v1.11
#     ('Import','Btn_Timeline_Import.svg','','','import_timeline_file'),  # v1.11  # v1.11 (entfallen)
    ('Import','Timeline_import.png','','','import_timeline_file'),  # v1.11
#     ('Export','Btn_Timeline_Export.svg','','','export_timeline_file'),  # v1.11  # v1.11 (entfallen)
    ('Export','Timeline_export.png','','','export_timeline_file'),  # v1.11
#     ('Optionen','Btn_Options.png','','','on_options'),  # v1.11  # v1.11 (entfallen)
    ('Beispiele','Examples_load.png','','','on_examples'),  # v1.11
    ('Multiplexer','Timeline_multiplexer.png','','','on_multiplexer'),  # v1.15
)  # v1.02

# class TimelineView(web_pattgen.PatternView):  # v1.00  # v1.09 (entfallen)
# class TimelineView(TimelineTabsMixin,web_pattgen.PatternView):  # v1.11 (entfallen)
class TimelineView(TimelineModulesMixin,TimelineTabsMixin,web_pattgen.PatternView):  # v1.11
    options_title='Beispiele'  # v1.11
    options_allow_delete=False  # v1.08
    options_show_files=False  # v1.11
#     exchange_tab="patt2"  # v1.11  # v1.13 (entfallen)
    exchange_tab="patt"  # v1.11  # v1.13

    def __init__(self,ctrl,page,grid_scale,offer_download=None):  # v1.00
        self.editor=None  # v1.00
        ui.add_css('.mll-timeline-sheet-tabs .q-tab[data-tabc] {background:var(--tab-color);color:var(--tab-fg)} .mll-timeline-sheet-tabs .q-tab--active[data-tabc] {background:linear-gradient(to bottom,var(--tab-mid),var(--tab-light) 55%,#fff);color:#102a43;box-shadow:inset 0 3px 0 var(--tab-color)}')  # v1.09
        self._applying=False  # v1.00
        # Original dialogs and actions keep their existing widgets and lifecycle, outside the visible editor.  # v1.00
        with ui.column().classes('hidden') as self.compatibility:  # v1.00
            super().__init__(ctrl,page,grid_scale,offer_download)  # v1.00
#         self.frame=ui.column().classes('w-full no-wrap').style('flex:1;min-height:0;overflow:auto')  # v1.00  # v1.08 (entfallen)
        self.frame=ui.column().classes('w-full no-wrap').style('flex:1;min-height:0;overflow:hidden')  # v1.08
        with self.frame:  # v1.00
            self.content=ui.column().classes('w-full no-wrap').style('flex:1;min-height:0;overflow:auto')  # v1.08
            with self.content:  # v1.08
#             self.toolbar=ui.row().classes('items-center gap-2 w-full')  # v1.02 (entfallen)
                self.toolbar=ui.row().classes('items-center gap-2 w-full mll-timeline-toolbar')  # v1.02
                with self.toolbar:  # v1.00
#                 self.selection=ui.select(self.visible_names(),value=self.ws.Name,label='Blatt',on_change=self.select_sheet).props('outlined dense')  # v1.00  # v1.08 (entfallen)
#                 ui.button('Test Pattern',on_click=self.on_test).props('outline dense no-caps')  # v1.00  # v1.02 (entfallen)
#                 ui.button('Neues Blatt',on_click=self.on_new_sheet).props('outline dense no-caps')  # v1.00  # v1.02 (entfallen)
#                 ui.button('Export zu ProgGen',on_click=self.on_export).props('outline dense no-caps')  # v1.00  # v1.02 (entfallen)
#                 ui.button('Import von ProgGen',on_click=self.import_pattern).props('outline dense no-caps')  # v1.00  # v1.02 (entfallen)
#                 ui.button('Optionen',on_click=self.on_options).props('outline dense no-caps')  # v1.00  # v1.02 (entfallen)
                    self.timeline_buttons=[]  # v1.02
                    self.toolbar_icons=[]  # v1.02
                    self.toolbar_labels=[]  # v1.02
                    self.placeholder_icons=[]  # v1.02
                    directory=Path(__file__).resolve().parents[1]  # v1.02
                    for label,image,icon,color,handler in TIMELINE_TOOLS:  # v1.02
                        caption=tr(label).replace(' ','\n',1)  # v1.02
                        button=web_toolbar.build_tool_button(ui,image,caption,tr(label),getattr(self,handler),str(directory/'images_btn'),str(directory/'images'),self.toolbar_icons,self.toolbar_labels)  # v1.02
                        button.props(f'aria-label="{tr(label)}"').classes('mll-timeline-tool')  # v1.02
                        self.timeline_buttons.append(button)  # v1.02
                        if image=='Buttons_TL.png':  # v1.03
                            position='left' if handler=='on_export' else 'right'  # v1.03
                            self.toolbar_icons[-1].props(f'fit=cover position={position}')  # v1.03
                        if icon:  # v1.02: erste beiden Symbole bleiben Platzhalter
                            self.toolbar_labels.append(button.default_slot.children[0])  # v1.02
                            with button:  # v1.02
                                self.placeholder_icons.append(ui.icon(icon,color=color).style('order:-1'))  # v1.02
                    self.apply_toolbar_size()  # v1.02
#                 ui.button('Bild einfügen',on_click=self.on_insert_picture).props('outline dense no-caps')  # v1.00  # v1.04 (entfallen)
#                 web_toolbar.build_tool_button(ui,'Btn_Timeline_Picture.png',tr('Bild einfügen').replace(' ','\n',1),tr('Bild einfügen'),self.on_insert_picture,str(directory/'images_btn'),str(directory/'images'),self.toolbar_icons,self.toolbar_labels)  # v1.04  # v1.05 (entfallen)
#                     ui.button('Spezialmodus',on_click=self.special_mode).props('outline dense no-caps')  # v1.00  # v1.08 (entfallen)
                self.desc_expansion=ui.expansion('Beschreibung',icon='info').props('dense').classes('w-full')  # v1.00
                with self.desc_expansion:  # v1.00
#                     self.desc_input=ui.textarea(value=self.page.description(self.ws),on_change=self.on_description_change).props('outlined dense autogrow').classes('w-full')  # v1.00  # v1.09 (entfallen)
#                     self.desc_input=ui.textarea(value=self.page.description(self.ws)).props('outlined dense autogrow readonly').classes('w-full')  # v1.09  # v1.14 (entfallen)
                    self.desc_input=ui.textarea(value=shown_description(self.page.description(self.ws))).props('outlined dense autogrow readonly').classes('w-full')  # v1.14
                    self.description_edit_button=ui.button(tr('Beschreibung bearbeiten'),icon='edit',on_click=self.edit_description).props('outline dense no-caps')  # v1.09
                self.editor_area=ui.column().classes('w-full no-wrap')  # v1.00
#             self.picture_area=ui.element('div').classes('w-full').style('position:relative;margin-top:24px;flex-shrink:0')  # v1.00  # v1.01 (entfallen)
            self.sheet_tabs=ui.tabs(on_change=self.on_sheet_tab).props('dense align=left no-caps active-color=primary indicator-color=transparent').classes('w-full sheet-tabs mll-timeline-sheet-tabs').style('flex-shrink:0')  # v1.09
            self.rebuild_tabs()  # v1.08
        self.reload_editor()  # v1.00

    def reload_editor(self):  # v1.00
        if self._applying:  # v1.00
            return  # v1.00
        self._applying=True  # v1.00
        try:  # v1.00
            if self.ws.Name not in self.timeline_names():  # v1.08
                self.ws=self.page.first_sheet()  # v1.06
            self.apply_toolbar_size()  # v1.02
            if not hasattr(self.ws,"RGB_LED_CheckBox"):self.page.attach_controls()  # v1.11
            self.update_description()  # v1.00
            self.previous=read_pattern(self.page,self.ws)  # v1.00
            self.signature=fingerprint(self.previous)  # v1.00
#             self.selection.options=self.visible_names()  # v1.00  # v1.08 (entfallen)
#             self.selection.value=self.ws.Name  # v1.00  # v1.08 (entfallen)
#             self.selection.update()  # v1.00  # v1.08 (entfallen)
            self.rebuild_tabs()  # v1.08
            self.editor_area.clear()  # v1.00
            with self.editor_area:  # v1.00
#                 self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value))  # v1.00  # v1.01 (entfallen)
#                 self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value),picture_renderer=self.show_pictures)  # v1.11  # v1.11 (entfallen)
#                 self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value),picture_renderer=self.show_pictures,settings_actions={'Goto-Einstellungen':partial(self.timeline_original_dialog,13),'Spezialmodule':self.timeline_modules})  # v1.11  # v1.11 (entfallen)
#                 self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value),picture_renderer=self.show_pictures)  # v1.11  # v1.11 (entfallen)
#                 self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value),picture_renderer=self.show_pictures,settings_actions={'Spezialmodus':self.timeline_modules})  # v1.11  # v1.11 (entfallen)
                self.editor=TimelineEditor(deepcopy(self.previous),self.store,result_provider=lambda:str(self.ws.Cells(20,5).Value),picture_renderer=self.show_pictures)  # v1.11
#             self.show_pictures()  # v1.00  # v1.01 (entfallen)
            self._shown_version=self.ws.tksheet.version  # v1.11
        finally:  # v1.00
            self._applying=False  # v1.00

    def store(self,pattern):  # v1.00
        if self._applying or self.busy or fingerprint(pattern)==self.signature:  # v1.00
            return  # v1.00
        if self.ws.tksheet.version != self._shown_version:  # v1.00
            ui.notify(tr('Das Blatt wurde inzwischen geändert. Der Timeline-Editor wird neu geladen.'),type='warning')  # v1.00
            self.reload_editor()  # v1.00
            return  # v1.00
        self._applying=True  # v1.00
        try:  # v1.00
            write_pattern(self.page,self.ws,pattern,self.previous)  # v1.00
            self.previous=deepcopy(pattern)  # v1.00
            self.signature=fingerprint(pattern)  # v1.00
            self._shown_version=self.ws.tksheet.version  # v1.00
        except Exception:  # v1.00
            logger.exception('Timeline-Änderung konnte nicht gespeichert werden')  # v1.00
            ui.notify(tr('Timeline-Änderung konnte nicht gespeichert werden. Einzelheiten stehen im Protokoll.'),type='negative')  # v1.00
        finally:  # v1.00
            self._applying=False  # v1.00

    def show(self,ws=None):  # v1.00
        candidate=ws if ws is not None else self.ws  # v1.06
        if candidate.Name not in self.timeline_names():  # v1.08
            ws=self.page.first_sheet()  # v1.06
#         super().show(ws)  # v1.00  # v1.09 (entfallen)
#         if self.editor is not None:  # v1.00  # v1.09 (entfallen)
#             self.reload_editor()  # v1.00  # v1.09 (entfallen)
        host=getattr(self,'frame',self.compatibility)  # v1.09
        with host:  # v1.09
            super().show(ws)  # v1.09
            if self.editor is not None:  # v1.09
                self.reload_editor()  # v1.09

#     def visible_names(self):  # v1.06  # v1.08 (entfallen)
#         main=self.page.find_sheet('Main')  # v1.06  # v1.08 (entfallen)
#         return ([main.Name] if main is not None else [])+[ws.Name for ws in self.page.data_sheets()]  # v1.06  # v1.08 (entfallen)
    def visible_names(self):  # v1.08
        return super().visible_names()  # v1.08

    def timeline_names(self):  # v1.08
        from headless.headless_pattgen import NON_DATA_SHEETS  # v1.08
        return [ws.Name for ws in self.page.workbook.sheets if ws.Name=='Main' or ws.Name not in NON_DATA_SHEETS]  # v1.08

    async def on_sheet_tab(self, event):  # v1.06
        if getattr(self,"_tabs_guard",False) or event.value is None:  # v1.08
            return  # v1.08
        if event.value not in self.timeline_names() or event.value not in self.visible_names():  # v1.08
#             if hasattr(self,'selection'):  # v1.06  # v1.08 (entfallen)
#                 self.selection.value=self.ws.Name if self.ws.Name in self.visible_names() else self.page.first_sheet().Name  # v1.06  # v1.08 (entfallen)
#                 self.selection.update()  # v1.06  # v1.08 (entfallen)
            if hasattr(self,'sheet_tabs'):  # v1.08
                self._tabs_guard=True  # v1.08
                try:  # v1.08
                    self.sheet_tabs.set_value(self.ws.Name if self.ws.Name in self.visible_names() else self.page.first_sheet().Name)  # v1.08
                finally:  # v1.08
                    self._tabs_guard=False  # v1.08
            return  # v1.06
        await super().on_sheet_tab(event)  # v1.06

    async def goto_sheet(self, ws):  # v1.06
        if ws is None or ws.Name not in self.timeline_names():  # v1.08
            ws=self.page.first_sheet()  # v1.06
        await super().goto_sheet(ws)  # v1.06


    def update_description(self, ws=None):  # v1.09
        super().update_description(ws)  # v1.09
        self.desc_input.props('readonly')  # v1.09
        shown=shown_description(self.desc_input.value)  # v1.14: Standardbeschreibung in der Sprache der Oberflaeche
        if shown!=self.desc_input.value:  # v1.14
            self.desc_input.set_value(shown)  # v1.14
        if hasattr(self,'description_edit_button'):  # v1.09
            self.description_edit_button.set_enabled(self.page.is_data_sheet(ws or self.ws))  # v1.09

    async def edit_description(self):  # v1.09
        target=self.ws  # v1.09
        if self.busy or not self.page.is_data_sheet(target):  # v1.09
            return  # v1.09
#         initial=self.page.description(target)  # v1.09  # v1.14 (entfallen)
        initial=shown_description(self.page.description(target))  # v1.14
        with ui.dialog().props('persistent') as dialog,ui.card().classes('w-[800px] max-w-full'):  # v1.09
            ui.label(tr('Beschreibung bearbeiten')).classes('text-h6')  # v1.09
            entry=ui.textarea(value=initial).props('outlined autofocus').classes('w-full').style('min-height:240px')  # v1.09
            with ui.row().classes('justify-end w-full'):  # v1.09
                ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(None)).props('flat').classes('mll-cancel')  # v1.09
                ui.button(tr('Speichern'),on_click=lambda:dialog.submit(entry.value)).props('color=primary')  # v1.09
        text=await dialog  # v1.09
        web_dialogs.safe_delete(dialog)  # v1.09
#         if text is not None and self.ws is target and target in self.page.workbook.sheets:  # v1.09  # v1.14 (entfallen)
        if text is not None and text!=initial and self.ws is target and target in self.page.workbook.sheets:  # v1.14: unveraendert (auch die uebersetzte Standardbeschreibung): nichts speichern
            await self.action(lambda ws:self.page.set_description(target,text) if ws is target else None)  # v1.09


    async def select_sheet(self,event):  # v1.00
        if self._applying:  # v1.00
            return  # v1.00
        await self.on_sheet_tab(event)  # v1.00

    def apply_toolbar_size(self):  # v1.02
        try:  # v1.02
            percent=float(self.ctrl.getConfigData('PGIconSize'))  # v1.02
        except (TypeError,ValueError):  # v1.02
            percent=100  # v1.02
        size=80*min(300,percent if percent>=10 else 100)/100  # v1.02
        for icon in self.toolbar_icons:  # v1.02
            icon.style(f'width:{size}px')  # v1.02
        for icon in self.placeholder_icons:  # v1.02
            icon.style(f'width:{size}px;height:{size/web_toolbar.ICON_RATIO}px;font-size:{size*.64}px')  # v1.02
        for label in self.toolbar_labels:  # v1.02
            label.style(f'font-size:{web_toolbar.label_px(size)}px')  # v1.02

    async def on_new_sheet(self):  # v1.11
        if self.busy:return  # v1.11
        source=self.ws  # v1.11
        choice=await self.choose_new_timeline()  # v1.11
        if choice not in ('empty','copy'):return  # v1.11
        if self.ws is not source:return  # v1.11
        if choice=='copy':  # v1.11
            await self.tab_duplicate(source.Name)  # v1.11
            return  # v1.11
        from _web import web_sheet_tabs as WT  # v1.11
        from _web.timeline_tabs import reserved_names,create_empty_timeline  # v1.11
        check=lambda value:WT.validate_sheet_name(value,[sh.Name for sh in self.page.workbook.sheets],reserved=reserved_names())  # v1.11
        name=await WT.ask_name(ui,tr('Neue Timeline'),tr('Neuer Name der Timeline'),WT.unique_name('Timeline',[sh.Name for sh in self.page.workbook.sheets]),check)  # v1.11
        if not name:return  # v1.11
        result={}  # v1.11
        def create(ws):result['sheet']=create_empty_timeline(self.page,name)  # v1.11
        if await self.action(create,refresh='never') and result.get('sheet') is not None:await self.goto_sheet(result['sheet'])  # v1.11

    async def choose_new_timeline(self):  # v1.11
        with ui.dialog() as dialog,ui.card().classes('max-w-full').style('width:fit-content;max-width:calc(100vw - 32px)!important'):  # v1.11
#             ui.label(tr('Neue Timeline'))  # v1.11  # v1.11 (entfallen)
            ui.label(tr('Neue Timeline')).classes('text-h6 text-center w-full')  # v1.11
            ui.label(tr('Leer beginnen oder die aktuelle Timeline als Vorlage verwenden.')).classes('text-center w-full')  # v1.11
            with ui.row().classes('justify-center items-center gap-3').style('width:max-content;max-width:100%'):  # v1.11
                ui.button(tr('Leere Timeline anlegen'),on_click=lambda:dialog.submit('empty')).props('outline no-caps')  # v1.11
                ui.button(tr('Daten von aktueller Timeline übernehmen'),on_click=lambda:dialog.submit('copy')).props('no-caps')  # v1.11
                ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(None)).props('flat').classes('mll-cancel')  # v1.11
        result=await dialog  # v1.11
        web_dialogs.safe_delete(dialog)  # v1.11
        return result  # v1.11

    async def on_delete_timeline(self):  # v1.02
        if self.busy:  # v1.02
            return  # v1.02
        target=self.ws  # v1.02
        if not self.page.is_data_sheet(target):  # v1.02
#             ui.notify(tr('Main und die Hilfsseiten können nicht gelöscht werden.'),type='warning')  # v1.02  # v1.16 (entfallen)
            self.choose_delete_timelines()  # v1.16
            return  # v1.02
#         if not await self.confirm(tr('Timeline „{name}“ löschen? Das kann nicht rückgängig gemacht werden.',name=target.Name)):  # v1.11  # v1.11 (entfallen)
        choice=await self.confirm_timeline_delete(target)  # v1.11
        if choice=='multiple':  # v1.11
            self.choose_delete_timelines()  # v1.11
            return  # v1.11
        if not choice:  # v1.11
            return  # v1.02
        if self.ws is not target:  # v1.02
            return  # v1.02
        result={}  # v1.02
        ok=await self.action(lambda ws:result.update(deleted=self.page.delete_sheet(target)),refresh='never')  # v1.02
        if ok and result.get('deleted'):  # v1.02
            await self.goto_sheet(self.page.first_sheet())  # v1.02

    async def confirm_timeline_delete(self,target):  # v1.11
        with ui.dialog().props('persistent') as dialog,ui.card().classes('w-[560px] max-w-full'):  # v1.11
            ui.label(tr('Timeline „{name}“ löschen? Das kann nicht rückgängig gemacht werden.',name=target.Name))  # v1.11
            with ui.row().classes('w-full justify-end'):  # v1.11
                ui.button(tr('Mehrere Timelines löschen'),on_click=lambda:dialog.submit('multiple')).props('outline no-caps')  # v1.11
                ui.button(tr('Löschen'),on_click=lambda:dialog.submit(True)).props('color=negative')  # v1.11
                ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(False)).props('flat')  # v1.11
        result=await dialog  # v1.11
        web_dialogs.safe_delete(dialog)  # v1.11
        return result  # v1.11

    def choose_delete_timelines(self):  # v1.11
        if self.busy:return  # v1.11
        boxes=[]  # v1.11
        with ui.dialog() as dialog,ui.card().classes('w-[480px] max-w-full'):  # v1.11
            ui.label(tr('Timelines zum Löschen auswählen')).classes('text-h6')  # v1.11
            def update_selection():delete_button.set_enabled(any(box.value for sh,box in boxes))  # v1.11
            def select_all(event):  # v1.11
                for sh,box in boxes:box.set_value(bool(event.value))  # v1.11
                update_selection()  # v1.11
            ui.checkbox(tr('Alle auswählen'),on_change=select_all)  # v1.11
            with ui.column().classes('w-full gap-0').style('max-height:50vh;overflow:auto'):  # v1.11
                for sh in self.page.data_sheets():boxes.append((sh,ui.checkbox(sh.Name,value=False,on_change=lambda:update_selection())))  # v1.11
            with ui.row().classes('w-full justify-end'):  # v1.11
                ui.button(tr('Abbrechen'),on_click=dialog.close).props('flat')  # v1.11
                delete_button=ui.button(tr('Ausgewählte Timelines löschen'),on_click=lambda:self.delete_timeline_selection([sh for sh,box in boxes if box.value],dialog)).props('color=negative no-caps')  # v1.11
                delete_button.disable()  # v1.11
        dialog.open()  # v1.11

    async def delete_timeline_selection(self,sheets,dialog):  # v1.11
        if self.busy:return  # v1.11
        targets=[]  # v1.11
        for sh in sheets:  # v1.11
            if any(sh is current for current in self.page.workbook.sheets) and self.page.is_data_sheet(sh) and not any(sh is target for target in targets):targets.append(sh)  # v1.11
        if not targets:return  # v1.11
        names='\n'.join(sh.Name for sh in targets)  # v1.11
        if not await self.confirm(tr('Diese {count} Timelines löschen? Das kann nicht rückgängig gemacht werden.\n\n{names}',count=len(targets),names=names)):return  # v1.11
        dialog.close()  # v1.11
        deleted=[]  # v1.11
        def remove(ws):  # v1.11
            for sh in targets:  # v1.11
                if not any(sh is current for current in self.page.workbook.sheets) or not self.page.is_data_sheet(sh):continue  # v1.11
                visible=sh.Visible  # v1.11
                try:  # v1.11
                    sh.Visible=True  # v1.11
                    if self.page.delete_sheet(sh):deleted.append(sh)  # v1.11
                finally:  # v1.11
                    if any(sh is current for current in self.page.workbook.sheets):sh.Visible=visible  # v1.11
        ok=await self.action(remove,refresh='never')  # v1.11
        if deleted:await self.goto_sheet(self.ws if any(self.ws is sh for sh in self.page.workbook.sheets) else self.page.first_sheet())  # v1.11

    async def on_test(self):  # v1.00
        if self.editor is not None and self.editor.activation_issues():  # v1.11
            ui.notify(self.editor.activation_issues()[0],type='warning')  # v1.11
            return  # v1.11
        if self.editor is not None and self.editor.duration_issues():  # v1.00
            ui.notify(tr('Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.'),type='warning')  # v1.00
            return  # v1.00
        await super().on_test()  # v1.00

    async def on_export(self):  # v1.00
        if self.editor is not None and self.editor.activation_issues():  # v1.11
            ui.notify(self.editor.activation_issues()[0],type='warning')  # v1.11
            return  # v1.11
        if self.editor is not None and self.editor.duration_issues():  # v1.00
            ui.notify(tr('Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.'),type='warning')  # v1.00
            return  # v1.00
        await super().on_export()  # v1.00

    async def import_timeline_file(self):  # v1.11
        if self.busy:return  # v1.11
        if self.editor is not None:self.editor.commit()  # v1.11
        from types import SimpleNamespace  # v1.11
        await self.load_own_file(SimpleNamespace(close=lambda:None))  # v1.11

    def export_timeline_file(self):  # v1.11
        if self.busy:return  # v1.11
        with ui.dialog() as dialog,ui.card().classes('w-96 max-w-full'):  # v1.11
            ui.label(tr('Timelines exportieren')).classes('text-h6')  # v1.11
            scope=ui.radio({'current':tr('Aktuelle Timeline exportieren'),'selected':tr('Ausgewählte Timelines exportieren')},value='current').classes('w-full')  # v1.11
#             ui.button(tr('Exportieren'),on_click=lambda:self.export_timeline_selection([self.ws],dialog) if scope.value=='current' else self.choose_export_timelines(dialog)).props('no-caps')  # v1.11  # v1.11 (entfallen)
            ui.label(tr('Dateiformat')).classes('text-subtitle2')  # v1.11
#             file_format=ui.radio({'web':tr('WebMLL (UTF-8)'),'excel':tr('Export alte Version')},value='web').classes('w-full')  # v1.11  # v1.11 (entfallen)
            file_format=ui.radio({'web':tr('MobaLedLib Studio'),'excel':tr('Export alte Version')},value='web').classes('w-full')  # v1.11
            ui.button(tr('Exportieren'),on_click=lambda:self.export_timeline_selection([self.ws],dialog,excel_charset=file_format.value=='excel') if scope.value=='current' else self.choose_export_timelines(dialog,excel_charset=file_format.value=='excel')).props('no-caps')  # v1.11
            ui.button(tr('Abbrechen'),on_click=dialog.close).props('flat no-caps')  # v1.11
        dialog.open()  # v1.11

#     def choose_export_timelines(self,previous):  # v1.11  # v1.11 (entfallen)
    def choose_export_timelines(self,previous,excel_charset=False):  # v1.11
        previous.close()  # v1.11
        sheets=[self.page.find_sheet(name) for name in self.timeline_names()]  # v1.11
        boxes=[]  # v1.11
        with ui.dialog() as dialog,ui.card().classes('w-[480px] max-w-full'):  # v1.11
            ui.label(tr('Timelines zum Exportieren auswählen')).classes('text-h6')  # v1.11
            ui.checkbox(tr('Alle auswählen'),on_change=lambda event:[box.set_value(bool(event.value)) for sh,box in boxes])  # v1.11
            with ui.column().classes('w-full gap-0').style('max-height:50vh;overflow:auto'):  # v1.11
                for sh in sheets:boxes.append((sh,ui.checkbox(sh.Name,value=sh is self.ws)))  # v1.11
            with ui.row().classes('w-full justify-end'):  # v1.11
                ui.button(tr('Abbrechen'),on_click=dialog.close).props('flat no-caps')  # v1.11
#                 ui.button(tr('Exportieren'),on_click=lambda:self.export_timeline_selection([sh for sh,box in boxes if box.value],dialog)).props('no-caps')  # v1.11  # v1.11 (entfallen)
                ui.button(tr('Exportieren'),on_click=lambda:self.export_timeline_selection([sh for sh,box in boxes if box.value],dialog,excel_charset=excel_charset)).props('no-caps')  # v1.11
        dialog.open()  # v1.11

#     async def export_timeline_selection(self,sheets,dialog):  # v1.11  # v1.11 (entfallen)
    async def export_timeline_selection(self,sheets,dialog,excel_charset=False):  # v1.11
        if self.busy:return  # v1.11
        if not sheets:  # v1.11
            ui.notify(tr('Bitte mindestens eine gültige Timeline auswählen.'),type='warning')  # v1.11
            return  # v1.11
        if self.editor is not None:self.editor.commit()  # v1.11
        dialog.close();result={}  # v1.11
        def save(ws):  # v1.11
            try:  # v1.11
#                 result['file']=self.page.save_for_download(ws=sheets[0] if len(sheets)==1 else None,selected=sheets)  # v1.11  # v1.11 (entfallen)
                result['file']=self.page.save_for_download(ws=sheets[0] if len(sheets)==1 else None,selected=sheets,excel_charset=excel_charset)  # v1.11
            finally:  # v1.11
                self.page.use(ws)  # v1.11
        if await self.action(save,refresh='never') and 'file' in result:  # v1.11
            path,name=result['file']  # v1.11
            if self.offer_download is not None:self.offer_download(path,name)  # v1.11
            else:  # v1.11
                with open(path,'rb') as stream:ui.download(stream.read(),name)  # v1.11

#     async def import_pattern(self):  # v1.11  # v1.11 (entfallen)
#         await self.on_import()  # v1.11  # v1.11 (entfallen)
#         active=self.page.workbook.ActiveSheet  # v1.11  # v1.11 (entfallen)
#         if active is not None and self.page.is_data_sheet(active):  # v1.11  # v1.11 (entfallen)
#             self.ws=active  # v1.11  # v1.11 (entfallen)
#         self.reload_editor()  # v1.11  # v1.11 (entfallen)
    async def choose_import_target(self):  # v1.11
        with self.client:  # v1.11
            with ui.dialog().props('persistent') as dialog,ui.card().classes('w-96 max-w-full'):  # v1.11
                ui.label(tr('Timeline abrufen')).classes('text-h6')  # v1.11
                ui.label(tr('Wie soll die Timeline übernommen werden?'))  # v1.11
                with ui.row().classes('justify-end w-full'):  # v1.11
                    ui.button(tr('Ersetzen'),on_click=lambda:dialog.submit('replace')).props('no-caps')  # v1.11
                    ui.button(tr('Neues Blatt'),on_click=lambda:dialog.submit('new')).props('no-caps')  # v1.11
                    ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(None)).props('flat no-caps').classes('mll-cancel')  # v1.11
            choice=await dialog  # v1.11
            web_dialogs.safe_delete(dialog)  # v1.11
            if choice!='replace':return (choice,None)  # v1.11
            names=[ws.Name for ws in self.page.workbook.sheets if ws.Name in self.timeline_names() and ws.Visible is not False]  # v1.11
            with ui.dialog().props('persistent') as target_dialog,ui.card().classes('w-96 max-w-full'):  # v1.11
                ui.label(tr('Welche Timeline soll ersetzt werden?')).classes('text-h6')  # v1.11
                target=ui.select(names,value=self.ws.Name if self.ws.Name in names else (names[0] if names else None)).props('outlined dense').classes('w-full')  # v1.11
                ui.label(tr('Die ausgewählte Timeline wird überschrieben.')).classes('text-sm')  # v1.11
                with ui.row().classes('justify-end w-full'):  # v1.11
                    button=ui.button(tr('Ersetzen'),on_click=lambda:target_dialog.submit(target.value)).props('no-caps')  # v1.11
                    button.set_enabled(bool(names))  # v1.11
                    ui.button(tr('Abbrechen'),on_click=lambda:target_dialog.submit(None)).props('flat no-caps').classes('mll-cancel')  # v1.11
            name=await target_dialog  # v1.11
            web_dialogs.safe_delete(target_dialog)  # v1.11
            return ('replace',name) if name in names else (None,None)  # v1.11

    async def on_import(self):  # v1.11
        await super().on_import()  # v1.11
        import proggen.F00_mainbuttons as F00  # v1.11
        form=F00.Select_ProgGen_Src_Form  # v1.11
        callback=form.Callback_Proc  # v1.11
        def import_selected(ok,description,macro,row):  # v1.11
            if not ok:return callback(ok,description,macro,row)  # v1.11
            choice,name=web_dialogs.call_in_loop(self.choose_import_target,default=(None,None))  # v1.11
            if choice is None:return  # v1.11
            if choice=='replace':  # v1.11
                target=next((ws for ws in self.page.workbook.sheets if ws.Name==name and ws.Name in self.timeline_names() and ws.Visible is not False),None)  # v1.11
                if target is None:return  # v1.11
                with self.page.activated():self.page.use(target)  # v1.11
            return callback(ok,description,macro,row,overwrite_sheet=choice=='replace',new_sheet=choice=='new')  # v1.11
        form.Callback_Proc=import_selected  # v1.11

    async def import_pattern(self):  # v1.11
        if self.busy:return  # v1.11
        if self.editor is not None:self.editor.commit()  # v1.11
        self._import_pending=True  # v1.11
        await self.on_import()  # v1.11

    def refresh(self):  # v1.11
        if getattr(self,'_import_pending',False):  # v1.11
            self.page.attach_controls()  # v1.11
            self._import_pending=False  # v1.11
            active=self.page.workbook.ActiveSheet  # v1.11
            if active is not None and active.Name in self.timeline_names():self.ws=active  # v1.11
        super().refresh()  # v1.11

#     def options_extra(self,dialog):  # v1.11  # v1.11 (entfallen)
#         async def open_modules():  # v1.11  # v1.11 (entfallen)
#             dialog.close()  # v1.11  # v1.11 (entfallen)
#             await self.timeline_modules()  # v1.11  # v1.11 (entfallen)
#         ui.separator()  # v1.11  # v1.11 (entfallen)
#         ui.button(tr('Spezialmodule'),on_click=open_modules).props('outline no-caps')  # v1.11  # v1.11 (entfallen)

    def mux_sheets(self):  # v1.15
        if self.editor is not None:  # v1.15
            self.editor.commit()  # v1.15
        names = set(self.timeline_names())  # v1.15
        with self.page.activated():  # v1.15
            for name in self.visible_names():  # v1.15
                if name not in names:  # v1.15
                    continue  # v1.15
                ws = self.page.find_sheet(name)  # v1.15
                if ws is not None:  # v1.15
                    try:  # v1.15
                        model = read_pattern(self.page, ws)  # v1.15
                        if model.goto_mode == GotoActivation.NONE:  # v1.15
                            for step in model.steps:  # v1.15
                                step.goto = ""  # v1.15
                        compiler = object.__new__(TimelineEditor)  # v1.15
                        compiler.pattern, compiler.result_provider = model, None  # v1.15
                        code = compiler.result_text()  # v1.15
                    finally:  # v1.15
                        self.page.use(self.ws)  # v1.15
                    yield name, name == self.ws.Name, code  # v1.15

    def on_multiplexer(self):  # v1.15
        if not hasattr(self, 'mux_dialog'):  # v1.15
            from _web import multiplexer_app  # v1.15
            ui.add_css(multiplexer_app.CSS)  # v1.15
            def transfer():  # v1.15
                self.mux_dialog.close()  # v1.15
                self.mux_to_generator()  # v1.15
            with ui.dialog().props('maximized') as dialog:  # v1.15
                with ui.card().classes('mux-editor no-wrap gap-2').style('overflow:auto'):  # v1.15
                    ui.button(tr('Timeline Editor'), icon='arrow_back', on_click=dialog.close).props('no-caps outline').classes('self-start shrink-0')  # v1.15
                    editor = multiplexer_app.Editor(transfer, self.mux_sheets)  # v1.15
                    editor.view.style('flex-shrink:0')  # v1.15
                    dialog.on('hide', editor.stop)  # v1.15
            self.mux_dialog = dialog  # v1.15
        self.mux_dialog.open()  # v1.15

    def on_examples(self):  # v1.11
        self.on_options()  # v1.11

    async def special_mode(self):  # v1.00
        await self.action(lambda ws:self.page.run_cell_dialog(ws,15,5))  # v1.00

#     def show_pictures(self):  # v1.00  # v1.01 (entfallen)
#         self.picture_area.clear()  # v1.00  # v1.01 (entfallen)
#         pictures=[p for p in self.shapes_payload(self.ws) if p.get('kind')=='pic']  # v1.00  # v1.01 (entfallen)
#         if not pictures:  # v1.00  # v1.01 (entfallen)
#             self.picture_area.style('height:0')  # v1.00  # v1.01 (entfallen)
#             return  # v1.00  # v1.01 (entfallen)
#         left=min(p.get('x',0) for p in pictures)  # v1.00  # v1.01 (entfallen)
#         top=min(p.get('y',0) for p in pictures)  # v1.00  # v1.01 (entfallen)
#         height=0  # v1.00  # v1.01 (entfallen)
#         with self.picture_area:  # v1.00  # v1.01 (entfallen)
#             for pic in pictures:  # v1.00  # v1.01 (entfallen)
#                 x,y=pic.get('x',0)-left,pic.get('y',0)-top  # v1.00  # v1.01 (entfallen)
#                 width,h=pic.get('w',100),pic.get('h',100)  # v1.00  # v1.01 (entfallen)
#                 ui.image(pic['url']).style(f'position:absolute;left:{x}px;top:{y}px;width:{width}px;height:{h}px').props('fit=contain no-spinner')  # v1.00  # v1.01 (entfallen)
#                 height=max(height,y+h)  # v1.00  # v1.01 (entfallen)
#         self.picture_area.style(f'height:{height}px')  # v1.00  # v1.01 (entfallen)
    def show_pictures(self,pattern):  # v1.01
#         pictures=picture_layout(self.shapes_payload(self.ws))  # v1.01  # v1.12 (entfallen)
        positions={web_pattgen.picture_url(path):column for path,column in picture_columns(self.page,self.ws).items()}  # v1.12
        pictures=picture_layout(self.shapes_payload(self.ws),columns=positions)  # v1.12
#         if not pictures:  # v1.01  # v1.05 (entfallen)
#             return  # v1.01  # v1.05 (entfallen)
#         height=max(p['h'] for p in pictures)  # v1.01  # v1.05 (entfallen)
#         width=max(312+66*len(pattern.steps),max(p['x']+p['w'] for p in pictures))  # v1.01  # v1.05 (entfallen)
        icon_size=80  # v1.05
        icon_x=312+66*(1.5+2*len(pictures))-icon_size/2  # v1.05
        if pictures:  # v1.05
            icon_x=max(icon_x,max(p['x']+p['w'] for p in pictures)+24)  # v1.05
        height=max([icon_size/web_toolbar.ICON_RATIO]+[p['h'] for p in pictures])  # v1.05
        width=max(312+66*len(pattern.steps),icon_x+icon_size)  # v1.05
        with ui.element('div').classes('mll-timeline-pictures').style(f'position:relative;margin-top:24px;width:{width}px;height:{height}px;flex-shrink:0'):  # v1.01
            with ui.button(on_click=self.on_insert_picture).props(f'flat dense aria-label="{tr("Bild einfügen")}"').classes('mll-timeline-add-picture').style(f'position:absolute;left:{icon_x}px;top:0;width:{icon_size}px;height:{icon_size/web_toolbar.ICON_RATIO}px;padding:0;min-height:0') as add_picture:  # v1.05
                ui.image('/mll_images_btn/Btn_Timeline_Picture.png').props('fit=contain no-spinner').style('width:100%;height:100%')  # v1.05
            add_picture.tooltip(tr('Bild einfügen'))  # v1.05
            for pic in pictures:  # v1.01
                x,w,h=pic['x'],pic['w'],pic['h']  # v1.01
#                 ui.image(pic['url']).style(f'position:absolute;left:{x}px;top:0;width:{w}px;height:{h}px').props('fit=contain no-spinner')  # v1.01  # v1.04 (entfallen)
                shapes=sorted((shape for shape in self.page.pictures_of(self.ws) if getattr(shape,'Visible',True) is not False and web_pattgen.picture_url(str(shape.Name))==pic['url']),key=lambda shape:float(shape.Left))  # v1.04
                occurrence=sum(1 for previous in pictures[:pictures.index(pic)] if previous['url']==pic['url'])  # v1.04
                shape=shapes[occurrence] if occurrence<len(shapes) else None  # v1.04
                with ui.image(pic['url']).style(f'position:absolute;left:{x}px;top:0;width:{w}px;height:{h}px').props('fit=contain no-spinner'):  # v1.04
                    if shape is not None:  # v1.04
                        with ui.context_menu():  # v1.04
                            column=positions[pic['url']]  # v1.12
                            occupied={value for url,value in positions.items() if url!=pic['url']}  # v1.12
                            ui.menu_item(tr('Eine Spalte nach links'),on_click=partial(self.move_timeline_picture,shape,-1)).props('disable' if column<=1 or column-1 in occupied else '')  # v1.12
                            ui.menu_item(tr('Eine Spalte nach rechts'),on_click=partial(self.move_timeline_picture,shape,1)).props('disable' if column+1 in occupied else '')  # v1.12
                            ui.separator()  # v1.12
                            ui.menu_item(tr('Bild ersetzen'),on_click=partial(self.edit_picture,shape))  # v1.04
                            ui.menu_item(tr('Bild löschen'),on_click=partial(self.remove_picture,shape))  # v1.04

    async def move_timeline_picture(self,picture,direction):  # v1.12
        if self.busy:return  # v1.12
        target=self.ws  # v1.12
        await self.action(lambda ws:move_picture(self.page,ws,picture,direction) if ws is target else None)  # v1.12

    async def on_insert_picture(self):  # v1.04
        await self.edit_picture()  # v1.04

    async def edit_picture(self, picture=None):  # v1.04
        target=self.ws  # v1.04
        def worker(ws):  # v1.04
            if ws is not target:  # v1.04
                return  # v1.04
            if picture is not None and not any(s is picture for s in self.page.pictures_of(ws)):  # v1.04
                return  # v1.04
            path=web_dialogs.web_askopenfilename(title=tr('Bild ersetzen') if picture is not None else tr('Bild einfügen (PNG oder JPG)'),filetypes=[(tr('Bilder'),'*.png *.jpg *.jpeg')])  # v1.04
            if path and self.ws is target:  # v1.04
                insert_picture(self.page,ws,path,replace=picture)  # v1.04
        await self.action(worker)  # v1.04

    async def remove_picture(self, picture):  # v1.04
        if self.busy:  # v1.04
            return  # v1.04
        target=self.ws  # v1.04
        if not await self.confirm(tr('Dieses Bild löschen?')):  # v1.04
            return  # v1.04
        if self.ws is not target:  # v1.04
            return  # v1.04
        await self.action(lambda ws:delete_picture(self.page,ws,picture) if ws is target else None)  # v1.04


def build(ctrl,page,grid_scale,offer_download=None):  # v1.00
    web_pattgen.web_form_select.install()  # v1.11
    return TimelineView(ctrl,page,grid_scale,offer_download)  # v1.00
