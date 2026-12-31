# Datei-Version: 1.17 (2026-12-31) - timeline_editor.py
# Name: timeline_editor.py
# Path: _web/timeline_editor.py
# Version: 1.17
# Last Update: 2026-12-31
# Author: Michael (raily74), moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.17  2026-12-31  Meldung, wenn ein Zellbereich zu groß ist. Zeilen mit '# v1.17'
#   1.16 2026-12-30 Eigene Inhalts-, Zeit- und Tabellenfunktionen mit den Zeit- und Goto-Korrekturen aus main zusammenführen.
#   1.16 2026-12-30 Pattern-Code vollständig mit Zeilenumbruch und automatisch wachsender Höhe anzeigen.
#   1.16 2026-12-29 Akzeptierte Zeiteinheiten in ms, Sec und Min überführen; geerbte Folgezeiten mit der Einheit des Rhythmusfelds anzeigen.
#   1.16 2026-12-28 moosbewohner: Zellbereiche auf aktuellen Studio-Stand übernehmen; Beschreibung und Pattern gegenseitig einklappen und in voller Breite anzeigen.
#   1.15  2026-12-30  Issues 510, 533 (4.4): Zeiten werden mit einer Einheit gespeichert, die auch die Tabelle versteht (s wird Sec, Minute wird Min), Goto-Text wird maskiert. Zeilen mit '# v1.15'
#   1.14 2026-12-28 Dauer: Zahl ohne Einheit gilt als ms, alle Schreibweisen von parse_duration (s, Sekunden, Minuten) wieder erlaubt; Prüfung und Grenze von 17 Minuten bleiben. Zeilen mit '# v1.14'
#   1.13 2026-12-27 moosbewohner: Beschreibung unter den Einstellkarten neben Pattern-Ausgabe einbetten; Kopfzeilen gleich hoch, Umschalter unter Goto und Abstände bündig im Kartenraster.
#   1.13 2026-12-26 moosbewohner: Checkbox Startpunkt 0 ignorieren als Startzustand überspringen beschriften.
#   1.13 2026-12-26 moosbewohner: Keine Startpunkte mit Erklärung auch als erste Menüoption anzeigen; interne Aktivierungsschlüssel erhalten.
#   1.13 2026-12-26 moosbewohner: Goto-Namen direkt im Options-Template fett markieren; Erklärungen normal und Schreibweise unverändert.
#   1.13 2026-12-26 moosbewohner: Im Reduktionsdialog vollständige Timeline vor dem Kürzen duplizieren können.
#   1.13 2026-12-26 moosbewohner: Vor Reduktion belegter Kanalzeilen Zustimmung einholen; Abbruch erhält Daten und Kanalzahl.
#   1.13 2026-12-26 moosbewohner: Goto-Checkboxen mit identischem kompaktem Zeilenabstand und Kästchengröße wie Ablauf-Flags.
#   1.13 2026-12-26 moosbewohner: Checkboxzeilen der Ablauf-Flags kompakter darstellen, Einrückung erhalten.
#   1.13 2026-12-26 moosbewohner: Manuelle Dauer nur mit Einheit und maximal 17 Minuten; Leerzeichen automatisch ergänzen, ungültige Eingaben nicht übernehmen.
#   1.13 2026-12-26 moosbewohner: Übergangs-Unteroptionen sichtbar einrücken; grau und anklickbar lassen, beim Aktivieren den weichen Übergang automatisch einschalten.
#   1.13 2026-12-26 moosbewohner: Goto-Auswahl mit neun mehrsprachigen Erklärungen in zwei Spalten; kurze Feldanzeige und gespeicherte Werte erhalten.
#   1.13 2026-12-26 moosbewohner: Äußeren 14-px-Abstand zurücknehmen; Beschriftungen innerhalb der Felder für symmetrische Innenabstände vier Pixel tiefer setzen.
#   1.13 2026-12-26 moosbewohner: Einstellungstitel wie Tabellenkopf mit 14 px, Feldwerte wie Tabellenwerte mit 12 px; kompaktere 32-px-Felder.
#   1.13 2026-12-25 moosbewohner: Ergebnis je Eingabe einmal aktualisieren; Startpunkte nur beim Ein-/Ausblenden der Zeile neu aufbauen.
#   1.13 2026-12-26 moosbewohner: Kanalzahl erst bei Enter/Verlassen oder zwei Sekunden nach Mausklick übernehmen; lange Zeiten im eigenständigen Compiler korrekt kodieren.
#   1.12  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.11 2026-12-22 moosbewohner: Manuelles Viertelgeschwindigkeits-Häkchen entfernen; farbige Schritt-Pfeile, mittige Startmarken und lesbare Tabellen in beiden Dunkelmodi.
#   1.10 2026-12-17 Harold Linke: Version 6.39: Einträge des Kontextmenüs der Goto-Zeile (Neuer Startpunkt, Sprungziel, Springen zu …, Sequenz beenden) laufen durch tr(); vorher standen sie mit dem Zeichen davor nie in der Sprache der Oberfläche.
#   1.09 2026-12-11 moosbewohner: Verkürzte erste LED-Gruppe bei Start Grün/Blau; gemischte Darstellung per Kontextmenü und Ausnahmesymbole.
#   1.08 2026-12-10 moosbewohner: Codeanzeige nach dem Speichern einer Checkbox-/Feldänderung erneut aktualisieren.
#   1.08 2026-12-10 moosbewohner: Rote Syntaxrahmen um gültige #-Platzhalter nur in der Codeanzeige entfernen. Enter schließt die Eingabe des Makronamens ab. Excel-Hinweis aus der sichtbaren Goto-Byte-Angabe entfernen. Michael (raily74), moosbewohner: Flash-Bedarf aus Beitrag 1.29 integrieren; Excel-Summe, Einzelanteile, separate Goto-Bytes, Warnung ab 2000 Bytes. 10 px Abstand zwischen Startpunkt-Checkboxen und Abschaltzeit; mehrzeilige Beschriftungen berücksichtigen. Einstellkarten und Eingabefelder kompakt begrenzen, einschließlich Goto. Nur Ergebniskopf kurz, aufgeklappter Code volle Breite und ein Kopierknopf. Zusätzliches Rohtextfeld Zähler-Flags ausblenden; Checkboxen und importierte Flags erhalten. Editor-Titel entfernen, kompakte Ergebniszeile mit Einstellungsumschalter daneben. Unterzeilen bündig zu 25-px-Datenzeilen, fortlaufende Kanalnummern neben LED-Nummer. Gemeinsame Sprungziele mit einer Pfeilspitze, kurze Rückläufe innen. Rote Sprunglinien mit Startpunkt, gerundeten Ecken und getrennten Höhen/Anschlüssen. v38-Aktivierungsbedienung, Zeitangaben und Übergabevorschau integriert; Studio-Anbindung erhalten. Goto-Sprünge als gebogene SVG-Verbindungen zu ihren P-Zielen. Originale Goto-Dialoge und Spezialmodule über den Host erreichbar. LED-Nummer mit Unterkanälen 1/2/3 und gemeinsamem Farbmenü. Fortlaufende Zeilennummern ohne Farbkanalzusätze, LED Nr. und Trennlinien bleiben. Separate RGB-Vorschau mit Standardfarben und geordneter Ansichtsumschaltung. Gemeinsame RGB-Grafik innerhalb angezeigter LED-Dreiergruppen ausrichten. Goto-Flags/Timeout, kombinierte Markierungen und Fehlerprüfung. Goto-Nummerierung überschreibt nicht mehr die Ergebnis-Aktualisierung. Gruppierte RGB-Nummern als LED Nr. beschriften. Nummerierungsgruppen immer ab erster Zeile, Startkanal dreht nur R/G/B. LED-Nummer einmal je RGB-Gruppe, Farbkanäle und Gruppentrenner. Vorgegebene Menüfarben und schwarze Rahmen nur um Farbfelder. Vier direkte Bezeichnungsfarben mit Speicherung und Rückgängig.
#   1.07 2026-12-06 moosbewohner: RGB/HSV-Umschaltung speichert und aktualisiert die Tabelle nacheinander.
#   1.06 2026-12-06 moosbewohner: Nullwerte im HSV-Modus leer anzeigen.
STEP_HEADER_COLORS = ('#FFE054', '#EF8733', '#EA3323', '#EA337F', '#EA33F7', '#7626F5', '#0000F5', '#377EF7', '#75FBFD', '#75FB8E', '#64D940', '#A1FC4E')  # v1.11

from dataclasses import dataclass, field  # v1.00
import asyncio  # v1.13
import html  # v1.15
import json  # v1.13
from types import SimpleNamespace  # v1.13
from nicegui import background_tasks  # v1.13
from pattern_timebase import encoded_times  # v1.13
from _web.web_busy import busy  # v1.13
from enum import Enum, IntEnum  # v1.00
from typing import List  # v1.00
import re  # v1.00
import colorsys  # v1.04
from copy import deepcopy  # v1.00
from _web.timeline_activation import normalize_time, activation_lines, generator_columns, mark_pattern_placeholders, FLAG_ORDER  # v1.08
from _web.timeline_columns import inspect_delete, delete_step  # v1.00
from _web.timeline_cells import TimelineCellMenuMixin  # v1.02
from _web.timeline_history import new_id, History, EditorSnapshot, build_references  # v1.00
from _web.timeline_validation import validate_times  # v1.00
from nicegui import ui, context  # v1.00
from _web.web_i18n import tr  # v1.00

class StartChannel(IntEnum):  # v1.00
    ROT = 0  # v1.00
    GRUEN = 1  # v1.00
    BLAU = 2  # v1.00

class PlaybackMode(str, Enum):  # v1.00
    NORMAL = 'PM_NORMAL'  # v1.00
    RESTART = 'PM_SEQUENZ_W_RESTART'  # v1.00
    ABORT = 'PM_SEQUENZ_W_ABORT'  # v1.00
    NO_RESTART = 'PM_SEQUENZ_NO_RESTART'  # v1.00
    PINGPONG = 'PM_PINGPONG'  # v1.00

class GotoActivation(str, Enum):  # v1.00
    NONE = ''  # v1.00
    BUTTONS = 'N_Buttons'  # v1.00
    ONE_TIME = 'N_OneTimeBut'  # v1.00
    BINARY = 'Binary'  # v1.00
    COUNTER = 'Counter'  # v1.00
    RAND_BUTTON = 'RandButton'  # v1.00
    RANDOM_TIME = 'RandomTime'  # v1.00
    RANDOM_COUNT = 'RandomCount'  # v1.00
    RANDOM_PINGPONG = 'RandomPingPong'  # v1.00
    NOTHING = 'Nothing'  # v1.00

@dataclass  # v1.00
class Step:  # v1.00
    step_id: str = field(default_factory=new_id)  # v1.00
    target_id: str | None = None  # v1.00
    duration: str = ''  # v1.00
    goto: str = ''  # v1.00
    values: List[str] = field(default_factory=list)  # v1.00

@dataclass  # v1.00
class Channel:  # v1.00
    name: str = ''  # v1.00
    background: str = '#FFFFFF'  # v1.00
    foreground: str = '#000000'  # v1.00
    bold: bool = False  # v1.00
    row_height: str = '15'  # v1.00
    raw_led_attr: str = ''  # v1.00

@dataclass  # v1.00
class Pattern:  # v1.00
    name: str = 'Wechselblinker'  # v1.00
    start: StartChannel = StartChannel.ROT  # v1.00
    channels: int = 3  # v1.00
    bits: int = 8  # v1.00
    minimum: int = 0  # v1.00
    maximum: int = 128  # v1.00
    inactive: int = 0  # v1.00
    hsv: bool = False  # v1.00
    mode: PlaybackMode = PlaybackMode.NORMAL  # v1.00
    fade: bool = False  # v1.00
    from_current: bool = False  # v1.00
    ease: bool = False  # v1.00
    slow: bool = False  # v1.00
    invert: bool = False  # v1.00
    no_off: bool = False  # v1.00
    goto_mode: GotoActivation = GotoActivation.NONE  # v1.00
    ignore_zero: bool = False  # v1.00
    activation_flags: str = ''  # v1.08
    activation_timeout: str = '0'  # v1.08
    min_time: int = 5000  # v1.00
    max_time: int = 120000  # v1.00
    graphic: bool = True  # v1.00
    rgb_together: bool = False  # v1.00
    rgb_shared_leds: List[int] = field(default_factory=list)  # v1.09
    rgb_separate_leds: List[int] = field(default_factory=list)  # v1.09
    steps: List[Step] = field(default_factory=list)  # v1.00
    channel_defs: List[Channel] = field(default_factory=list)  # v1.00
    source: dict = field(default_factory=dict)  # v1.00
START = {'Rot': StartChannel.ROT, 'Grün': StartChannel.GRUEN, 'Blau': StartChannel.BLAU}  # v1.00
LEVELS = {'2': 1, '4': 2, '8': 3, '16': 4, '32': 5, '64': 6, '128': 7, '256': 8}  # v1.00
MODES = {'Ein/Aus': PlaybackMode.NORMAL, 'Einmalig, Neustart möglich': PlaybackMode.RESTART, 'Einmalig, Abbruch möglich': PlaybackMode.ABORT, 'Einmalig, unterbrechungsfrei': PlaybackMode.NO_RESTART, 'Richtungswechsel, endlos': PlaybackMode.PINGPONG}  # v1.00
GOTOS = {'ohne (nur eine Sequenz)': GotoActivation.NONE, 'Taster': GotoActivation.BUTTONS, 'Einmal-Taster': GotoActivation.ONE_TIME, 'Schalter': GotoActivation.BINARY, 'Zähler': GotoActivation.COUNTER, 'Zufallstaste': GotoActivation.RAND_BUTTON, 'Zufallssprung': GotoActivation.RANDOM_TIME, 'Zufallstakt': GotoActivation.RANDOM_COUNT, 'Zufallstakt-Pendel': GotoActivation.RANDOM_PINGPONG, 'Zielspeicher': GotoActivation.NOTHING}  # v1.00
# GOTO_HELP = {'ohne (nur eine Sequenz)': 'Durchgehender Ablauf als eine einzelne Sequenz.', 'Taster': 'Der zuletzt gedrückte Taster wählt den Startpunkt; erneutes Drücken startet erneut.', 'Einmal-Taster': 'Wie Taster, aber wiederholtes Drücken wird ignoriert. Benötigt 2 Byte RAM.', 'Schalter': 'Fasst mehrere Zustände auf einer Adresse zusammen.', 'Zähler': 'Steuert Startpunkte über einen Zähler; ein Timeout setzt ihn auf 0.', 'Zufallstaste': 'Ein Tastendruck aktiviert einen zufälligen Startpunkt. Keine Schaltzeiten nötig.', 'Zufallssprung': 'Aktiviert nach einer zufälligen Zeit einen zufälligen Startpunkt.', 'Zufallstakt': 'Aktiviert nach einer zufälligen Zeit den nächsten Startpunkt.', 'Zufallstakt-Pendel': 'Wie Zufallstakt, mit Richtungswechsel am Ende.', 'Zielspeicher': 'Springt zu den gespeicherten Zielen der darüberliegenden TmpVar-Zeile.'}  # v1.00  # v1.13 (entfallen)
GOTO_HELP = {  # v1.13
    'ohne (nur eine Sequenz)': 'Führt die gesamte Timeline als einen Ablauf aus.',  # v1.13
    'Taster': 'Bis zu 64 Taster steuern die einzelnen Startpunkte.',  # v1.13
    'Einmal-Taster': 'Kein doppeltes Auslösen desselben Tasters.',  # v1.13
    'Schalter': 'Bis zu 64 Schalter steuern die einzelnen Startpunkte.',  # v1.13
    'Zähler': 'Startpunkt wird über einen Zähler (z. B. Taster) hochgezählt.',  # v1.13
    'Zufallstaste': 'Startpunkt wird zufällig (z. B. per Taster) gewählt.',  # v1.13
    'Zufallssprung': 'Wählt nach zufälliger Zeit einen zufälligen Startpunkt.',  # v1.13
    'Zufallstakt': 'Wählt nach zufälliger Zeit den nächsten Startpunkt.',  # v1.13
    'Zufallstakt-Pendel': 'Wie Zufallstakt, Umkehrung der Zählrichtung am Ende.',  # v1.13
    'Zielspeicher': 'Liest den Startpunkt aus dem Zielspeicher der Vorzeile.',  # v1.13
}  # v1.13
EDITOR_CSS = '.mll-timeline-v37{--blue:#1976c9;--line:#b3b6ba;--pale:#dfe7f1}.mll-timeline-v37{background:#f7f8fa;color:#17191c}.mll-timeline-v37{padding:12px 14px 22px}.mll-timeline-v37 .title{font-size:20px;font-weight:800;margin:0 0 7px 4px}.mll-timeline-v37 .top{display:grid;grid-template-columns:1.18fr .83fr 1fr 1fr;gap:12px;width:100%;align-items:stretch}.mll-timeline-v37 .cardx{border:1px solid #8c9094;border-radius:9px;background:white;box-shadow:0 2px 5px #0002;padding:8px 12px 7px;height:248px;min-height:248px;max-height:248px;overflow:hidden;position:relative}.mll-timeline-v37 .heading{font-size:17px;font-weight:750;line-height:1;margin:0 0 4px}.mll-timeline-v37 .subhead{font-size:17px;font-weight:750;line-height:1;margin:12px 0 5px}.mll-timeline-v37 .subhead.tight{margin-top:7px}.mll-timeline-v37 .subhead.gap-before{margin-top:16px}.mll-timeline-v37 .cardx .q-field__native,.mll-timeline-v37 .cardx .q-field__input{font-size:16px}.mll-timeline-v37 .cardx .q-field--dense .q-field__control,.mll-timeline-v37 .cardx .q-field--dense .q-field__marginal{height:36px;min-height:36px}.mll-timeline-v37 .cardx .q-field--dense .q-field__label{font-size:13px;top:7px}.mll-timeline-v37 .cardx .q-field--dense.q-field--float .q-field__label{transform:translateY(-36%) scale(.82)}.mll-timeline-v37 .cardx .q-field__native,.mll-timeline-v37 .cardx .q-field__input{padding-top:10px!important;padding-bottom:0!important;line-height:20px!important}.mll-timeline-v37 .cardx .q-field__append,.mll-timeline-v37 .cardx .q-field__prepend{height:36px;align-items:center}.mll-timeline-v37 .field{margin-bottom:5px}.mll-timeline-v37 .flags{gap:0!important}.mll-timeline-v37 .flag{min-height:25px;margin:-2px 0}.mll-timeline-v37 .flag .q-checkbox__label{font-size:14px;line-height:1.05}.mll-timeline-v37 .child{margin-left:25px}.mll-timeline-v37 .child .q-checkbox__label{font-size:13px}.mll-timeline-v37 .dim{opacity:.45}.mll-timeline-v37 .cardx .q-checkbox__inner{font-size:32px;min-width:32px;width:32px;height:32px}.mll-timeline-v37 .cardx .q-checkbox{height:27px;min-height:27px}.mll-timeline-v37 .cardx .q-field{padding-bottom:0;margin-bottom:2px}.mll-timeline-v37 .cardx .q-field__bottom{display:none}.mll-timeline-v37 .cardx .q-field--dense .q-field__control-container{padding-top:0}.mll-timeline-v37 .buildtag{font-size:11px;color:#79828d;margin-left:5px;margin-top:-6px;margin-bottom:5px}.mll-timeline-v37 .headerbar{width:100%;display:flex;align-items:center;justify-content:space-between;margin:0 0 7px}.mll-timeline-v37 .headerbar .title{margin:0}.mll-timeline-v37 .controlbar{display:flex;justify-content:flex-end;margin:0}.mll-timeline-v37 .controlbar .q-btn{font-size:13px;color:#52606d}.mll-timeline-v37 .section-gap{margin-top:13px!important}.mll-timeline-v37 .duration-cell{min-height:25px!important;height:25px!important}.mll-timeline-v37 .duration-invalid{background:#ffe0e0!important;box-shadow:inset 0 0 0 1px #d64545}.mll-timeline-v37 .duration-invalid .q-field__native{color:#9b1c1c!important}.mll-timeline-v37 .duration-note{grid-column:3 / span 18;min-height:24px!important;height:24px!important;justify-content:flex-start!important;color:#4e5660;font-size:12px;padding-left:5px!important}.mll-timeline-v37 .note-spacer{grid-column:span 2;min-height:24px!important;height:24px!important;border-bottom:1px solid var(--line)}.mll-timeline-v37 .goto-label,.mll-timeline-v37 .goto-space{min-height:72px!important;height:72px!important}.mll-timeline-v37 .goto-space{background:#fff;position:relative;cursor:context-menu;padding:0!important;overflow:visible}.mll-timeline-v37 .goto-space:hover{background:#f7fbff}.mll-timeline-v37 .goto-raw{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:700;color:#245b85;font-size:13px;pointer-events:none}.mll-timeline-v37 .goto-editor{position:absolute;inset:2px;opacity:0;z-index:3;width:calc(100% - 4px);height:calc(100% - 4px)}.mll-timeline-v37 .goto-editor:focus-within{opacity:1;background:#fff}.mll-timeline-v37 .goto-editor .q-field__control,.mll-timeline-v37 .goto-editor .q-field__control-container{height:100%!important;min-height:100%!important;display:flex!important;align-items:center!important;justify-content:center!important;padding:0!important}.mll-timeline-v37 .goto-editor .q-field__native,.mll-timeline-v37 .goto-editor .q-field__input{height:100%!important;min-height:100%!important;text-align:center!important;line-height:68px!important;padding:0!important;font-weight:700;color:#245b85!important;-webkit-text-fill-color:#245b85!important}.mll-timeline-v37 .goto-vis{position:absolute;inset:1px 0;display:grid;grid-template-rows:23px 24px 23px;align-items:center;text-align:center;pointer-events:none;font-size:12px}.mll-timeline-v37 .goto-top{white-space:nowrap;color:#174f7d;align-self:end}.mll-timeline-v37 .ground-mark{font-size:15px;color:#52606d}.mll-timeline-v37 .seq-dot{font-size:15px}.mll-timeline-v37 .seq-nr{font-weight:700}.mll-timeline-v37 .goto-line{border-top:1px solid #aeb9c4;position:relative;height:20px;line-height:1;margin-top:10px}.mll-timeline-v37 .play-mark{color:#1976c9;font-size:17px;position:relative;top:-9px;display:inline-block;line-height:16px}.mll-timeline-v37 .stop-mark{color:#39434c;font-size:17px;position:relative;top:-9px;margin-left:3px;display:inline-block;line-height:16px}.mll-timeline-v37 .goto-bottom{white-space:nowrap;color:#d64545;align-self:start;position:relative;top:-4px}.mll-timeline-v37 .target-dot{font-size:18px;color:#d64545}.mll-timeline-v37 .target-nr{font-weight:700;color:#d64545}.mll-timeline-v37 .jump-mark{font-weight:700;margin-left:3px;color:#d64545;font-size:14px;line-height:1;display:inline-block;position:relative;top:7px}.mll-timeline-v37 .goto-space{z-index:1}.mll-timeline-v37 .goto-vis{z-index:2}.mll-timeline-v37 .data-cell{min-height:25px!important;height:25px!important}.mll-timeline-v37 .channel-head{min-height:31px!important;height:31px!important}.mll-timeline-v37 .timelinebox .q-field--dense .q-field__control,.mll-timeline-v37 .timelinebox .q-field--dense .q-field__marginal{height:24px;min-height:24px}.mll-timeline-v37 .timelinebox .q-field__native,.mll-timeline-v37 .timelinebox .q-field__input{font-size:12px;padding:0 2px!important;line-height:22px!important}.mll-timeline-v37 .timelinebox .q-field__bottom{display:none}.mll-timeline-v37 .designation-cell{padding:0 3px!important;gap:3px;justify-content:stretch!important}.mll-timeline-v37 .designation-input{flex:1;min-width:0}.mll-timeline-v37 .designation-input .q-field__native,.mll-timeline-v37 .designation-input .q-field__input{font-weight:inherit!important;color:var(--designation-fg)!important;-webkit-text-fill-color:var(--designation-fg)!important;opacity:1!important}.mll-timeline-v37 .pattern-data-cell{position:relative;padding:0!important;overflow:hidden}.mll-timeline-v37 .pattern-data-cell.rgb-shared-anchor{overflow:visible!important;z-index:2}.mll-timeline-v37 .pattern-data-cell.rgb-shared-member{overflow:visible!important;z-index:3;background:transparent!important}.mll-timeline-v37 .pattern-visual.rgb-shared-visual{height:300%!important;bottom:auto!important;right:-1px!important;z-index:1;pointer-events:none}.mll-timeline-v37 .rgb-shared-anchor .q-field,.mll-timeline-v37 .rgb-shared-member .q-field{z-index:4!important}.mll-timeline-v37 .pattern-visual{position:absolute;inset:0;z-index:0;pointer-events:none}.mll-timeline-v37 .pattern-fill{position:absolute;inset:0}.mll-timeline-v37 .pattern-data-cell .q-field{position:relative;z-index:2;width:100%;height:100%}.mll-timeline-v37 .pattern-data-cell .q-field__native,.mll-timeline-v37 .pattern-data-cell .q-field__input{text-align:center!important;color:#20252a!important;-webkit-text-fill-color:#20252a!important;font-weight:600}.mll-timeline-v37 .color-dot{min-width:20px!important;width:20px!important;height:20px!important;border:1px solid #7d8790;border-radius:4px;padding:0!important}.mll-timeline-v37 .result{width:94%;margin:18px auto 0}.mll-timeline-v37 .resultbar{display:grid;grid-template-columns:235px 1fr auto;border:1px solid var(--line);background:white;align-items:center}.mll-timeline-v37 .resultlabel{background:var(--pale);font-size:21px;font-weight:750;text-align:center;padding:5px;border-right:1px solid var(--line)}.mll-timeline-v37 .code{font-family:Consolas,monospace;font-size:14px;font-weight:650;padding:4px 10px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.mll-timeline-v37 .flash{font-size:13px;color:#46505a;padding-left:245px}.mll-timeline-v37 .timeline-tools{height:29px;min-width:1500px;padding-left:312px;background:#fff}.mll-timeline-v37 .timeline-tools .q-btn{min-height:25px!important;height:25px!important}.mll-timeline-v37 .timelinebox{width:94%;margin:16px auto 0;overflow-x:auto;border:1px solid var(--line);background:white}.mll-timeline-v37 .grid{display:grid;position:relative;min-width:1500px;grid-template-columns:82px 230px repeat(18,66px)}.mll-timeline-v37 .cell{min-height:34px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:center;padding:2px 4px}.mll-timeline-v37 .head{background:var(--blue);color:white;font-weight:750;font-size:14px}.mll-timeline-v37 .rowlabel{background:var(--pale);font-weight:750;font-size:14px;justify-content:flex-end;padding-right:12px}.mll-timeline-v37 .note{width:94%;margin:3px auto 12px;padding-left:245px;color:#4e5660;font-size:13px}.mll-timeline-v37 .q-expansion-item{border:1px solid var(--line);background:white;margin-top:8px}@media(max-width:1400px){.mll-timeline-v37 .top{grid-template-columns:1fr 1fr}.mll-timeline-v37 .cardx{min-height:0}}@media(max-width:760px){.mll-timeline-v37 .top{grid-template-columns:1fr}.mll-timeline-v37 .result,.mll-timeline-v37 .timelinebox,.mll-timeline-v37 .note{width:100%}}\n\n.mll-timeline-v37{width:100%;overflow:auto;min-height:0;flex:1;background:var(--q-page-background,#f7f8fa)}.body--dark .mll-timeline-v37{color:#e6e9ef}.body--dark .mll-timeline-v37 .cardx,.body--dark .mll-timeline-v37 .timelinebox,.body--dark .mll-timeline-v37 .resultbar{background:#29313d;color:#e6e9ef}.mll-timeline-v37 .cardx{height:auto;min-height:248px;max-height:none}.mll-timeline-v37 .result,.mll-timeline-v37 .timelinebox{width:100%}'  # v1.00

