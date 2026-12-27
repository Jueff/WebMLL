# Datei-Version: 1.02 (2026-12-25) - web_sicherungsverteiler.py
# ----------------------------------------------------------------------------------------------
# Name:           web_sicherungsverteiler.py
# Path:           _web/web_sicherungsverteiler.py
# Version:        1.02
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-25  Bootloader-Angabe einheitlich klein: alt, neu, full. Zeilen mit '# v1.02'
#   1.01  2026-12-24  Version 6.65 (Issue 241, Schritt C): Verweis auf forms/select_com_port.py
#   1.00  2026-12-21  Neu: Reiter Sicherungsverteiler PRO (ACS712 mit Display, ATMEGA): Werkzeugleiste wie im Programm Generator (web_toolbar.Toolbar), Eingabe von Namen, Grenzwerten und Farben, Übertragen mit der Geräteauswahl und dem Build des Programm Generators.
# ----------------------------------------------------------------------------------------------
"""Reiter Sicherungsverteiler PRO.

Die Firmware (ACS712 mit ST7735-Display auf einem Arduino Nano, Beispiel ACS712-Display aus MobaLedLib_Docu) bekommt ihre Einstellungen aus dem Reiter:
zwei Textzeilen, drei Grenzen, die Anzahl der LEDs und die Farben. "Setup übertragen" erzeugt daraus die Kopfdateien (headless_sicherungsverteiler), wählt das Gerät mit
der Geräteauswahl der LichtMaschine (forms/select_com_port.py, SelectDevice mit key SVP) und übersetzt und lädt mit dem Build des Programm Generators hoch
(M08_ARDUINO.Compile_and_Upload_Source_Project).
"""
from __future__ import annotations

import logging
import os

from nicegui import ui

from _web import web_toolbar
from _web.web_i18n import tr
from headless import headless_sicherungsverteiler as data

logger = logging.getLogger(__name__)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIKI_URL = 'https://wiki.mobaledlib.de/anleitungen/bauanleitungen/sicherungsverteiler_pro_221de'
TITLE = 'Sicherungsverteiler PRO'
# Knöpfe: (Schlüssel, Symbol, Text, Tooltip) wie in toolbar_buttons() des Programm Generators (gleiche Texte, soweit es sie dort gibt; eigene Symbole für Setup übertragen und Werte zurücksetzen)
# BOOTLOADER_NAMES = {'old': 'alt (57600 Baud)', 'new': 'neu (115200 Baud)', 'full': 'Full (115200 Baud)'}  # v1.02 (entfallen)
BOOTLOADER_NAMES = {'old': 'alt (57600 Baud)', 'new': 'neu (115200 Baud)', 'full': 'full (115200 Baud)'}  # v1.02: Schreibweise wie alt und neu
TOOLS = (
    ('send', 'Btn_SV_Setup.png', 'Setup\nübertragen', 'Einstellungen und Programm zum Sicherungsverteiler PRO (Arduino Nano) übertragen'),
    ('defaults', 'Btn_SV_Reset.png', 'Werte\nzurücksetzen', 'Namen, Grenzen und Farben auf die Vorgaben zurücksetzen'),
    ('options', 'Btn_Options.png', 'Hardware\nOptionen', 'Optionen für den Sicherungsverteiler PRO: nur Geräte mit Arduino Nano (ATMEGA)'),
    ('help', 'Btn_Help.png', 'Online\nWiki', 'Online Wiki im Webbrowser öffnen'),
)


