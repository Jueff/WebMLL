# Datei-Version: 1.35 (2026-12-31) - macro_params.py
# ----------------------------------------------------------------------------------------------
# Name:           macro_params.py
# Path:           _web/forms/macro_params.py
# Version:        1.35
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.35  2026-12-31  Version 7.31: Baustellenlicht 3-15x (ConstrWarnLight12) öffnet mit den Werten der Zeile. Zeilen mit '# v1.35'
#   1.34  2026-12-30  Issue 534: Obergrenze für den LM-Ausgang, Meldung bei Kommazahlen. Zeilen mit '# v1.34'
#   1.33  2026-12-30  Issue 515: „An LED zeigen“ schaltet die LichtMaschine in den Direktmodus und beim Ausschalten oder Schließen zurück. Zeilen mit '# v1.33'
#   1.32  2026-12-28  Nummer der LED (Mainboard_LED): Pin-Alias wie KEY80_P1 und auf ESP32 und Pico GPIO17 sind erlaubt, wenn der Pin auf der eingestellten Plattform ein Ausgang sein kann. Zeilen mit '# v1.32'
#   1.31  2026-12-27  Issue 332: Knopf Patch (WLAN-Pico) entfernt
#   1.30  2026-12-24  Umzug von _web/web_form_other.py: Prüfungen und Ergebnis aus Userform_Other.py stehen hier, das Tk-Formular entfällt (Version 6.65, Issue 241, Schritt C)
#   1.29  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.28  2026-12-23  Version 6.55: Funktionserklaerung war bei kleinem Bildschirm (1366 x 768) und vielen Parametern auf etwa eine angeschnittene Zeile zusammengedrueckt. Sie behaelt jetzt ihre Hoehe (flex: none), der Dialog scrollt als Ganzes. Zeile mit '# v1.28'
#   1.27  2026-12-03  Fehler in 1.26: die Parameter von Set_CandleTab heissen in csv/Lib_Macros.csv MinHue und MaxHue (nicht Min_Hue/Max_Hue), der Farbbalken erschien deshalb nicht. Zeile mit '# v1.27'
#   1.26  2026-12-03  Wunsch (Forum): Set_CandleTab: die Parameter Min_Hue und Max_Hue bekommen wie HSVColor (RGB_Heartbeat_Color) den Farbbalken mit Farbfeld; alle Farbbalken haben den Schalter 'An LED zeigen': solange er an ist, zeigt LED 0 die Farbe des Reglers (nur Farbton, ohne Flackern). Zeilen mit '# v1.26'
#   1.25  2026-11-30  Pull Request 101 (Jueff, dort 1.22), Version 5.80, Issue 94: der Farbregler des HSV-Farbwerts zeigt den eingestellten Farbton mit einem weissen Ring, der auch waehrend des Ziehens sichtbar bleibt (vorher unsichtbar). Zeilen mit '# v1.22'
#   1.24  2026-11-30  Issue 94 (Zusatzwunsch): Farbregler HSV-Farbwert zeigt eine deutlich sichtbare Markierung (weißer Griff mit dunklem Rand) an der eingestellten Farbe, auch beim Wiederöffnen des Makros. Zeilen mit '# v5.78'
#   1.23  2026-11-30  Issue 97 (Prio1): Makro ohne Parameter (zum Beispiel Use_DMX512) zeigte ein leeres Parameterfeld, weil Split("") in Python eine leere Zeichenkette liefert (in VB keine Elemente). Leere Eintraege der Parameterliste werden uebersprungen. Zeilen mit '# v5.75'
#   1.22  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.21  2026-11-27  Version 5.57: LED Kanal Auswahl heisst LED RGB-Anschluss Auswahl
#   1.20  2026-11-27  Version 5.56: Feld LM-Ausgang im Makro-Dialog breiter (Beschriftung nicht mehr abgeschnitten) und mit Tooltip "Nummer des Lichtmaschinen Ausgangs"
#   1.19  2026-11-27  Version 5.55: das Zahlenfeld des Makro-Dialogs heisst LM-Ausgang (vorher LED Channel); Voreinstellung kommt aus M09_Select_Macro
#   1.18  2026-11-26  Parameternamen der Variablen der Tabelle ohne den Kommentar der Makrozelle (Text nach dem §). Zeile mit '# v1.18'
#   1.17  2026-11-26  Parameter vom Typ Mode (OptCtrPar, CtrMode, RandMode): aufklappbare Gruppe 'Flags auswaehlen' mit einem Haken je Flag unter dem Textfeld, Haken und Text gleichen sich ab. Zeilen mit '# v1.17'
#   1.16  2026-11-25  Korrektur: Variablen der Tabelle fuer den Baukasten lesen den Typ der Parameter ohne Fehlerdialog (On_Min, On_Limit u.a. fehlen in Par_Description: Logic liess sich nicht oeffnen). Zeilen mit '# v1.16'
#   1.15  2026-11-25  Logic: Baukasten (Bedingungen mit UND/ODER, 'nicht', Variablenauswahl der Tabelle, Vorschau, Pruefung) statt Texteingabe, kuerzere Beschreibung, Bezeichnungen Ergebnisvariable und Bedingungen (web_logic_builder 1.00, Version 5.26). Zeilen mit '# v1.15'
#   1.14  2026-11-25  Tooltip der einzigen Zielvariable: Eingabe des Namens fuer Zustand 0 (zum Beispiel Test0), die weiteren Zustaende heissen Test1, Test2 ... Zeilen mit '# v1.14'
#   1.13  2026-11-25  Mini-Farbtest aus dem Parameterformular: LED-Nummer 0 und LED-Kanal 0 voreingestellt (nur die Heartbeat-LED bekommt die Farbe), der Anwender kann die LED von Hand einstellen. Zeilen mit '# v1.13'
#   1.12  2026-11-25  Die Bezeichnung 'Zielvariable' (ohne 1) gilt auch in den Fehlermeldungen. Zeilen mit '# v1.12'
#   1.11  2026-11-25  Parameterformular: 0/1-Flags als Ein/Aus-Schalter, RGB-Farben als Textfeld mit Taste 'Farbe waehlen' (Mini-Farbtest) und Farbfeldern, 'Zielvariable 1' heisst bei nur einer Zielvariable 'Zielvariable'. Zeilen mit '# v1.11'
#   1.10  2026-11-24  LED Kanal Auswahl als farbige Tasten (Gelb, Zyan, Rot, Gruen, Blau) statt Auswahlkreise. Zeilen mit '# v1.10'
#   1.09  2026-11-24  Zahlenfelder mit fester Breite (Zahl sichtbar neben dem Regler), LED Channel als Zahlenfeld mit minus/plus wie die ms-Felder, Mausrad ueber Zahlenfeld und Regler aendert den Wert. Zeilen mit '# v1.09'
#   1.08  2026-11-24  Eingabe der Parameter: Zahlenwerte mit Minimum und Maximum (Spannweite bis 1000) als Schieberegler mit Zahlenfeld und Tasten minus und plus, Zeitwerte als Felder Min, Sek und ms, der HSV-Farbwert (HSVColor) mit Regler im Farbverlauf und Farbfeld (Umrechnung wie hsv2rgb_rainbow der MobaLedLib). Der Wert bleibt derselbe Text wie vorher, die Pruefungen des Originals sind unveraendert. Zeilen mit '# v1.08'
#   1.07  2026-11-05  Die Auswahlpruefung (Wert in der Liste, sonst Rueckfall auf den Standardwert mit Meldung) gilt nur fuer den Typ List, nicht fuer Mode (Flags wie OptCtrPar haben keine feste Liste; Korrektur des Entwicklers) (fruehere Versionen ohne Eintrag)
# ----------------------------------------------------------------------------------------------
"""Parameterformular für Makros ohne eigenes Fenster (Aufruf aus M09_Select_Macro).

Show_UserForm_Other bereitet die Parameter vor (alte Werte, Optionen, Listen, Standardwerte) und zeigt den Dialog. Create_Result prüft die Eingaben
(Bereiche, Zeitangaben, RGB-Listen ...) und baut den Makroaufruf. Bei einer Fehleingabe erscheint die Meldung, der Dialog bleibt offen.
"""
from __future__ import annotations

import logging
import re  # v1.11
import sys
import time  # v1.26

import ExcelAPI.XLA_Application as P01
import mlpyproggen.Prog_Generator as PG
import proggen.M02_Public as M02
import proggen.M06_Write_Header_SW as M06SW  # v1.32
import proggen.M09_Language as M09
import proggen.M09_Select_Macro as M09SM
import proggen.M10_Par_Description as M10
import proggen.M25_Columns as M25
import proggen.M30_Tools as M30
from _web import web_dialogs as wd
from _web import web_logic_builder as LB  # v1.15
from _web.web_i18n import tr
from headless import headless_macro_edit as macro_edit  # v1.35
from vb2py.vbconstants import vbCr, vbCritical, vbInformation
from vb2py.vbclasses import Debug
from vb2py.vbfunctions import (Boolean, CStr, InStr, Int, IsNumeric, LCase, Left, Len, Like, Long, Mid, Replace, Round, Split, String, Trim, UBound, Variant,
                               vbForRange, vbObjectInitialize)

logger = logging.getLogger(__name__)

LED_OPTION_LABELS = {"1": "Alle", "2": "1&2 / Gelb", "3": "2&3 / Zyan",
                     "4": "1 / Rot", "5": "2 / Grün", "6": "3 / Blau"}
MLL_TYPE_TO_WIDGET = {"Mode": "String", "SheetName": "String", "Var": "String", "CmpMod": "String",
                      "MB_LED": "String", "List": "List", "Time": "Time", "RGB": "String", "RGB2": "String",
                      "PinNr": "String", "PinLst": "String", "InpVar": "String", "GVarNr": "String",
                      "OutList": "String", "Logic": "BigEntry", "Cx": "String", "#": "String"}