EDITOR_CSS += '.mll-timeline-v37 .led-channel-group{padding:0;display:grid;grid-template-columns:40px 1fr;align-items:stretch}.mll-timeline-v37 .led-channel-group .led-number{display:flex;align-items:center;justify-content:center;border-right:1px solid var(--line);font-weight:700}.mll-timeline-v37 .led-channel-group .rgb-letter{display:flex;align-items:center;justify-content:center;border-bottom:1px solid var(--line);font-size:12px}.mll-timeline-v37 .led-channel-group .rgb-letter:last-child{border-bottom:0}.mll-timeline-v37 .led-group-end{border-bottom:2px solid #687786!important}'  # v1.08

# CHANNEL_COLOR_PRESETS = (('Farbe Rot setzen','#FF0000'),('Farbe Grün setzen','#00FF00'),('Farbe Blau setzen','#0000FF'),('Farbe Gelb setzen','#FFFF00'))  # v1.08 (entfallen)
CHANNEL_COLOR_PRESETS = (('Farbe Rot setzen','#EB0000'),('Farbe Grün setzen','#00D200'),('Farbe Blau setzen','#0066D2'),('Farbe Gelb setzen','#FFE100'))  # v1.08

EDITOR_CSS += '.mll-timeline-v37 .led-channel-group{min-height:0!important;box-sizing:border-box;align-self:stretch}.mll-timeline-v37 .led-channel-group .rgb-letter{min-height:0;box-sizing:border-box;line-height:1}'  # v1.08

EDITOR_CSS += '.mll-timeline-v37 .pattern-heading-layout{position:relative;width:100%;min-width:0}.mll-timeline-v37 .pattern-heading{border:0!important;background:transparent!important;margin-top:0!important;width:100%}.mll-timeline-v37 .pattern-heading>.q-expansion-item__container>.q-item{width:min(540px,calc(100% - 232px));border:1px solid var(--line);background:var(--q-page-background,#fff)}.mll-timeline-v37 .pattern-heading .q-item__label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.mll-timeline-v37 .pattern-heading>.q-expansion-item__container>.q-expansion-item__content{width:100%;min-width:0;box-sizing:border-box;margin-top:8px;padding:12px;border:1px solid var(--line);overflow:hidden}.mll-timeline-v37 .pattern-heading-layout>.controlbar{position:absolute;top:4px;left:min(552px,calc(100% - 220px));margin:0}.mll-timeline-v37 .pattern-heading .nicegui-code{width:100%;min-width:0;max-width:100%}'  # v1.08

# Kompakte Karten statt über die gesamte Fensterbreite verteilter Eingaben.  # v1.08
EDITOR_CSS += '.mll-timeline-v37 .top{grid-template-columns:minmax(0,360px) minmax(0,250px) minmax(0,310px) minmax(0,320px);justify-content:start;gap:10px}.mll-timeline-v37 .cardx{min-width:0;padding:8px 10px}.mll-timeline-v37 .cardx .q-field{min-width:0}.mll-timeline-v37 .cardx .no-wrap>.q-field{width:calc(50% - 4px);flex:1 1 0}.mll-timeline-v37 .cardx .heading{font-size:16px}.mll-timeline-v37 .cardx .q-checkbox__label{overflow-wrap:anywhere}@media(max-width:1150px){.mll-timeline-v37 .top{grid-template-columns:minmax(0,360px) minmax(0,320px)}}@media(max-width:650px){.mll-timeline-v37 .top{grid-template-columns:minmax(0,360px)}}'  # v1.08

EDITOR_CSS += '.mll-timeline-v37 .cardx .q-checkbox.flag{height:auto}.mll-timeline-v37 .cardx .goto-timeout{margin-top:10px!important}'  # v1.08

# Platzhalter wie #LED und #InCh sind gültige Studio-Syntax, keine C++-Fehler.  # v1.08
EDITOR_CSS += '.mll-timeline-v37 .nicegui-code .err{border:none!important;outline:none!important;box-shadow:none!important}'  # v1.08

# v1.11: Graue Kopfzeile mit farbig umrandeten Pfeilen; Menüs werden nicht abgeschnitten.
EDITOR_CSS += """
.mll-timeline-v37 .timelinebox .head{background:#808080;color:#ffffff}
.mll-timeline-v37 .timelinebox .timeline-step-head{position:relative;isolation:isolate;background:transparent;border-right:0;overflow:visible}
.mll-timeline-v37 .timeline-step-head::before,.mll-timeline-v37 .timeline-step-head::after{content:'';position:absolute;pointer-events:none;clip-path:polygon(0 0,calc(100% - 9px) 0,100% 50%,calc(100% - 9px) 100%,0 100%,9px 50%)}
.mll-timeline-v37 .timeline-step-head::before{inset:0 -8px 0 0;background:var(--step-frame);z-index:-2}
.mll-timeline-v37 .timeline-step-head::after{inset:2px -5px 2px 3px;background:#808080;z-index:-1}
.mll-timeline-v37 .timeline-step-head[data-step-index='0']::before,.mll-timeline-v37 .timeline-step-head[data-step-index='0']::after{clip-path:polygon(0 0,calc(100% - 9px) 0,100% 50%,calc(100% - 9px) 100%,0 100%)}
.mll-timeline-v37 .timeline-step-head .q-label{position:relative;pointer-events:none}

.mll-timeline-v37 .goto-vis{grid-template-rows:1fr 24px 1fr}
.mll-timeline-v37 .goto-line{border-top:0;margin-top:0;height:24px;display:flex;align-items:center;justify-content:center;line-height:1}
.mll-timeline-v37 .goto-line::before{content:'';position:absolute;left:0;right:0;top:50%;border-top:2px dotted #b3b6ba;pointer-events:none}
.mll-timeline-v37 .play-mark,.mll-timeline-v37 .stop-mark{position:relative;top:0;z-index:1;display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;font-size:24px;line-height:24px;background:#ffffff;color:#176a95}
.mll-timeline-v37 .stop-mark{margin-left:1px}
.mll-timeline-v37 .goto-top{align-self:center}
.mll-timeline-v37 .goto-bottom{align-self:center;top:0}
"""  # v1.11


# Tabellenfarben folgen wie im Programm Generator der Option „Dunkel mit Tabelle“.  # v1.11
EDITOR_CSS += """
.mll-timeline-v37{--tl-table-bg:#ffffff;--tl-table-fg:#17191c;--tl-label-bg:#dfe7f1;--tl-goto-fg:#245b85;--tl-mark-bg:#ffffff;--tl-table-muted:#4e5660}
body.body--dark .mll-timeline-v37{background:#272e38;color:#edf1f5;--line:#657382;--pale:#354252}
body.body--dark .mll-timeline-v37 .cardx,body.body--dark .mll-timeline-v37 .resultbar,body.body--dark .mll-timeline-v37 .q-expansion-item{background:#29313d;color:#edf1f5}
body.body--dark .mll-timeline-v37 .pattern-heading>.q-expansion-item__container>.q-item{background:#29313d;color:#edf1f5}
body.body--dark .mll-timeline-v37 .flash,body.body--dark .mll-timeline-v37 .note,body.body--dark .mll-timeline-v37 .buildtag,body.body--dark .mll-timeline-v37 .text-grey-7{color:#c4cdd8!important}
body.body--dark .mll-timeline-v37 .controlbar .q-btn{color:#90caf9}
html.mll-grid-dark body.body--dark .mll-timeline-v37{--tl-table-bg:#29313d;--tl-table-fg:#edf1f5;--tl-label-bg:#354252;--tl-goto-fg:#90caf9;--tl-mark-bg:#29313d;--tl-table-muted:#c4cdd8}
body.body--dark .mll-timeline-v37 .timelinebox,body.body--dark .mll-timeline-v37 .timeline-tools{background:var(--tl-table-bg);color:var(--tl-table-fg)}
body.body--dark .mll-timeline-v37 .timelinebox .rowlabel{background:var(--tl-label-bg);color:var(--tl-table-fg)}
body.body--dark .mll-timeline-v37 .duration-note{color:var(--tl-table-muted)}
body.body--dark .mll-timeline-v37 .goto-space,body.body--dark .mll-timeline-v37 .goto-editor:focus-within{background:var(--tl-table-bg)}
body.body--dark .mll-timeline-v37 .goto-space:hover{box-shadow:inset 0 0 0 1px #90caf9}
body.body--dark .mll-timeline-v37 .goto-raw,body.body--dark .mll-timeline-v37 .goto-top,body.body--dark .mll-timeline-v37 .ground-mark{color:var(--tl-goto-fg)}
body.body--dark .mll-timeline-v37 .play-mark,body.body--dark .mll-timeline-v37 .stop-mark{background:var(--tl-mark-bg);color:var(--tl-goto-fg)}
body.body--dark .mll-timeline-v37 .timelinebox .q-field__native,body.body--dark .mll-timeline-v37 .timelinebox .q-field__input{color:var(--tl-table-fg);-webkit-text-fill-color:var(--tl-table-fg)}
body.body--dark .mll-timeline-v37 .pattern-data-cell .q-field__native,body.body--dark .mll-timeline-v37 .pattern-data-cell .q-field__input{color:var(--tl-table-fg)!important;-webkit-text-fill-color:var(--tl-table-fg)!important}
body.body--dark .mll-timeline-v37 .goto-editor .q-field__native,body.body--dark .mll-timeline-v37 .goto-editor .q-field__input{color:var(--tl-goto-fg)!important;-webkit-text-fill-color:var(--tl-goto-fg)!important}
body.body--dark .mll-timeline-v37 .designation-input .q-field__native,body.body--dark .mll-timeline-v37 .designation-input .q-field__input{color:var(--designation-fg)!important;-webkit-text-fill-color:var(--designation-fg)!important}
body.body--dark .mll-timeline-v37 .duration-invalid .q-field__native{color:#9b1c1c!important;-webkit-text-fill-color:#9b1c1c!important}
html.mll-grid-dark body.body--dark .mll-timeline-v37 .pattern-data-cell .q-field__native{text-shadow:0 1px 2px #000000}
"""  # v1.11

# Kräftigere Vorschaufarben nur bei dunkler Tabelle; gespeicherte RGB-/HSV-Werte bleiben unverändert.  # v1.11
EDITOR_CSS += """
html.mll-grid-dark body.body--dark .mll-timeline-v37{--tl-alpha-504:.86;--tl-alpha-378:.78;--tl-alpha-230:.34;--tl-main-opacity:.86;--tl-possible-opacity:.34}
html.mll-grid-dark body.body--dark .mll-timeline-v37 .pattern-visual{filter:drop-shadow(0 0 .5px #dce5ef)}
html.mll-grid-dark body.body--dark .mll-timeline-v37 .pattern-data-cell .q-field__native{text-shadow:-1px 0 1px #000000,1px 0 1px #000000,0 -1px 1px #000000,0 1px 1px #000000}
"""  # v1.11

# Gleiche Schriftgrößen wie Tabellenüberschriften (14 px) und Zellwerte (12 px).  # v1.13
EDITOR_CSS += """
.mll-timeline-v37{--tl-settings-gap:10px;row-gap:0}
.mll-timeline-v37 .top{gap:var(--tl-settings-gap)}
.mll-timeline-v37 .timelinebox{margin-top:8px}
.mll-timeline-v37 .timeline-summary-row{display:grid;grid-template-columns:minmax(0,360px) minmax(0,250px) minmax(0,310px) minmax(0,320px);gap:var(--tl-settings-gap);width:100%;margin-top:var(--tl-settings-gap);align-items:start;justify-content:start}
.mll-timeline-v37 .timeline-result-slot{grid-column:2 / span 2}
.mll-timeline-v37 .timeline-settings-slot{grid-column:4;min-height:48px;justify-content:center}
.mll-timeline-v37 .timeline-settings-slot .controlbar{justify-content:flex-start}
.mll-timeline-v37 .timeline-summary-row .result{margin:0;width:100%;min-width:0}
.mll-timeline-v37 .timeline-description-panel{border:0!important;background:transparent!important;margin:0!important;width:100%}
.mll-timeline-v37 .timeline-description-panel>.q-expansion-item__container>.q-item,.mll-timeline-v37 .timeline-result-slot .pattern-heading>.q-expansion-item__container>.q-item{height:48px;min-height:48px;box-sizing:border-box;border:1px solid var(--line);background:var(--q-page-background,#fff);width:100%}
.mll-timeline-v37 .timeline-description-panel>.q-expansion-item__container>.q-expansion-item__content{margin-top:8px;padding:12px;border:1px solid var(--line)}
@media(max-width:1150px){.mll-timeline-v37 .timeline-summary-row{grid-template-columns:minmax(0,360px) minmax(0,320px)}.mll-timeline-v37 .timeline-result-slot,.mll-timeline-v37 .timeline-settings-slot{grid-column:2}}
@media(max-width:650px){.mll-timeline-v37 .timeline-summary-row{grid-template-columns:minmax(0,360px)}.mll-timeline-v37 .timeline-result-slot,.mll-timeline-v37 .timeline-settings-slot{grid-column:1}}

/* Aufgeklappte Inhalte nutzen die volle Breite unter den unveränderten Kopfzeilen. v1.15 */
.mll-timeline-v37 .timeline-summary-content{align-self:stretch;width:100%;min-width:0}
.mll-timeline-v37 .timeline-pattern-code,.mll-timeline-v37 .timeline-pattern-code .nicegui-markdown,.mll-timeline-v37 .timeline-pattern-code .codehilite{height:auto!important;max-height:none!important;min-width:0;max-width:100%;overflow:visible!important}
.mll-timeline-v37 .timeline-pattern-code pre,.mll-timeline-v37 .timeline-pattern-code code{white-space:pre-wrap!important;overflow-wrap:anywhere;word-break:normal;max-width:100%;height:auto!important;max-height:none!important;overflow:visible!important}
.mll-timeline-v37 .timeline-pattern-code pre{box-sizing:border-box;padding-inline-end:3rem}

.mll-timeline-v37 .timeline-description-content,.mll-timeline-v37 .timeline-pattern-content{box-sizing:border-box;width:100%;min-width:0;margin-top:8px;padding:12px;border:1px solid var(--line);background:var(--q-page-background,#fff)}
.mll-timeline-v37 .timeline-summary-row .q-expansion-item__content{display:none!important}
.mll-timeline-v37 .top{font-size:12px}
.mll-timeline-v37 .cardx{height:auto;min-height:0;max-height:none;overflow:visible}
.mll-timeline-v37 .cardx .heading,.mll-timeline-v37 .cardx .subhead{font-size:14px;line-height:1.2}
.mll-timeline-v37 .cardx .q-field__native,.mll-timeline-v37 .cardx .q-field__input{font-size:12px;line-height:16px!important;padding-top:11px!important}
.mll-timeline-v37 .cardx .q-field--dense .q-field__control,.mll-timeline-v37 .cardx .q-field--dense .q-field__marginal,.mll-timeline-v37 .cardx .q-field__append,.mll-timeline-v37 .cardx .q-field__prepend{height:32px;min-height:32px}
.mll-timeline-v37 .cardx .q-field--dense .q-field__label{font-size:12px;top:9px}
.mll-timeline-v37 .cardx .flag .q-checkbox__label,.mll-timeline-v37 .cardx .child .q-checkbox__label{font-size:12px;line-height:1.2}
.mll-timeline-v37 .cardx .q-checkbox__inner{font-size:28px;min-width:28px;width:28px;height:28px}
.mll-timeline-v37 .cardx .q-checkbox{height:auto;min-height:24px}
.mll-timeline-v37 .cardx .flag{min-height:24px;margin:0}
.mll-timeline-v37 .cardx .q-checkbox.flag{min-height:22px;margin-top:-1px;margin-bottom:-1px}
.mll-timeline-v37 .cardx .q-checkbox.flag .q-checkbox__inner{font-size:24px;min-width:24px;width:24px;height:24px}
.mll-timeline-v37 .cardx .flag.child{margin-left:26px!important}
.mll-timeline-v37 .cardx .flag.child:not(.dim) .q-checkbox__inner--falsy{color:inherit}
.mll-timeline-v37 .section-gap{margin-top:9px!important}

.tl-settings-options .q-item__label,.tl-settings-options .q-item{font-size:12px}
.tl-goto-options{width:620px;max-width:calc(100vw - 24px)}
.tl-goto-options .q-item{display:grid;grid-template-columns:145px minmax(0,1fr);column-gap:12px;min-height:44px;padding:8px 12px}
.tl-goto-options .q-item__section{min-width:0;margin-left:0}
.tl-goto-options .q-item__label{white-space:normal;line-height:1.35}
.tl-goto-options .q-item__section:first-child .q-item__label{font-weight:700;text-transform:none}
.tl-goto-options .q-item__section+.q-item__section .q-item__label{font-weight:400}
@media(max-width:480px){.tl-goto-options .q-item{grid-template-columns:110px minmax(0,1fr);column-gap:8px}}
"""  # v1.13