class SicherungsverteilerView:
    def __init__(self, ctrl, *, job_runner, get_px, get_str=None, after=None):
        self.ctrl, self.job_runner = ctrl, job_runner
        self.values = data.load()
        self.fields = {}
        self.building = False
        self._error = None
        self.note = ''
        self.root = ui.column().classes('w-full gap-2').style('flex:1 1 0;min-height:0;overflow:auto;flex-wrap:nowrap')
        with self.root:
            self.toolbar = web_toolbar.Toolbar(ui, os.path.join(HERE, 'images_btn'), os.path.join(HERE, 'images'), get_px, get_str, after)
            handlers = {'send': self.transfer, 'defaults': self.reset_defaults, 'options': self.hardware_options, 'help': lambda: None}
            for key, icon, text, tip in TOOLS:
                button = self.toolbar.add(key, icon, text, tip, handlers[key])
                if key == 'help':    # der Browser öffnet das Wiki selbst im neuen Tab (kein Umweg über den Server, wie im Programm Generator)
                    button.on('click', js_handler="() => window.open(%r, '_blank', 'noopener')" % WIKI_URL)
            self.status = ui.label('').classes('text-sm')
            self.form()
        self.apply_values(self.values)

    def say(self, text, classes='text-sm'):
        """Zeile unter der Werkzeugleiste: Hinweis, Fehler (text-negative) oder Erfolg (text-positive)"""
        self.status.set_text(text)
        self.status.classes(replace=classes)

    # ------------------------------------------------------------------ Eingaben
    def form(self):
        with ui.row().classes('w-full gap-4 items-start'):
            with ui.card().classes('gap-2').style('min-width:320px'):
                ui.label(tr('Anzeige')).classes('text-subtitle1')
                for key, label in (('supply1', tr('Name Zeile 1')), ('supply2', tr('Name Zeile 2'))):
                    self.fields[key] = ui.input(label, on_change=self.changed).props('outlined dense maxlength=%d counter' % data.TEXT_LIMIT).classes('w-full')
                ui.label(tr('Höchstens {n} Zeichen, ohne Umlaute und Sonderzeichen.', n=data.TEXT_LIMIT)).classes('text-caption text-grey-7')
                ui.label(tr('Ist Zeile 2 leer, läuft unten die Farbanimation. Unten links steht Zeile 1, ohne Zeile 1 „{name}“.', name=data.DEFAULT_NAME2)).classes('text-caption text-grey-7')
                self.fields['display_type'] = ui.select({key: tr(text) for key, text in data.DISPLAY_TYPES.items()}, label=tr('Displaytyp'), on_change=self.changed).props('outlined dense').classes('w-full')
                ui.label(tr('Mit Pixelversatz: Passt das Bild nicht (am Rand versetzt), den anderen Displaytyp wählen.')).classes('text-caption text-grey-7')
                self.fields['rotate_keys'] = ui.checkbox(tr('Display mit den Tasten drehen'), on_change=self.changed)
                ui.label(tr('Taste hoch dreht das Display um 180 Grad, Taste runter zurück.')).classes('text-caption text-grey-7')
                self.fields['screensaver'] = ui.checkbox(tr('Bildschirmschoner nach einer Minute'), on_change=self.changed)
                ui.label(tr('Eine Taste, ein Kurzschluss oder ein Strom über Grenze 2 schalten das Display wieder ein.')).classes('text-caption text-grey-7')
            with ui.card().classes('gap-2').style('min-width:320px'):
                ui.label(tr('Grenzen und LEDs')).classes('text-subtitle1')
                for key, label, tip in (('current_a', tr('Grenze 1 (A)'), tr('Bis hierher gilt der Bereich grün (5 V) oder blau (12 V).')),
                                        ('current_b', tr('Grenze 2 (A)'), tr('Zwischen Grenze 1 und Grenze 2 gilt gelb, darüber rot.')),
                                        ('currentfuse', tr('Kurzschlussgrenze (A)'), tr('Ein Strom unter diesem negativen Wert wird als Kurzschluss (Fuse) angezeigt.'))):
                    self.fields[key] = ui.number(label, step=0.1, format='%.2f', on_change=self.changed).props('outlined dense').classes('w-full').tooltip(tip)
            with ui.card().classes('gap-1'):
                ui.label(tr('Farben')).classes('text-subtitle1')
                with ui.grid(columns=3).classes('items-center gap-x-4 gap-y-1').style('grid-template-columns:auto 190px 190px'):
                    ui.label('')
                    ui.label(tr('LED')).classes('text-caption')
                    ui.label(tr('Schrift im Display')).classes('text-caption')
                    for key, label in zip(data.COLOR_KEYS, data.COLOR_LABELS):
                        ui.label(tr(label))
                        for group in ('led', 'typo'):
                            self.fields[(group, key)] = ui.color_input(on_change=self.changed, preview=True).props('outlined dense').style('width:190px')

    def apply_values(self, values):
        """Werte in die Felder schreiben, ohne dass das Ändern der Felder wieder speichert"""
        self.building = True
        try:
            for key in ('supply1', 'supply2', 'current_a', 'current_b', 'currentfuse', 'display_type', 'rotate_keys', 'screensaver'):
                self.fields[key].set_value(values[key])
            for group in ('led', 'typo'):
                for key in data.COLOR_KEYS:
                    self.fields[(group, key)].set_value(values[group][key])
        finally:
            self.building = False

    def collect(self):
        values = {key: self.fields[key].value for key in ('supply1', 'supply2', 'current_a', 'current_b', 'currentfuse', 'display_type', 'rotate_keys', 'screensaver')}
        values.update({group: {key: self.fields[(group, key)].value for key in data.COLOR_KEYS} for group in ('led', 'typo')})
        values['board'], values['port'] = self.values.get('board', ''), self.values.get('port', '')
        return values

    def changed(self, _event=None):
        """Jede gültige Änderung wird gespeichert, eine ungültige bleibt im Feld stehen und wird beim Übertragen gemeldet"""
        if self.building:
            return
        try:
            self.values = data.save(self.collect())
            self.say('')
        except ValueError as error:
            self.say(tr(str(error)), 'text-sm text-negative')

    async def hardware_options(self):
        """Knopf Hardware Optionen: die Geräteauswahl wie beim Übertragen, nur Geräte mit Arduino Nano (ATMEGA). Das gewählte Gerät wird gespeichert."""
        if self.building:
            return
        try:
            port = await self.job_runner(lambda: self._choose_port(self.values))
        except ValueError as error:                                        # zum Beispiel: Es läuft noch ein Vorgang
            ui.notify(str(error), type='warning')
            return
        if port:
            self.say(tr('Gerät gewählt: {port}', port=port), 'text-sm')

    def _choose_port(self, values):
        """Läuft im Arbeits-Thread: Geräteauswahl öffnen und den gewählten Anschluss speichern. Rückgabe: Anschluss oder None (abgebrochen)"""
        import proggen.F00_mainbuttons as F00
        import proggen.M09_Language as M09
        text = tr('Es wird nur ein Arduino Nano (ATMEGA) angeboten. Die Firmware auf dem gewählten Gerät wird ersetzt.')
        port, board = F00.Select_COM_Port_UserForm.SelectDevice(M09.Get_Language_Str('Geräteauswahl', False, M09.xlWhole), data.PLATFORM, values.get('port', ''), text=text, own_type=data.TYPE)
        if not port:
            return None
        self.values = data.save({**values, 'port': port, 'board': board or values.get('board', '')})
        return port

    def reset_defaults(self):
        keep = {'board': self.values.get('board', ''), 'port': self.values.get('port', '')}   # Anschluss gehört zum Gerät, nicht zu den Vorgaben
        self.values = data.save({**data.defaults(), **keep})
        self.apply_values(self.values)
        self.say('')

    # ------------------------------------------------------------------ Übertragen
    def _upload(self, values):
        """Läuft im Arbeits-Thread (Dialoge erscheinen im Browser): Gerät wählen, dann übersetzen und hochladen. None = abgebrochen, sonst True oder False"""
        import ExcelAPI.XLA_Application as P01
        import proggen.F00_mainbuttons as F00
        import proggen.M02_Public as M02
        import proggen.M08_ARDUINO as M08
        import proggen.M09_Language as M09
        import mlpyproggen.Prog_Generator as PG
        disconnected = ''
        try:                                                              # eine bestehende Verbindung zur LichtMaschine wird getrennt, damit sich Verbindung und Upload nicht in die Quere kommen
            if PG.global_controller.is_connection_open():
                PG.global_controller.disconnect()
                disconnected = tr('Die Verbindung zur LichtMaschine wurde getrennt.')
        except Exception:                                                 # noqa: BLE001
            logger.debug('Verbindung zur LichtMaschine nicht getrennt', exc_info=True)
        text = tr('Es wird nur ein Arduino Nano (ATMEGA) angeboten. Die Firmware auf dem gewählten Gerät wird ersetzt.')
        port, board = F00.Select_COM_Port_UserForm.SelectDevice(M09.Get_Language_Str('Geräteauswahl', False, M09.xlWhole), data.PLATFORM, values.get('port', ''), text=text, own_type=data.TYPE)
        if not port:
            return None
        # kind = str(getattr(F00.Select_COM_Port_UserForm, 'chosen_kind', '') or '')  # v1.00 (entfallen: die Geraeteauswahl hat den Identitaetswechsel schon bestaetigen lassen)
        # if kind == 'nano':  # v1.00 (entfallen)
        #     if P01.MsgBox(tr('Auf diesem Nano läuft die Firmware der LichtMaschine. Sie wird durch den Sicherungsverteiler PRO ersetzt.\n\nTrotzdem übertragen?'), 256 + 4 + 32, tr(TITLE)) != 6:  # v1.00 (entfallen)
        #         return None  # v1.00 (entfallen)
        boards = {'old': M02.BOARD_NANO_OLD, 'new': M02.BOARD_NANO_NEW, 'full': M02.BOARD_NANO_FULL}
        stored = values.get('board', '') if values.get('port', '').upper() == port.upper() else ''                # ein früher erkannter Bootloader gilt nur für denselben Anschluss
        option, source = data.choose_bootloader(board, stored, boards)   # der Bootloader wird immer automatisch erkannt
        key = next(k for k, v in boards.items() if v == option)
        logger.info('Sicherungsverteiler PRO: Bootloader %s (%s) an %s, Board %s', key, source, port, option)
        bootnote = tr('Bootloader: {name}', name=tr(BOOTLOADER_NAMES[key])) + (' (' + tr('nicht erkannt, die neue Version wurde verwendet') + ')' if source == 'default' else '')
        self.note = ' '.join(text for text in (disconnected, bootnote) if text)
        values = data.save({**values, 'port': port, 'board': option if source == 'detected' else values.get('board', '')})
        self.values = values
        return M08.Compile_and_Upload_Source_Project(TITLE, str(data.TEMPLATE_SRC), data.generated_files(values), data.LIB_DEPS, port, option,
                                                     Device=tr('der Sicherungsverteiler PRO'), StepTitle=tr('Sicherungsverteiler PRO: Kompilieren und Hochladen'))

    async def transfer(self):
        if self.building:
            return
        try:
            values = data.save(self.collect())
        except ValueError as error:
            self.say(tr(str(error)), 'text-sm text-negative')
            ui.notify(tr(str(error)), type='negative')
            return
        self.values = values
        self.building = True
        weblog = getattr(self.ctrl, 'weblog', None)
        if weblog is not None:
            weblog.last_result = None
            weblog.set_title(tr(TITLE))
        failed = False
        self.note = ''
        try:
            result = await self.job_runner(lambda: self._upload(values))
            if result is None:
                self.say(tr('Abgebrochen'), 'text-sm')
            elif result:
                logger.info('Sicherungsverteiler PRO: Setup übertragen. %s', self.note)   # nur im Log, nicht in der Oberfläche
                self.say('')
            else:
                failed = True
                logger.info('Sicherungsverteiler PRO: Übertragung fehlgeschlagen. %s', self.note)
                self.say(tr('Die Übertragung ist fehlgeschlagen.'), 'text-sm text-negative')
        except ValueError as error:                                        # zum Beispiel: Es läuft noch ein Vorgang
            failed = True
            ui.notify(str(error), type='warning')
        except Exception as error:                                         # noqa: BLE001
            failed = True
            logger.exception('Sicherungsverteiler PRO: Übertragung fehlgeschlagen')
            ui.notify(tr('Fehler {typ}: {ex}\nEinzelheiten im Protokoll (Hilfe → Logfile anzeigen).', typ=type(error).__name__, ex=error), type='negative')
        finally:
            self.building = False
            if weblog is not None:
                weblog.close_later_if_ok(on_error=True) if failed else weblog.close_later_if_ok()


def build(ctrl, *, job_runner, get_px, get_str=None, after=None):
    """Reiter aufbauen (im aktuellen Behälter). job_runner führt Arbeit im gemeinsamen Arbeits-Thread aus und sperrt weitere Vorgänge, get_px liefert die Symbolbreite der Werkzeugleiste."""
    return SicherungsverteilerView(ctrl, job_runner=job_runner, get_px=get_px, get_str=get_str, after=after)