# ------------------------------------------------------------------ reine Hilfsfunktionen
class Var:
    """Ersatz fuer tk.StringVar: nur get()/set()."""
    def __init__(self, value=""):
        self._v = value

    def get(self):
        return self._v

    def set(self, v):
        self._v = v


def available_led_options(led_channels: int) -> list[str]:
    """Welche der Optionsfelder 1..6 angeboten werden (Logik aus Show_UserForm_Other)."""
    all_, o12, o23, c1 = True, True, True, True
    if led_channels == -1:
        all_ = o12 = o23 = False
    elif led_channels == -2:
        all_ = False
    elif led_channels == 2:
        all_ = False
    opts = []
    if all_:
        opts.append("1")
    if o12:
        opts.append("2")
    if o23:
        opts.append("3")
    if c1:
        opts += ["4", "5", "6"]
    return opts


def option_value_for(val: str, only_single: bool):
    """Logik aus Set_OptionButton: bestehende Kanalbezeichnung -> Wert des Optionsfeldes (None = unbekannt)."""
    table = {"C_ALL": "4" if only_single else "1", "C1": "4", "C2": "5", "C3": "6",
             "C12": "4" if only_single else "2", "C23": "5" if only_single else "3"}
    return table.get(val)


def norm(x):
    """CRange/Zelle -> Wert; None -> ''."""
    if hasattr(x, "Value"):
        x = x.Value
    return "" if x is None else x



# ------------------------------------------------------------------ Hilfsfunktionen fuer die Eingabe (v1.08)
SLIDER_MAX_SPAN = 1000                                                                       # v1.08: Zahlenwerte mit groesserer Spannweite bleiben Textfelder


def _scale8(i: int, scale: int) -> int:  # v1.08
    return (i * (scale + 1)) >> 8  # v1.08