class TimelineEditor(TimelineCellMenuMixin):  # v1.02

#     def __init__(self, pattern=None, on_change=None, result_provider=None, picture_renderer=None):  # v1.08  # v1.08 (entfallen)
#     def __init__(self, pattern=None, on_change=None, result_provider=None, picture_renderer=None, settings_actions=None):  # v1.08 # v1.13 (entfallen)
    def __init__(self, pattern=None, on_change=None, result_provider=None, picture_renderer=None, settings_actions=None, duplicate_callback=None, description_renderer=None):  # v1.13
        self.description_renderer=description_renderer  # v1.13
        self.duplicate_callback=duplicate_callback  # v1.13
        self.settings_actions=settings_actions or {}  # v1.08
        self.picture_renderer=picture_renderer  # v1.01
        self.result_provider = result_provider  # v1.00
        self.pattern = pattern if pattern is not None else Pattern()  # v1.00
        if not self.pattern.steps:  # v1.00
            self.pattern.steps = [Step(values=[''] * self.pattern.channels) for _ in range(18)]  # v1.00
        while len(self.pattern.channel_defs) < self.pattern.channels:  # v1.00
            self.pattern.channel_defs.append(Channel())  # v1.00
        self.editor_history = History(limit=50)  # v1.00
        self.pattern_expanded = {'value': False}  # v1.00
        self.top_hidden = {'value': False}  # v1.00
        self.on_change = on_change or (lambda pattern: None)  # v1.00
        self.root = ui.column().classes('mll-timeline-v37 mll-timeline-range no-wrap')  # v1.16
        self.root.on('mll-range-write', self.write_cell_range, js_handler='event => emit(event.detail)')  # v1.16
        if not getattr(context.client,'mll_timeline_css',False):  # v1.00
            ui.add_css(EDITOR_CSS)  # v1.00
            context.client.mll_timeline_css=True  # v1.00
        with self.root:  # v1.00
            self.render()  # v1.00

    def commit(self):  # v1.00
        if self.activation_issues():return  # v1.08
        self.on_change(self.pattern)  # v1.00

    def refresh_result(self):  # v1.13
        """Während eines Eingabe-Callbacks übernimmt changed() die einmalige Aktualisierung."""  # v1.13
        if not getattr(self,'_change_callback_active',False):  # v1.13
            return self.result.refresh()  # v1.13

    def changed(self, callback):  # v1.00

        def handle(event):  # v1.00
            # value = callback(event)  # v1.00  # v1.13 (entfallen)
            active=getattr(self,'_change_callback_active',False)  # v1.13
            self._change_callback_active=True  # v1.13
            try:value=callback(event)  # v1.13
            finally:self._change_callback_active=active  # v1.13
            self.commit()  # v1.00
            # self.result.refresh()  # v1.08  # v1.13 (entfallen)
            self.refresh_result()  # v1.08  # v1.13
            return value  # v1.00
        return handle  # v1.00

    @ui.refreshable  # v1.00
    def render(self):  # v1.00
        self.summary_content=None  # v1.16: beim vollständigen Neuaufbau kein altes Inhaltsziel verwenden.
#         with ui.row().classes('headerbar'):  # v1.08  # v1.08 (entfallen)
#             with ui.row().classes('items-center gap-2'):  # v1.08  # v1.08 (entfallen)
#                 ui.label('Timeline-Editor').classes('title')  # v1.08  # v1.08 (entfallen)
#                 ui.label('v0.38 Beta').style('font-size:13px;font-weight:400;color:#65717d')  # v1.08  # v1.08 (entfallen)
#             with ui.row().classes('items-center gap-1'):  # v1.08  # v1.08 (entfallen)
#                 for label, callback in self.settings_actions.items():  # v1.08  # v1.08 (entfallen)
#                     ui.button(tr(label), on_click=callback).props('flat dense no-caps')  # v1.08  # v1.08 (entfallen)
#                 self.control_bar()  # v1.08  # v1.08 (entfallen)
        if self.settings_actions:  # v1.08
            with ui.row().classes('items-center gap-1'):  # v1.08
                for label,callback in self.settings_actions.items():  # v1.08
                    ui.button(tr(label),on_click=callback).props('flat dense no-caps')  # v1.08
        with ui.element('div').classes('top') as self.topcards:  # v1.00
            with ui.element('section').classes('cardx'):  # v1.00
                ui.label('Bezeichnung').classes('heading')  # v1.00
#                 ui.input('Makroname', value=self.pattern.name, on_change=self.changed(lambda e: (setattr(self.pattern, 'name', e.value or ''), self.result.refresh()))).props('outlined dense').classes('w-full field')  # v1.08  # v1.08 (entfallen)
                # macro_name=ui.input('Makroname', value=self.pattern.name, on_change=self.changed(lambda e: (setattr(self.pattern, 'name', e.value or ''), self.result.refresh()))).props('outlined dense').classes('w-full field')  # v1.08  # v1.13 (entfallen)
                macro_name=ui.input('Makroname', value=self.pattern.name, on_change=self.changed(lambda e: (setattr(self.pattern, 'name', e.value or ''), self.refresh_result()))).props('outlined dense').classes('w-full field')  # v1.08  # v1.13
                macro_name.on('keydown.enter',js_handler='event => { event.preventDefault(); event.target.blur(); }')  # v1.08
                ui.label('RGB-LED (WS2811 oder WS2812)').classes('heading section-gap')  # v1.00
                with ui.row().classes('w-full gap-2 no-wrap'):  # v1.00
                    ui.select(list(START), value=next(k for k,v in START.items() if v == self.pattern.start), label='Start-Kanal', on_change=self.set_start_channel).props('popup-content-class=tl-settings-options outlined dense').classes('w-1/2')  # v1.08
                    # ui.number('Ausgabekanäle', value=self.pattern.channels, min=1, max=255, on_change=self.changed(lambda e: self.set_channels(e.value))).props('outlined dense').classes('w-1/2')  # v1.00  # v1.13 (entfallen)
                    self.channel_input=ui.number('Ausgabekanäle',value=self.pattern.channels,min=1,max=255,on_change=self.channel_number_changed).props('outlined dense').classes('w-1/2')  # v1.13
                    self.channel_input.tooltip(tr('Kanalzahl mit Enter oder beim Verlassen übernehmen. Mauspfeile: zwei Sekunden nach dem letzten Klick.'))  # v1.13
                    self.channel_input.on('keydown',self.channel_number_key,args=['key'])  # v1.13
                    self.channel_input.on('pointerdown',self.channel_number_pointer,args=[])  # v1.13
                    self.channel_input.on('wheel',self.channel_number_pointer,args=[])  # v1.13
                    self.channel_input.on('blur',self.channel_number_blur,args=[])  # v1.13
                ui.label('Darstellung').classes('heading section-gap')  # v1.00
                with ui.row().classes('w-full gap-2 no-wrap'):  # v1.00
                    ui.select(['Ein', 'Aus'], value='Ein' if self.pattern.graphic else 'Aus', label='Grafische Anzeige', on_change=self.changed(lambda e: (setattr(self.pattern, 'graphic', e.value == 'Ein'), self.timeline.refresh()))).props('popup-content-class=tl-settings-options outlined dense').classes('w-1/2')  # v1.00
                    ui.select(['separat', 'gemeinsam'], value='gemeinsam' if self.pattern.rgb_together else 'separat', label='RGB-Kanäle darstellen', on_change=self.set_rgb_display).props('popup-content-class=tl-settings-options outlined dense').classes('w-1/2')  # v1.08
            with ui.element('section').classes('cardx'):  # v1.00
                ui.label('Helligkeit').classes('heading')  # v1.00
                # ui.select(list(LEVELS), value=str(1 << self.pattern.bits), label='Helligkeitswerte', on_change=self.changed(lambda e: (setattr(self.pattern, 'bits', LEVELS[e.value]), self.result.refresh(), self.timeline.refresh()))).props('popup-content-class=tl-settings-options outlined dense').classes('w-full field').tooltip('Mehr Stufen ermöglichen feinere Übergänge, benötigen aber mehr Speicher. 2 = Ein/Aus; 4 = 25-%-Schritte; 256 = maximale Feinheit.')  # v1.00  # v1.13 (entfallen)
                ui.select(list(LEVELS), value=str(1 << self.pattern.bits), label='Helligkeitswerte', on_change=self.changed(lambda e: (setattr(self.pattern, 'bits', LEVELS[e.value]), self.refresh_result(), self.timeline.refresh()))).props('popup-content-class=tl-settings-options outlined dense').classes('w-full field').tooltip('Mehr Stufen ermöglichen feinere Übergänge, benötigen aber mehr Speicher. 2 = Ein/Aus; 4 = 25-%-Schritte; 256 = maximale Feinheit.')  # v1.00  # v1.13
                for label, attr, val in [('Minimale Helligkeit', 'minimum', 0), ('Maximale Helligkeit', 'maximum', 128), ('Helligkeit inaktiv', 'inactive', 0)]:  # v1.00
                    # ui.number(label, value=getattr(self.pattern,attr), min=0, max=255, on_change=self.changed(lambda e, a=attr, d=val: (setattr(self.pattern, a, self.integer(e.value, 0, 255, d)), self.result.refresh()))).props('outlined dense').classes('w-full field')  # v1.00  # v1.13 (entfallen)
                    ui.number(label, value=getattr(self.pattern,attr), min=0, max=255, on_change=self.changed(lambda e, a=attr, d=val: (setattr(self.pattern, a, self.integer(e.value, 0, 255, d)), self.refresh_result()))).props('outlined dense').classes('w-full field')  # v1.00  # v1.13
                ui.select(['Aus', 'Ein'], value='Ein' if self.pattern.hsv else 'Aus', label='HSV-Werte statt RGB-Werte verwenden', on_change=self.set_hsv_mode).props('popup-content-class=tl-settings-options outlined dense').classes('w-full field').tooltip('Profioption: Die drei Kanäle stehen für H, S und V, jeweils 0 bis 255.')  # v1.07
            with ui.element('section').classes('cardx'):  # v1.00
                ui.label('Art des Ablaufs (Mode)').classes('heading')  # v1.00
                # ui.select(list(MODES), value=next(k for k,v in MODES.items() if v == self.pattern.mode), label='Wiedergabemodus', on_change=self.changed(lambda e: (setattr(self.pattern, 'mode', MODES[e.value]), self.result.refresh()))).props('popup-content-class=tl-settings-options outlined dense').classes('w-full field')  # v1.00  # v1.13 (entfallen)
                ui.select(list(MODES), value=next(k for k,v in MODES.items() if v == self.pattern.mode), label='Wiedergabemodus', on_change=self.changed(lambda e: (setattr(self.pattern, 'mode', MODES[e.value]), self.refresh_result()))).props('popup-content-class=tl-settings-options outlined dense').classes('w-full field')  # v1.00  # v1.13
                ui.label('Steuerung des Ablaufs (Flags)').classes('heading section-gap')  # v1.00
                with ui.column().classes('flags w-full'):  # v1.00
                    self.flags()  # v1.00
            with ui.element('section').classes('cardx'):  # v1.00
                ui.label('Startpunkte im Ablauf (Goto)').classes('heading')  # v1.00
                self.goto_panel()  # v1.00
        if self.description_renderer is not None:  # v1.13
            with ui.element('div').classes('timeline-summary-row'):  # v1.13
                with ui.column().classes('timeline-description-slot w-full min-w-0 gap-0'):  # v1.13
                    rendered_description=self.description_renderer()  # v1.16
                    self.description_expansion,self.description_content=rendered_description if isinstance(rendered_description,tuple) else (None,None)  # v1.16
                with ui.column().classes('timeline-result-slot w-full min-w-0 gap-0'):  # v1.13
                    self.result()  # v1.13
                with ui.column().classes('timeline-settings-slot w-full min-w-0 gap-0'):  # v1.13
                    self.control_bar()  # v1.13
            self.summary_content=ui.column().classes('timeline-summary-content w-full min-w-0 gap-0')  # v1.16
            if self.description_content is not None:self.description_content.move(self.summary_content)  # v1.16
            if getattr(self,'pattern_content',None) is not None:self.pattern_content.move(self.summary_content)  # v1.16
            if self.description_expansion is not None:  # v1.16
                self.description_expansion.on_value_change(lambda e:self.set_summary_open('description',bool(e.value)))  # v1.16
                if self.description_expansion.value:self.set_summary_open('description',True)  # v1.16
        else:self.result()  # v1.13
        self.timeline()  # v1.00

    def integer(self, value, lo, hi, old):  # v1.00
        try:  # v1.00
            return max(lo, min(hi, int(value)))  # v1.00
        except:  # v1.00
            return old  # v1.00

    def color_input(self, ui_module, **kwargs):  # v1.00
        """Same picker positioning as MobaLedLib Studio web_dialogs.color_input."""  # v1.00
        entry = ui_module.color_input(**kwargs)  # v1.00
        picker = getattr(entry, 'picker', None)  # v1.00
        if picker is not None and hasattr(picker, 'props'):  # v1.00
            picker.props('anchor="top right" self="top left"')  # v1.00
        return entry  # v1.00

    def normalize_hex(self, color):  # v1.00
        value = str(color or '#FFFFFF').strip().upper()  # v1.00
        if not value.startswith('#'):  # v1.00
            value = '#' + value  # v1.00
        if len(value) == 4:  # v1.00
            value = '#' + ''.join((ch * 2 for ch in value[1:]))  # v1.00
        return value if re.fullmatch(r'#[0-9A-F]{6}',value) else '#FFFFFF'  # v1.00

    def contrast_text_color(self, background):  # v1.00
        """Automatic black/white text for colored cells.
    Weighted YIQ brightness matches the desired MLL Studio behavior for strong colors
    such as #FF0000 (white text) and #FFFF00 (black text).
    """
        bg = self.normalize_hex(background)  # v1.00
        r, g, b = (int(bg[i:i + 2], 16) for i in (1, 3, 5))  # v1.00
        brightness = (r * 299 + g * 587 + b * 114) / 1000  # v1.00
        return '#000000' if brightness >= 160 else '#FFFFFF'  # v1.00

    def rgb_hex_to_excel_int(self, color):  # v1.00
        bg = self.normalize_hex(color)  # v1.00
        r, g, b = (int(bg[i:i + 2], 16) for i in (1, 3, 5))  # v1.00
        return r + (g << 8) + (b << 16)  # v1.00

    def led_attr_text(self, channel):  # v1.00
        attrs = []  # v1.00
        if self.normalize_hex(channel.foreground) != '#000000':  # v1.00
            attrs.append(f'c{self.rgb_hex_to_excel_int(channel.foreground)}')  # v1.00
        attrs.append(f'i{self.rgb_hex_to_excel_int(channel.background)}')  # v1.00
        if channel.bold:  # v1.00
            attrs.append('B')  # v1.00
        return f'LED_Attr¯{channel.row_height}¯' + ','.join(attrs)  # v1.00

    async def choose_channel_color(self, index, led_group=False):  # v1.08
        channel = self.pattern.channel_defs[index]  # v1.00
#         with ui.dialog() as dialog, ui.card().classes('w-80'):  # v1.08 (entfallen)
#             ui.label('Hintergrundfarbe der Bezeichnung').classes('text-lg font-bold')  # v1.08 (entfallen)
#             picker = self.color_input(ui, label='Farbe', value=channel.background).classes('w-full')  # v1.08 (entfallen)
#             with ui.row().classes('w-full justify-end'):  # v1.08 (entfallen)
#                 ui.button('Farbe entfernen', on_click=lambda: dialog.submit('__REMOVE__')).props('flat no-caps')  # v1.08 (entfallen)
#                 ui.button('Abbrechen', on_click=dialog.close).props('flat no-caps')  # v1.08 (entfallen)
#                 ui.button('Übernehmen', on_click=lambda: dialog.submit(picker.value)).props('unelevated no-caps color=primary')  # v1.08 (entfallen)
#         selected = await dialog  # v1.08 (entfallen)
        from _web.timeline_color_dialog import show_color_dialog  # v1.08
        with self.root:  # v1.08
            selected,self._color_format=await show_color_dialog(channel.background,index,getattr(self,'_color_format','RGB'),designation=True)  # v1.08
        if selected is None:  # v1.00
            return  # v1.00
#         channel.background = self.normalize_hex('#FFFFFF' if selected == '__REMOVE__' else selected)  # v1.08  # v1.08 (entfallen)
#         channel.foreground = self.contrast_text_color(channel.background)  # v1.08  # v1.08 (entfallen)
#         channel.bold = channel.background != '#FFFFFF'  # v1.08  # v1.08 (entfallen)
#         channel.raw_led_attr = self.led_attr_text(channel)  # v1.08  # v1.08 (entfallen)
#         self.timeline.refresh()  # v1.08  # v1.08 (entfallen)
#     def remove_channel_color(self, index):  # v1.08  # v1.08 (entfallen)
#         channel = self.pattern.channel_defs[index]  # v1.08  # v1.08 (entfallen)
#         channel.background = '#FFFFFF'  # v1.08  # v1.08 (entfallen)
#         channel.foreground = '#000000'  # v1.08  # v1.08 (entfallen)
#         channel.bold = False  # v1.08  # v1.08 (entfallen)
#         channel.raw_led_attr = self.led_attr_text(channel)  # v1.08  # v1.08 (entfallen)
#         self.timeline.refresh()  # v1.08  # v1.08 (entfallen)

        await self.set_channel_color(index, '#FFFFFF' if selected == '__REMOVE__' else selected, led_group=led_group)  # v1.08

#     async def set_channel_color(self, index, color, led_group=False):  # v1.08 (entfallen)
#         with self.root:  # v1.08 (entfallen)
#             channel=self.pattern.channel_defs[index]  # v1.08 (entfallen)
#             color=self.normalize_hex(color)  # v1.08 (entfallen)
#             self.editor_history.checkpoint(self.editor_snapshot())  # v1.08 (entfallen)
#             channel.background=color  # v1.08 (entfallen)
# #            channel.foreground='#000000' if color in ('#00FF00','#FFFF00','#FFFFFF') else self.contrast_text_color(color)  # v1.08 (entfallen) (entfallen)
#             channel.foreground='#000000' if color in ('#00FF00','#FFFF00','#00D200','#FFE100','#FFFFFF') else self.contrast_text_color(color)  # v1.08 (entfallen)
#             channel.bold=color!='#FFFFFF'  # v1.08 (entfallen)
#             channel.raw_led_attr=self.led_attr_text(channel)  # v1.08 (entfallen)
#             self.commit()  # v1.08 (entfallen)
#             await self.timeline.refresh()  # v1.08 (entfallen)
#             await self.history_controls.refresh()  # v1.08 (entfallen)
#  (entfallen)
    async def set_channel_color(self, index, color, led_group=False):  # v1.08
        with self.root:  # v1.08