def hsv_rainbow(hue: int) -> tuple:  # v1.08
    """Farbton 0..255 (Saettigung und Helligkeit 255) wie hsv2rgb_rainbow der MobaLedLib (libraries/MobaLedLib/src/PicoFastLED.cpp, Y1=1). Rueckgabe (r, g, b)."""  # v1.08
    hue = int(hue) & 0xFF  # v1.08
    offset8 = (hue & 0x1F) << 3  # v1.08
    third = _scale8(offset8, 256 // 3)  # v1.08
    twothirds = _scale8(offset8, (256 * 2) // 3)  # v1.08
    if not hue & 0x80:  # v1.08
        if not hue & 0x40:  # v1.08
            if not hue & 0x20:  # v1.08
                return 255 - third, third, 0  # Rot nach Orange  # v1.08
            return 171, 85 + third, 0  # Orange nach Gelb  # v1.08
        if not hue & 0x20:  # v1.08
            return 171 - twothirds, 170 + third, 0  # Gelb nach Gruen  # v1.08
        return 0, 255 - third, third  # Gruen nach Aqua  # v1.08
    if not hue & 0x40:  # v1.08
        if not hue & 0x20:  # v1.08
            return 0, 171 - twothirds, 85 + twothirds  # Aqua nach Blau  # v1.08
        return third, 0, 255 - third  # Blau nach Violett  # v1.08
    if not hue & 0x20:  # v1.08
        return 85 + third, 0, 171 - third  # Violett nach Rosa  # v1.08
    return 170 + third, 0, 85 - third  # Rosa nach Rot  # v1.08


def hue_hex(hue: int) -> str:  # v1.08
    r, g, b = hsv_rainbow(hue)  # v1.08
    return "#%02x%02x%02x" % (r, g, b)  # v1.08


def hue_gradient_css() -> str:  # v1.08
    """CSS-Farbverlauf ueber alle Farbtoene 0..255 (Hintergrund des Reglers)."""  # v1.08
    return "linear-gradient(to right, " + ", ".join(hue_hex(h) for h in range(0, 256, 8)) + ", " + hue_hex(255) + ")"  # v1.08


def parse_int(text):  # v1.08
    """'12', ' -3 ' -> Zahl; sonst None (zum Beispiel ein Variablenname)."""  # v1.08
    t = str(text).strip()  # v1.08
    if t.lstrip("-").isdigit():  # v1.08
        return int(t)  # v1.08
    return None  # v1.08


def slider_range(mn, mx, current):  # v1.08
    """(min, max, wert), wenn der Parameter als Schieberegler mit Zahlenfeld gezeigt werden kann, sonst None."""  # v1.08
    lo, hi, val = parse_int(mn), parse_int(mx), parse_int(current)  # v1.08
    if lo is None or hi is None or val is None or hi <= lo or hi - lo > SLIDER_MAX_SPAN:  # v1.08
        return None  # v1.08
    return lo, hi, min(max(val, lo), hi)  # v1.08


_TIME_UNITS = {"min": 60000.0, "sek": 1000.0, "sec": 1000.0, "ms": 1.0}  # v1.08


def parse_time_ms(text):  # v1.08
    """Zeitangabe ('1 Sek', '0.5 Sec', '2 Min', '100 ms', '250') in Millisekunden; None, wenn nicht lesbar. Eine Zahl ohne Einheit sind Millisekunden (wie im Original)."""  # v1.08
    t = str(text).strip().replace(",", ".")  # v1.08
    parts = t.split()  # v1.08
    try:  # v1.08
        if len(parts) == 1:  # v1.08
            return int(float(parts[0]) + 0.5)  # v1.08
        if len(parts) == 2 and parts[1].lower() in _TIME_UNITS:  # v1.08
            return int(float(parts[0]) * _TIME_UNITS[parts[1].lower()] + 0.5)  # v1.08
    except ValueError:  # v1.08
        pass  # v1.08
    return None  # v1.08


def format_time_ms(ms: int) -> str:  # v1.08
    """Millisekunden als Zeitangabe mit der groessten passenden ganzen Einheit: 1000 -> '1 Sek', 90000 -> '90 Sek', 120000 -> '2 Min', 1500 -> '1500 ms'."""  # v1.08
    ms = int(ms)  # v1.08
    if ms > 0 and ms % 60000 == 0:  # v1.08
        return f"{ms // 60000} Min"  # v1.08
    if ms > 0 and ms % 1000 == 0:  # v1.08
        return f"{ms // 1000} Sek"  # v1.08
    return f"{ms} ms"  # v1.08


class _Holder:  # v1.08
    """Ersetzt ein NiceGUI-Eingabefeld fuer collect(): value liefert den Text des Parameters (wie vorher ein Textfeld)."""  # v1.08
    def __init__(self, getter):  # v1.08
        self._getter = getter  # v1.08

    @property
    def value(self):  # v1.08
        return self._getter()  # v1.08


def _wheel(ui, widget, num, mn, mx, step):  # v1.09
    """Mausrad ueber dem Widget aendert das Zahlenfeld (Rad nach oben = plus). Die Seite scrollt dabei nicht."""  # v1.09
    def on_wheel(e):  # v1.09
        dy = (e.args or {}).get("deltaY", 0) or 0  # v1.09
        if dy:  # v1.09
            cur = int(num.value or 0)  # v1.09
            num.set_value(min(mx, cur + step) if dy < 0 else max(mn, cur - step))  # v1.09
    widget.on("wheel.prevent", on_wheel, args=["deltaY"])  # v1.09


def _stepper(ui, value, mn, mx, step=1, width="w-36", wheel_on=None):  # v1.09
    """Zahlenfeld mit den Tasten minus und plus (wie im Excel-Programm), feste Breite, Mausrad."""  # v1.09
    num = ui.number(value=value, min=mn, max=mx, step=step, format="%d").props("dense outlined input-class=text-center").classes(width + " shrink-0")  # v1.09
    _wheel(ui, num, num, mn, mx, step)  # v1.09
    with num.add_slot("prepend"):  # v1.08
        ui.button(icon="remove", on_click=lambda: num.set_value(max(mn, int(num.value or 0) - step))).props("flat dense round size=sm")  # v1.08
    with num.add_slot("append"):  # v1.08
        ui.button(icon="add", on_click=lambda: num.set_value(min(mx, int(num.value or 0) + step))).props("flat dense round size=sm")  # v1.08
    return num  # v1.08


def _add_number_row(ui, p, cur, rng):  # v1.08
    """Schieberegler und Zahlenfeld mit minus/plus, beide immer gleich. Rueckgabe: Holder mit dem Wert als Text."""  # v1.08
    lo, hi, val = rng  # v1.08
    state = {"busy": False}  # v1.08
    with ui.row().classes("w-full items-center no-wrap gap-3"):  # v1.08
        ui.label(p["title"]).classes("w-48 shrink-0")  # v1.08
        slider = ui.slider(min=lo, max=hi, step=1, value=val).props("label").classes("grow")  # v1.08
        num = _stepper(ui, val, lo, hi)  # v1.08
        _wheel(ui, slider, num, lo, hi, 1)  # v1.09

    def clamp(v):  # v1.08
        try:  # v1.08
            return min(max(int(v), lo), hi)  # v1.08
        except (TypeError, ValueError):  # v1.08
            return lo  # v1.08

    def from_slider(e):  # v1.08
        if not state["busy"]:  # v1.08
            state["busy"] = True  # v1.08
            num.set_value(clamp(e.value))  # v1.08
            state["busy"] = False  # v1.08

    def from_num(e):  # v1.08
        if not state["busy"] and e.value is not None:  # v1.08
            state["busy"] = True  # v1.08
            slider.set_value(clamp(e.value))  # v1.08
            state["busy"] = False  # v1.08
    slider.on_value_change(from_slider)  # v1.08
    num.on_value_change(from_num)  # v1.08
    if p["tooltip"]:  # v1.08
        num.tooltip(p["tooltip"])  # v1.08
    return _Holder(lambda: str(clamp(num.value)))  # v1.08


HUE_KEYS = ("HSVColor", "MinHue", "MaxHue")  # v1.27: Namen wie in csv/Lib_Macros.csv: Parameter, die als Farbbalken (Farbton 0 bis 255) eingegeben werden
HUE_LED_LEVEL = 0.6  # v1.26: Helligkeit der LED bei 'An LED zeigen' (Anteil der vollen Farbe)


def hue_led_message(hue: int, version: int = 2, offset: int = 0) -> str:  # v1.26
    """Befehl #L, der LED 0 (plus Offset des Kanals) in der Farbe des Farbtons leuchten laesst"""
    r, g, b = (int(c * HUE_LED_LEVEL) for c in hsv_rainbow(hue))  # v1.26
    if version == 1:  # v1.26
        return "#L{:04x} {:02x} {:02x} {:02x} {:03x}\n".format(offset, r, g, b, 1)  # v1.26
    return "#L {:04x} {:02x} {:02x} {:02x} {:03x}\n".format(offset, r, g, b, 1)  # v1.26



_HUE_DIRECT = {"on": False}  # v1.33


def _hue_direct(on):  # v1.33
    """Direktmodus für „An LED zeigen“ (Issue 515): ohne ihn überschreibt die laufende Konfiguration die Farbe sofort. Nur bei offener Verbindung"""  # v1.33
    if on == _HUE_DIRECT["on"]:  # v1.33
        return  # v1.33
    ctrl = _main_ctrl()  # v1.33
    try:  # v1.33
        if ctrl is None or on and (not ctrl.is_connection_open() or getattr(ctrl, "direct_mode_active", False)):  # v1.33
            return  # nicht verbunden, oder eine andere Seite hat den Direktmodus schon eingeschaltet  # v1.33
        _HUE_DIRECT["on"] = on  # v1.33
        if on:  # v1.33
            ctrl.ARDUINO_begin_direct_mode()  # v1.33
        else:  # v1.33
            ctrl.ARDUINO_end_direct_mode()  # v1.33
    except Exception:  # noqa: BLE001  # v1.33
        logger.debug("Direktmodus für den Farbton nicht umgeschaltet", exc_info=True)  # v1.33
def _add_hue_row(ui, p, cur):  # v1.08
    """HSV-Farbwert: Regler im Farbverlauf, Zahlenfeld mit minus/plus und ein Feld mit der eingestellten Farbe."""  # v1.08
    val = min(max(parse_int(cur) or 0, 0), 255)  # v1.08
    try:  # v1.08
        ui.add_css(".mll-hue .q-slider__track-container { background: %s !important; height: 12px !important; opacity: 1 !important; }"  # v1.22
                   " .mll-hue .q-slider__track { background: transparent !important; }"  # v1.22
                   " .mll-hue .q-slider__thumb { color: #ffffff !important; }"  # v1.22: weisser Griff mit dunklem Rand zeigt den eingestellten Farbton (Issue 94)
                   " .mll-hue .q-slider__thumb-shape { display: none !important; }"  # v1.22: Quasar blendet den Griff beim Ziehen aus (Zustand active), deshalb ein eigener Ring, der immer sichtbar bleibt
                   " .mll-hue .q-slider__thumb::after { content: ''; position: absolute; left: 3px; top: 3px; width: 14px; height: 14px; box-sizing: border-box; border-radius: 999px; background: #ffffff; border: 3px solid #333333; pointer-events: none; }"  # v1.22
                   " .mll-hue .q-slider__thumb { cursor: grab; } .mll-hue.q-slider--active .q-slider__thumb { cursor: grabbing; }" % hue_gradient_css())  # v1.22
    except Exception:                                      # noqa: BLE001  # v1.08
        logger.debug("CSS fuer den Farbregler nicht gesetzt", exc_info=True)  # v1.08
    state = {"busy": False}  # v1.08
    with ui.row().classes("w-full items-center no-wrap gap-3"):  # v1.08
        ui.label(p["title"]).classes("w-48 shrink-0")  # v1.08
        slider = ui.slider(min=0, max=255, step=1, value=val).props("label color=white label-color=grey-9 track-color=transparent selection-color=transparent inner-track-color=transparent").classes("grow mll-hue")  # v5.78
        num = _stepper(ui, val, 0, 255)  # v1.08
        _wheel(ui, slider, num, 0, 255, 1)  # v1.09
        swatch = ui.element("div").style("width: 44px; height: 32px; border: 1px solid #888; border-radius: 4px; background: %s" % hue_hex(val))  # v1.08
        led_btn = ui.button(icon="lightbulb").props("flat dense round color=grey-7").classes("shrink-0").tooltip("An LED zeigen: die LED 0 leuchtet in der Farbe des Reglers (nur der Farbton, ohne Flackern). Noch einmal klicken schaltet aus.")  # v1.26
        led_state = {"on": False, "t": 0.0}  # v1.26

    def clamp(v):  # v1.08
        try:  # v1.08
            return min(max(int(v), 0), 255)  # v1.08
        except (TypeError, ValueError):  # v1.08
            return 0  # v1.08

    def led_send(v, force=False):  # v1.26
        """Farbton an LED 0 senden (hoechstens alle 0,2 s, force: sofort); ohne Verbindung geschieht nichts"""  # v1.26
        if not led_state["on"]:  # v1.26
            return  # v1.26
        now = time.perf_counter()  # v1.26
        if not force and now - led_state["t"] < 0.2:  # v1.26
            return  # v1.26
        led_state["t"] = now  # v1.26
        ctrl = _main_ctrl()  # v1.26
        if ctrl is None:  # v1.26
            return  # v1.26
        try:  # v1.26
            offset = ctrl.get_lednum_offset_for_channel(0)  # v1.26
            ctrl.send_to_ARDUINO(hue_led_message(clamp(v), 1 if getattr(ctrl, "mobaledlib_version", 2) == 1 else 2, offset))  # v1.26
        except Exception:  # noqa: BLE001  # v1.26
            logger.debug("Farbton nicht an die LED gesendet", exc_info=True)  # v1.26

    def led_toggle():  # v1.26
        led_state["on"] = not led_state["on"]  # v1.26
        if led_state["on"]:  # v1.33
            _hue_direct(True)  # v1.33
        led_btn.props("color=amber-9" if led_state["on"] else "color=grey-7")  # v1.26
        if led_state["on"]:  # v1.26
            led_send(num.value, force=True)  # v1.26
        else:  # v1.33
            _hue_direct(False)  # v1.33
    led_btn.on_click(led_toggle)  # v1.26

    def show(v):  # v1.08
        swatch.style("background: %s" % hue_hex(clamp(v)))  # v1.08
        led_send(v)  # v1.26

    def from_slider(e):  # v1.08
        if not state["busy"]:  # v1.08
            state["busy"] = True  # v1.08
            num.set_value(clamp(e.value))  # v1.08
            state["busy"] = False  # v1.08
        show(e.value)  # v1.08

    def from_num(e):  # v1.08
        if not state["busy"] and e.value is not None:  # v1.08
            state["busy"] = True  # v1.08
            slider.set_value(clamp(e.value))  # v1.08
            state["busy"] = False  # v1.08
            show(e.value)  # v1.08
    slider.on_value_change(from_slider)  # v1.08
    num.on_value_change(from_num)  # v1.08
    if p["tooltip"]:  # v1.08
        num.tooltip(p["tooltip"])  # v1.08
    return _Holder(lambda: str(clamp(num.value)))  # v1.08


def _add_time_row(ui, p, cur, ms):  # v1.08
    """Zeitwert als drei Zahlenfelder Min, Sek und ms mit minus/plus (wie im Excel-Programm). Ein Ueberlauf wird weitergegeben (1000 ms = 1 Sek)."""  # v1.08
    mx = parse_time_ms(p.get("mx", "")) if p.get("mx", "") != "" else None  # v1.08
    top = mx if mx else 35 * 60000  # v1.08
    state = {"busy": False}  # v1.08
    with ui.row().classes("w-full items-center no-wrap gap-2"):  # v1.08
        ui.label(p["title"]).classes("w-48 shrink-0")  # v1.08
        fields = {}  # v1.08
        parts = divmod(max(ms, 0), 60000)  # v1.08
        mins, rest = parts  # v1.08
        secs, msec = divmod(rest, 1000)  # v1.08
        for key, unit, v, hi, step in (("min", "Min", mins, max(top // 60000, 0), 1), ("sec", "Sek", secs, 59, 1), ("ms", "ms", msec, 999, 10)):  # v1.08
            if key == "min" and top < 60000:  # v1.08: der Maximalwert ist unter einer Minute: kein Feld
                continue  # v1.08
            if key == "sec" and top < 1000:  # v1.08
                continue  # v1.08
            fields[key] = _stepper(ui, v, 0, 99999999, step, "w-36")  # v1.08
            ui.label(unit).classes("text-grey-8")  # v1.08
    mult = {"min": 60000, "sec": 1000, "ms": 1}  # v1.08

    def total():  # v1.08
        t = 0  # v1.08
        for k, f in fields.items():  # v1.08
            try:  # v1.08
                t += max(int(f.value or 0), 0) * mult[k]  # v1.08
            except (TypeError, ValueError):  # v1.08
                pass  # v1.08
        return t  # v1.08

    def normalize(_e=None):  # v1.08
        if state["busy"]:  # v1.08
            return  # v1.08
        t = total()  # v1.08
        want = {"min": t // 60000, "sec": (t % 60000) // 1000, "ms": t % 1000}  # v1.08
        if "min" not in fields:  # v1.08
            want["sec"] = t // 1000  # v1.08
        if "sec" not in fields:  # v1.08
            want["ms"] = t  # v1.08
        state["busy"] = True  # v1.08
        try:  # v1.08
            for k, f in fields.items():  # v1.08
                if f.value != want[k]:  # v1.08
                    f.set_value(want[k])  # v1.08
        finally:  # v1.08
            state["busy"] = False  # v1.08
    for f in fields.values():  # v1.08
        f.on_value_change(normalize)  # v1.08
        if p["tooltip"]:  # v1.08
            f.tooltip(p["tooltip"])  # v1.08
    return _Holder(lambda: format_time_ms(total()))  # v1.08


# ------------------------------------------------------------------ Schalter, Farbwahl, Bezeichnung (v1.11)

def title_without_flag(title):
    """'Zustände rotieren [0 / 1]' -> 'Zustände rotieren' (der Schalter zeigt den Wert)"""
    return re.sub(r"\s*\[\s*0\s*/\s*1\s*\]\s*$", "", str(title))


def single_target_title(title, keys):
    """Die Zielvariable heisst 'Zielvariable 1', auch wenn das Makro nur eine hat (DstVar1 ohne DstVar2/DstVarN): dann ohne die Ziffer"""
    if "DstVar1" in keys and not ({"DstVar2", "DstVarN"} & set(keys)):
        return re.sub(r"\s+1\s*$", "", str(title))
    return title


def parse_rgb(text, count):
    """'20 13 10' (oder mit Komma) -> Liste von count Zahlen 0..255; None, wenn die Anzahl nicht stimmt oder etwas keine Zahl ist"""
    parts = [x for x in re.split(r"[\s,;]+", str(text).strip()) if x != ""]
    if len(parts) != count:
        return None
    try:
        return [min(max(int(x), 0), 255) for x in parts]
    except ValueError:
        return None


def rgb_text(values):
    """[r, g, b, r, g, b] -> 'r g b  r g b' (wie bei RGB2 im Excel-Programm: zwei Leerzeichen zwischen den Farben)"""
    values = [int(v) for v in values]
    return "  ".join(" ".join(str(v) for v in values[i:i + 3]) for i in range(0, len(values), 3))


def _main_ctrl():
    """Steuerung des Programms (fuer den Mini-Farbtest); None, wenn nicht gefunden"""
    for name in ("__main__", "webmobaledlib"):
        c = getattr(sys.modules.get(name), "ctrl", None)
        if c is not None:
            return c
    return None


FLAG_RE = re.compile(r"\b[A-Z]{2,3}_[A-Z0-9_]+\b")  # v1.17


def flags_in_hint(hint) -> list:  # v1.17
    """Namen der Flags (CF_BINARY, RF_SLOW ...) aus dem Hinweistext des Parameters, in der Reihenfolge des Texts, ohne die Normalwerte (CM_NORMAL, RM_NORMAL).
    Der Text steht in allen Sprachen mit denselben Namen."""  # v1.17
    names: list = []  # v1.17
    for m in FLAG_RE.findall(str(hint or "")):  # v1.17
        if m not in names and not m.endswith("_NORMAL"):  # v1.17
            names.append(m)  # v1.17
    return names  # v1.17


def normal_value(hint) -> str:  # v1.17
    """Wert ohne gesetzte Flags: der Normalwert aus dem Hinweistext (CM_NORMAL), sonst 0 (OptCtrPar)"""  # v1.17
    for m in FLAG_RE.findall(str(hint or "")):  # v1.17
        if m.endswith("_NORMAL"):  # v1.17
            return m  # v1.17
    return "0"  # v1.17


def split_flags(text) -> list:  # v1.17
    return [t.strip() for t in str(text or "").split("|") if t.strip() != ""]  # v1.17


def join_flags(text, flags: list, checked: set, normal: str) -> str:  # v1.17
    """Neuer Text: unbekannte Teile des alten Texts (zum Beispiel eine Zahl) bleiben, dann die angehakten Flags in der Reihenfolge der Liste.
    Ist nichts uebrig, steht der Normalwert da."""  # v1.17
    keep = [t for t in split_flags(text) if t not in flags and t != normal and not t.endswith("_NORMAL") and t != "0"]  # v1.17
    parts = keep + [f for f in flags if f in checked]  # v1.17
    return "|".join(parts) if parts else normal  # v1.17


def _add_flags_picker(ui, p, w):  # v1.17
    """Aufklappbare Gruppe mit einem Haken je Flag unter dem Textfeld w. Haken und Text gehen in beide Richtungen: Der Text bleibt von Hand aenderbar.
    Rueckgabe: die Gruppe oder None, wenn der Hinweistext keine Flags nennt."""  # v1.17
    from _web.web_i18n import tr
    flags = flags_in_hint(p.get("tooltip"))  # v1.17
    if not flags:  # v1.17
        return None  # v1.17
    normal = normal_value(p.get("tooltip"))  # v1.17
    guard = {"on": False}  # v1.17
    boxes: dict = {}  # v1.17
    with ui.expansion(tr("Flags auswählen"), icon="checklist").classes("w-full").props("dense dense-toggle header-class=text-grey-8") as group:  # v1.17
        with ui.element("div").style("display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:2px 16px"):  # v1.17
            for name in flags:  # v1.17
                boxes[name] = ui.checkbox(name, value=name in split_flags(w.value)).props("dense")  # v1.17

    def from_boxes(_=None):  # v1.17
        if guard["on"]:  # v1.17
            return  # v1.17
        guard["on"] = True  # v1.17
        try:  # v1.17
            w.set_value(join_flags(w.value, flags, {n for n, b in boxes.items() if b.value}, normal))  # v1.17
        finally:  # v1.17
            guard["on"] = False  # v1.17

    def from_text(_=None):  # v1.17
        if guard["on"]:  # v1.17
            return  # v1.17
        guard["on"] = True  # v1.17
        try:  # v1.17
            have = split_flags(w.value)  # v1.17
            for n, b in boxes.items():  # v1.17
                b.set_value(n in have)  # v1.17
        finally:  # v1.17
            guard["on"] = False  # v1.17

    for b in boxes.values():  # v1.17
        b.on_value_change(from_boxes)  # v1.17
    w.on_value_change(from_text)  # v1.17
    return group  # v1.17


def _add_flag_row(ui, p, cur):
    """Wert 0 / 1 als Ein/Aus-Schalter. Rueckgabe: Holder mit '0' oder '1'."""
    with ui.row().classes("w-full items-center no-wrap gap-3"):
        ui.label(title_without_flag(p["title"])).classes("grow")
        sw = ui.switch(value=(parse_int(cur) or 0) != 0)
        shown = ui.label("1" if sw.value else "0").classes("text-grey-7 w-4 text-center")
    sw.on_value_change(lambda e: shown.set_text("1" if e.value else "0"))
    if p["tooltip"]:
        sw.tooltip(p["tooltip"])
    return _Holder(lambda: "1" if sw.value else "0")


def _add_rgb_row(ui, p, cur, count):
    """Farbe als Zahlen im Textfeld (nur so breit wie noetig, Experten aendern sie von Hand), Taste 'Farbe wählen' (Mini-Farbtest) und Felder mit der eingestellten Farbe.
    count: 3 (RGB) oder 6 (RGB2: zwei Farben im Wechsel). Rueckgabe: das Eingabefeld (value = Text der Zahlen)."""
    from _web.web_i18n import tr
    with ui.row().classes("w-full items-center no-wrap gap-3"):
        ui.label(p["title"]).classes("w-48 shrink-0")
        inp = ui.input(value=str(cur)).props("outlined dense").style("width: %dch; flex: none" % (14 if count == 3 else 24))
        button = ui.button(tr("Farbe wählen")).props("outline no-caps dense").classes("shrink-0")
        swatches = [ui.element("div").style("width: 44px; height: 32px; border: 1px solid #888; border-radius: 4px; flex: none") for _ in range(count // 3)]

    def show():
        vals = parse_rgb(inp.value, count)
        for i, sw in enumerate(swatches):
            if vals is None:
                sw.style("background: repeating-linear-gradient(45deg, #fff, #fff 4px, #ddd 4px, #ddd 8px)")
            else:
                sw.style("background: rgb(%d,%d,%d)" % tuple(vals[3 * i:3 * i + 3]))

    async def pick():
        from _web import web_colorcheck
        from _web.web_i18n import tr
        vals = parse_rgb(inp.value, count) or [0] * count
        names = [tr("Farbe (R, G, B)")] if count == 3 else [tr("Farbe 1 (R1, G1, B1)"), tr("Farbe 2 (R2, G2, B2)")]
        slots = [(names[i], tuple(vals[3 * i:3 * i + 3])) for i in range(count // 3)]
        ctrl = _main_ctrl()
        if ctrl is None:
            return
        res = await web_colorcheck.open_mini(ctrl, None, title=tr("Mini-Farbtest"), slots=slots, led=(0, 1, 0), passive=True)  # LED 0, Kanal 0: nur die Heartbeat-LED; die Nummer kann im Mini-Farbtest von Hand geaendert werden; gesendet wird erst bei einer Farbaenderung  # v1.13
        if res:
            inp.set_value(rgb_text([v for c in res for v in c]))
    inp.on_value_change(lambda _e: show())
    button.on_click(pick)
    show()
    if p["tooltip"]:
        inp.tooltip(p["tooltip"])
    return inp



LED_OPTION_COLORS = {"1": "#e0e0e0", "2": "#ffe44d", "3": "#4de8f0", "4": "#ff5c6e", "5": "#7ee07e", "6": "#6f8fff"}  # v1.10


def _add_led_buttons(ui, options, initial):  # v1.10
    """LED Kanal Auswahl als farbige Tasten (Gelb, Zyan, Rot, Gruen, Blau). Die gewaehlte Taste hat Rahmen und Fettschrift. Rueckgabe: Holder mit dem Wert."""  # v1.10
    state = {"v": initial if initial in options else options[0]}  # v1.10
    buttons = {}  # v1.10

    def style(v):  # v1.10
        sel = state["v"] == v  # v1.10
        return ("background-color: %s !important; color: #222 !important; opacity: %s; border: %s; font-weight: %s; min-width: 7em; text-transform: none;"  # v1.10
                % (LED_OPTION_COLORS.get(v, "#e0e0e0"), "1" if sel else "0.45", "3px solid #1976d2" if sel else "3px solid transparent", "bold" if sel else "normal"))  # v1.10

    def choose(v):  # v1.10
        state["v"] = v  # v1.10
        for k, b in buttons.items():  # v1.10
            b.style(replace=style(k))  # v1.10
    with ui.row().classes("w-full items-center gap-3"):  # v1.10
        for v in options:  # v1.10
            b = ui.button(LED_OPTION_LABELS[v], on_click=lambda _e, v=v: choose(v)).props("unelevated no-caps")  # v1.10
            b.style(replace=style(v))  # v1.10
            buttons[v] = b  # v1.10
    return _Holder(lambda: state["v"])  # v1.10


# ------------------------------------------------------------------ Dialog (Event-Loop)
async def _other_async(spec: dict, values: dict):
    from nicegui import ui
    inputs = {}
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[820px] max-w-full"):
            ui.label(spec["title"]).classes("text-h6")
            ui.label(spec["description"]).classes("mll-desc").style(
                # "white-space: pre-line; border: 1px solid #ccc; padding: 6px; width: 100%; max-height: 14em; overflow: auto")  # v1.28 (entfallen)
                "white-space: pre-line; border: 1px solid #ccc; padding: 6px; width: 100%; max-height: 14em; overflow: auto; flex: none")  # v1.28: nicht zusammendruecken, wenn die Eingabefelder nicht auf den Bildschirm passen
            radio = chan = None
            builder = None  # v1.15
            if spec["led_options"]:
                try:  # v1.21
                    from _web.web_i18n import tr as _tr_rgb  # v1.21
                except ImportError:  # v1.21
                    _tr_rgb = lambda t: t  # v1.21
                ui.label(_tr_rgb("LED RGB-Anschluss Auswahl")).classes("text-bold")  # v1.21
                radio = _add_led_buttons(ui, spec["led_options"], values.get("option", spec["led_initial"]))  # v1.10
            if spec["channel"]:
                cval = values.get("channel", spec["channel"]["value"])  # v1.09
                if parse_int(cval) is not None:  # v1.09: Zahl: Feld wie die anderen Zahlenfelder
                    # cnum = _stepper(ui, parse_int(cval), 0, 99999, 1, "w-48")  # v1.20: breiter, Beschriftung wurde abgeschnitten  # v1.34 (entfallen)
                    last = M02.LED_CHANNELS - 1  # v1.34
                    cnum = _stepper(ui, min(parse_int(cval), last), 0, last, 1, "w-48")  # v1.34
                    cnum.props("label=\"%s\"" % spec["channel"]["label"])  # v1.09
                    if spec["channel"].get("tooltip"):  # v1.20
                        cnum.tooltip(spec["channel"]["tooltip"])  # v1.20
                    # chan = _Holder(lambda: str(int(cnum.value or 0)))  # v1.09  # v1.34 (entfallen)
                    chan = _Holder(lambda: str(min(max(int(cnum.value or 0), 0), last)))      # die Grenzen des Feldes gelten sonst nur beim Verlassen, nicht bei Enter  # v1.34
                else:  # v1.09
                    chan = ui.input(label=spec["channel"]["label"], value=cval).props("outlined dense").classes("w-40")  # v1.09
                    if spec["channel"].get("tooltip"):  # v1.20
                        chan.tooltip(spec["channel"]["tooltip"])  # v1.20
            with ui.column().classes("w-full gap-1"):
                keys_all = [q["key"] for q in spec["params"]]  # v1.11
                for p in spec["params"]:
                    p = dict(p, title=single_target_title(p["title"], keys_all))  # v1.11: Zielvariable ohne die 1, wenn es nur eine gibt
                    cur = values.get("params", {}).get(p["key"], p["value"])
                    if p["key"] in ("...", "…") and LB.is_builder_func(spec.get("func")):  # v1.15: Baukasten statt Texteingabe (Logic)
                        from _web.web_i18n import tr as _tr  # v1.15
                        builder = LB.LogicBuilder(ui, cur, spec.get("variables") or [], _tr, p["title"])  # v1.15
                        inputs[p["key"]] = builder  # v1.15
                        continue  # v1.15
                    if p["type"] == "List":
                        opts = list(p["options"] or [])
                        if cur not in opts:
                            opts.append(cur)
                        w = ui.select(opts, value=cur, label=p["title"]).props("outlined dense").classes("w-full")
                    else:
                        w = None  # v1.08
                        if p.get("plain", True):  # v1.08: Optionen wie Inv oder pf veraendern den Wert: nur das Textfeld
                            if p["key"] in HUE_KEYS and parse_int(cur) is not None:  # v1.26
                                w = _add_hue_row(ui, p, cur)  # v1.08
                            elif p.get("ptype") == "Time" and parse_time_ms(cur) is not None:  # v1.08
                                w = _add_time_row(ui, p, cur, parse_time_ms(cur))  # v1.08
                            elif p.get("ptype") in ("RGB", "RGB2") and parse_rgb(cur, 3 if p.get("ptype") == "RGB" else 6) is not None:  # v1.11
                                w = _add_rgb_row(ui, p, cur, 3 if p.get("ptype") == "RGB" else 6)  # v1.11
                            elif p.get("ptype") == "" and str(p.get("mn", "")).strip() == "0" and str(p.get("mx", "")).strip() == "1" and parse_int(cur) in (0, 1):  # v1.11
                                w = _add_flag_row(ui, p, cur)  # v1.11
                            elif p.get("ptype") == "" and slider_range(p.get("mn", ""), p.get("mx", ""), cur):  # v1.08
                                w = _add_number_row(ui, p, cur, slider_range(p.get("mn", ""), p.get("mx", ""), cur))  # v1.08
                        if w is None:  # v1.08
                            w = ui.input(label=p["title"], value=str(cur)).props("outlined dense").classes("w-full")  # v1.08
                            if p["tooltip"]:  # v1.08
                                w.tooltip(p["tooltip"])  # v1.08
                            if p.get("ptype") == "Mode" and p.get("plain", True):  # v1.17: Flags zum Anklicken (OptCtrPar, CtrMode, RandMode)
                                _add_flags_picker(ui, p, w)  # v1.17
                        inputs[p["key"]] = w  # v1.08
                        continue  # v1.08
                    if p["tooltip"]:
                        w.tooltip(p["tooltip"])
                    inputs[p["key"]] = w

            def collect():
                return {"params": {k: w.value for k, w in inputs.items()},
                        "option": radio.value if radio else None,
                        "channel": chan.value if chan else None}

            with ui.row().classes("justify-end w-full"):
                ui.button("Abbrechen", on_click=lambda: dlg.submit((None, None))).props("flat").classes("mll-cancel")
                def try_ok():  # v1.15: Eingaben des Baukastens pruefen, bevor das Fenster schliesst
                    errs = builder.errors() if builder else []  # v1.15
                    if errs:  # v1.15
                        builder.show_errors(errs)  # v1.15
                        return  # v1.15
                    dlg.submit(("ok", collect()))  # v1.15
                ui.button("Ok", on_click=try_ok).classes("mll-default")  # v1.15
        # res = await dlg  # v1.33 (entfallen)
        try:  # v1.33
            res = await dlg  # v1.33
        finally:  # v1.33
            _hue_direct(False)  # v1.33
        wd.safe_delete(dlg)
    return res


def _sheet_variables() -> list:  # v1.15
    """Variablen der aktuellen Tabelle (Parameter vom Typ Var der Makros in der Spalte Beleuchtung, Namen in Logic-Ausdruecken)."""  # v1.15
    try:
        sheet = P01.ActiveSheet  # v1.15
        lib = PG.ThisWorkbook.Sheets(M02.LIBMACROS_SH)  # v1.15
    except Exception:                                  # noqa: BLE001  # v1.15
        logger.debug("Variablen der Tabelle: Module nicht erreichbar", exc_info=True)  # v1.15
        return []  # v1.15
    par_cache: dict = {}  # v1.15
    var_cache: dict = {}  # v1.15

    def par_names_of(name):  # v1.15
        if name not in par_cache:  # v1.15
            par_cache[name] = None  # v1.15
            row = M09SM.Find_Macro_in_Lib_Macros_Sheet(name + "(")  # v1.15
            if row and lib is not None:  # v1.15
                text = str(lib.Cells(row, M02.SM_Macro_COL)).split("§")[0]  # v1.18: ohne Kommentar der Zelle
                if "(" in text:  # v1.15
                    inner = text.split("(", 1)[1].rsplit(")", 1)[0]  # v1.15
                    par_cache[name] = [x.strip() for x in LB.split_args(inner)]  # v1.15
        return par_cache[name]  # v1.15

    def is_var_par(par):  # v1.16: Typ aus der Tabelle Par_Description lesen, ohne Fehlermeldung bei unbekannten Namen
        if not var_cache:  # v1.16
            try:  # v1.16
                sh = PG.ThisWorkbook.Sheets(M02.PAR_DESCR_SH)  # v1.16
                for r_ in range(getattr(M10, "__FirstDatRow", 2), M30.LastUsedRowIn(sh) + 1):  # v1.16
                    n_ = str(sh.Cells(r_, M10.ParName_COL))  # v1.16
                    if n_ and n_ not in var_cache:  # v1.16
                        var_cache[n_] = str(sh.Cells(r_, M10.ParType_COL)) == "Var"  # v1.16
            except Exception:                              # noqa: BLE001  # v1.16
                logger.debug("Par_Description nicht gelesen", exc_info=True)  # v1.16
                var_cache["DstVar"] = True  # v1.16
        return var_cache.get(par, False)  # v1.16
    names: list = []  # v1.15
    try:  # v1.15
        for row in range(M02.FirstDat_Row, M30.LastUsedRow() + 1):  # v1.15
            cell = str(sheet.Cells(row, M25.Config__Col))  # v1.15
            if "(" in cell:  # v1.15
                names += LB.variables_in_line(cell, par_names_of, is_var_par)  # v1.15
    except Exception:                                  # noqa: BLE001  # v1.15
        logger.debug("Variablen der Tabelle nicht gelesen", exc_info=True)  # v1.15
    return LB.unique_sorted(names)  # v1.15


# ------------------------------------------------------------------ Klasse
def ValToParVal(Prefix, val):
    """Präfix (Option pf=...) vom Wert des Parameters abziehen, damit der Anwender nur den Namen sieht (8.12.25: Juergen)"""
    return val[len(Prefix):] if Prefix != "" and val[:len(Prefix)] == Prefix else val


def ParValToVal(Prefix, val):
    """Präfix wieder vorsetzen; nur bei Variablen, nicht bei Zahlen (11.2.26)"""
    return val if IsNumeric(val) else Prefix + val


class UserForm_Other:
    MAX_PAR_CNT = 14

    def __init__(self):
        self.UserForm_Res = ""
        self.ParList = []
        self.FuncName = ""
        self.TypA = vbObjectInitialize((self.MAX_PAR_CNT,), String)
        self.MinA = vbObjectInitialize((self.MAX_PAR_CNT,), Variant)
        self.MaxA = vbObjectInitialize((self.MAX_PAR_CNT,), Variant)
        self.ParName = vbObjectInitialize((self.MAX_PAR_CNT,), String)
        self.Invers = vbObjectInitialize((self.MAX_PAR_CNT,), Boolean)
        self.Prefix = vbObjectInitialize((self.MAX_PAR_CNT,), String)         # Präfix der Parameter (Option pf=...)
        self.ParamVar = {}
        self.Controls = {}

    def Show_UserForm_Other(self, Par, Name, Description, LedChannels, Show_Channel, LED_Channel,
                            Def_Channel):  # v1.31
        self.UserForm_Res = ""
        self.title = M09.Get_Language_Str("Parametereingabe der '") + Name + M09.Get_Language_Str("' Funktion")
        self.FuncName = Name
        self.Show_Channel_Type = Show_Channel
        if Description == "":
            Description = (M09.Get_Language_Str("Noch keine Beschreibung zur Funktion '") + Name
                           + M09.Get_Language_Str("' vorhanden ;-("))
        self.ParList = Split(Par, ",")
        uses_cx = M30.Is_Contained_in_Array("Cx", self.ParList) or M30.Is_Contained_in_Array("B_LED_Cx", self.ParList)

        led_options = available_led_options(LedChannels) if uses_cx else None
        led_initial = led_options[0] if led_options else "1"

        # OldCmdLine = P01.Cells(P01.ActiveCell().Row, M25.Config__Col)  # v1.35 (entfallen)
        OldCmdLine = macro_edit.library_call(P01.Cells(P01.ActiveCell().Row, M25.Config__Col).Value or '')  # die Zahl der LEDs steht im Makronamen (ConstrWarnLight12)  # v1.35
        UseOldParams = False
        OldParams = None
        if Len(OldCmdLine) > Len(Name) and Left(OldCmdLine, Len(Name) + 1) == Name + "(":
            UseOldParams = True
            OldParams = Split(Trim(Replace(Mid(OldCmdLine, Len(Name) + 2), ")", "")), ",")

        channel = None
        if Show_Channel != M10.CHAN_TYPE_NONE:
            channel = {"label": tr("LM-Ausgang"), "value": "1", "tooltip": tr("Nummer des LichtMaschinen Ausgangs")}  # v1.19: Lichtmaschine Ausgang; v1.20 Tooltip  # v5.74
            if Show_Channel == M10.CHAN_TYPE_SERIAL:
                channel = {"label": M09.Get_Language_Str("Sound Kanal"), "value": str(LED_Channel), "tooltip": tr("Nummer des LichtMaschinen Ausgangs")}  # v1.20: Tooltip  # v5.74
            elif Show_Channel == M10.CHAN_TYPE_LED:
                channel["value"] = str(LED_Channel if UseOldParams else Def_Channel)

        params = []
        self.ParamVar = {}
        Nr = 0
        UsedParNr = 0
        for p in self.ParList:
            p = Trim(p)
            if p == "":  # v5.75: Makro ohne Parameter (Use_DMX512): Split("") liefert in Python ein leeres Element, das kein Eingabefeld bekommen darf (Issue 97)
                continue  # v5.75
            if Left(p, 1) != "#" and InStr(" Cx B_LED_Cx ", " " + p + " ") == 0:
                if UsedParNr >= self.MAX_PAR_CNT:
                    P01.MsgBox("Internal error: The number of parameters is to large in Show_UserForm_Other()",
                               vbCritical, "Internal Error")
                    M30.EndProg()
                ParVal = ""
                Typ, Min, Max, Def, Opt, InpTxt, Hint = M10.Get_Par_Data(p)
                if UseOldParams:
                    if Typ == "RGB":
                        if Nr + 2 <= UBound(OldParams):                         # nur wenn die drei Werte in der Zelle stehen (sonst Vorgabe, zum Beispiel bei "Name(" aus der Grafik)  # v1.06
                            ParVal = self.Get_RGB_from_OldParams(OldParams, Nr, 3)  # v1.06
                        Nr = Nr + 2
                    elif Typ == "RGB2":
                        if Nr + 5 <= UBound(OldParams):  # v1.06
                            ParVal = (self.Get_RGB_from_OldParams(OldParams, Nr, 3) + "  "  # v1.06
                                      + self.Get_RGB_from_OldParams(OldParams, Nr + 3, 3))  # v1.06
                        Nr = Nr + 5
                    else:
                        if Nr <= UBound(OldParams):
                            ParVal = OldParams(Nr)
                ParVal = Trim(ParVal)
                self.Prefix[UsedParNr] = ''                                                       # Version K  # v1.04
                self.TypA[UsedParNr] = Typ
                self.MinA[UsedParNr] = Min
                self.MaxA[UsedParNr] = Max
                self.ParName[UsedParNr] = p
                UsedParNr = UsedParNr + 1
                SelectValues = None
                plain = True                                                                # v1.08: False bei den Optionen Inv, pf und ... (Wert wird veraendert): nur Textfeld
                if norm(Opt) != "":
                    for OptionValue in Split(Opt, ";"):
                        OptionValue = Trim(OptionValue)
                        if OptionValue.lower().startswith("values:"):
                            SelectValues = Trim(Mid(OptionValue, 8)).split(",")
                        else:
                            for o in Split(OptionValue, " "):
                                Parts = Split(o, "=")
                                key = Parts(0)
                                if key in ("w", "wn"):
                                    pass                         # Breite: im Web nicht noetig
                                elif key == "Inv":
                                    plain = False  # v1.08
                                    self.Invers[UsedParNr - 1] = True
                                    ParVal = 1 if ParVal == 0 else 0
                                elif key == "pf":                                        # Version K: Praefix fuer das Argument (08.12.25: Juergen)  # v1.04
                                    plain = False  # v1.08
                                    self.Prefix[UsedParNr - 1] = Parts(1)  # v1.04
                                    ParVal = ValToParVal(Parts(1), ParVal)  # v1.04
                                elif key in ("...", "…"):
                                    plain = False  # v1.08
                                    if UseOldParams:
                                        for i in range(UsedParNr + 1, UBound(OldParams) + 1):
                                            ParVal = ParVal + ", " + Trim(OldParams(i))
                                else:
                                    P01.MsgBox("Internal Error: Unknown option '" + o + "' in parameter '"
                                               + str(norm(InpTxt)) + "'", vbCritical, "Internal Error")
                                    M30.EndProg()
                validListEntry = False
                if SelectValues:
                    for SelectValue in SelectValues:
                        SelectValue = Trim(SelectValue)
                        if SelectValue != "" and SelectValue == ParVal:
                            validListEntry = True
                if ParVal == "":
                    ParVal = Def
                    validListEntry = True
                if Typ == "List":  # v1.07: Mode hat keine feste Auswahl (OptCtrPar: Flags und Zahlen)
                    if not validListEntry:
                        P01.MsgBox(Replace(Replace(Replace(M09.Get_Language_Str(
                            "Fehler: Der Parameter '#1#' hat einen ungültigen Wert #2#. Der Parameter wird auf den "
                            "Standardwert #3# zurückgesetzt."), "#1#", p), "#2#", ParVal), "#3#", Def),
                            vbCritical, M09.Get_Language_Str("Ungültiger Parameter"))
                        ParVal = Def
                self.Controls["Par" + str(UsedParNr)] = ParVal
                self.Controls["LabelPar" + str(UsedParNr)] = str(norm(InpTxt))
                wtype = MLL_TYPE_TO_WIDGET.get(str(norm(Typ)), "String")
                params.append({"key": p, "title": str(norm(InpTxt)), "tooltip": str(norm(Hint)),
                               "type": wtype, "options": [Trim(s) for s in (SelectValues or []) if Trim(s) != ""],
                               "value": "" if norm(ParVal) == "" else str(norm(ParVal)),
                               "ptype": str(norm(Typ)), "mn": str(norm(Min)), "mx": str(norm(Max)), "plain": plain})  # v1.08
            if p == "Cx" or p == "B_LED_Cx":
                if UseOldParams and Nr <= UBound(OldParams):                  # steht in der Zelle nur der Makroname ("Name(", zum Beispiel aus der Grafik) oder weniger Parameter: Vorgabe nehmen  # v1.05
                    v = option_value_for(Trim(OldParams(Nr)), p == "B_LED_Cx")
                    if v is None:
                        P01.MsgBox(M09.Get_Language_Str("Fehler beim Lesen der bestehenden Kanalbezeichnung '")
                                   + Trim(OldParams(Nr)) + "'", vbCritical,
                                   M09.Get_Language_Str("Unbekannte Kanalbezeichnung"))
                    else:
                        led_initial = v
            Nr = Nr + 1

        for q_nr, q in enumerate(params):  # v1.12: Bezeichnung 'Zielvariable' ohne die 1 auch in den Fehlermeldungen
            q_old = q["title"]  # v1.14
            q["title"] = single_target_title(q["title"], [x["key"] for x in params])  # v1.12
            if q["title"] != q_old and q["key"] == "DstVar1":  # v1.14: nur eine Zielvariable: Hinweis auf die Namen der weiteren Zustaende
                q["tooltip"] = (str(q["tooltip"]) + "\n" if q["tooltip"] else "") + tr("Hier wird der Name für den Zustand 0 eingegeben, zum Beispiel Test0. Die Variablen für die weiteren Zustände heißen dann Test1, Test2, … (Zielvariable 1, 2, … in der Beschreibung).")  # v1.14
        for q_nr, q in enumerate(params, 1):  # v1.12
            if "LabelPar" + str(q_nr) in self.Controls:  # v1.12
                self.Controls["LabelPar" + str(q_nr)] = q["title"]  # v1.12
        variables = []  # v1.15
        if LB.is_builder_func(Name):  # v1.15: Bezeichnungen, Beschreibung und Variablen der aktuellen Tabelle fuer den Baukasten
            for q_nr, q in enumerate(params, 1):  # v1.15
                if q["key"] == "DstVar":  # v1.15
                    q["title"] = tr("Ergebnisvariable")  # v1.15
                elif q["key"] in ("...", "…"):  # v1.15
                    q["title"] = tr("Bedingungen")  # v1.15
                if "LabelPar" + str(q_nr) in self.Controls:  # v1.15
                    self.Controls["LabelPar" + str(q_nr)] = q["title"]  # v1.15
            Description = tr("Das Ergebnis ist 1, wenn mindestens eine Bedingung zutrifft. Eine Bedingung trifft zu, wenn alle Eingänge in ihr zutreffen. „nicht“ kehrt einen Eingang um.\nBeispiel: Das Signal zeigt Halt, wenn (Schalter A und Schalter B) oder (A und nicht C) oder D gesetzt ist.\nDas Ergebnis wird in der Ergebnisvariable gespeichert und kann in anderen Zeilen als Eingang benutzt werden.")  # v1.15
            variables = _sheet_variables()  # v1.15
        spec = {"title": self.title, "description": str(Description), "led_options": led_options, "func": Name, "variables": variables,  # v1.15
                "led_initial": led_initial, "channel": channel, "params": params}  # v1.31
        values: dict = {}
        while True:
            action, vals = wd.call_in_loop(_other_async, spec, values, default=(None, None))
            if action is None:
                self.UserForm_Res = "<Abort>"
                break
            values = vals
            self._apply_values(vals)
            res = self.Create_Result()                         # Pruefungen des Originals
            if res:
                self.UserForm_Res = res
                break
            # ungueltige Eingabe: Meldung wurde angezeigt, Dialog bleibt mit den Eingaben offen
        P01.ActiveSheet.Redraw_table()

    def _apply_values(self, vals):
        """Werte des Dialogs in die Variablen schreiben, die Create_Result/Check_* lesen."""
        for i in range(self.MAX_PAR_CNT):
            name = self.ParName[i]
            if name in vals["params"]:
                self.ParamVar[name] = Var(vals["params"][name])
                self.Controls["Par" + str(i + 1)] = vals["params"][name]
        self.RB_Option_Button_var = Var(vals["option"] if vals["option"] is not None else "1")
        self.LED_Channel_TextBox_svar = Var(vals["channel"]) if vals["channel"] is not None else None

    # -------------------------------------------------------------- Prüfungen und Ergebnis (aus dem Excel-Programm)
    def Check_Limit_to_MinMax(self, ParNr, Value):
        fn_return_value = None
        Msg = String()

        ValidRangeTxt = String()
        # Return true if its within the alowed range
        ValidRangeTxt = vbCr + M09.Get_Language_Str('Bitte einen Wert zwischen ') + self.MinA(ParNr - 1) + M09.Get_Language_Str(' und ') + self.MaxA(ParNr - 1) + M09.Get_Language_Str(' eingeben.')
        if Value == '':
            Msg = M09.Get_Language_Str('leer.') + ValidRangeTxt
        elif not IsNumeric(Value):
            Msg = M09.Get_Language_Str('keine gültige Zahl.') + ValidRangeTxt
        # elif CStr(Round((int(Value)), 0)) != CStr(Value):  # v1.34 (entfallen)
        elif not re.fullmatch(r'-?(0|[1-9][0-9]*)', CStr(Value)):          # int("1.5") bricht ab  # v1.34
            Msg = M09.Get_Language_Str('nicht Ganzzahlig.') + ValidRangeTxt
        elif self.MinA(ParNr - 1) != '' and int(Value) < P01.val(self.MinA(ParNr - 1)):
            Msg = M09.Get_Language_Str('zu klein!' + vbCr + 'Der Minimal zulässiger Wert ist: ') + self.MinA(ParNr - 1)
        elif self.MaxA(ParNr - 1) != '' and int(Value) > P01.val(self.MaxA(ParNr - 1)):
            Msg = M09.Get_Language_Str('zu groß!' + vbCr + 'Der Maximal zulässige Wert ist: ') + self.MaxA(ParNr - 1)
        if Msg != '':
            P01.MsgBox(M09.Get_Language_Str('Der Parameter \'') + self.Controls.get('LabelPar' + str(ParNr),"key not found") + M09.Get_Language_Str('\' ist ') + Msg, vbInformation, M09.Get_Language_Str('Bereichsüberschreitung'))
        else:
            fn_return_value = True
        return fn_return_value

    def Check_Txt_Limit_to_MinMax(self, ParNr, Value):
        _fn_return_value = None
        Msg = String()
        # 03.03.23 Juergen
        # Return true if its within the alowed range
        Msg = ''
        if self.MinA(ParNr - 1) != '' and Len(Value) < P01.val(self.MinA(ParNr - 1)):
            Msg = M09.Get_Language_Str('zu kurz!' + vbCr + 'Die minimal zulässiger Länge ist: ') + self.MinA(ParNr - 1)
        elif self.MaxA(ParNr - 1) != '' and Len(Value) > P01.val(self.MaxA(ParNr - 1)):
            Msg = M09.Get_Language_Str('zu lang!' + vbCr + 'Die maximal zulässige Länge ist: ') + self.MaxA(ParNr - 1)
        if Msg != '':
            P01.MsgBox(M09.Get_Language_Str('Der Parameter \'') + self.Controls.get('LabelPar' + str(ParNr),"key not found") + M09.Get_Language_Str('\' ist ') + Msg, vbInformation, M09.Get_Language_Str('Bereichsüberschreitung'))
        else:
            _fn_return_value = True
        return _fn_return_value

    def Check_Variable_Name(self, ParNr, value):
        # 01.02.26: Juergen - Name einer LED-Variablen pruefen (Buchstaben, Ziffern, Unterstrich; beginnt mit einem Buchstaben)
        if not M30.IsValidVariableName(str(value)):
            P01.MsgBox(Replace(M09.Get_Language_Str('Der Parameter \'#1#\' hat einen ungültigen Variablennamen'), '#1#', self.Controls.get('LabelPar' + str(ParNr), 'key not found')), vbInformation, M09.Get_Language_Str('Ungültigen Variablennamen'))
            return False
        return True

    def Check_Time_String(self, ParNr):
        fn_return_value = None
        ValidRangeTxt = String()

        Parts = Variant()
        ValidRangeTxt = vbCr + M09.Get_Language_Str('Bitte einen Zeit zwischen ') + self.MinA(ParNr - 1) + M09.Get_Language_Str(' ms und ') + self.MaxA(ParNr - 1) + M09.Get_Language_Str(' ms eingeben.' + vbCr + 'Die Zeitangabe kann auch eine der folgenden Einheit enthalten:' + vbCr + ' Min, Sec, ms ' + vbCr + 'Achtung: Zwischen Zahl und Einheit muss ein Leerzeichen stehen.' + vbCr + 'Beispiel: 3 Sec')
        with_1 = self.Controls['Par' + str(ParNr)]
        if type(with_1) == str:
            Parts = Split(Trim(Replace(with_1, ',', '.')), ' ')  # v1.03 Komma als Dezimalzeichen
        else:
            Parts = Split(Trim(Replace(with_1.Value, ',', '.')), ' ')
        ValidUnits = " Min Sek sek Sec sec Ms ms "
        Err = UBound(Parts) != 1
        if not Err:
            Err = not IsNumeric(Parts(0))
        if not Err:
            Err = InStr(ValidUnits, ' ' + Parts(1) + ' ') == 0
        if Err:
            P01.MsgBox(M09.Get_Language_Str('Der Parameter \'') + self.ParName(ParNr - 1) + M09.Get_Language_Str('\' ist ungültig') + ValidRangeTxt, vbInformation, M09.Get_Language_Str('Ungültiger Parameter'))
            return fn_return_value
        else:
            select_0 = LCase(Parts(1))
            if (select_0 == 'min'):
                value = int(float(Parts(0)) * 60 * 1000 + 0.5)  # v1.03 (P01.val schnitt 0.5 auf 0 ab)
            elif (select_0 == 'sec') or (select_0 == 'sek'):
                value = int(float(Parts(0)) * 1000 + 0.5)
            elif (select_0 == 'ms'):
                value = int(float(Parts(0)) + 0.5)
            else:
                P01.MsgBox('Internal error: Unknown unit \'' + Parts(1) + '\' in Check_Time_String()', vbCritical, 'Internal error')
                M30.EndProg()
            if not self.Check_Limit_to_MinMax(ParNr, value):  # v1.03 (liefert bei einem Fehler None, nicht False)
                return fn_return_value
        fn_return_value = True
        return fn_return_value

    def Check_RGB_List(self, TypStr, Value, ParNr):
        fn_return_value = None
        s = Variant()

        Err = Boolean()

        ExpCnt = Long()
        if TypStr == 'RGB':
            ExpCnt = 3
        else:
            ExpCnt = 6
        if UBound(Split(Value, ',')) != ExpCnt - 1:
            P01.MsgBox(Replace(M09.Get_Language_Str('Fehler: Es müssen #1# Farbwerte zwischen 0 und 255 angegeben werden'), '#1#', ExpCnt), vbCritical, M09.Get_Language_Str('Anzahl der angegebenen Farbwerte ist falsch'))
            return fn_return_value
        for s in Split(Value, ','):
            if not IsNumeric(Trim(s)):
                Err = True
            if not Err:
                Err = P01.val(s) < 0 or P01.val(s) > 255 or InStr(Value, '.') > 0
            if Err:
                P01.MsgBox(Replace(M09.Get_Language_Str('Fehler der Parameter \'#1#\' ist ungültig.' + vbCr + 'Die Farbwerte müssen im Bereich von 0 bis 255 liegen'), '#1#', self.ParName[ParNr - 1]), vbCritical, M09.Get_Language_Str('Ungültiger RGB Parameter'))
                return fn_return_value
        fn_return_value = Value
        return fn_return_value

    def Check_Par_with_ErrMsg(self, ParNr, value):
        fn_return_value = None  # v1.04: bei einem Fehler None (Create_Result prueft auf None; vorher "": ein ungueltiger Wert, zum Beispiel eine leere Zielvariable, wurde trotz Meldung uebernommen)
        VarLabel = String()

        ShowErr = Boolean()
        if ParNr > self.MAX_PAR_CNT:
            P01.MsgBox('Internal error in Check_Range', vbCritical,'Internal error in Check_Range')
            M30.EndProg()
        paramName = self.ParName[ParNr-1]
        parVariable = self.ParamVar.get(paramName)
        value = parVariable.get()
        VarLabel = self.Controls.get('LabelPar' + str(ParNr), paramName) if hasattr(self, 'Controls') else paramName
        select_1 = self.TypA(ParNr - 1)
        if (select_1 == ''):
            if not self.Check_Limit_to_MinMax(ParNr, value):  # v1.03 (liefert bei einem Fehler None, nicht False)
                return fn_return_value
        elif (select_1 == 'Time'):
            if IsNumeric(value):
                value = Int(value)
                if not self.Check_Limit_to_MinMax(ParNr, value):  # v1.03 (liefert bei einem Fehler None, nicht False)
                    return fn_return_value
            else:
                if not self.Check_Time_String(ParNr):  # v1.03 (liefert bei einem Fehler None)
                    return fn_return_value
                value = Replace(Trim(value), ',', '.')  # v1.03 im Makro steht der Punkt als Dezimalzeichen
        elif (select_1 == 'Var'):
            ShowErr = ( value == '' )
            if not ShowErr:
                if Left(value, Len('#InCh')) != '#InCh':
                    ShowErr = not Like(Left(value, 1), '[_a-zA-Z]')
            if ShowErr:
                P01.MsgBox(Replace(M09.Get_Language_Str('Fehler: Der Parameter \'#1#\' muss einen gültigen Variablennamen enthalten'), '#1#', VarLabel), vbCritical, M09.Get_Language_Str('Ungültiger Variablenname'))
                return fn_return_value
        elif (select_1 == 'Txt'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'SheetName'):
            # 03.03.23 Juergen
            if self.Check_Txt_Limit_to_MinMax(ParNr, value) == False:
                return fn_return_value
            if not M30.WorksheetExists(value):
                P01.MsgBox(M09.Get_Language_Str('Der angegebene Blattname existiert nicht: \'') + value + '\'', vbCritical, M09.Get_Language_Str('Fehler beim Einbinden eines Blattes'))
                return fn_return_value
        elif (select_1 == 'Mode'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'List'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'PinList'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'PinNr'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'Logic'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'OutList'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'InpVar'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'GVarNr'):
            Debug.Print('ToDo: Check parameter typ \'' + self.TypA(ParNr - 1) + '\'')
        elif (select_1 == 'RGB') or (select_1 == 'RGB2'):
            value = self.Check_RGB_List(self.TypA(ParNr - 1), Replace(Trim(M30.Replace_Multi_Space(Replace(value, ',', ' '))), ' ', ', '), ParNr)
            if value == "":  # v1.02: leere Eingabe ist ein Fehler (None)
                value = None
            fn_return_value = value  # v1.02: gibt den geprueften Farbwert zurueck (Check_RGB_List liefert bei einem Fehler None)
            return fn_return_value
        elif (select_1 == 'CmpMod'):
            if InStr(' ' + M02.L2V_COM_OPERATORS + ' ', ' ' + value + ' ') == 0:
                P01.MsgBox(Replace(Replace(M09.Get_Language_Str('Fehler: Der Parameter \'#1#\' muss eine der folgenden Vergleichsoperatoren enthalten:' + vbCr + '  #2#'), '#1#', VarLabel), '#2#', M02.L2V_COM_OPERATORS), vbCritical, M09.Get_Language_Str('Ungültiger Vergleichsoperator'))
                return fn_return_value
        elif (select_1 == 'MB_LED'):
            # if ( IsNumeric(value) and  ( int(value) < 0 or int(value) > 16 ) )  or  ( not IsNumeric(value) and int(InStr(' ' + M02.MB_LED_NR_STR + ' ', ' ' + value + ' ')) == 0 ) :  # v1.32 (entfallen)
            if ( IsNumeric(value) and  ( int(value) < 0 or int(value) > 16 ) )  or  ( not IsNumeric(value) and value not in M02.MB_LED_NR_STR.split() and M06SW.Alias_To_Output_Pin(value) == '' ) :  # v1.32
                P01.MsgBox(Replace(Replace(M09.Get_Language_Str('Fehler: Der Parameter \'#1#\' muss eine der folgenden Werte enthalten:' + vbCr + '  #2#'), '#1#', VarLabel), '#2#', '0 - 16, D2 - D5, D7 - D13, A0 - A5, ' + M09.Get_Language_Str('Pin-Alias (zum Beispiel KEY80_P1) oder auf ESP32 und Pico GPIO17')), vbCritical, M09.Get_Language_Str('Ungültige LED Bezeichnung'))  # v1.32
                return fn_return_value
        elif (select_1 == M02.VT_LEDOrName):
            # Either a LED number or a LED variable name                              01.02.26: Juergen
            if not IsNumeric(value):
                if self.Check_Variable_Name(ParNr, value) == False:
                    return fn_return_value
            else:
                if not self.Check_Limit_to_MinMax(ParNr, value):  # v1.01 (Check_Limit_to_MinMax liefert bei einem Fehler None, nicht False)
                    return fn_return_value
        elif (select_1 == M02.VT_LEDName):
            # a LED-Name                                                              01.02.26: Juergen
            if self.Check_Variable_Name(ParNr, value) == False:
                return fn_return_value
        else:
            P01.MsgBox('Internal error: Unknown parameter Typ: \'' + self.TypA(ParNr - 1) + '\'', vbCritical, 'Internal Error')
            M30.EndProg()
        fn_return_value = value
        return fn_return_value

    def Get_RGB_from_OldParams(self, OldParams, StartNr, Cnt):
        fn_return_value = None
        Nr = Long()

        Res = String()
        for Nr in vbForRange(StartNr, StartNr + Cnt - 1):
            Res = Res + Trim(OldParams(Nr)) + ' '
        fn_return_value = Res
        return fn_return_value

    def Get_OptionButton_Res(self):
        fn_return_value = None
        val = String()

        res = self.RB_Option_Button_var.get()
        if res == "1": #OptionButton_All:
            val = 'C_ALL'
        elif res == "4": #OptionButton_C1:
            val = 'C1'
        elif res == "5": #OptionButton_C2:
            val = 'C2'
        elif res == "6": #OptionButton_C3:
            val = 'C3'
        elif res == "2": #OptionButton_12:
            val = 'C12'
        elif res == "3": #OptionButton_23:
            val = 'C23'
        else:
            P01.MsgBox(M09.Get_Language_Str('LED Auswahl Fehler'), vbCritical,"Error")
        fn_return_value = val
        return fn_return_value

    def Create_Result(self):
        fn_return_value = ""
        p = Variant()
        # Return True if sucessfully checked all inputs
        Res = ''
        for p in self.ParList:
            val = 'Not Found'
            p = Trim(p)
            if p == '':  # v5.75: Makro ohne Parameter (Issue 97): leeres Element der Parameterliste ueberspringen, nicht als fehlenden Parameter melden
                continue  # v5.75
            if Left(p, 1) == '#':
                val = p
            else:
                if p == 'Cx' or p == 'B_LED_Cx':
                    val = self.Get_OptionButton_Res()
                else:
                    for Nr in vbForRange(1, self.MAX_PAR_CNT):
                        if self.ParName(Nr - 1) == p:
                            val = self.Check_Par_with_ErrMsg(Nr, val)
                            if val == None:
                                return fn_return_value
                            if self.Invers(Nr - 1):
                                if val == 0:
                                    val = 1
                                else:
                                    val = 0
                            val = ParValToVal(self.Prefix(Nr - 1), str(val))                      # 8.12.25: Juergen
                            break
            if val == 'Not Found':
                P01.MsgBox(M09.Get_Language_Str('Fehler der Parameter \'') + p + M09.Get_Language_Str('\' wurde nicht gefunden'), vbCritical, M09.Get_Language_Str('Programm Fehler'))
            Res = Res + str(val) + ', '
        Res = self.FuncName + '(' + M30.DelLast(Res, 2) + ')'
        if self.LED_Channel_TextBox_svar:
            if self.LED_Channel_TextBox_svar.get():
                Res = Res + '$' + self.LED_Channel_TextBox_svar.get()
        fn_return_value = Res
        return fn_return_value