#             indices=range((index//3)*3,min((index//3)*3+3,self.pattern.channels)) if led_group else (index,)  # v1.08  # v1.09 (entfallen)
            bounds=self.channel_number_group(index) if led_group else None  # v1.09
            indices=range(bounds[1],bounds[2]) if bounds else (range((index//3)*3,min((index//3)*3+3,self.pattern.channels)) if led_group else (index,))  # v1.09
            color=self.normalize_hex(color)  # v1.08
            self.editor_history.checkpoint(self.editor_snapshot())  # v1.08
            for channel_index in indices:  # v1.08
                channel=self.pattern.channel_defs[channel_index]  # v1.08
                channel.background=color  # v1.08
                channel.foreground='#000000' if color in ('#00FF00','#FFFF00','#00D200','#FFE100','#FFFFFF') else self.contrast_text_color(color)  # v1.08
                channel.bold=color!='#FFFFFF'  # v1.08
                channel.raw_led_attr=self.led_attr_text(channel)  # v1.08
            self.commit()  # v1.08
            await self.timeline.refresh()  # v1.08
            await self.history_controls.refresh()  # v1.08

    def channel_color_menu(self, index, led_group=False):  # v1.08
        with ui.context_menu():  # v1.08
            if led_group and not self.pattern.hsv and self.rgb_group(index) is not None:  # v1.09
                led=(int(self.pattern.start)+index)//3+1  # v1.09
                enabled=self.shared_rgb_group(index) is not None  # v1.09
                label=tr('RGB-Kanäle separat darstellen') if enabled else tr('RGB-Kanäle gemeinsam darstellen')  # v1.09
                ui.menu_item(label,on_click=lambda n=led,value=not enabled:self.set_led_rgb_display(n,value))  # v1.09
                ui.separator()  # v1.09
            for caption,color in CHANNEL_COLOR_PRESETS:  # v1.08
                with ui.menu_item(on_click=lambda c=index,bg=color,g=led_group:self.set_channel_color(c,bg,led_group=g)):  # v1.08
                    ui.element('span').style(f'display:inline-block;width:18px;height:18px;flex-shrink:0;background-color:{color};border:1px solid #000000;box-sizing:border-box;margin-right:8px')  # v1.08
                    ui.label(tr(caption))  # v1.08
            ui.separator()  # v1.08
            with ui.menu_item(on_click=lambda:self.choose_channel_color(index,led_group=led_group)):  # v1.08
                self.menu_row('Farbe setzen','')  # v1.08
            with ui.menu_item(on_click=lambda:self.set_channel_color(index,'#FFFFFF',led_group=led_group)):  # v1.08
                self.menu_row('Farbe entfernen','')  # v1.08

    async def remove_channel_color(self, index):  # v1.08
        await self.set_channel_color(index, '#FFFFFF')  # v1.08

    def mode_text(self):  # v1.00
        x = [self.pattern.mode.value]  # v1.00
        if self.pattern.hsv:  # v1.00
            x.append('PM_HSV')  # v1.00
        if self.pattern.ease:  # v1.00
            x.append('PF_EASEINOUT')  # v1.00
        if self.pattern.slow:  # v1.00
            x.append('PF_SLOW')  # v1.00
        if self.pattern.invert:  # v1.00
            x.append('PF_INVERT_INP')  # v1.00
        if self.pattern.no_off:  # v1.00
            x.append('PF_NO_SWITCH_OFF')  # v1.00
        return '+'.join(x)  # v1.00

    def pattern_cell_value(self, raw):  # v1.00
        """Excel-compatible Pattern cell semantics for the confirmed special tokens."""  # v1.00
        txt = str(raw if raw is not None else '').strip().upper()  # v1.00
        if txt in ('', '.'):  # v1.00
            return 0  # v1.00
        if txt == 'X':  # v1.00
            return (1 << self.pattern.bits) - 1  # v1.00
        try:  # v1.00
            return int(txt)  # v1.00
        except ValueError:  # v1.00
            return 0  # v1.00

    DURATION_UNITS = {**dict.fromkeys(('', 'ms', 'msec', 'millisek', 'millisekunde', 'millisekunden'), 1),  # v1.14: Einheiten wie in parse_duration
                      **dict.fromkeys(('s', 'sec', 'sek', 'sekunde', 'sekunden', 'second', 'seconds'), 1000),  # v1.14
                      **dict.fromkeys(('min', 'minute', 'minuten', 'minutes'), 60000)}  # v1.14
    SHEET_UNITS = ('ms', 'Ms', 'sec', 'Sec', 'sek', 'Sek', 'Min')  # Issue 510: nur diese Schreibweisen versteht Convert_TimeStr_to_ms in der Tabelle  # v1.15

    @classmethod  # v1.16
    def engine_duration(cls,raw):  # v1.16
        """Einfache TLE-Zeiten für Originalberechnung und Firmware vereinheitlichen."""  # v1.16
        text=str(raw if raw is not None else '').strip()  # v1.16
        match=re.fullmatch(r'(\d+(?:[.,]\d+)?) *([a-z]*)',text,re.IGNORECASE|re.ASCII)  # v1.16
        factor=cls.DURATION_UNITS.get(match[2].lower()) if match else None  # v1.16
        if factor is None or not match[2]:return raw  # v1.16: Zahlen, ältere Formeln und zusammengesetzte Ausdrücke unverändert erhalten.
        unit={1:'ms',1000:'Sec',60000:'Min'}[factor]  # v1.16
        return f'{match[1]} {unit}'  # v1.16

    def normalize_duration_input(self, raw):  # v1.13
        """Manuelle Eingabe prüfen: gleiche Einheiten wie parse_duration, ohne Einheit gelten ms, höchstens 17 Minuten"""  # v1.14
        text=str(raw if raw is not None else '').strip()  # v1.13
        if not text:return '',None  # v1.13
        # match=re.fullmatch(r'(\d+(?:[.,]\d+)?) *(ms|sec|sek|min)',text,re.IGNORECASE)  # v1.13  # v1.14 (entfallen)
        match=re.fullmatch(r'(\d+(?:[.,]\d+)?) *([a-z]*)',text,re.IGNORECASE|re.ASCII)  # v1.14
        factor=self.DURATION_UNITS.get(match.group(2).lower()) if match else None  # v1.14
        if factor is None:return text,tr('Bitte eine Zeit eingeben, z. B. 100, 100 ms, 2 s, 2 Sek oder 1 Min. Ohne Einheit gelten ms.')  # v1.14
        from decimal import Decimal  # v1.13
        value=Decimal(match.group(1).replace(',','.'))*factor  # v1.14
        if value>1020000:return text,tr('Die Dauer darf höchstens 17 Minuten betragen (1020 Sek oder 1020000 ms). Bitte einen kleineren Wert eingeben.')  # v1.13
        # return f"{match.group(1)} {match.group(2) or 'ms'}",None  # v1.16 (entfallen)
        return self.engine_duration(f"{match[1]} {match[2] or 'ms'}"),None  # v1.16

    def set_duration_input(self,index,raw):  # v1.13
        text,error=self.normalize_duration_input(raw)  # v1.13
        if error:return False  # v1.13
        self.pattern.steps[index].duration=text  # v1.13
        self.refresh_result()  # v1.13
        return True  # v1.13

    def finish_duration_input(self,index,field):  # v1.13
        text,error=self.normalize_duration_input(field.value)  # v1.13
        if error:  # v1.13
            field.validate();ui.notify(error,type='negative');return  # v1.13
        field.set_value(text)  # v1.13
        self.timeline.refresh()  # v1.13

    def parse_duration(self, raw):  # v1.00
        """Milliseconds or seconds, with or without a space before the unit."""  # v1.00
        txt = str(raw if raw is not None else '').strip().lower().replace(',', '.')  # v1.00
        if not txt:  # v1.00
            return None  # v1.00
        match = re.fullmatch('(\\d+(?:\\.\\d+)?)\\s*([a-z]*)', txt)  # v1.00
        if not match:  # v1.00
            return None  # v1.00
        value = float(match.group(1))  # v1.00
        unit = match.group(2)  # v1.00
        if unit in ('', 'ms', 'msec', 'millisek', 'millisekunde', 'millisekunden'):  # v1.00
            return int(round(value)) if value<=1048560 else None  # v1.08
        if unit in ('s', 'sec', 'sek', 'sekunde', 'sekunden', 'second', 'seconds'):  # v1.00
            return int(round(value * 1000)) if value*1000<=1048560 else None  # v1.08
        if unit in ('min','minute','minuten','minutes'):  # v1.08
            return int(round(value*60000)) if value*60000<=1048560 else None  # v1.08
        return None  # v1.00

    def duration_issues(self):  # v1.00
        return validate_times([step.duration for step in self.pattern.steps], self.used_step_count(), self.parse_duration)  # v1.00

    def explicit_duration_pattern(self):  # v1.00
        count = self.used_step_count()  # v1.00
        last_explicit = -1  # v1.00
        parsed = []  # v1.00
        for i, step in enumerate(self.pattern.steps[:count]):  # v1.00
            value = self.parse_duration(step.duration)  # v1.00
            parsed.append(value)  # v1.00
            if value is not None:  # v1.00
                last_explicit = i  # v1.00
        if last_explicit < 0:  # v1.00
            return []  # v1.00
        rhythm = parsed[:last_explicit + 1]  # v1.00
        return rhythm if all((v is not None for v in rhythm)) else []  # v1.00

    def effective_durations(self):  # v1.00
        count = self.used_step_count()  # v1.00
        rhythm = self.explicit_duration_pattern()  # v1.00
        if not rhythm:  # v1.00
            return [None] * count  # v1.00
        return [rhythm[i % len(rhythm)] for i in range(count)]  # v1.00

    def inherited_duration_labels(self,durations=None):  # v1.16
        """Geerbte Zeiten mit der Einheit ihres wiederholten Rhythmusfelds anzeigen."""  # v1.16
        durations=self.effective_durations() if durations is None else durations  # v1.16
        rhythm=self.explicit_duration_pattern()  # v1.16
        labels=['']*len(self.pattern.steps)  # v1.16
        if not rhythm:return labels  # v1.16
        for index,step in enumerate(self.pattern.steps):  # v1.16
            if str(step.duration or '').strip() or index>=len(durations) or durations[index] is None:continue  # v1.16
            source=self.pattern.steps[index % len(rhythm)].duration  # v1.16
            label=str(self.engine_duration(source)).strip()  # v1.16
            if re.fullmatch(r'\d+(?:[.,]\d+)?',label):label+=' ms'  # v1.16
            labels[index]=label  # v1.16
        return labels  # v1.16

    def used_step_count(self):  # v1.00
        last = 0  # v1.00
        for i, step in enumerate(self.pattern.steps):  # v1.00
            if any((self.pattern_cell_value(v) != 0 or str(v or '').strip() == '.' for v in step.values[:self.pattern.channels])) or (step.goto or '').strip():  # v1.00
                last = i + 1  # v1.00
        return last  # v1.00

    def packed_pattern(self):  # v1.00
        count = self.used_step_count()  # v1.00
        values = []  # v1.00
        for step in self.pattern.steps[:count]:  # v1.00
            vals = (step.values + [0] * self.pattern.channels)[:self.pattern.channels]  # v1.00
            values.extend((self.pattern_cell_value(v) for v in vals))  # v1.00
        if not values:  # v1.00
            return ([], 0)  # v1.00
        max_value = (1 << self.pattern.bits) - 1  # v1.00
        out = []  # v1.00
        acc = 0  # v1.00
        used = 0  # v1.00
        for raw in values:  # v1.00
            value = max(0, min(int(raw), max_value))  # v1.00
            acc |= value << used  # v1.00
            used += self.pattern.bits  # v1.00
            while used >= 8:  # v1.00
                out.append(acc & 255)  # v1.00
                acc >>= 8  # v1.00
                used -= 8  # v1.00
        if used:  # v1.00
            out.append(acc & 255)  # v1.00
        return (out, -len(values) * self.pattern.bits % 8)  # v1.00

    def metadata_byte(self, free_bits):  # v1.00
        return free_bits // 2 << 6 | self.pattern.bits - 1 << 2 | int(self.pattern.start)  # v1.00

    def parse_goto_token(self, token):  # v1.00
        t = str(token or '').strip().upper()  # v1.00
        jump = None  # v1.00
        if 'G' in t:  # v1.00
            pos = t.find('G')  # v1.00
            digits = ''.join((ch for ch in t[pos + 1:] if ch.isdigit()))  # v1.00
            if digits:  # v1.00
                jump = int(digits)  # v1.00
        return {'start': 'S' in t, 'position': 'P' in t, 'end': 'E' in t, 'jump': jump}  # v1.00

    def editor_snapshot(self):  # v1.00
        targets, jumps = build_references(self.pattern.steps, self.parse_goto_token)  # v1.00
        return EditorSnapshot(pattern=self.pattern, target_refs=targets, jump_refs=jumps)  # v1.00

#     def goto_token(self, start=False, position=False, end=False, jump=None):  # v1.08 (entfallen)
#         if jump is not None:  # v1.08 (entfallen)
#             return ('S' if start else '') + f'G{jump}'  # v1.08 (entfallen)
#         return ('S' if start else '') + ('P' if position else '') + ('E' if end else '')  # v1.08 (entfallen)
#  (entfallen)
    def goto_token(self, start=False, position=False, end=False, jump=None):  # v1.08
        return ('S' if start else '')+('P' if position else '')+('E' if end else '')+(f'G{jump}' if jump is not None else '')  # v1.08

    def set_goto_action(self, index, action):  # v1.00
        state = self.parse_goto_token(self.pattern.steps[index].goto)  # v1.00
        if action == 'start':  # v1.00
            state['start'] = not state['start']  # v1.00
        elif action == 'position':  # v1.00
            state['position'] = not state['position']  # v1.00
#             if state['position']:  # v1.08 (entfallen)
#                 state['jump'] = None  # v1.08 (entfallen)
        elif action == 'end':  # v1.00
            state['end'] = not state['end']  # v1.00
            if state['end']:  # v1.00
                state['jump'] = None  # v1.00
        elif action == 'clear_jump':  # v1.00
            state['jump'] = None  # v1.00
        self.pattern.steps[index].goto = self.goto_token(**state)  # v1.00
        self.timeline.refresh()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13

    def jump_targets(self):  # v1.00
        targets = []  # v1.00
        number = 0  # v1.00
        for index, step in enumerate(self.pattern.steps):  # v1.00
            if self.parse_goto_token(step.goto)['position']:  # v1.00
                number += 1  # v1.00
                targets.append((number, index))  # v1.00
        return targets  # v1.00

    def goto_connections(self):  # v1.08
        targets=dict(self.jump_targets())  # v1.08
        connections=[]  # v1.08
        for source,step in enumerate(self.pattern.steps):  # v1.08
            try:  # v1.08
                self.goto_value(step.goto,source)  # v1.08
            except ValueError:  # v1.08
                continue  # v1.08
            jump=self.parse_goto_token(step.goto)['jump']  # v1.08
            if jump in targets:  # v1.08
                connections.append((source,targets[jump]))  # v1.08
        return connections  # v1.08

    def goto_connections_svg(self):  # v1.08
        connections=self.goto_connections()  # v1.08
        if not connections:  # v1.08
            return ''  # v1.08
#         lanes=[];paths=[]  # v1.08  # v1.08 (entfallen)
#         for source,target in connections:  # v1.08  # v1.08 (entfallen)
#             low,high=sorted((source,target))  # v1.08  # v1.08 (entfallen)
#             lane=next((i for i,spans in enumerate(lanes) if all(high<a or low>b for a,b in spans)),len(lanes))  # v1.08  # v1.08 (entfallen)
#             if lane==len(lanes):lanes.append([])  # v1.08  # v1.08 (entfallen)
#             lanes[lane].append((low,high))  # v1.08  # v1.08 (entfallen)
#             x1=312+66*(source+.5);x2=312+66*(target+.5)  # v1.08  # v1.08 (entfallen)
#             depth=28+lane*14  # v1.08  # v1.08 (entfallen)
#             curve=f'M {x1} 2 C {x1} {depth*1.35} {x2} {depth*1.35} {x2} 2'  # v1.08  # v1.08 (entfallen)
#             if source==target:  # v1.08  # v1.08 (entfallen)
#                 curve=f'M {x1-9} 2 C {x1-35} {depth*1.35} {x1+35} {depth*1.35} {x1+9} 2'  # v1.08  # v1.08 (entfallen)
#             paths.append(f'<path data-goto-source="{source+1}" data-goto-target="{target+1}" d="{curve}"/>')  # v1.08  # v1.08 (entfallen)
#         width=312+66*len(self.pattern.steps);height=32+14*(len(lanes)-1)  # v1.08  # v1.08 (entfallen)
#         marker='goto-arrow-'+new_id()  # v1.08  # v1.08 (entfallen)
#         return f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="display:block;pointer-events:none;color:#5266bb"><defs><marker id="{marker}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 0 L 8 4 L 0 8 Z" fill="currentColor"/></marker></defs><g fill="none" stroke="currentColor" stroke-width="1.5" marker-end="url(#{marker})">{"".join(paths)}</g></svg>'  # v1.08  # v1.08 (entfallen)
#         lanes=[];paths=[];dots=[]  # v1.08  # v1.08 (entfallen)
#         endpoints={}  # v1.08  # v1.08 (entfallen)
#         for source,target in connections:  # v1.08  # v1.08 (entfallen)
#             for column in (source,target):endpoints[column]=endpoints.get(column,0)+1  # v1.08  # v1.08 (entfallen)
#         used={}  # v1.08  # v1.08 (entfallen)
#         def anchor(column):  # v1.08  # v1.08 (entfallen)
#             index=used.get(column,0);used[column]=index+1  # v1.08  # v1.08 (entfallen)
#             return 312+66*(column+.5)+(index-(endpoints[column]-1)/2)*min(9,42/max(1,endpoints[column]-1))  # v1.08  # v1.08 (entfallen)
#         for source,target in connections:  # v1.08  # v1.08 (entfallen)
#             low,high=sorted((source,target))  # v1.08  # v1.08 (entfallen)
#             lane=next((i for i,spans in enumerate(lanes) if all(high<a or low>b for a,b in spans)),len(lanes))  # v1.08  # v1.08 (entfallen)
#             if lane==len(lanes):lanes.append([])  # v1.08  # v1.08 (entfallen)
#             lanes[lane].append((low,high))  # v1.08  # v1.08 (entfallen)
#             x1=anchor(source);x2=anchor(target)  # v1.08  # v1.08 (entfallen)
#             if source==target and abs(x2-x1)<22:x1-=9;x2+=9  # v1.08  # v1.08 (entfallen)
#             depth=30+lane*16;direction=1 if x2>x1 else -1;radius=min(10,abs(x2-x1)/3)  # v1.08  # v1.08 (entfallen)
#             curve=f'M {x1} 7 V {depth-radius} Q {x1} {depth} {x1+direction*radius} {depth} H {x2-direction*radius} Q {x2} {depth} {x2} {depth-radius} V 7'  # v1.08  # v1.08 (entfallen)
#             paths.append(f'<path data-goto-source="{source+1}" data-goto-target="{target+1}" data-goto-lane="{lane}" d="{curve}"/>')  # v1.08  # v1.08 (entfallen)
#             dots.append(f'<circle cx="{x1}" cy="7" r="3.5" fill="currentColor"/>')  # v1.08  # v1.08 (entfallen)
        lanes=[];paths=[];dots=[];arrow_targets=set()  # v1.08
        marker='goto-arrow-'+new_id()  # v1.08
        # Innere Intervalle zuerst: äußere Rückläufe erhalten tiefere Ebenen.  # v1.08
        for source,target in sorted(connections,key=lambda pair:(abs(pair[0]-pair[1]),min(pair),max(pair))):  # v1.08
            low,high=sorted((source,target))  # v1.08
            lane=next((i for i,spans in enumerate(lanes) if all(high<a or low>b for a,b in spans)),len(lanes))  # v1.08
            if lane==len(lanes):lanes.append([])  # v1.08
            lanes[lane].append((low,high))  # v1.08
            x1=312+66*(source+.5);x2=312+66*(target+.5)  # v1.08
            if source==target:x1-=12  # v1.08
            depth=30+lane*16;direction=1 if x2>x1 else -1;radius=min(10,abs(x2-x1)/3)  # v1.08
            curve=f'M {x1} 7 V {depth-radius} Q {x1} {depth} {x1+direction*radius} {depth} H {x2-direction*radius} Q {x2} {depth} {x2} {depth-radius} V 7'  # v1.08
            # Gemeinsamer Zielanschluss ohne versetzte, sich kreuzende Endstücke.  # v1.08
            arrow='none' if target in arrow_targets else f'url(#{marker})'  # v1.08
            arrow_targets.add(target)  # v1.08
            paths.append(f'<path data-goto-source="{source+1}" data-goto-target="{target+1}" data-goto-lane="{lane}" marker-end="{arrow}" d="{curve}"/>')  # v1.08
            dots.append(f'<circle cx="{x1}" cy="7" r="3.5" fill="currentColor"/>')  # v1.08
        width=312+66*len(self.pattern.steps);height=36+16*(len(lanes)-1)  # v1.08
#         marker='goto-arrow-'+new_id()  # v1.08 (entfallen)
        return f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="display:block;pointer-events:none;color:#e71920"><defs><marker id="{marker}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M 0 0 L 8 4 L 0 8 L 2 4 Z" fill="currentColor"/></marker></defs><g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#{marker})">{"".join(paths)}</g>{"".join(dots)}</svg>'  # v1.08

    async def choose_jump_target(self, index):  # v1.00
        targets = self.jump_targets()  # v1.00
        current = self.parse_goto_token(self.pattern.steps[index].goto)['jump']  # v1.00
        if not targets:  # v1.00
            ui.notify('Noch kein Sprungziel vorhanden. Markiere zuerst eine Spalte als Sprungziel.', type='warning')  # v1.00
            return  # v1.00
        with ui.dialog() as dialog, ui.card().classes('w-96'):  # v1.00
            ui.label('Springen zu …').classes('text-lg font-bold')  # v1.00
            ui.label('Es werden nur vorhandene Sprungziele angeboten.').classes('text-sm text-grey-7')  # v1.00
            with ui.column().classes('w-full gap-1'):  # v1.00
                for number, column in targets:  # v1.00
                    if number>62:continue  # v1.08
                    marker = 'radio_button_checked' if current == number else 'radio_button_unchecked'  # v1.00
                    ui.button(tr('Sprungziel {number}  ·  Spalte {column}',number=number,column=column+1), icon=marker, on_click=lambda n=number: dialog.submit(n)).props('flat no-caps align=left').classes('w-full')  # v1.00
                if current is not None:  # v1.00
                    ui.separator()  # v1.00
                    ui.button('Kein Sprung', icon='close', on_click=lambda: dialog.submit(0)).props('flat no-caps align=left').classes('w-full')  # v1.00
            with ui.row().classes('w-full justify-end'):  # v1.00
                ui.button('Abbrechen', on_click=dialog.close).props('flat no-caps')  # v1.00
        selected = await dialog  # v1.00
        if selected is None:  # v1.00
            return  # v1.00
        state = self.parse_goto_token(self.pattern.steps[index].goto)  # v1.00
        state['jump'] = None if selected == 0 else int(selected)  # v1.00
        if state['jump'] is not None:  # v1.00
#             state['position'] = False  # v1.08 (entfallen)
            state['end'] = False  # v1.00
        self.pattern.steps[index].goto = self.goto_token(**state)  # v1.00
        self.timeline.refresh()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13

    def menu_row(self, label, shortcut=''):  # v1.00
        with ui.row().classes('w-full items-center justify-between no-wrap gap-8'):  # v1.00
            ui.label(label)  # v1.00
            if shortcut:  # v1.00
                ui.label(shortcut).classes('text-grey-6 text-xs')  # v1.00

    def sequence_numbers(self):  # v1.00
        """Human numbering: implicit first/ground state is not labelled 0; explicit starts are 1..n."""  # v1.00
#         self.result = {}  # v1.08 (entfallen)
        numbers = {}  # v1.08
        number = 0  # v1.00
        for i, step in enumerate(self.pattern.steps):  # v1.00
            if self.parse_goto_token(step.goto)['start']:  # v1.00
                if i == 0:  # v1.00
#                     self.result[i] = 'Grundzustand'  # v1.08 (entfallen)
                    numbers[i] = 'Grundzustand'  # v1.08
                else:  # v1.00
                    number += 1  # v1.00
#                     self.result[i] = str(number)  # v1.08 (entfallen)
                    numbers[i] = str(number)  # v1.08
#         return self.result  # v1.08 (entfallen)
        return numbers  # v1.08

    def target_numbers(self):  # v1.00
#         self.result = {}  # v1.08 (entfallen)
        numbers = {}  # v1.08
        number = 0  # v1.00
        for i, step in enumerate(self.pattern.steps):  # v1.00
            if self.parse_goto_token(step.goto)['position']:  # v1.00
                number += 1  # v1.00
#                 self.result[i] = number  # v1.08 (entfallen)
                numbers[i] = number  # v1.08
#         return self.result  # v1.08 (entfallen)
        return numbers  # v1.08


    def goto_visual_html(self, index):  # v1.00
        state = self.parse_goto_token(self.pattern.steps[index].goto)  # v1.00
        seq = self.sequence_numbers().get(index)  # v1.00
        target = self.target_numbers().get(index)  # v1.00
        top = []  # v1.00
        line = []  # v1.00
        bottom = []  # v1.00
        if index == 0:  # v1.00
            top.append('<span class="ground-mark">⚐</span>')  # v1.00
        elif seq:  # v1.00
            top.append(f'<span class="seq-dot">⚑</span> <span class="seq-nr">{seq}</span>')  # v1.00
        if state['start'] or index == 0:  # v1.00
            line.append('<span class="play-mark material-icons">play_arrow</span>')  # v1.00
        if state['end']:  # v1.00
            line.append('<span class="stop-mark material-icons">stop</span>')  # v1.00
        if target:  # v1.00
            bottom.append(f'<span class="target-dot">⦿</span> <span class="target-nr">{target}</span>')  # v1.00
        if state['jump'] is not None:  # v1.00
            bottom.append(f"""<span class="jump-mark">⤶ {state['jump']}</span>""")  # v1.00
        return f"""<div class="goto-vis"><div class="goto-top">{' &nbsp; '.join(top)}</div><div class="goto-line">{''.join(line)}</div><div class="goto-bottom">{' &nbsp; '.join(bottom)}</div></div>"""  # v1.00

    def goto_context_menu(self, index):  # v1.00
        state = self.parse_goto_token(self.pattern.steps[index].goto)  # v1.00
        with ui.context_menu():  # v1.00
            with ui.menu_item(on_click=lambda i=index: self.set_goto_action(i, 'start')):  # v1.00
#                 self.menu_row(('✓ ' if state['start'] else '⚑ ') + 'Neuer Startpunkt', 'S')  # v1.00  # v1.10 (entfallen)
                self.menu_row(('✓ ' if state['start'] else '⚑ ') + tr('Neuer Startpunkt'), 'S')  # v1.10
            with ui.menu_item(on_click=lambda i=index: self.set_goto_action(i, 'position')):  # v1.00
#                 self.menu_row(('✓ ' if state['position'] else '⦿ ') + 'Sprungziel', 'P')  # v1.00  # v1.10 (entfallen)
                self.menu_row(('✓ ' if state['position'] else '⦿ ') + tr('Sprungziel'), 'P')  # v1.10
            with ui.menu_item(on_click=lambda i=index: self.choose_jump_target(i)):  # v1.00
#                 jump_label = tr('Springen zu Sprungziel {number}',number=state['jump']) if state['jump'] else 'Springen zu …'  # v1.00  # v1.10 (entfallen)
                jump_label = tr('Springen zu Sprungziel {number}',number=state['jump']) if state['jump'] else tr('Springen zu …')  # v1.10
                self.menu_row('⤶ ' + jump_label, 'G')  # v1.00
            with ui.menu_item(on_click=lambda i=index: self.set_goto_action(i, 'end')):  # v1.00
#                 self.menu_row(('✓ ' if state['end'] else '■ ') + 'Sequenz beenden', 'E')  # v1.00  # v1.10 (entfallen)
                self.menu_row(('✓ ' if state['end'] else '■ ') + tr('Sequenz beenden'), 'E')  # v1.10

#     def goto_value(self, token, index):  # v1.08 (entfallen)
#         t = (token or '').strip().upper()  # v1.08 (entfallen)
#         if not t:  # v1.08 (entfallen)
#             return 0  # v1.08 (entfallen)
#         value = 0  # v1.08 (entfallen)
#         if 'P' in t:  # v1.08 (entfallen)
#             value |= 64  # v1.08 (entfallen)
#         if 'E' in t:  # v1.08 (entfallen)
#             value |= 63  # v1.08 (entfallen)
#         else:  # v1.08 (entfallen)
#             g = t.find('G')  # v1.08 (entfallen)
#             if g >= 0:  # v1.08 (entfallen)
#                 digits = ''.join((c for c in t[g + 1:] if c.isdigit()))  # v1.08 (entfallen)
#                 if digits:  # v1.08 (entfallen)
#                     n = int(digits)  # v1.08 (entfallen)
#                     value |= 0 if n == 63 else max(1, min(62, n))  # v1.08 (entfallen)
#         if 'S' in t and index != 0:  # v1.08 (entfallen)
#             value |= 128  # v1.08 (entfallen)
#         return value  # v1.08 (entfallen)
#  (entfallen)
    def goto_value(self, token, index):  # v1.08
        t=str(token or '').strip().upper()  # v1.08
        words=re.findall(r'[SPEG]|[+-]?\d+|[^\sSPEG\d]+',t)  # v1.08
        if any(w not in ('S','P','E','G') and not re.fullmatch(r'[+-]?\d+',w) for w in words):raise ValueError(tr('Ungültiger Goto-Befehl. Erlaubt sind S, P, E und G1 bis G62.'))  # v1.08
        numbers=[int(w) for w in words if re.fullmatch(r'[+-]?\d+',w)]  # v1.08
        number=numbers[-1] if numbers else 0  # v1.08
        if 'G' in words and not 1<=number<=62:raise ValueError(tr('Ungültige Sprungnummer. Erlaubt sind G1 bis G62.'))  # v1.08
        return (128 if 'S' in words and index else 0)+(64 if 'P' in words else 0)+(number if 'G' in words else (63 if 'E' in words else 0))  # v1.08

    def goto_errors(self):  # v1.08
        if self.pattern.goto_mode==GotoActivation.NONE:return []  # v1.08
        errors=[]  # v1.08
        for i,step in enumerate(self.pattern.steps[:self.used_step_count()]):  # v1.08
            try:self.goto_value(step.goto,i)  # v1.08
            except ValueError as error:errors.append(tr('Spalte {column}: {message}',column=i+1,message=str(error)))  # v1.08
        return errors  # v1.08

    def encoded_goto(self):  # v1.00
        if self.pattern.goto_mode == GotoActivation.NONE:  # v1.00
            return []  # v1.00
        return [self.goto_value(step.goto, i) for i, step in enumerate(self.pattern.steps[:self.used_step_count()])]  # v1.00

    def output_times(self):  # v1.00
        return self.explicit_duration_pattern()  # v1.00

    def time_definition_count(self):  # v1.00
        return len(self.explicit_duration_pattern())  # v1.00

    def format_time(self, ms):  # v1.00
        return str(int(ms))  # v1.00

    def result_text(self):  # v1.00
        if self.goto_errors():return '\n'.join(self.goto_errors())  # v1.08
        if self.duration_issues():  # v1.00
            return tr('Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.')  # v1.00
        if self.result_provider is not None:  # v1.00
            return self.result_provider()  # v1.00
        pattern, free = self.packed_pattern()  # v1.00
        times = self.output_times()  # v1.00
        family = 'XPatternT' if self.pattern.from_current else 'APatternT' if self.pattern.fade else 'PatternT'  # v1.00
        inp = 'SI_LocalVar' if self.pattern.goto_mode != GotoActivation.NONE else 'SI_1'  # v1.00
        args = ['0', str(self.metadata_byte(free)), inp, str(self.pattern.channels), str(self.pattern.minimum), str(self.pattern.maximum), str(self.pattern.inactive), self.mode_text()]  # v1.00
        # args += [self.format_time(t) for t in times]  # v1.00  # v1.13 (entfallen)
        args[7],time_args=encoded_times(times,args[7])  # v1.13
        args+=time_args  # v1.13
        args += [str(v) for v in pattern]  # v1.00
        time_count = self.time_definition_count()  # v1.00
        goto = self.encoded_goto()  # v1.00
        body = ','.join(args)  # v1.00
        if goto:  # v1.00
            body += ' ,' + ','.join((str(v) for v in goto))  # v1.00
        return f'{family}{time_count}(' + body + f') // {self.pattern.name}'  # v1.00

#     def flash(self):  # v1.08  # v1.08 (entfallen)
#         pattern, _ = self.packed_pattern()  # v1.08  # v1.08 (entfallen)
#         return len(pattern) + (0 if self.goto_errors() else len(self.encoded_goto()))  # v1.08  # v1.08 (entfallen)
    FLASH_FIX_BYTES = 11  # v1.08 Excel: FixBytes (Pattern_Configurator, Main!E44)
    FLASH_WARN_BYTES = 2000  # v1.08 Excel färbt den Flash Bedarf ab 2000 Bytes rot

    def flash_parts(self):  # v1.08
        """Flash Bedarf wie Excel (Main!E46 = FixBytes + TimerBytes + DataBytes): 2 Byte je explizit eingetragener Zeit, dazu die Pattern-Bytes. Die Goto-Bytes zählt Excel nicht mit und werden getrennt ausgewiesen."""  # v1.08
        pattern, _ = self.packed_pattern()  # v1.08
        return {'fix': self.FLASH_FIX_BYTES, 'timer': 2 * self.time_definition_count(), 'data': len(pattern), 'goto': 0 if self.goto_errors() else len(self.encoded_goto())}  # v1.08

    def flash(self):  # v1.08
        parts = self.flash_parts()  # v1.08
        return parts['fix'] + parts['timer'] + parts['data']  # v1.08

    async def set_start_channel(self, event):  # v1.08
        with self.root:  # v1.08
            self.pattern.start=START[event.value]  # v1.08
            self.commit()  # v1.08
            # await self.result.refresh()  # v1.08  # v1.13 (entfallen)
            await self.refresh_result()  # v1.08  # v1.13
            await self.timeline.refresh()  # v1.08

    def shared_rgb_group(self,channel):  # v1.09
        if self.pattern.hsv:return None  # v1.09
        led=(int(self.pattern.start)+channel)//3+1  # v1.09
        enabled=(led not in self.pattern.rgb_separate_leds) if self.pattern.rgb_together else (led in self.pattern.rgb_shared_leds)  # v1.09
        return self.rgb_visual_group(channel) if enabled else None  # v1.09

    async def set_led_rgb_display(self,led,enabled):  # v1.09
        with self.root:  # v1.09
            attribute='rgb_separate_leds' if self.pattern.rgb_together else 'rgb_shared_leds'  # v1.09
            selected=set(getattr(self.pattern,attribute))  # v1.09
            exception=not enabled if self.pattern.rgb_together else enabled  # v1.09
            if exception:selected.add(led)  # v1.09
            else:selected.discard(led)  # v1.09
            setattr(self.pattern,attribute,sorted(selected))  # v1.09
            self.commit()  # v1.09
            await self.timeline.refresh()  # v1.09

    async def set_rgb_display(self, event):  # v1.08
        with self.root:  # v1.08
            self.pattern.rgb_together=event.value=='gemeinsam'  # v1.08
            self.commit()  # v1.08
            await self.timeline.refresh()  # v1.08

    async def set_hsv_mode(self, event):  # v1.07
        with self.root:  # v1.07
            self.pattern.hsv = event.value == 'Ein'  # v1.07
            self.commit()  # v1.07
            # await self.result.refresh()  # v1.07  # v1.13 (entfallen)
            await self.refresh_result()  # v1.07  # v1.13
            await self.timeline.refresh()  # v1.07

    def refresh_all(self):  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13
        self.timeline.refresh()  # v1.00

    def ensure_values(self):  # v1.00
        while len(self.pattern.channel_defs) < self.pattern.channels:  # v1.00
            self.pattern.channel_defs.append(Channel())  # v1.00
        del self.pattern.channel_defs[self.pattern.channels:]  # v1.00
        for s in self.pattern.steps:  # v1.00
            s.values = (s.values + [''] * self.pattern.channels)[:self.pattern.channels]  # v1.00

    def set_channels(self, v):  # v1.00
        self.pattern.channels = self.integer(v, 1, 255, self.pattern.channels)  # v1.00
        self.ensure_values()  # v1.00
        self.refresh_all()  # v1.00

    def cancel_channel_timer(self):  # v1.13
        task=getattr(self,'_channel_task',None)  # v1.13
        if task is not None and task is not asyncio.current_task():task.cancel()  # v1.13
        self._channel_task=None  # v1.13

    def channel_number_pointer(self,event=None):  # v1.13
        self._channel_edit_kind='mouse'  # v1.13

    async def channel_number_key(self,event):  # v1.13
        key=event.args.get('key','')  # v1.13
        self.cancel_channel_timer()  # v1.13
        self._channel_edit_kind='keyboard'  # v1.13
        if key=='Enter':await self.apply_channel_number()  # v1.13

    def channel_number_changed(self,event):  # v1.13
        if not getattr(self,'_applying_channel_number',False) and getattr(self,'_channel_edit_kind','keyboard')=='mouse':  # v1.13
            self.schedule_channel_number()  # v1.13

    def schedule_channel_number(self):  # v1.13
        self.cancel_channel_timer()  # v1.13
        async def later():  # v1.13
            try:  # v1.13
                await asyncio.sleep(2)  # v1.13
                await self.apply_channel_number()  # v1.13
            except asyncio.CancelledError:pass  # v1.13
        self._channel_task=background_tasks.create(later(),name='Timeline-Kanalzahl übernehmen')  # v1.13

    async def channel_number_blur(self,event=None):  # v1.13
        if getattr(self,'_channel_edit_kind','keyboard')=='mouse':  # v1.13
            if getattr(self,'_channel_task',None) is None:self.schedule_channel_number()  # v1.13
        else:await self.apply_channel_number()  # v1.13

    def populated_removed_channels(self,value):  # v1.13
        rows=[]  # v1.13
        for index in range(value,self.pattern.channels):  # v1.13
            has_values=any(index<len(step.values) and str(step.values[index] if step.values[index] is not None else '').strip() for step in self.pattern.steps)  # v1.13
            has_definition=index<len(self.pattern.channel_defs) and self.pattern.channel_defs[index]!=Channel()  # v1.13
            if has_values or has_definition:rows.append(index+1)  # v1.13
        return rows  # v1.13

    async def confirm_channel_reduction(self,value,rows):  # v1.13
        with self.root,ui.dialog() as dialog,ui.card().classes('w-full max-w-lg'):  # v1.13
            ui.label(tr('Kanalanzahl reduzieren?')).classes('text-lg font-bold')  # v1.13
            ui.label(tr('Die Kanalanzahl wird von {old} auf {new} reduziert. Die Zeilen {first} bis {last} werden entfernt. Davon sind {count} Zeilen nicht leer.',old=self.pattern.channels,new=value,first=value+1,last=self.pattern.channels,count=len(rows)))  # v1.13
            ui.label(tr('Alle Werte, Bezeichnungen und Farben dieser Zeilen gehen verloren. Möchtest du die Kanalanzahl trotzdem reduzieren?'))  # v1.13
            with ui.row().classes('justify-end w-full'):  # v1.13
                if self.duplicate_callback is not None:  # v1.13
                    ui.button(tr('Duplizieren und reduzieren'),on_click=lambda:dialog.submit('duplicate')).props('outline no-caps')  # v1.13
                ui.button(tr('Trotzdem reduzieren'),on_click=lambda:dialog.submit(True)).props('color=negative no-caps')  # v1.13
                ui.button(tr('Abbrechen'),on_click=lambda:dialog.submit(False)).props('flat no-caps')  # v1.13
        try:return await dialog  # v1.13
        finally:dialog.delete()  # v1.13

    async def apply_channel_number(self):  # v1.13
        if getattr(self,'_channel_confirmation_pending',False):return  # v1.13
        self.cancel_channel_timer()  # v1.13
        if self.root.is_deleted:return  # v1.13
        value=self.integer(self.channel_input.value,1,255,self.pattern.channels)  # v1.13
        if value==self.pattern.channels:  # v1.13
            self._applying_channel_number=True  # v1.13
            try:self.channel_input.set_value(value)  # v1.13
            finally:self._applying_channel_number=False  # v1.13
            return  # v1.13
        removed=self.populated_removed_channels(value)  # v1.13
        if removed:  # v1.13
            self._channel_confirmation_pending=True  # v1.13
            previous=self.pattern.channels  # v1.13
            try:  # v1.13
                choice=await self.confirm_channel_reduction(value,removed)  # v1.13
                accepted=choice is True  # v1.13
                if choice=='duplicate' and self.duplicate_callback is not None:  # v1.13
                    accepted=bool(await self.duplicate_callback())  # v1.13
            finally:self._channel_confirmation_pending=False  # v1.13
            if self.root.is_deleted:return  # v1.13
            if self.pattern.channels!=previous or self.integer(self.channel_input.value,1,255,previous)!=value:return  # v1.13
            if not accepted:  # v1.13
                self._applying_channel_number=True  # v1.13
                try:self.channel_input.set_value(previous)  # v1.13
                finally:self._applying_channel_number=False  # v1.13
                self._channel_edit_kind='keyboard'  # v1.13
                return  # v1.13
        async with busy(self):  # v1.13
            if self.root.is_deleted:return  # v1.13
            if self.integer(self.channel_input.value,1,255,self.pattern.channels)!=value:return  # v1.13
            self._applying_channel_number=True  # v1.13
            try:  # v1.13
                self.channel_input.set_value(value)  # v1.13
                self.changed(lambda e:self.set_channels(e.value))(SimpleNamespace(value=value))  # v1.13
            finally:self._applying_channel_number=False  # v1.13
        self._channel_edit_kind='keyboard'  # v1.13

    def set_fade(self, v):  # v1.00
        self.pattern.fade = bool(v)  # v1.00
        if not self.pattern.fade:  # v1.00
            self.pattern.from_current = self.pattern.ease = False  # v1.00
        self.flags.refresh()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13
        self.timeline.refresh()  # v1.00

    def set_transition_option(self,attribute,value):  # v1.13
        setattr(self.pattern,attribute,bool(value))  # v1.13
        if value:self.pattern.fade=True  # v1.13: Unteroptionen schalten ihren benötigten weichen Übergang mit ein.
        self.flags.refresh()  # v1.13
        self.refresh_result()  # v1.13
        self.timeline.refresh()  # v1.13

    def visual_level(self, raw):  # v1.00
        """Normalize a pattern cell to 0..1 using the selected bits-per-value."""  # v1.00
        value = self.pattern_cell_value(raw)  # v1.00
        maximum = max(1, (1 << self.pattern.bits) - 1)  # v1.00
        return max(0.0, min(1.0, value / maximum))  # v1.00

    def rgba(self, hex_color, alpha):  # v1.00
        color = self.normalize_hex(hex_color)  # v1.00
        r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))  # v1.00
        # return f'rgba({r},{g},{b},{alpha:.3f})'  # v1.00  # v1.11 (entfallen)
        return f'rgba({r},{g},{b},var(--tl-alpha-{round(alpha * 1000)},{alpha:.3f}))'  # v1.11

    def is_sequence_start(self, index):  # v1.00
        return index == 0 or self.parse_goto_token(self.pattern.steps[index].goto)['start']  # v1.00

    def channel_number_group(self, channel_index):  # v1.08
#         """Drei Zeilen je LED; der Startkanal bestimmt nur die Buchstabenfolge."""  # v1.08  # v1.09 (entfallen)
#         if self.pattern.hsv or self.pattern.channels < 3:return None  # v1.08  # v1.09 (entfallen)
        """Erste LED nur mit verbleibenden Kanälen, danach vollständige RGB-Gruppen."""  # v1.09
        if self.pattern.hsv:return None  # v1.09
#         physical=(int(self.pattern.start)+channel_index)//3  # v1.08 (entfallen)
#         physical=channel_index//3  # v1.08  # v1.09 (entfallen)
        physical=(int(self.pattern.start)+channel_index)//3  # v1.09
#         first=max(0,physical*3-int(self.pattern.start))  # v1.08 (entfallen)
#         first=physical*3  # v1.08  # v1.09 (entfallen)
        first=max(0,physical*3-int(self.pattern.start))  # v1.09
#         end=min(self.pattern.channels,(physical+1)*3-int(self.pattern.start))  # v1.08 (entfallen)
#         end=min(self.pattern.channels,first+3)  # v1.08  # v1.09 (entfallen)
        end=min(self.pattern.channels,(physical+1)*3-int(self.pattern.start))  # v1.09
        letters=tuple(('R','G','B')[(int(self.pattern.start)+ch)%3] for ch in range(first,end))  # v1.08
        return physical+1,first,end,letters  # v1.08

    def rgb_group(self, channel_index):  # v1.00
        """Return (R,G,B) channel indexes only for complete WS2811 groups."""  # v1.00
        physical = (int(self.pattern.start) + channel_index) // 3  # v1.00
        first = 3 * physical - int(self.pattern.start)  # v1.00
        indices = (first, first + 1, first + 2)  # v1.00
        if first < 0 or indices[-1] >= self.pattern.channels:  # v1.00
            return None  # v1.00
        return indices  # v1.00

    def rgb_at(self, group, step_index):  # v1.00
        step = self.pattern.steps[step_index]  # v1.00
        return tuple((round(255 * self.visual_level(step.values[c] if c < len(step.values) else '')) for c in group))  # v1.00

    def rgb_visual_group(self, channel_index):  # v1.08
#         first=(channel_index//3)*3  # v1.08  # v1.09 (entfallen)
#         return (first,first+1,first+2) if first+2<self.pattern.channels else None  # v1.08  # v1.09 (entfallen)
        return self.rgb_group(channel_index)  # v1.09

    def rgb_color_group(self, channel_index):  # v1.08
        group=self.rgb_visual_group(channel_index)  # v1.08
        return tuple(sorted(group,key=lambda ch:(int(self.pattern.start)+ch)%3)) if group else None  # v1.08

    def rgb_visual_at(self, group, step_index):  # v1.08
#         ordered=sorted(group,key=lambda ch:(int(self.pattern.start)+ch)%3)  # v1.08 (entfallen)
        ordered=self.rgb_color_group(group[0])  # v1.08
        return self.rgb_at(ordered,step_index)  # v1.08

    def rgb_fill(self, channel_index, step_index):  # v1.00
        """Actual RGB mixture for each full group, with linear color interpolation for fades."""  # v1.00
        group = self.rgb_visual_group(channel_index)  # v1.08
        if group is None:  # v1.00
            return None  # v1.00
        end = self.rgb_visual_at(group, step_index)  # v1.08
        begin = (0, 0, 0) if self.is_sequence_start(step_index) else self.rgb_visual_at(group, step_index - 1)  # v1.08

        def rgb(c):  # v1.00
            return f'rgb({c[0]},{c[1]},{c[2]})'  # v1.00
        if self.pattern.fade:  # v1.00
            return f'linear-gradient(90deg,{rgb(begin)} 0%,{rgb(end)} 100%)'  # v1.00
        return rgb(end)  # v1.00

    def hsv_values(self, channel, step):  # v1.04
        group=self.rgb_group(channel)  # v1.04
        if group is None:return None  # v1.04
        return tuple(round(255*self.visual_level(self.pattern.steps[step].values[c])) for c in group)  # v1.04

    def hsv_visual_html(self, channel, step):  # v1.05
        group=self.rgb_group(channel)  # v1.05
        if group is None or channel!=group[0]:return ''  # v1.05
        values=self.hsv_values(channel,step)  # v1.05
        previous=(0,0,0) if self.is_sequence_start(step) else self.hsv_values(channel,step-1)  # v1.05
        def rgb(hsv):  # v1.05
            return 'rgb('+','.join(str(round(255*c)) for c in colorsys.hsv_to_rgb(*(v/255 for v in hsv)))+')'  # v1.05
        label=f'H {values[0]} · S {values[1]} · V {values[2]}'  # v1.05
        end=rgb(values);begin=rgb(previous)  # v1.05
        current=self.visual_level(self.pattern.steps[step].values[group[2]])  # v1.05
        prior=0.0 if self.is_sequence_start(step) else self.visual_level(self.pattern.steps[step-1].values[group[2]])  # v1.05
        y1=100-current*100;y0=100-(prior if self.pattern.fade else current)*100  # v1.05
        background=f'linear-gradient(90deg,{begin} 0%,{end} 100%)' if self.pattern.fade else end  # v1.05
        # main=f'<div class="pattern-fill" style="background:{background};opacity:.504;clip-path:polygon(0 {y0:.2f}%,100% {y1:.2f}%,100% 100%,0 100%)"></div>'  # v1.05  # v1.11 (entfallen)
        main=f'<div class="pattern-fill" style="background:{background};opacity:var(--tl-main-opacity,.504);clip-path:polygon(0 {y0:.2f}%,100% {y1:.2f}%,100% 100%,0 100%)"></div>'  # v1.05  # v1.11
        possible=''  # v1.05
        if self.pattern.fade and self.pattern.from_current and self.is_sequence_start(step):  # v1.05
            possible='<div class="pattern-fill x-possible" style="background:#808080;opacity:.46;clip-path:polygon(0 0,100% 100%,0 100%)"></div>'  # v1.05
        return f'<div class="pattern-visual rgb-shared-visual" title="{label}">{possible}{main}</div>'  # v1.05

    def pattern_visual_html(self, channel_index, step_index):  # v1.00
        """First browser renderer: Pattern=step, APattern=linear ramp,
    XPattern=linear ramp plus the symbolic 100→0 wedge at sequence starts.
    """
        if not self.pattern.graphic or channel_index >= len(self.pattern.channel_defs):  # v1.00
            return ''  # v1.00
        if self.pattern.hsv:  # v1.04
            return self.hsv_visual_html(channel_index,step_index)  # v1.04
#         group = self.rgb_group(channel_index) if self.pattern.rgb_together and (not self.pattern.hsv) else None  # v1.08 (entfallen)
#         group = self.rgb_visual_group(channel_index) if self.pattern.rgb_together and (not self.pattern.hsv) else None  # v1.08  # v1.09 (entfallen)
        group = self.shared_rgb_group(channel_index)  # v1.09
        base = self.pattern.channel_defs[channel_index].background  # v1.00
        if not group and self.pattern.channels>=3 and self.normalize_hex(base)=='#FFFFFF':  # v1.08
            base=CHANNEL_COLOR_PRESETS[(int(self.pattern.start)+channel_index)%3][1]  # v1.08
        if group and channel_index != group[0]:  # v1.00
            return ''  # v1.00
        if group:  # v1.00
            current = max((self.visual_level(self.pattern.steps[step_index].values[c]) for c in group))  # v1.00
            previous = 0.0 if self.is_sequence_start(step_index) else max((self.visual_level(self.pattern.steps[step_index - 1].values[c]) for c in group))  # v1.00
            mixed = self.rgb_fill(channel_index, step_index)  # v1.00
            main_bg = mixed  # v1.00
        else:  # v1.00
            if self.normalize_hex(base) == '#FFFFFF':  # v1.00
                return ''  # v1.00
            current = self.visual_level(self.pattern.steps[step_index].values[channel_index])  # v1.00
            previous = 0.0  # v1.00
            if step_index > 0 and (not self.is_sequence_start(step_index)):  # v1.00
                previous = self.visual_level(self.pattern.steps[step_index - 1].values[channel_index])  # v1.00
            main_bg = self.rgba(base, 0.504 if self.pattern.fade else 0.378)  # v1.00
        if not self.pattern.fade:  # v1.00
            y = 100 - current * 100  # v1.00
            # main = f'<div class="pattern-fill" style="background:{main_bg};opacity:{(0.378 if group else 1)};clip-path:polygon(0 {y:.2f}%,100% {y:.2f}%,100% 100%,0 100%)"></div>'  # v1.00  # v1.11 (entfallen)
            main = f'<div class="pattern-fill" style="background:{main_bg};opacity:{("var(--tl-main-opacity,.378)" if group else 1)};clip-path:polygon(0 {y:.2f}%,100% {y:.2f}%,100% 100%,0 100%)"></div>'  # v1.00  # v1.11
        else:  # v1.00
            y0 = 100 - previous * 100  # v1.00
            y1 = 100 - current * 100  # v1.00
            # main = f'<div class="pattern-fill" style="background:{main_bg};opacity:{(0.504 if group else 1)};clip-path:polygon(0 {y0:.2f}%,100% {y1:.2f}%,100% 100%,0 100%)"></div>'  # v1.00  # v1.11 (entfallen)
            main = f'<div class="pattern-fill" style="background:{main_bg};opacity:{("var(--tl-main-opacity,.504)" if group else 1)};clip-path:polygon(0 {y0:.2f}%,100% {y1:.2f}%,100% 100%,0 100%)"></div>'  # v1.00  # v1.11
        possible = ''  # v1.00
        if self.pattern.from_current and self.is_sequence_start(step_index):  # v1.00
            # possible = f'<div class="pattern-fill x-possible" style="background:{(main_bg if group else self.rgba(base, 0.23))};opacity:{(0.23 if group else 1)};clip-path:polygon(0 0,100% 100%,0 100%)"></div>'  # v1.00  # v1.11 (entfallen)
            possible = f'<div class="pattern-fill x-possible" style="background:{(main_bg if group else self.rgba(base, 0.23))};opacity:{("var(--tl-possible-opacity,.23)" if group else 1)};clip-path:polygon(0 0,100% 100%,0 100%)"></div>'  # v1.00  # v1.11
        return f"""<div class="pattern-visual{(' rgb-shared-visual' if group else '')}">{possible}{main}</div>"""  # v1.00

    def focus_cell_below(self, kind, row_index, col_index=None):  # v1.00
        """Move focus one visual row down after Enter; no-op at the bottom."""  # v1.00
        if kind == 'goto':  # v1.00
            ui.run_javascript('setTimeout(() => { const el=document.querySelector(\'[data-designation="0"] input\'); if(el){el.focus();el.select();}}, 0)')  # v1.00
        elif kind == 'value' and col_index is not None:  # v1.00
            nxt = row_index + 1  # v1.00
            ui.run_javascript(f'''setTimeout(() => {{ const el=document.querySelector('[data-cell=\\"{nxt}-{col_index}\\"] input'); if(el){{el.focus();el.select();}}}}, 0)''')  # v1.00

    def activation_issues(self):  # v1.08
        p=self.pattern  # v1.08
        times=[p.activation_timeout] if p.goto_mode in {GotoActivation.COUNTER,GotoActivation.RAND_BUTTON} else ([p.min_time,p.max_time] if p.goto_mode in {GotoActivation.RANDOM_TIME,GotoActivation.RANDOM_COUNT,GotoActivation.RANDOM_PINGPONG} else [])  # v1.08
        return [tr('Ungültige Aktivierungszeit. Erlaubt sind 0 bis 1048560 ms, z. B. 30 Sek oder 2 Min.')] if any(normalize_time(value) is None for value in times) else []  # v1.08

    def activation_flags_list(self):  # v1.08
        return [name for name in FLAG_ORDER if re.search(r'\b'+name+r'\b',self.pattern.activation_flags)]  # v1.08

    def toggle_activation_flag(self, name, enabled):  # v1.08
        flags=[part.strip() for part in self.pattern.activation_flags.split('|') if part.strip() not in ('','0','CM_NORMAL',name)]  # v1.08
        if enabled:flags.append(name)  # v1.08
        self.pattern.activation_flags=' | '.join(flags) or 'CM_NORMAL'  # v1.08
        self.goto_panel.refresh()  # v1.08
        # self.result.refresh()  # v1.08  # v1.13 (entfallen)
        self.refresh_result()  # v1.08  # v1.13

    def start_point_count(self):  # v1.08
        return 1+sum(bool(self.parse_goto_token(step.goto)['start']) for i,step in enumerate(self.pattern.steps[:self.used_step_count()]) if i>0)  # v1.08

    def transfer_text(self):  # v1.08
        p=self.pattern  # v1.08
        issues=self.activation_issues()  # v1.08
        if issues:return None,issues[0]  # v1.08
        text=re.sub(r'^(\w+?\d*)\(0,',r'\1(LED,',self.result_text().split(' //')[0])  # v1.08
        options=dict(ignore_zero=p.ignore_zero,flags=self.activation_flags_list(),timeout=p.activation_timeout,min_time=p.min_time,max_time=p.max_time)  # v1.08
        lines=activation_lines(p.goto_mode.value,self.start_point_count(),**options)  # v1.08
        # Unbekannte importierte Flag-Ausdrücke auch in der Vorschau erhalten.  # v1.08
        known=' | '.join(self.activation_flags_list()) or 'CM_NORMAL'  # v1.08
        raw=p.activation_flags.strip()  # v1.08
        if raw and raw not in ('0','CM_NORMAL') and p.goto_mode in {GotoActivation.COUNTER,GotoActivation.RAND_BUTTON}:  # v1.08
            lines=[line.replace(known,raw) for line in lines]  # v1.08
        return '\n'.join(lines+[mark_pattern_placeholders(text)]),''  # v1.08

    def transfer_columns(self):  # v1.08
        p=self.pattern  # v1.08
        return generator_columns(p.goto_mode.value,self.start_point_count(),p.channels,int(p.start),ignore_zero=p.ignore_zero)  # v1.08

    def activation_time_field(self,label,attr):  # v1.08
        # entry=ui.input(tr(label),value=str(getattr(self.pattern,attr)),on_change=self.changed(lambda e:(setattr(self.pattern,attr,str(e.value or '').strip()),self.result.refresh())),validation=lambda value:None if normalize_time(value) is not None else tr('Ungültige Aktivierungszeit. Erlaubt sind 0 bis 1048560 ms, z. B. 30 Sek oder 2 Min.')).props('outlined dense').classes('w-full field')  # v1.08  # v1.13 (entfallen)
        entry=ui.input(tr(label),value=str(getattr(self.pattern,attr)),on_change=self.changed(lambda e:(setattr(self.pattern,attr,str(e.value or '').strip()),self.refresh_result())),validation=lambda value:None if normalize_time(value) is not None else tr('Ungültige Aktivierungszeit. Erlaubt sind 0 bis 1048560 ms, z. B. 30 Sek oder 2 Min.')).props('outlined dense').classes('w-full field')  # v1.08  # v1.13
        return entry  # v1.08

    def set_goto(self, label):  # v1.00
        was_off=self.pattern.goto_mode==GotoActivation.NONE  # v1.13
        self.pattern.goto_mode = GOTOS[label]  # v1.00
        if self.pattern.goto_mode not in {GotoActivation.BUTTONS, GotoActivation.ONE_TIME, GotoActivation.BINARY}:  # v1.00
            self.pattern.ignore_zero = False  # v1.00
        self.goto_panel.refresh()  # v1.00
        # self.timeline.refresh()  # v1.00  # v1.13 (entfallen)
        if was_off!=(self.pattern.goto_mode==GotoActivation.NONE):  # v1.13
            self.timeline.refresh()  # v1.13
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13

    def set_step(self, si, ch, v):  # v1.00
        self.ensure_values()  # v1.00
        self.pattern.steps[si].values[ch] = str(v if v is not None else '').strip()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13

    def set_summary_open(self,kind,opened):  # v1.16
        if kind=='pattern':self.pattern_expanded['value']=opened  # v1.16
        if not opened:return  # v1.16
        other=getattr(self,'description_expansion' if kind=='pattern' else 'pattern_expansion',None)  # v1.16
        if other is not None and not other.is_deleted and other.value:other.set_value(False)  # v1.16

    @ui.refreshable  # v1.00
    def result(self):  # v1.00
        previous_content=getattr(self,'pattern_content',None)  # v1.16
        if previous_content is not None and not previous_content.is_deleted:previous_content.delete()  # v1.16
        self.commit()  # v1.00
        with ui.column().classes('result gap-0'):  # v1.00
#             expansion = ui.expansion('Erzeugtes MobaLedLib Pattern', icon='code', value=self.pattern_expanded['value'], on_value_change=lambda e: self.pattern_expanded.__setitem__('value', bool(e.value))).classes('w-full')  # v1.08  # v1.08 (entfallen)
#             with ui.row().classes('w-full items-start gap-3'):  # v1.08  # v1.08 (entfallen)
#                 expansion = ui.expansion('Erzeugtes MobaLedLib Pattern', icon='code', value=self.pattern_expanded['value'], on_value_change=lambda e: self.pattern_expanded.__setitem__('value', bool(e.value))).classes('pattern-heading').style('flex:0 1 540px;min-width:0;max-width:100%;margin-top:0')  # v1.08  # v1.08 (entfallen)
#                 self.control_bar()  # v1.08  # v1.08 (entfallen)
            with ui.element('div').classes('pattern-heading-layout'):  # v1.08
                expansion = ui.expansion('Erzeugtes MobaLedLib Pattern', icon='code', value=self.pattern_expanded['value'], on_value_change=lambda e:self.set_summary_open('pattern',bool(e.value))).classes('pattern-heading')  # v1.16
                self.pattern_expansion=expansion  # v1.16
                if self.description_renderer is None:self.control_bar()  # v1.13
            goto_errors=self.goto_errors()+self.activation_issues()  # v1.08
            for message in goto_errors:ui.label(message).classes('text-red-8 text-sm px-2')  # v1.08
            issues = self.duration_issues()  # v1.00
            if issues:  # v1.00
                ui.label(tr('⚠ {count} Zeitfehler: Bitte rot markierte Felder korrigieren.',count=len(issues))).classes('text-red-8 text-sm px-2')  # v1.00
            with expansion,ui.column().classes('timeline-pattern-content w-full min-w-0 gap-2') as self.pattern_content:  # v1.16
#                 with ui.row().classes('w-full items-center no-wrap'):  # v1.08  # v1.08 (entfallen)
#                     ui.code(self.transfer_text()[0] or '').classes('grow text-sm')  # v1.08  # v1.08 (entfallen)
#                     ui.button(icon='content_copy', on_click=lambda: ui.run_javascript(f'navigator.clipboard.writeText({self.transfer_text()[0]!r})')).props('flat dense' + (' disable' if issues or goto_errors else '')).tooltip('Ergebnis kopieren' if not issues else 'Zeitfehler zuerst korrigieren')  # v1.08  # v1.08 (entfallen)
                code=ui.code(self.transfer_text()[0] or '',language='cpp').classes('timeline-pattern-code w-full min-w-0 text-sm')  # v1.16
                code.markdown.style('overflow:visible;height:auto').classes('w-full min-w-0')  # v1.16
                code.copy_button.set_enabled(not (issues or goto_errors))  # v1.08
            with self.pattern_content:  # v1.16
                columns=self.transfer_columns()  # v1.08
                ui.label('LEDs: '+columns['LEDs']+' · InCnt: '+columns['InCnt']+' · Loc InCh: '+columns['LocInCh']).classes('text-caption')  # v1.08
#             ui.label(tr('Datenbytes (vorläufig): {count}',count=self.flash())).classes('flash').style('padding-left: 10px; margin-top: 3px')  # v1.08  # v1.08 (entfallen)
            parts=self.flash_parts()  # v1.08
            total=parts['fix']+parts['timer']+parts['data']  # v1.08
            with ui.row().classes('flash items-baseline gap-2').style('padding-left: 10px; margin-top: 3px'):  # v1.08
                ui.label(tr('Flash-Bedarf: {total} Bytes',total=total)).classes('text-weight-bold'+(' text-red-8' if total>=self.FLASH_WARN_BYTES else '')).tooltip(tr('Speicher im Arduino für dieses Muster. Weniger Zeiten, weniger Helligkeitsstufen oder weniger Spalten sparen Speicher.'))  # v1.08
                detail=tr('{fix} fest + {timer} für {times} Zeiten + {data} Pattern-Daten',fix=parts['fix'],timer=parts['timer'],times=parts['timer']//2,data=parts['data'])  # v1.08
#                 if parts['goto']:detail+=' '+tr('(zusätzlich {goto} Goto-Bytes, in Excel nicht mitgezählt)',goto=parts['goto'])  # v1.08  # v1.08 (entfallen)
                if parts['goto']:detail+=' '+tr('(zusätzlich {goto} Goto-Bytes)',goto=parts['goto'])  # v1.08
                ui.label(detail).classes('text-grey-7 text-xs')  # v1.08

        self.pattern_content.bind_visibility_from(expansion,'value')  # v1.16
        content_target=getattr(self,'summary_content',None)  # v1.16
        if content_target is not None and not content_target.is_deleted:self.pattern_content.move(content_target)  # v1.16

    @ui.refreshable  # v1.00
    def flags(self):  # v1.00
        ui.checkbox('Weicher Übergang', value=self.pattern.fade, on_change=self.changed(lambda e: self.set_fade(e.value))).classes('flag')  # v1.00
        state = 'flag child' + ('' if self.pattern.fade else ' dim')  # v1.00
        # ui.checkbox('Vom aktuellen Wert beginnen', value=self.pattern.from_current, on_change=self.changed(lambda e: (setattr(self.pattern, 'from_current', bool(e.value)), self.result.refresh(), self.timeline.refresh()))).props('disable' if not self.pattern.fade else '').classes(state)  # v1.00  # v1.13 (entfallen)
#         ui.checkbox('Vom aktuellen Wert beginnen', value=self.pattern.from_current, on_change=self.changed(lambda e: (setattr(self.pattern, 'from_current', bool(e.value)), self.refresh_result(), self.timeline.refresh()))).props('disable' if not self.pattern.fade else '').classes(state)  # v1.00  # v1.13  # v1.13 (entfallen)
        ui.checkbox('Vom aktuellen Wert beginnen',value=self.pattern.from_current,on_change=self.changed(lambda e:self.set_transition_option('from_current',e.value))).classes(state)  # v1.13
        # ui.checkbox('Sanft beschleunigen und abbremsen', value=self.pattern.ease, on_change=self.changed(lambda e: (setattr(self.pattern, 'ease', bool(e.value)), self.result.refresh()))).props('disable' if not self.pattern.fade else '').classes(state).tooltip('Beginnt langsam, wird in der Mitte schneller und läuft am Ende weich aus.')  # v1.00  # v1.13 (entfallen)
#         ui.checkbox('Sanft beschleunigen und abbremsen', value=self.pattern.ease, on_change=self.changed(lambda e: (setattr(self.pattern, 'ease', bool(e.value)), self.refresh_result()))).props('disable' if not self.pattern.fade else '').classes(state).tooltip('Beginnt langsam, wird in der Mitte schneller und läuft am Ende weich aus.')  # v1.00  # v1.13  # v1.13 (entfallen)
        ui.checkbox('Sanft beschleunigen und abbremsen',value=self.pattern.ease,on_change=self.changed(lambda e:self.set_transition_option('ease',e.value))).classes(state).tooltip('Beginnt langsam, wird in der Mitte schneller und läuft am Ende weich aus.')  # v1.13
#         ui.checkbox('¼ Geschwindigkeit', value=self.pattern.slow, on_change=self.changed(lambda e: (setattr(self.pattern, 'slow', bool(e.value)), self.result.refresh()))).classes('flag')  # v1.00  # v1.11 (entfallen)
        # ui.checkbox('Schaltzustand umkehren', value=self.pattern.invert, on_change=self.changed(lambda e: (setattr(self.pattern, 'invert', bool(e.value)), self.result.refresh()))).classes('flag').tooltip('Kehrt die Wirkung des Steuereingangs um: Aus wird zu Ein und Ein wird zu Aus.')  # v1.00  # v1.13 (entfallen)
        ui.checkbox('Schaltzustand umkehren', value=self.pattern.invert, on_change=self.changed(lambda e: (setattr(self.pattern, 'invert', bool(e.value)), self.refresh_result()))).classes('flag').tooltip('Kehrt die Wirkung des Steuereingangs um: Aus wird zu Ein und Ein wird zu Aus.')  # v1.00  # v1.13
        # ui.checkbox('Abschaltung blockieren', value=self.pattern.no_off, on_change=self.changed(lambda e: (setattr(self.pattern, 'no_off', bool(e.value)), self.result.refresh()))).classes('flag')  # v1.00  # v1.13 (entfallen)
        ui.checkbox('Abschaltung blockieren', value=self.pattern.no_off, on_change=self.changed(lambda e: (setattr(self.pattern, 'no_off', bool(e.value)), self.refresh_result()))).classes('flag')  # v1.00  # v1.13

    def goto_selector(self,label):  # v1.13
        selector=ui.select({key:tr('Keine Startpunkte' if mode==GotoActivation.NONE else key) for key,mode in GOTOS.items()},value=label,label=tr('Startpunkte aktivieren'),on_change=self.changed(lambda e:self.set_goto(e.value))).props('popup-content-class="tl-settings-options tl-goto-options" outlined dense').classes('w-full field').tooltip(tr(GOTO_HELP[label]))  # v1.13
        descriptions=[tr(GOTO_HELP[key]) for key in GOTOS]  # v1.13: NiceGUI-Indizes und gespeicherte Schlüssel unverändert lassen.
        selector.add_slot('option', '''
            <q-item v-bind="props.itemProps">
                <q-item-section><q-item-label><strong style="font-weight:700!important;text-transform:none!important">{{ props.opt.label }}</strong></q-item-label></q-item-section>
                <q-item-section><q-item-label style="font-weight:400!important">{{ __DESCRIPTIONS__[props.opt.value] }}</q-item-label></q-item-section>
            </q-item>
        '''.replace('__DESCRIPTIONS__',json.dumps(descriptions,ensure_ascii=False)))  # v1.13
        return selector  # v1.13

    @ui.refreshable  # v1.00
    def goto_panel(self):  # v1.00
        label = next((k for k, v in GOTOS.items() if v == self.pattern.goto_mode))  # v1.00
#         ui.select(list(GOTOS), value=label, label='Startpunkte aktivieren', on_change=self.changed(lambda e: self.set_goto(e.value))).props('popup-content-class=tl-settings-options outlined dense').classes('w-full field').tooltip(GOTO_HELP[label])  # v1.00  # v1.13 (entfallen)
        self.goto_selector(label)  # v1.13
#         allow = self.pattern.goto_mode in {GotoActivation.BUTTONS, GotoActivation.ONE_TIME, GotoActivation.BINARY}  # v1.08  # v1.08 (entfallen)
#         ui.checkbox('Startpunkt 0 ignorieren', value=self.pattern.ignore_zero, on_change=self.changed(lambda e: (setattr(self.pattern, 'ignore_zero', bool(e.value)), self.result.refresh()))).props('disable' if not allow else '').classes('flag').tooltip('Nur für Taster, Einmal-Taster und Schalter.')  # v1.08  # v1.08 (entfallen)
#         if self.pattern.goto_mode in {GotoActivation.COUNTER,GotoActivation.RAND_BUTTON}:  # v1.08  # v1.08 (entfallen)
#             ui.input(tr('Zähler-Flags'),value=self.pattern.activation_flags,on_change=self.changed(lambda e:(setattr(self.pattern,'activation_flags',str(e.value or '').strip()),self.result.refresh()))).props('outlined dense').classes('w-full field').tooltip(tr('Optional, z. B. CF_ROTATE. Mehrere Flags mit | verbinden.'))  # v1.08  # v1.08 (entfallen)
#             ui.input(tr('Timeout'),value=self.pattern.activation_timeout,on_change=self.changed(lambda e:(setattr(self.pattern,'activation_timeout',str(e.value or '0').strip()),self.result.refresh()))).props('outlined dense').classes('w-full field').tooltip(tr('Zeit wie im Original, z. B. 5 Sec. 0 deaktiviert den Timeout.'))  # v1.08  # v1.08 (entfallen)
#         if self.pattern.goto_mode in {GotoActivation.RANDOM_TIME, GotoActivation.RANDOM_COUNT, GotoActivation.RANDOM_PINGPONG}:  # v1.08  # v1.08 (entfallen)
#             ui.label('Schaltzeiten').classes('subhead gap-before')  # v1.08  # v1.08 (entfallen)
#             ui.label('Für Zufallssprung, Zufallstakt und Zufallstakt-Pendel').classes('text-xs text-grey-7 -mt-1 mb-1')  # v1.08  # v1.08 (entfallen)
#             ui.number('Minimale Zeit (ms)', value=self.pattern.min_time, min=0, on_change=self.changed(lambda e: setattr(self.pattern, 'min_time', self.integer(e.value, 0, 1020000, 5000)))).props('outlined dense').classes('w-full field')  # v1.08  # v1.08 (entfallen)
#             ui.number('Maximale Zeit (ms)', value=self.pattern.max_time, min=0, on_change=self.changed(lambda e: setattr(self.pattern, 'max_time', self.integer(e.value, 0, 1020000, 120000)))).props('outlined dense').classes('w-full field')  # v1.08  # v1.08 (entfallen)
        p=self.pattern  # v1.08
        if p.goto_mode in {GotoActivation.BUTTONS,GotoActivation.ONE_TIME,GotoActivation.BINARY}:  # v1.08
            # ui.checkbox(tr('Startpunkt 0 ignorieren'),value=p.ignore_zero,on_change=self.changed(lambda e:(setattr(p,'ignore_zero',bool(e.value)),self.result.refresh()))).classes('flag')  # v1.08  # v1.13 (entfallen)
            ui.checkbox(tr('Startzustand überspringen'),value=p.ignore_zero,on_change=self.changed(lambda e:(setattr(p,'ignore_zero',bool(e.value)),self.refresh_result()))).classes('flag')  # v1.08  # v1.13  # v1.13
        if p.goto_mode in {GotoActivation.COUNTER,GotoActivation.RAND_BUTTON}:  # v1.08
            for label,flag in [('Startzustand überspringen','CF_SKIP0'),('Eingang invertieren','CF_INV_INPUT'),('Reset, wenn lange betätigt','CF_RESET_LONG'),('Am Ende wieder von vorne beginnen','CF_ROTATE'),('Auf- und Abzähler (Richtung am Ende umkehren)','CF_PINGPONG')]:  # v1.08  # v1.13
                ui.checkbox(tr(label),value=flag in self.activation_flags_list(),on_change=self.changed(lambda e,f=flag:self.toggle_activation_flag(f,bool(e.value)))).classes('flag w-full')  # v1.08
#             with ui.expansion(tr('Zähler-Flags')).classes('w-full'):  # v1.08  # v1.08 (entfallen)
#                 entry=ui.input(tr('Zähler-Flags'),value=p.activation_flags,on_change=self.changed(lambda e:(setattr(p,'activation_flags',str(e.value or '').strip()),self.result.refresh()))).props('outlined dense').classes('w-full')  # v1.08  # v1.08 (entfallen)
#                 entry.on('blur',lambda:self.goto_panel.refresh())  # v1.08  # v1.08 (entfallen)
#             self.activation_time_field('Abschaltzeit','activation_timeout')  # v1.08  # v1.08 (entfallen)
            self.activation_time_field('Abschaltzeit','activation_timeout').classes('goto-timeout')  # v1.08
        if p.goto_mode in {GotoActivation.RANDOM_TIME,GotoActivation.RANDOM_COUNT,GotoActivation.RANDOM_PINGPONG}:  # v1.08
            ui.label(tr('Schaltzeiten')).classes('subhead')  # v1.08
            self.activation_time_field('Minimale Zeit','min_time')  # v1.08
            self.activation_time_field('Maximale Zeit','max_time')  # v1.08
        if p.goto_mode==GotoActivation.NOTHING:  # v1.08
            ui.label(tr('Diese Zeile nutzt die Aktivierung der vorangegangenen Zeile.')).classes('text-sm')  # v1.08

    def goto_connector_html(self, step_count):  # v1.00
        """Orthogonal red return paths with rounded 8px corner, Rams-style."""  # v1.00
        if self.pattern.goto_mode == GotoActivation.NONE or not self.pattern.graphic or step_count <= 0:  # v1.00
            return ''  # v1.00
        target_map = {number: column for number, column in self.jump_targets()}  # v1.00
        cell_w = 66  # v1.00
        y = 111  # v1.00
        pieces = []  # v1.00
        level = 0  # v1.00
        for src, step in enumerate(self.pattern.steps[:step_count]):  # v1.00
            jump = self.parse_goto_token(step.goto)['jump']  # v1.00
            if jump is None or jump not in target_map:  # v1.00
                continue  # v1.00
            dst = target_map[jump]  # v1.00
            x_src = src * cell_w + cell_w / 2  # v1.00
            x_dst = dst * cell_w + cell_w / 2  # v1.00
            left = min(x_src, x_dst)  # v1.00
            width = max(10, abs(x_src - x_dst))  # v1.00
            top = y + 4 + level % 3 * 7  # v1.00
            level += 1  # v1.00
            direction = 'backward' if dst < src else 'forward'  # v1.00
            pieces.append(f'<div class="goto-connector {direction}" style="left:{left}px;top:{top}px;width:{width}px"></div>')  # v1.00
            if direction == 'backward':  # v1.00
                pieces.append(f'<div class="goto-arrow backward" style="left:{x_dst - 7}px;top:{top + 18}px"></div>')  # v1.00
            else:  # v1.00
                pieces.append(f'<div class="goto-arrow forward" style="left:{x_dst}px;top:{top + 18}px"></div>')  # v1.00
        return '<div class="goto-connectors">' + ''.join(pieces) + '</div>' if pieces else ''  # v1.00

    def insert_column(self, position):  # v1.00
        """Insert a new, genuinely blank timeline column without discarding any data."""  # v1.00
        if len(self.pattern.steps) >= 148:  # v1.00
            ui.notify(tr('Maximal 148 Spalten sind im Pattern-Dateiformat möglich.'), type='warning')  # v1.00
            return  # v1.00
        if not 0 <= position <= len(self.pattern.steps):  # v1.00
            return  # v1.00
        self.editor_history.checkpoint(self.editor_snapshot())  # v1.00
        self.pattern.steps.insert(position, Step(values=[''] * self.pattern.channels))  # v1.00
        self.history_controls.refresh()  # v1.00
        self.timeline.refresh()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13

    def restore_snapshot(self, snapshot):  # v1.00
        self.pattern.__dict__.clear()  # v1.00
        self.pattern.__dict__.update(deepcopy(snapshot.pattern.__dict__))  # v1.00
        self.timeline.refresh()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13
        self.history_controls.refresh()  # v1.00

    def undo_edit(self):  # v1.00
        previous = self.editor_history.undo(self.editor_snapshot())  # v1.00
        if previous is not None:  # v1.00
            self.restore_snapshot(previous)  # v1.00

    def redo_edit(self):  # v1.00
        next_state = self.editor_history.redo(self.editor_snapshot())  # v1.00
        if next_state is not None:  # v1.00
            self.restore_snapshot(next_state)  # v1.00

    @ui.refreshable  # v1.00
    def history_controls(self):  # v1.00
        with ui.row().classes('items-center gap-1'):  # v1.00
            ui.button(icon='undo', on_click=self.undo_edit).props('flat dense round' + ('' if self.editor_history.undo_stack else ' disable')).tooltip(tr('Rückgängig'))  # v1.02
            ui.button(icon='redo', on_click=self.redo_edit).props('flat dense round' + ('' if self.editor_history.redo_stack else ' disable')).tooltip(tr('Wiederholen'))  # v1.02

    async def confirm_delete_column(self, index):  # v1.00
        if len(self.pattern.steps) <= 1:  # v1.00
            ui.notify('Mindestens eine Timeline-Spalte muss erhalten bleiben.', type='warning')  # v1.00
            return  # v1.00
        impact = inspect_delete(self.pattern.steps, index, self.parse_goto_token)  # v1.00
        warnings = []  # v1.00
        if impact.has_start:  # v1.00
            warnings.append('Die Spalte enthält einen Sequenzstart.')  # v1.00
        if impact.has_end:  # v1.00
            warnings.append('Die Spalte enthält ein Sequenzende.')  # v1.00
        if impact.has_position:  # v1.00
            warnings.append(tr('Die Spalte enthält ein Sprungziel. {count} andere Sprünge verweisen darauf.',count=impact.incoming_jumps))  # v1.00
        if warnings:  # v1.00
            with ui.dialog() as dialog, ui.card().classes('w-96'):  # v1.00
                ui.label(tr('Spalte {number} löschen?',number=index+1)).classes('text-lg font-bold')  # v1.00
                for warning in warnings:  # v1.00
                    ui.label(warning)  # v1.00
                ui.label('Sprünge zu einem gelöschten Ziel werden entfernt. Andere Sprünge behalten ihr Ziel.')  # v1.00
                with ui.row().classes('justify-end w-full'):  # v1.00
                    ui.button('Abbrechen', on_click=lambda: dialog.submit(False)).props('flat no-caps')  # v1.00
                    ui.button('Spalte löschen', on_click=lambda: dialog.submit(True)).props('color=negative no-caps')  # v1.00
            if not await dialog:  # v1.00
                return  # v1.00
        self.editor_history.checkpoint(self.editor_snapshot())  # v1.00
        self.pattern.steps = delete_step(self.pattern.steps, index, self.parse_goto_token, self.goto_token, lambda: Step(values=[''] * self.pattern.channels), append_blank=False)  # v1.00
        self.timeline.refresh()  # v1.00
        # self.result.refresh()  # v1.00  # v1.13 (entfallen)
        self.refresh_result()  # v1.00  # v1.13
        self.history_controls.refresh()  # v1.00

    def column_context_menu(self, index):  # v1.00
        with ui.context_menu():  # v1.00
            with ui.menu_item(on_click=lambda i=index: self.insert_column(i)):  # v1.00
                self.menu_row('Spalte davor einfügen', '+')  # v1.00
            with ui.menu_item(on_click=lambda i=index: self.insert_column(i + 1)):  # v1.00
                self.menu_row('Spalte danach einfügen', '+')  # v1.00
            ui.separator()  # v1.00
            with ui.menu_item(on_click=lambda i=index: self.confirm_delete_column(i)):  # v1.00
                self.menu_row('Spalte löschen', '−')  # v1.00

    def write_cell_range(self, event):  # v1.16
        payload = event.args  # v1.16
        if not isinstance(payload, dict):  # v1.16
            return  # v1.16
        operation = payload.get("op")  # v1.16
        if operation == "undo":  # v1.16
            self.undo_edit()  # v1.16
            return  # v1.16
        if operation == "redo":  # v1.16
            self.redo_edit()  # v1.16
            return  # v1.16
        if operation == "too_big":  # v1.17
            ui.notify(tr("Der Bereich ist zu groß. Höchstens 50000 Zellen auf einmal."), type="warning")  # v1.17
            return  # v1.17
        items = payload.get("items")  # v1.16
        if not isinstance(items, list) or len(items) > 50000:  # v1.16
            return  # v1.16
        changes = {}  # v1.16
        for item in items:  # v1.16
            if not isinstance(item, list) or len(item) != 3:  # v1.16
                return  # v1.16
            row, col, value = item  # v1.16
            if type(row) is not int or type(col) is not int or not isinstance(value, str):  # v1.16
                return  # v1.16
            if not (0 <= row <= self.pattern.channels and 0 <= col < len(self.pattern.steps)):  # v1.16
                continue  # v1.16
            step = self.pattern.steps[col]  # v1.16
            value = value.strip()  # v1.16
            if row == 0:  # v1.16
                if re.fullmatch(r'\d+(?:[.,]\d+)?', value):  # v1.16
                    value += ' ms'  # v1.16
                value, error = self.normalize_duration_input(value)  # v1.16
                if error:  # v1.16
                    ui.notify(error, type='negative')  # v1.16
                    return  # v1.16
                previous = step.duration  # v1.16
            else:  # v1.16
                previous = step.values[row - 1] if row <= len(step.values) else ''  # v1.16
            if str(previous) != value:  # v1.16
                changes[row, col] = value  # v1.16
        if not changes:  # v1.16
            return  # v1.16
        self.editor_history.checkpoint(self.editor_snapshot())  # v1.16
        self.ensure_values()  # v1.16
        for (row, col), value in changes.items():  # v1.16
            step = self.pattern.steps[col]  # v1.16
            if row:  # v1.16
                step.values[row - 1] = value  # v1.16
            else:  # v1.16
                step.duration = value  # v1.16
        self.refresh_all()  # v1.16
        self.history_controls.refresh()  # v1.16

    @ui.refreshable  # v1.00
    def timeline(self):  # v1.00
        self.cell_visuals = {}  # v1.03
        self.commit()  # v1.00
        with ui.element('div').classes('timelinebox'):  # v1.00
            with ui.row().classes('timeline-tools items-center gap-1').style(f'min-width:{312 + 66 * len(self.pattern.steps)}px;border-top:1px solid var(--line)'):  # v1.00
                self.history_controls()  # v1.00
            with ui.element('div').classes('grid').style(f'min-width:{312 + 66 * len(self.pattern.steps)}px;grid-template-columns:82px 230px repeat({len(self.pattern.steps)},66px)'):  # v1.00
                ui.label('Dauer (ms)').classes('cell rowlabel duration-cell').style('grid-column:span 2')  # v1.00
                durations = self.effective_durations()  # v1.00
                duration_labels=self.inherited_duration_labels(durations)  # v1.16
                issues_by_col = {issue.column: issue.message for issue in self.duration_issues()}  # v1.00
                for i, s in enumerate(self.pattern.steps):  # v1.00
                    inherited = durations[i] if i < len(durations) and (not str(s.duration or '').strip()) else None  # v1.00
                    # placeholder = str(inherited) if inherited is not None else ''  # v1.16 (entfallen)
                    placeholder = duration_labels[i]  # v1.16
                    # field = ui.input(value=str(s.duration), placeholder=placeholder, on_change=self.changed(lambda e, j=i: (setattr(self.pattern.steps[j], 'duration', str(e.value or '').strip()), self.result.refresh()))).props('dense borderless').classes('cell duration-cell' + (' duration-invalid' if i in issues_by_col else ''))  # v1.00  # v1.13 (entfallen)
#                     field = ui.input(value=str(s.duration), placeholder=placeholder, on_change=self.changed(lambda e, j=i: (setattr(self.pattern.steps[j], 'duration', str(e.value or '').strip()), self.refresh_result()))).props('dense borderless').classes('cell duration-cell' + (' duration-invalid' if i in issues_by_col else ''))  # v1.00  # v1.13 (entfallen)
                    displayed=str(s.duration or '')  # v1.13
                    if re.fullmatch(r'\d+(?:[.,]\d+)?',displayed.strip()):displayed=displayed.strip()+' ms'  # v1.13
                    field=ui.input(value=displayed,placeholder=placeholder,on_change=self.changed(lambda e,j=i:self.set_duration_input(j,e.value)),validation=lambda value:self.normalize_duration_input(value)[1]).props(f'dense borderless data-mll-cell=0:{i}').classes('cell duration-cell'+(' duration-invalid' if i in issues_by_col else ''))  # v1.16
                    if inherited is not None:  # v1.00
                        field.style('--q-field-placeholder-color:#9aa3ab;color:#9aa3ab').props('input-class=text-grey-5')  # v1.00
#                     field.on('blur', lambda e: self.timeline.refresh())  # v1.00 # v1.13 (entfallen)
                    field.on('blur',lambda e,j=i,entry=field:self.finish_duration_input(j,entry))  # v1.13
                    field.on('keydown.enter',lambda e,j=i,entry=field:self.finish_duration_input(j,entry))  # v1.13
                    field.tooltip(issues_by_col.get(i, 'Zahl mit Einheit eingeben (ms, s, sek oder min), ohne Einheit gelten ms. Höchstens 17 Minuten. Leere Folgefelder wiederholen den Rhythmus.'))  # v1.14
                ui.element('div').classes('note-spacer')  # v1.00
                ui.label('Ein einmalig eingegebener Ablauf setzt sich automatisch im selben Rhythmus fort. Das spart Eingabearbeit und Flash-Speicher bei wiederkehrenden Takten.').classes('cell duration-note').style(f'grid-column:3 / span {len(self.pattern.steps)}')  # v1.00
                if self.pattern.goto_mode != GotoActivation.NONE:  # v1.00
                    ui.label('Startpunkte').classes('cell rowlabel goto-label').style('grid-column:span 2')  # v1.00
                    for i, s in enumerate(self.pattern.steps):  # v1.00
                        with ui.element('div').classes('cell goto-space') as goto_cell:  # v1.00
                            # ui.html(self.goto_visual_html(i) if self.pattern.graphic else f"""<div class="goto-raw">{s.goto or ''}</div>""", sanitize=False)  # v1.00  # v1.15 (entfallen)
                            ui.html(self.goto_visual_html(i) if self.pattern.graphic else f"""<div class="goto-raw">{html.escape(str(s.goto or ''))}</div>""", sanitize=False)  # v1.00  # v1.15
                            goto_input = ui.input(value=s.goto).props('dense borderless').classes('goto-editor')  # v1.00

                            def store_goto(j=i, field=goto_input):  # v1.00
                                token=str(field.value or '').strip().upper()  # v1.08
                                try:self.goto_value(token,j)  # v1.08
                                except ValueError as error:  # v1.08
                                    ui.notify(str(error),type='warning');return  # v1.08
#                                 self.pattern.steps[j].goto = str(field.value or '').strip().upper()  # v1.08 (entfallen)
                                changed=self.pattern.steps[j].goto!=token  # v1.08
                                self.pattern.steps[j].goto=token  # v1.08
                                # self.result.refresh()  # v1.00  # v1.13 (entfallen)
                                self.refresh_result()  # v1.00  # v1.13
                                return changed  # v1.08

                            def commit_goto_enter(e=None, j=i, field=goto_input):  # v1.00
#                                 store_goto(j, field)  # v1.08 (entfallen)
#                                 self.timeline.refresh()  # v1.08 (entfallen)
                                if store_goto(j, field):self.timeline.refresh()  # v1.08
                            goto_input.on('keydown.enter', commit_goto_enter)  # v1.00
                            goto_input.on('keydown.tab', commit_goto_enter)  # v1.00
#                             goto_input.on('blur', lambda e, j=i, field=goto_input: store_goto(j, field))  # v1.08  # v1.08 (entfallen)
                            goto_input.on('blur', commit_goto_enter)  # v1.08
                            goto_input.on('keydown.enter', lambda e, j=i: self.focus_cell_below('goto', j))  # v1.00
                            with goto_cell:  # v1.00
                                self.goto_context_menu(i)  # v1.00
                    if self.pattern.graphic:  # v1.08
                        arrows=self.goto_connections_svg()  # v1.08
                        if arrows:  # v1.08
                            ui.html(arrows,sanitize=False).classes('goto-connections').style('grid-column:1 / -1;pointer-events:none;overflow:hidden')  # v1.08
#                 ui.label('Kanal-Nr.').classes('cell head channel-head')  # v1.08 (entfallen)
#                 ui.label(tr('LED Nr.' if self.channel_number_group(0) else 'Kanal-Nr.')).classes('cell head channel-head')  # v1.08 (entfallen)
                ui.label(tr('LED Nr.')).classes('cell head channel-head')  # v1.08
                ui.label('Bezeichnung').classes('cell head channel-head')  # v1.00
                for i in range(len(self.pattern.steps)):  # v1.00
#                     with ui.element('div').classes('cell head channel-head').style('cursor:context-menu') as column_header:  # v1.00  # v1.11 (entfallen)
                    with ui.element('div').classes('cell head channel-head timeline-step-head').style(f'cursor:context-menu;--step-frame:{STEP_HEADER_COLORS[i % len(STEP_HEADER_COLORS)]}').props(f'data-step-index={i}') as column_header:  # v1.11
                        ui.label(str(i + 1))  # v1.00
                        with column_header:  # v1.00
                            self.column_context_menu(i)  # v1.00
                for ch in range(self.pattern.channels):  # v1.00
#                     hsv_label=('H','S','V')[(int(self.pattern.start)+ch)%3] if self.pattern.hsv else ''  # v1.08 (entfallen)
# #                     ui.label(f'{ch+1} {hsv_label}'.strip()).classes('cell data-cell').tooltip(tr({'H':'Farbton','S':'Sättigung','V':'Helligkeit'}.get(hsv_label,'Kanal-Nr.')))  # v1.08 (entfallen) (entfallen)
#                     number_group=self.channel_number_group(ch)  # v1.08 (entfallen)
#                     group_end=bool(number_group and ch==number_group[2]-1)  # v1.08 (entfallen)
#                     if number_group:  # v1.08 (entfallen)
#                         led,first,end,letters=number_group  # v1.08 (entfallen)
#                         if ch==first:  # v1.08 (entfallen)
#                             with ui.element('div').classes('cell led-channel-group led-group-end').style(f'grid-row:span {end-first};grid-template-rows:repeat({end-first},1fr)').props(f'data-led-number={led}'):  # v1.08 (entfallen)
#                                 ui.label(str(led)).classes('led-number').style(f'grid-row:span {end-first}').tooltip(f'LED {led}')  # v1.08 (entfallen)
#                                 for letter in letters:ui.label(letter).classes('rgb-letter')  # v1.08 (entfallen)
#                     else:  # v1.08 (entfallen)
#                         ui.label(f'{ch+1} {hsv_label}'.strip()).classes('cell data-cell').tooltip(tr({'H':'Farbton','S':'Sättigung','V':'Helligkeit'}.get(hsv_label,'Kanal-Nr.')))  # v1.08 (entfallen)
#                     # hint = ('H', 'S', 'V')[ch] if self.pattern.hsv and ch < 3 else ''  # v1.08  # v1.08 (entfallen) (entfallen)
#                     hint = hsv_label  # v1.08 (entfallen)
#                     group_end=(ch+1)%3==0 or ch==self.pattern.channels-1  # v1.08  # v1.09 (entfallen)
                    bounds=self.channel_number_group(ch)  # v1.09
                    led,first,end,_=bounds if bounds else (ch//3+1,(ch//3)*3,min((ch//3)*3+3,self.pattern.channels),())  # v1.09
                    group_end=ch==end-1  # v1.09
#                     ui.label(str(ch+1)).classes('cell data-cell'+(' led-group-end' if group_end else '')).props(f'data-channel-number={ch+1}')  # v1.08 (entfallen)
#                     first=(ch//3)*3;end=min(first+3,self.pattern.channels)  # v1.08  # v1.09 (entfallen)

                    if ch==first:  # v1.08
#                         with ui.element('div').classes('cell led-channel-group led-group-end').style(f'grid-row:span {end-first};grid-template-rows:repeat({end-first},1fr)'):  # v1.08  # v1.08 (entfallen)
                        with ui.element('div').classes('cell led-channel-group led-group-end').style(f'grid-row:span {end-first};grid-template-rows:{"25px "*(end-first-1)}minmax(0,1fr)'):  # v1.08
#                             with ui.label(str(ch//3+1)).classes('led-number').style(f'grid-row:span {end-first};cursor:context-menu').props(f'data-led-number={ch//3+1}'):  # v1.08  # v1.09 (entfallen)
                            with ui.label(str(led)).classes('led-number').style(f'grid-row:span {end-first};cursor:context-menu;display:flex;flex-direction:column;align-items:center;justify-content:center').props(f'data-led-number={led}'):  # v1.09
                                self.channel_color_menu(first,led_group=True)  # v1.08
#                                 if not self.pattern.hsv and not self.pattern.rgb_together and self.rgb_group(first) is not None:  # v1.09  # v1.09 (entfallen)
#                                     caption=tr('LED {number} gemeinsam darstellen',number=led)  # v1.09  # v1.09 (entfallen)
#                                     ui.checkbox(value=led in self.pattern.rgb_shared_leds,on_change=lambda e,n=led:self.set_led_rgb_display(n,bool(e.value))).props('dense size=xs').tooltip(caption).classes('led-shared-checkbox').props('aria-label="'+caption+'"')  # v1.09  # v1.09 (entfallen)
                                if not self.pattern.rgb_together and led in self.pattern.rgb_shared_leds and self.shared_rgb_group(first) is not None:  # v1.09
                                    ui.element('span').classes('led-rgb-indicator').props(f'data-led-rgb={led}').style('display:block;width:20px;height:7px;min-height:7px;margin:3px auto 0;border:1px solid #333;border-radius:2px;background:linear-gradient(90deg,#eb0000 0%,#00d200 50%,#0066d2 100%)').tooltip(tr('LED {number} gemeinsam darstellen',number=led))  # v1.09
                                elif not self.pattern.hsv and self.pattern.rgb_together and led in self.pattern.rgb_separate_leds and self.rgb_group(first) is not None:  # v1.09
                                    ui.element('span').classes('led-separate-indicator').props(f'data-led-separate={led}').style('display:block;width:20px;height:7px;min-height:7px;margin:3px auto 0;border:1px solid #333;border-radius:2px;background:linear-gradient(90deg,#f59e0b 0%,#f59e0b 50%,#8b5cf6 50%,#8b5cf6 100%)').tooltip(tr('RGB-Kanäle separat darstellen'))  # v1.09
#                             for number in range(1,end-first+1):ui.label(str(number)).classes('rgb-letter').props(f'data-led-channel={number}')  # v1.08  # v1.08 (entfallen)
                            for number in range(first+1,end+1):ui.label(str(number)).classes('rgb-letter').props(f'data-led-channel={number}')  # v1.08
                    hint=''  # v1.08
                    channel = self.pattern.channel_defs[ch]  # v1.00
                    with ui.row().classes('cell data-cell designation-cell'+(' led-group-end' if group_end else '')).style(f"background:{channel.background};color:{channel.foreground};--designation-fg:{channel.foreground};font-weight:{('700' if channel.bold else '400')}"):  # v1.08
                        name_input = ui.input(value=channel.name, placeholder=hint, on_change=self.changed(lambda e, c=ch: setattr(self.pattern.channel_defs[c], 'name', str(e.value or '')))).props(f'dense borderless data-designation={ch}').classes('designation-input')  # v1.00
                        name_input.on('keydown.enter', lambda e, c=ch: ui.run_javascript(f'''setTimeout(() => {{ const el=document.querySelector('[data-designation="{c + 1}"] input'); if(el){{el.focus();el.select();}}}}, 0)'''))  # v1.00
#                         with ui.context_menu():  # v1.08 (entfallen)
#                             for caption,color in CHANNEL_COLOR_PRESETS:  # v1.08 (entfallen)
#                                 with ui.menu_item(on_click=lambda c=ch,bg=color: self.set_channel_color(c,bg)):  # v1.08 (entfallen)
# #                                    ui.icon('square').style(f'color:{color};margin-right:8px')  # v1.08 (entfallen) (entfallen)
#                                     ui.element('span').style(f'display:inline-block;width:18px;height:18px;flex-shrink:0;background-color:{color};border:1px solid #000000;box-sizing:border-box;margin-right:8px')  # v1.08 (entfallen)
#                                     ui.label(tr(caption))  # v1.08 (entfallen)
#                             ui.separator()  # v1.08 (entfallen)
#                             with ui.menu_item(on_click=lambda c=ch: self.choose_channel_color(c)):  # v1.08 (entfallen)
#                                 self.menu_row('Farbe setzen', '')  # v1.08 (entfallen)
#                             with ui.menu_item(on_click=lambda c=ch: self.remove_channel_color(c)):  # v1.08 (entfallen)
#                                 self.menu_row('Farbe entfernen', '')  # v1.08 (entfallen)
                        self.channel_color_menu(ch)  # v1.08
                    for i, s in enumerate(self.pattern.steps):  # v1.00
                        v = s.values[ch] if ch < len(s.values) else ''  # v1.00
#                         group = self.rgb_group(ch) if (self.pattern.rgb_together or self.pattern.hsv) else None  # v1.08 (entfallen)
#                         group = self.rgb_group(ch) if self.pattern.hsv else (self.rgb_visual_group(ch) if self.pattern.rgb_together else None)  # v1.08  # v1.09 (entfallen)
                        group = self.rgb_group(ch) if self.pattern.hsv else self.shared_rgb_group(ch)  # v1.09
                        group_class = (' rgb-shared-anchor' if ch == group[0] else ' rgb-shared-member') if group else ''  # v1.00
                        with ui.element('div').classes('cell data-cell pattern-data-cell' + group_class+(' led-group-end' if group_end else '')).props(f'data-mll-cell={ch + 1}:{i}'):  # v1.16
                            visual = self.pattern_visual_html(ch, i)  # v1.00
                            visual_element = ui.html(visual or '', sanitize=False)  # v1.03
                            self.cell_visuals[(ch,i)] = visual_element  # v1.03
                            shown_value=(str(self.pattern_cell_value(v)) if self.pattern_cell_value(v) else '') if self.pattern.hsv else str(v)  # v1.06
                            value_input = ui.input(value=shown_value, on_change=self.changed(lambda e, si=i, c=ch: self.set_step(si, c, e.value))).props(f'dense borderless data-cell={ch}-{i}')  # v1.04
                            self.cell_context_menu(i,ch,value_input)  # v1.02
                            value_input.on('blur', lambda e: self.refresh_cell_visuals())  # v1.03
                            value_input.on('keydown.enter', lambda e: self.timeline.refresh())  # v1.00
                            value_input.on('keydown.enter', lambda e, r=ch, c=i: self.focus_cell_below('value', r, c))  # v1.00

            if self.picture_renderer is not None:  # v1.01
                self.picture_renderer(self.pattern)  # v1.01

    def set_top_hidden(self, hidden: bool):  # v1.00
        self.top_hidden['value'] = hidden  # v1.00
        self.topcards.set_visibility(not hidden)  # v1.00
        self.control_bar.refresh()  # v1.00

    @ui.refreshable  # v1.00
    def control_bar(self):  # v1.00
        text = 'Einstellungen einblenden' if self.top_hidden['value'] else 'Einstellungen ausblenden'  # v1.00
        icon = 'visibility' if self.top_hidden['value'] else 'visibility_off'  # v1.00
        with ui.row().classes('controlbar'):  # v1.00
            ui.button(text, icon=icon, on_click=lambda: self.set_top_hidden(not self.top_hidden['value'])).props('flat dense no-caps')  # v1.00

# Ersetzte Zeilen beim Übergang von v37 auf v38.
#                 ui.label('v0.37 Beta').style('font-size:13px;font-weight:400;color:#65717d')  # v1.08  # v1.08 (entfallen)
#             return int(round(value))  # v1.08  # v1.08 (entfallen)
#             return int(round(value * 1000))  # v1.08  # v1.08 (entfallen)
#             goto_errors=self.goto_errors()  # v1.08  # v1.08 (entfallen)
#                     ui.code(self.result_text()).classes('grow text-sm')  # v1.08  # v1.08 (entfallen)
#                     ui.button(icon='content_copy', on_click=lambda: ui.run_javascript(f'navigator.clipboard.writeText({self.result_text()!r})')).props('flat dense' + (' disable' if issues or goto_errors else '')).tooltip('Ergebnis kopieren' if not issues else 'Zeitfehler zuerst korrigieren')  # v1.08  # v1.08 (entfallen)
#         allow = self.pattern.goto_mode in {GotoActivation.BUTTONS, GotoActivation.ONE_TIME, GotoActivation.BINARY}  # v1.08  # v1.08 (entfallen)
#         ui.checkbox('Startpunkt 0 ignorieren', value=self.pattern.ignore_zero, on_change=self.changed(lambda e: (setattr(self.pattern, 'ignore_zero', bool(e.value)), self.result.refresh()))).props('disable' if not allow else '').classes('flag').tooltip('Nur für Taster, Einmal-Taster und Schalter.')  # v1.08  # v1.08 (entfallen)
#         if self.pattern.goto_mode in {GotoActivation.COUNTER,GotoActivation.RAND_BUTTON}:  # v1.08  # v1.08 (entfallen)
#             ui.input(tr('Zähler-Flags'),value=self.pattern.activation_flags,on_change=self.changed(lambda e:(setattr(self.pattern,'activation_flags',str(e.value or '').strip()),self.result.refresh()))).props('outlined dense').classes('w-full field').tooltip(tr('Optional, z. B. CF_ROTATE. Mehrere Flags mit | verbinden.'))  # v1.08  # v1.08 (entfallen)
#             ui.input(tr('Timeout'),value=self.pattern.activation_timeout,on_change=self.changed(lambda e:(setattr(self.pattern,'activation_timeout',str(e.value or '0').strip()),self.result.refresh()))).props('outlined dense').classes('w-full field').tooltip(tr('Zeit wie im Original, z. B. 5 Sec. 0 deaktiviert den Timeout.'))  # v1.08  # v1.08 (entfallen)
#         if self.pattern.goto_mode in {GotoActivation.RANDOM_TIME, GotoActivation.RANDOM_COUNT, GotoActivation.RANDOM_PINGPONG}:  # v1.08  # v1.08 (entfallen)
#             ui.label('Schaltzeiten').classes('subhead gap-before')  # v1.08  # v1.08 (entfallen)
#             ui.label('Für Zufallssprung, Zufallstakt und Zufallstakt-Pendel').classes('text-xs text-grey-7 -mt-1 mb-1')  # v1.08  # v1.08 (entfallen)
#             ui.number('Minimale Zeit (ms)', value=self.pattern.min_time, min=0, on_change=self.changed(lambda e: setattr(self.pattern, 'min_time', self.integer(e.value, 0, 1020000, 5000)))).props('outlined dense').classes('w-full field')  # v1.08  # v1.08 (entfallen)
#             ui.number('Maximale Zeit (ms)', value=self.pattern.max_time, min=0, on_change=self.changed(lambda e: setattr(self.pattern, 'max_time', self.integer(e.value, 0, 1020000, 120000)))).props('outlined dense').classes('w-full field')  # v1.08  # v1.08 (entfallen)
