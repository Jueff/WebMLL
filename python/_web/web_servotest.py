# Datei-Version: 2.21 (2026-12-15) - web_servotest.py
# ----------------------------------------------------------------------------------------------
# Name:           web_servotest.py
# Path:           _web/web_servotest.py
# Version:        2.21
# Last Update:    2026-12-15
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   2.18  2026-11-30  Servo Test: Hilfetexte (Mouse-Over) erscheinen erst nach 0,8 s, unter dem Element mit Abstand und fangen keine Mausklicks ab (Tester: Texte verdeckten die Beschriftung der Knoepfe). Zeilen mit '# v2.18'
#   2.17  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.00  2026-10-20  Neu: Seite Servo Test 1 nach ServoTestPage.py (Tk): Regler, Servo STOP, Dec/Inc mit Halten, Programmieren in vier Schritten
#   2.00  2026-10-20  Umbau nach dem Excel-Dialog Servo Test und Einstellung (UserForm): Auswahl LED Nummer, Anschluss, LED Kanal; Regler mit Wackeln und Keep-Alive; Konfigurieren in drei Schritten mit gehaltenen Pfeiltasten (Zeitgeber 100 ms); Servo zuruecksetzen; Schliessen
#   2.01  2026-10-20  Layout fuer das Smartphone: Beschreibung eine Zeile und aufklappbar, Servo Modul Auswahl in der Zeile der Felder, die drei Tasten in einer Zeile (auch beim Konfigurieren)
#   2.02  2026-10-20  Die dritte Taste im Zustand Einstellen heisst Verbinden (statt Schliessen) und ruft die Funktion des Menuepunkts ARDUINO -> Verbinden auf; close entfaellt
#   2.03  2026-10-20  Verlassen von Reiter und Seite: leave() sendet Wert 0 und beendet den Direktmodus, bricht laufende Ablaeufe ab (epoch), nur einmal und ohne eine andere Seite zu stoeren; stop_all fuer Beenden und Neustart; page_closed fuer das Trennen des Browsers
#   2.04  2026-10-21  Die dritte Taste im Zustand Einstellen (Verbinden) entfaellt: verbunden wird mit der Taste Mit ARDUINO verbinden in der Kopfzeile fuer alle Reiter; neu ServoPage.on_connected (Direktmodus und Servo waehlen nach dem Verbinden)
#   2.05  2026-10-23  Texte mit eingesetzten Werten (f-Strings) mit tr("... {name}", name=...) umgestellt, damit sie uebersetzt werden
#   2.06  2026-10-26  Zusammengesetzte Meldungen (Verkettungen und f-Strings) mit tr(...) uebersetzbar gemacht
#   2.07  2026-11-09  Die Beschreibung wird uebersetzt, bevor die erste Zeile fuer die zugeklappte Anzeige genommen wird (zugeklappt stand sie auf Deutsch, aufgeklappt in der Sprache)
#   2.08  2026-11-12  Tastatur wie im Excel-Programm 3.5.0L (UserForm_ServoPos): Pfeil hoch/runter = > und <, Bild hoch/runter = >> und <<, solange die Pfeiltasten aktiv sind (Taste gedrueckt halten = Pfeiltaste gehalten); handle_servo_key; die Seite scrollt dabei nicht
#   2.09  2026-11-27  Version 5.55: LED Kanal heisst LM-Anschluss (Feld und Hinweis)
#   2.10  2026-11-27  Version 5.56: LM-Anschluss heisst jetzt LM-Ausgang
#   2.11  2026-11-28  Version 5.66: LM-Ausgang ist eine Auswahlliste mit den Ausgaengen aus der Startmeldung der Lichtmaschine (ohne Verbindung 0 bis 3); LED Nummer hoechstens Anzahl der LEDs des Ausgangs - 1; Grenzen werden beim Betreten der Seite und nach dem Verbinden neu gesetzt; gespeicherter LM-Ausgang wird auf die vorhandenen Ausgaenge begrenzt
#   2.12  2026-11-28  Version 5.68: Regler fluessiger (wie DM Servo): es wird nur die neueste Position gesendet, und nur wenn die Sendewarteschlange leer ist (vorher ging jede Bewegung in die Warteschlange, der Servo lief alten Positionen hinterher); Regler alle 50 ms statt 100 ms; eigener Zeitgeber 50 ms fuer die wartende Position; die Position geht mit der normalen Pause je Zeichen (send_to_ARDUINO) statt der zehnfachen Servo-Pause; Befehle zum Konfigurieren (Servo waehlen, Grenzen, Geschwindigkeit) und Wackeln unveraendert mit der Servo-Pause
#   2.13  2026-11-28  Version 5.69: Anschluss ueber 2 hinaus (Pfeil hoch bei 2) geht zur naechsten LED Nummer mit Anschluss 0, unter 0 (Pfeil runter bei 0) zur vorigen LED Nummer mit Anschluss 2, soweit die LED Nummer das zulaesst (Feld Anschluss erlaubt dafuer -1 und 3)
#   2.14  2026-11-28  Version 5.70: Anschluss blieb nach dem Weiterschalten auf 3 oder -1 stehen: NiceGUI (ui.number, LOOPBACK = False) sendet einen im eigenen Aenderungsereignis gesetzten Wert nicht an den Browser; refresh() ruft nach set_value jetzt update() auf
#   2.15  2026-11-28  Version 5.71: Tasten < und > neben dem Regler gedrueckt halten: die Position laeuft weiter, bis losgelassen wird oder der Endpunkt erreicht ist, und wird stufenweise schneller (HOLD_STAGES); ein kurzer Klick bleibt ein Schritt
#   2.16  2026-11-28  Version 5.84 (Tester-Log ESP32 344 LEDs: Programmieren und Abbrechen minutenlang verzoegert): alle Servo-Nachrichten gehen wie im Excel-Dialog ueber send_to_ARDUINO_servo (web_serial 1.35, fast entfaellt); Zeitgeber beim Konfigurieren und beim Wackeln sendet nur bei leerer Sendewarteschlange (Excel sendet blockierend); Konfigurieren, Speichern, nicht speichern und Verlassen leeren zuerst die Warteschlange (clear_tx_queue), damit sie sofort wirken
#   2.19  2026-11-30  Version 5.85: wie im Excel-Dialog 3.6.0: Nachricht in Excel-Schreibweise ('#L1 64 0 0 1' statt '#L 0001 64 00 00 01'); Keep-Alive ueber send_to_ARDUINO_servo; beim Wechsel der LED Nummer zuerst Wert 0 an die vorige LED, danach 200 ms Pause (Warteschlange vorher leeren); Geschwindigkeit einstellen ohne Taste: abwechselnd 100 und 101, damit die Firmware (ServoConfigurator readSpeed) den Servo selbst zwischen min und max pendeln laesst (readSpeed laeuft nur bei geaendertem Wert, bei dauernd 100 faehrt er nur einmal). Zeilen mit '# v2.19'
#   2.20  2026-11-30  Version 5.85: Pfeiltasten beim Einstellen der Geschwindigkeit: Hilfetexte stark verlangsamen (<<), verlangsamen (<), beschleunigen (>), stark beschleunigen (>>), bei Minimal- und Maximalposition Position stark verringern, verringern, erhoehen, stark erhoehen (statt Wert und Schrittweite), jeweils mit der Information zum Halten; die Texte wechseln mit dem Schritt (arrow_tip, SPEED_TIPS); Uebersetzungen in Web_Languages.csv
#   2.21  2026-12-15  Pause nach dem Wert 0 an die vorige LED beim Wechsel der LED Nummer aus dem Plattform-Parameter ServoLedChangePauseMs (Platform_Parameters.csv, serial_transport 1.01), Rückfall SRV_WAIT_TIME_CMD. Zeilen mit '# v2.21'
# ----------------------------------------------------------------------------------------------
"""Web-Version der Seite "Servo Test 1" nach dem Excel-Dialog "Servo Test und Einstellung" (UserForm der Excel-Fassung, Stand Oktober 2026).

Die Seite schickt Servo-Kommandos als LED-Befehl ueber dieselbe serielle Schnittstelle wie der Farb Test (web_serial):

  #L <Adresse> <s0> <s1> <s2> 01      (mobaledlib_version 2: Adresse 4 Hex-Ziffern, Version 1: #L<Adresse mit 2 Hex-Ziffern>)

Adresse = Versatz des LED-Kanals + LED Nummer; s0, s1, s2 sind die Werte der drei Anschluesse (Anschluss 0, 1, 2). Die Namen folgen dem VBA-Code (ShowDialog, SendValue,
SetMin_Button_Click, OnTimer ...).

Zwei Zustaende wie im Dialog:
  * Einstellen (prog_step 0): LED Nummer, Anschluss, LED Kanal waehlen; Schieberegler fuer die Position; nach jeder Wahl waehlt die Seite den Servo (225, 230, 235) und
    laesst ihn kurz wackeln (110 und 120 im Wechsel, 20 Schritte), damit man ihn erkennt. Der Zeitgeber (100 ms) schickt sonst ein Keep-Alive (#L 0 0 0 0 0).
  * Konfigurieren (prog_step 1 bis 3: Minimalposition, Maximalposition, Geschwindigkeit): Die Pfeiltasten << < > >> werden gehalten; der Zeitgeber schickt alle 100 ms den Wert
    (100 in der Ruhe, davon weg in Schritten von 1 oder 5, begrenzt auf 20 bis 180).

Unterschiede zum Excel-Dialog (siehe HOC_intern.md, Version 1.84):
  * Die Pausen von 200 ms zwischen den Befehlen sind asynchron (await), der Browser bleibt bedienbar; waehrenddessen ruhen Zeitgeber und Tasten (busy).
  * Das Keep-Alive geht nur, wenn die Sendewarteschlange leer ist (Servo-Nachrichten dauern pro Zeichen maxLEDcnt * 0,2 ms).
  * Die dritte Taste im Zustand Einstellen (im Excel-Dialog Schliessen) gibt es im Browser nicht: Sie ist ausgeblendet. Verbunden wird mit dem Knopf Mit ARDUINO verbinden in der
    Kopfzeile (fuer alle Reiter); danach startet die Seite den Direktmodus und waehlt den Servo (ServoPage.on_connected).
  * ResetPostition im VBA-Code ruft SendValue mit der Position statt mit dem Anschluss als Modul auf und sendet deshalb nie etwas. Das Verhalten ist uebernommen
    (reset_position tut nichts); gemeint war wohl "Wert 0 an den vorher gewaehlten Servo".
  * Tippfehler "Positition" im Text berichtigt.
"""
from __future__ import annotations

import asyncio
import logging
import time
try:  # v2.05
    from _web.web_i18n import tr  # v2.05
except ImportError:  # v2.05                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v2.05
    def tr(text, **values):  # v2.05
        return text.format(**values) if values else text  # v2.05

logger = logging.getLogger(__name__)

ACTIVE_MODELS: dict = {}              # Modelle der Seiten, die den Servo gerade bedienen (Reiter offen) -> laufende Nummer ihres Betretens  # v2.03
_SEQ = [0]  # v2.03


class _Aborted(Exception):  # v2.03
    """Ein Ablauf mit Pausen wurde durch das Verlassen des Reiters oder der Seite abgebrochen"""  # v2.03


def stop_all(wait=False):  # v2.03
    """Fuer alle Seiten, die den Servo bedienen: Ablaeufe abbrechen, Wert 0 senden, Direktmodus beenden (Programm wird beendet oder neu gestartet).
    wait: kurz warten, bis die Nachrichten gesendet sind (der Sendethread ist ein Hintergrundthread)."""
    models = sorted(ACTIVE_MODELS, key=lambda m: ACTIVE_MODELS[m], reverse=True)          # die zuletzt betretene Seite zuerst: sie sendet, die aelteren schweigen  # v2.03
    for index, model in enumerate(models):  # v2.03
        ctrl = model.ctrl  # v2.03
        model.leave(quiet=index > 0)  # v2.03
        if wait:  # v2.03
            try:  # v2.03
                ctrl._wait_sent(1.0)  # v2.03
            except Exception:                                      # noqa: BLE001  # v2.03
                pass  # v2.03

SERVO_SCALE_MIN = 10                  # Bereich des Schiebereglers (wie ServoTestPage.py: Servo_Scale_Min, Servo_Scale_Max)
SERVO_SCALE_MAX = 210
# SERVO_RATE = 0.1                      # Sekunden: hoechstens zehn Positionen je Sekunde beim Ziehen des Reglers  # v2.12 (entfallen)
SERVO_RATE = 0.05                     # Sekunden: hoechstens 20 Positionen je Sekunde vom Regler (wie DM Servo)  # v2.12
POSITION_TICK = 0.05                  # Zeitgeber fuer die wartende Reglerposition (gesendet wird, sobald die Sendewarteschlange leer ist)  # v2.12
# Tasten < und > neben dem Regler gedrueckt halten (je Takt POSITION_TICK): (ab Sekunden gehalten, Schritte je Takt). Vorher nur der erste Schritt beim Druecken.  # v2.15
HOLD_STAGES = ((0.4, 1), (1.5, 2), (3.0, 5))  # v2.15: ab 0,4 s 20 je Sekunde, ab 1,5 s 40, ab 3 s 100
TICK = 0.1                            # Zeitgeber (StartTimer Me, 100)

SRV_WAIT_TIME_CMD = 0.2               # Pause zwischen den Befehlen (Sleep 200); Rückfall für ServoLedChangePauseMs (Platform_Parameters.csv)  # v2.21
SRV_POS_DEFAULT = 100                 # Ruhewert beim Konfigurieren
SRV_WIGG_MIN, SRV_WIGG_MAX = 110, 120
SRV_WIGG_TIME = 0.5                   # Sekunden zwischen den Wackel-Schritten
SRV_WIGG_FIRST = 0.2                  # Sekunden bis zum ersten Wackel-Schritt
SRV_WIGG_COUNT = 20
SRV_DEFAULT_MIN_POS = 55              # Grundeinstellung (Servo zuruecksetzen)
SRV_DEFAULT_MAX_POS = 110
SRV_DEFAULT_SPEED = 58
SRV_BUTTON1 = 205
SRV_SEL_LED = {0: 225, 1: 230, 2: 235}
SRV_MIN_MAX = 240
SRV_SPEED = 245
SRV_SPECIAL = 250
SRV_FINISH = 254
LIMIT_LOW, LIMIT_HIGH = 20, 180       # Begrenzung des Werts beim Konfigurieren

# gehaltene Pfeiltasten: (Startwert bei MouseDown, Schritt je Zeitgeber)
ARROWS = {"minus2": (90, -5), "minus1": (96, -1), "plus1": (104, 1), "plus2": (110, 5)}
ARROW_LABELS = {"minus2": "<<", "minus1": "<", "plus1": ">", "plus2": ">>"}
SPEED_TIPS = {"minus2": "stark verlangsamen", "minus1": "verlangsamen", "plus1": "beschleunigen", "plus2": "stark beschleunigen"}  # v2.20: Hilfetexte der Pfeiltasten beim Einstellen der Geschwindigkeit
POSITION_TIPS = {"minus2": "Position stark verringern", "minus1": "Position verringern", "plus1": "Position erhöhen", "plus2": "Position stark erhöhen"}  # v2.20: beim Einstellen von Minimal- und Maximalposition
TEXT_HOLD_SPEED = "Gedrückt halten: die Veränderung der Geschwindigkeit wird immer schneller."  # v2.20
TEXT_HOLD_POSITION = "Gedrückt halten: die Veränderung der Position wird immer schneller."  # v2.20: Pfeiltasten (TEXT_HOLD gilt fuer die Tasten neben dem Regler: die Position laeuft weiter)
# Tastatur (Excel 3.5.0L, UserForm_ServoPos: KeyCode 38/40/33/34): Pfeil hoch = >, Pfeil runter = <, Bild hoch = >>, Bild runter = <<  # v2.08
KEY_ARROWS = {"ArrowUp": "plus1", "ArrowDown": "minus1", "PageUp": "plus2", "PageDown": "minus2"}  # v2.08


def handle_servo_key(model, key_name, action, shift=False, ctrl=False, alt=False, meta=False) -> bool:  # v2.08
    """Taste der Tastatur wie im Excel-Dialog: keydown haelt die Pfeiltaste (nur wenn die Pfeiltasten aktiv sind und keine andere gehalten wird), keyup laesst sie los.
    Mit Umschalt, Strg, Alt oder Meta tut sie nichts (Shift <> 0: Exit Sub). Rueckgabe True, wenn die Taste behandelt wurde."""  # v2.08
    name = KEY_ARROWS.get(str(key_name))  # v2.08
    if not name or shift or ctrl or alt or meta:  # v2.08
        return False  # v2.08
    if not (model.arrows_visible and model.min_max_active):  # v2.08: nur bei aktiven Pfeiltasten (Minimal- und Maximalposition einstellen)
        return False  # v2.08
    if action == "keydown":  # v2.08
        if model.active_button == 0 and getattr(model, "pressed", None) is None:  # v2.08: If Plus_Button.Enabled And ActiveButton = 0
            model.arrow_press(name)  # v2.08
        return True  # v2.08
    if action == "keyup":  # v2.08
        model.arrow_release(name)  # v2.08
        return True  # v2.08
    return False  # v2.08 (Wiederholung der gehaltenen Taste: nichts)

PARAMS = ("ServoAddress", "ServoLEDChannel", "ServoChannel")          # Namen der gemerkten Werte (wie in der Tk-Fassung)
PARAM_DEFAULTS = {                    # (Text im Excel-Dialog, Min, Max, Vorgabe, Hinweis)
    "ServoAddress": ("LED Nummer", 0, 32767, 1, "Moduladresse des Servos (LED-Nummer des Anschlusses)"),
    # "ServoLEDChannel": ("LED Kanal", 0, 99, 0, "LED Kanal an dem die Servoplatine angeschlossen ist"),  # v5.55 (entfallen)
    # "ServoLEDChannel": ("LM-Anschluss", 0, 99, 0, "LM-Anschluss an dem die Servoplatine angeschlossen ist"),  # v5.55  # v2.10 (entfallen)
    "ServoLEDChannel": ("LM-Ausgang", 0, 99, 0, "LM-Ausgang an dem die Servoplatine angeschlossen ist"),  # v2.10
    "ServoChannel": ("Anschluss", 0, 2, 0, "Anschluss des Servos (RGB-Nummer des Anschlusses)"),
}
CHANNELS_UNKNOWN = 4                  # Zahl der LM-Ausgaenge in der Auswahl, solange die Startmeldung der Lichtmaschine fehlt (0 bis 3)  # v2.11
TEXT_CHANNEL_HINT = "Zur Auswahl stehen die Ausgänge, die die LichtMaschine beim Verbinden meldet. Ohne Verbindung: 0 bis 3."  # v2.11  # v5.74
TEXT_HOLD = "Gedrückt halten: die Position läuft weiter und wird immer schneller."  # v2.15
TEXT_MODULE_WRAP = "Pfeil hoch bei Anschluss 2: nächste LED Nummer mit Anschluss 0. Pfeil runter bei Anschluss 0: vorige LED Nummer mit Anschluss 2."  # v2.13

TEXT_DEFAULT = ("Wählen sie zuerst die Adresse des Servos.\nMit dem Schieberegler wird die Position eingestellt.\n\n"
                "Mit den Knöpfen unten wird der aktuelle Servo konfiguriert.")
TEXT_POSITION = "Mit den Pfeiltasten wird die Position eingestellt. Durch Halten der Tasten wird die Position schneller verändert"
# TEXT_MIN = "Konfiguration der Minimalposition\n\n" + TEXT_POSITION  # v2.06 (entfallen)
# TEXT_MAX = "Konfiguration der Maximalposition\n\n" + TEXT_POSITION  # v2.06 (entfallen)
TEXT_MIN = "Konfiguration der Minimalposition\n\n" + TEXT_POSITION  # v2.06 (wieder wie vorher; uebersetzt wird beim Aufruf mit text_min(), nicht beim Import)
TEXT_MAX = "Konfiguration der Maximalposition\n\n" + TEXT_POSITION  # v2.06


def text_min():  # v2.06
    return tr("Konfiguration der Minimalposition\n\n") + tr(TEXT_POSITION)  # v2.06


def text_max():  # v2.06
    return tr("Konfiguration der Maximalposition\n\n") + tr(TEXT_POSITION)  # v2.06
TEXT_SPEED = ("Konfiguration der Geschwindigkeit\n\nMit den Pfeiltasten wird die Geschwindigkeit eingestellt. "
              "Durch Halten der Tasten wird die Geschwindigkeit schneller verändert")
BUTTON_START, BUTTON_NEXT = "Servo Konfigurieren", "Weiter"
BUTTON2_RESET, BUTTON2_SAVE = "Servo zurücksetzen", "Einstellungen speichern"
# BUTTON_CONNECT, BUTTON_NO_SAVE = "Verbinden", "nicht speichern"  # v2.04 (entfallen)
BUTTON_CONNECT, BUTTON_NO_SAVE = "", "nicht speichern"          # die dritte Taste ist im Zustand Einstellen ausgeblendet (verbunden wird in der Kopfzeile)  # v2.04
CONFIRM_RESET_TITLE = "Servo zurücksetzen"
CONFIRM_RESET_TEXT = "Sollen der Servo auf die Grundeinstellungen (Limits, Geschwindigkeit) zurückgesetzt werden?"
COLOR_DEFAULT, COLOR_STEP = "#f0f0f0", "#c0ffc0"

CSS = """
.mll-servo { max-width: 760px; margin: 0 auto; padding: 8px; }
.mll-servo-btn { min-height: 52px; min-width: 64px; touch-action: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
.mll-servo-wide { min-height: 52px; }
.mll-servo-hold { touch-action: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
@media (max-width: 600px) { .mll-servo-arrow { flex: 1 1 20%; min-width: 0; } }
.mll-servo-desc { cursor: pointer; }
.mll-servo-fields { flex-wrap: nowrap; }
.mll-servo-caption { flex: 0 1 auto; align-self: center; max-width: 7em; line-height: 1.15; }
.mll-servo-field { flex: 1 1 0; min-width: 64px; max-width: 150px; }
.mll-servo-actions { flex-wrap: nowrap; }
.mll-servo-action { flex: 1 1 0; min-width: 0; min-height: 52px; padding: 4px 6px; font-size: 13px; line-height: 1.15; }
.mll-servo-action .q-btn__content { white-space: normal; text-align: center; }
"""


def _to_int(value, default=0):
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return default


class ServoModel:
    """Logik des Dialogs. Die Anzeige liest die Felder unter "Anzeige" und ruft die Methoden auf. sleep und now lassen sich fuer Tests ersetzen."""

    def __init__(self, ctrl, sleep=None, now=None):
        self.ctrl = ctrl
        self.sleep = sleep or asyncio.sleep
        self.now = now or time.monotonic
        self.address = self._clamp_param("ServoAddress", self._stored("ServoAddress"))
        self.channel = self._clamp_param("ServoLEDChannel", self._stored("ServoLEDChannel"))
        self.module = self._clamp_param("ServoChannel", self._stored("ServoChannel"))
        self.fit_limits()                   # gespeicherte Werte an die Ausgaenge der verbundenen Lichtmaschine anpassen  # v2.11
        self.position = SERVO_SCALE_MIN + (SERVO_SCALE_MAX - SERVO_SCALE_MIN) // 2        # 110
        self.pressed = None                 # Name der gehaltenen Pfeiltaste
        self.position_pending = False       # Reglerposition wartet auf eine leere Sendewarteschlange  # v2.12
        self.hold_direction = 0             # gehaltene Taste neben dem Regler: -1 (<), +1 (>), 0 keine  # v2.15
        self.hold_start = 0.0               # Zeitpunkt des Drueckens  # v2.15
        self.busy = False                   # laeuft ein Ablauf mit Pausen: Zeitgeber und Tasten ruhen
        self._epoch = 0                     # wird beim Verlassen erhoeht: ein laufender Ablauf bricht dann beim naechsten Schritt ab  # v2.03
        self.min_max_active = False         # MinMaxActive
        self.active_button = 0
        self.min_max_value = SRV_POS_DEFAULT
        self.last_value = 0
        self.ticks_since_press = 0
        self.release_pending = False
        self.demo_value = SRV_POS_DEFAULT   # letzter Wert beim Geschwindigkeit einstellen ohne Taste (100 oder 101)  # v2.19
        self.wig_count = 0
        self.wig_time = 0.0
        self.reset_buttons()

    # ---- Parameter und Grenzen
    def definition(self, key):
        """(Text, Min, Max, Vorgabe, Hinweis) aus MacroParamDef (Min, Max, Vorgabe, Hinweis) und dem Excel-Dialog (Text)"""
        d = {}
        try:
            d = self.ctrl.MacroParamDef.data.get(key, {}) or {}
        except AttributeError:
            pass
        text, lo, hi, default, hint = PARAM_DEFAULTS[key]
        return (text, _to_int(d.get("Min"), lo), _to_int(d.get("Max"), hi), _to_int(d.get("Default"), default), d.get("Hint") or hint)

    def _stored(self, key):
        try:
            value = self.ctrl.getConfigData(key)
        except Exception:                                          # noqa: BLE001
            value = ""
        return value if value not in ("", None) else self.definition(key)[3]

    def _clamp_param(self, key, value):
        _, lo, hi, default, _ = self.definition(key)
        return max(lo, min(hi, _to_int(value, default)))

    def leds_per_channel(self):
        """LEDs je Kanal (LEDsPerChannel im Dialog): aus der Startmeldung des Arduinos, sonst leer"""
        try:
            return [int(x) for x in (self.ctrl.max_ledcnt_list or [])]
        except (TypeError, ValueError, AttributeError):
            return []

    def channel_max(self):
        leds = self.leds_per_channel()
        return max(0, len(leds) - 1) if leds else self.definition("ServoLEDChannel")[2]

    def channel_options(self):  # v2.11
        """Werte der Auswahl LM-Ausgang: die Ausgaenge aus der Startmeldung; ohne Startmeldung 0 bis 3 (und der gemerkte Wert, falls groesser)"""  # v2.11
        leds = self.leds_per_channel()  # v2.11
        if leds:  # v2.11
            return list(range(len(leds)))  # v2.11
        return list(range(max(CHANNELS_UNKNOWN, self.channel + 1)))  # v2.11

    def address_max(self, channel=None):
        leds = self.leds_per_channel()
        channel = self.channel if channel is None else channel
        # return leds[channel] if leds and 0 <= channel < len(leds) else self.definition("ServoAddress")[2]  # v2.11 (entfallen)
        return max(0, leds[channel] - 1) if leds and 0 <= channel < len(leds) else self.definition("ServoAddress")[2]  # v2.11: hoechste LED Nummer = Anzahl - 1 (20 LEDs: 0 bis 19)

    def fit_limits(self):  # v2.11
        """LM-Ausgang und LED Nummer in die Grenzen der verbundenen LichtMaschine bringen; geaenderte Werte werden gemerkt. Rueckgabe: True, wenn sich etwas geaendert hat"""  # v2.11  # v5.74
        channel = max(0, min(self.channel_max(), self.channel))  # v2.11
        address = max(0, min(self.address_max(channel), self.address))  # v2.11
        changed = (channel, address) != (self.channel, self.address)  # v2.11
        if channel != self.channel:  # v2.11
            self.channel = channel  # v2.11
            self._persist("ServoLEDChannel", channel)  # v2.11
        if address != self.address:  # v2.11
            self.address = address  # v2.11
            self._persist("ServoAddress", address)  # v2.11
        return changed  # v2.11

    def _persist(self, key, value):
        try:
            self.ctrl.setConfigData(key, value)
            self.ctrl.SaveConfigData()
        except Exception:                                          # noqa: BLE001
            logger.debug("Wert %s nicht gesichert", key, exc_info=True)

    # ---- Anzeige (ResetButtons, SetLabelText, EnableControl_Buttons ...)
    def reset_buttons(self):
        """ResetButtons: zurueck in den Zustand Einstellen"""
        self.min_max_active = False
        self.prog_step = 0
        self.description = TEXT_DEFAULT
        self.description_color = COLOR_DEFAULT
        self.arrows_visible = False                 # VisibilityControl_Buttons False: Regler statt Pfeiltasten
        self.control_mode = ""                      # TxtControlMode (Minimalposition ...), nur bei aktiven Pfeiltasten sichtbar
        self.action_text, self.action_visible = BUTTON_START, True
        self.action2_text = BUTTON2_RESET
        self.cancel_text = BUTTON_CONNECT  # v2.02
        self.fields_enabled = True                  # EnableAdressSelection True
        self.active_button = 0
        self.release_pending = False

    def _enter_step(self, step, text, mode, action_text=None):
        self.prog_step = step
        self.description, self.description_color = text, COLOR_STEP
        self.control_mode = mode
        if action_text is not None:
            self.action_text = action_text

    # ---- Senden (SendValue, SendValueToCurrent, SendSelectCurrentModule)
    def get_current_address(self):
        return int(self.ctrl.get_lednum_offset_for_channel(self.channel)) + self.address

    def send_value(self, address, module, value, fast=False, pause_after=0.0):  # v2.12: fast, v2.19: pause_after
        """SendValue: Wert an einen der drei Anschluesse (0, 1, 2); sonst nichts.
        fast: mit der normalen Pause je Zeichen (send_to_ARDUINO) statt der zehnfachen Servo-Pause; fuer die Reglerposition"""  # v2.12
        if module not in (0, 1, 2):
            return None
        values = [0, 0, 0]
        values[module] = value
        if self.ctrl.mobaledlib_version == 1:
            message = "#L" + "{:02x}".format(address)
            message += " " + " ".join("{:02x}".format(v) for v in values) + " " + "{:02x}".format(1) + "\n"
        else:  # v2.19: Excel 3.6.0 SendValue: "#L" & Hex(address) & " " & Hex(value) ..., ohne fuehrende Nullen (kuerzer: weniger Zeichen auf der Leitung)
            message = "#L" + "{:X}".format(address) + " " + " ".join("{:X}".format(v) for v in values) + " 1\n"
        # message = "#L " + "{:04x}".format(address) + ...  # v2.19 (entfallen): '#L 0001 64 00 00 01', 19 Zeichen
        # self.ctrl.send_to_ARDUINO_servo(message)  # v2.12 (entfallen)
        # if fast:  # v2.12: Reglerposition mit der normalen Pause (wie DM Servo)  # v2.16 (entfallen)
            # self.ctrl.send_to_ARDUINO(message)  # v2.12  # v2.16 (entfallen)
        # else:  # v2.12  # v2.16 (entfallen)
            # self.ctrl.send_to_ARDUINO_servo(message)  # v2.12  # v2.16 (entfallen)
        if pause_after > 0:  # v2.19: Sleep SRV_WAIT_TIME_CMD nach dieser Nachricht (als Pause im Sendethread, die Oberflaeche bleibt frei)
            try:  # v2.19
                self.ctrl.send_to_ARDUINO_servo(message, extra_pause=pause_after)  # v2.19
            except TypeError:                                      # noqa: BLE001  # v2.19: Controller ohne extra_pause
                self.ctrl.send_to_ARDUINO_servo(message)  # v2.19
        else:
            self.ctrl.send_to_ARDUINO_servo(message)  # v2.16: alle Servo-Nachrichten wie im Excel-Dialog (ohne Pause je Zeichen, web_serial 1.35); fast bleibt als Parameter ohne Wirkung
        return message

    def tx_idle(self):  # v2.16
        """Ist die Sendewarteschlange leer? (ohne tx_idle am Controller: ja)"""  # v2.16
        idle = getattr(self.ctrl, "tx_idle", None)  # v2.16
        return idle is None or bool(idle())  # v2.16

    def clear_queue(self):  # v2.16
        """Noch nicht gesendete Nachrichten verwerfen, damit ein Abbruch oder ein neuer Schritt sofort wirkt"""  # v2.16
        clear = getattr(self.ctrl, "clear_tx_queue", None)  # v2.16
        if clear is not None:  # v2.16
            clear()  # v2.16

    def send_value_to_current(self, value):
        return self.send_value(self.get_current_address(), self.module, value)

    def send_select_current_module(self):
        return self.send_value_to_current(SRV_SEL_LED.get(self.module, SRV_SEL_LED[0]))

    def send_keep_alive(self):
        """SendKeepAlive: LED 0 mit Farbe 0 und Anzahl 0 (haelt den Direktmodus), nur wenn nichts anderes gesendet wird"""
        idle = getattr(self.ctrl, "tx_idle", None)
        if idle is not None and not idle():
            return None
        message = "#L 0 0 0 0 0\n" if self.ctrl.mobaledlib_version != 1 else "#L00 00 00 00 00\n"
        # self.ctrl.send_to_ARDUINO(message)  # v2.19 (entfallen)
        self.ctrl.send_to_ARDUINO_servo(message)  # v2.19: wie Excel SendKeepAlive: SendMLLCommandEx mit Pause 0, Nano zweimal, danach DynamicSleep
        return message

    # ---- Wackeln (StartWig, StopWig)
    def start_wig(self):
        if self.position != SRV_WIGG_MIN:               # ScrollBarPosition.value = SRV_WIGG_MIN loest Change aus (Position senden)
            self.position = SRV_WIGG_MIN
            self.position_changed()
        self.wig_time = self.now() + SRV_WIGG_FIRST
        self.wig_count = SRV_WIGG_COUNT

    def stop_wig(self):
        self.wig_count = 0

    # ---- Wahl von LED Nummer, Anschluss, LED Kanal (AddressChanged, ModuleChanged, ChannelChanged)
    def reset_position(self):
        """ResetPostition: im VBA-Code ohne Wirkung (SendValue bekommt die Position als Anschluss und sendet dann nichts)"""
        return None

    def _check_end_settings(self):
        if self.min_max_active:                         # CheckEndSettings
            self.reset_buttons()

    def address_changed(self, address):
        self.reset_position()
        previous = getattr(self, "last_address", None)  # v2.19: AddressChanged im Excel-Dialog: zuerst den bisherigen Servo auf 0 setzen, danach 200 ms Pause
        if previous is not None:  # v2.19
            if not self.tx_idle():  # v2.19: Excel sendet blockierend; hier vorher aufraeumen, damit sich bei schnellem Wechseln keine Pausen stapeln
                self.clear_queue()  # v2.19
            self.send_value(int(self.ctrl.get_lednum_offset_for_channel(self.channel)) + previous, self.module, 0, pause_after=srv_wait_time_cmd())  # v2.21  # v2.19
        self.address = max(0, min(self.address_max(), _to_int(address, self.address)))
        self.last_address = self.address  # v2.19
        self._persist("ServoAddress", self.address)
        self._check_end_settings()
        self.send_select_current_module()
        self.start_wig()
        return self.address

    def module_changed(self, module):
        self.reset_position()
        # self.module = max(0, min(2, _to_int(module, self.module)))  # v2.13 (entfallen)
        value = _to_int(module, self.module)  # v2.13
        if value > 2:  # v2.13: ueber Anschluss 2 hinaus: naechste LED Nummer, Anschluss 0 (wenn die LED Nummer noch erhoeht werden kann)
            if self.address < self.address_max():  # v2.13
                self.address += 1  # v2.13
                self._persist("ServoAddress", self.address)  # v2.13
                value = 0  # v2.13
        elif value < 0:  # v2.13: unter Anschluss 0: vorige LED Nummer, Anschluss 2 (wenn die LED Nummer noch verringert werden kann)
            if self.address > 0:  # v2.13
                self.address -= 1  # v2.13
                self._persist("ServoAddress", self.address)  # v2.13
                value = 2  # v2.13
        self.module = max(0, min(2, value))  # v2.13
        self._persist("ServoChannel", self.module)
        self._check_end_settings()
        self.send_select_current_module()
        self.start_wig()
        return self.module

    def channel_changed(self, channel):
        self.reset_position()
        self.channel = max(0, min(self.channel_max(), _to_int(channel, self.channel)))
        self._persist("ServoLEDChannel", self.channel)
        return self.address_changed(min(self.address, self.address_max()))              # LED Nummer in den neuen Kanal einpassen

    # ---- Regler (ScrollBarPosition_Change)
    def position_changed(self):
        """Die Position hat sich geaendert (Regler, Pfeile am Regler, Wackeln): Wackeln beenden und den Wert senden"""
        self.stop_wig()
        return self.send_value(self.get_current_address(), self.module, self.position)

    def set_position(self, position):
        """Regler und Pfeile am Regler: neue Position merken und senden, sobald die Sendewarteschlange leer ist (nur die neueste Position, kein Stau)"""  # v2.12
        self.position = max(SERVO_SCALE_MIN, min(SERVO_SCALE_MAX, _to_int(position, self.position)))
        # return self.position_changed()  # v2.12 (entfallen)
        self.stop_wig()  # v2.12
        self.position_pending = True  # v2.12
        return self.send_pending_position()  # v2.12

    # ---- Tasten < und > neben dem Regler gedrueckt halten  # v2.15
    def hold_press(self, direction):  # v2.15
        """Taste < (-1) oder > (+1) gedrueckt: sofort ein Schritt, danach laeuft die Position im Zeitgeber weiter (hold_tick)"""  # v2.15
        if self.busy or self.min_max_active or direction not in (-1, 1):  # v2.15
            return None  # v2.15
        self.hold_direction = direction  # v2.15
        self.hold_start = self.now()  # v2.15
        return self._hold_step(1)  # v2.15

    def hold_release(self, direction=None):  # v2.15
        """Taste losgelassen (oder Finger abgerutscht): Bewegung beenden. direction: nur diese Taste (eine andere gehaltene bleibt)"""  # v2.15
        if direction is None or direction == self.hold_direction:  # v2.15
            self.hold_direction = 0  # v2.15

    def hold_step_size(self):  # v2.15
        """Schritte je Takt nach der gehaltenen Zeit (HOLD_STAGES); 0 in der ersten Pause"""  # v2.15
        held = self.now() - self.hold_start  # v2.15
        size = 0  # v2.15
        for since, step in HOLD_STAGES:  # v2.15
            if held >= since:  # v2.15
                size = step  # v2.15
        return size  # v2.15

    def hold_tick(self):  # v2.15
        """Ein Takt der gehaltenen Taste. Rueckgabe: True, wenn sich die Position geaendert hat (die Anzeige folgt)"""  # v2.15
        if not self.hold_direction:  # v2.15
            return False  # v2.15
        if self.busy or self.min_max_active:  # v2.15
            self.hold_direction = 0  # v2.15
            return False  # v2.15
        size = self.hold_step_size()  # v2.15
        if size == 0:  # v2.15
            return False  # v2.15
        before = self.position  # v2.15
        self._hold_step(size)  # v2.15
        return self.position != before  # v2.15

    def _hold_step(self, size):  # v2.15
        target = max(SERVO_SCALE_MIN, min(SERVO_SCALE_MAX, self.position + self.hold_direction * size))  # v2.15
        if target == self.position:  # v2.15: Endpunkt erreicht
            self.hold_direction = 0  # v2.15
            return None  # v2.15
        result = self.set_position(target)  # v2.15
        if target in (SERVO_SCALE_MIN, SERVO_SCALE_MAX):  # v2.15: am Endpunkt anhalten
            self.hold_direction = 0  # v2.15
        return result  # v2.15

    def send_pending_position(self):  # v2.12
        """Wartende Reglerposition senden, wenn nichts anderes mehr zu senden ist. Rueckgabe: die gesendete Nachricht oder None"""  # v2.12
        if not getattr(self, "position_pending", False) or self.busy or self.min_max_active:  # v2.12
            return None  # v2.12
        idle = getattr(self.ctrl, "tx_idle", None)  # v2.12
        if idle is not None and not idle():  # v2.12: die vorige Nachricht ist noch unterwegs: spaeter (der Zeitgeber fragt wieder)
            return None  # v2.12
        self.position_pending = False  # v2.12
        # return self.send_value(self.get_current_address(), self.module, self.position, fast=True)  # v2.12  # v2.16 (entfallen)
        return self.send_value(self.get_current_address(), self.module, self.position)  # v2.16

    # ---- Pfeiltasten beim Konfigurieren (Minus_Button_MouseDown ... Plus2_Button_MouseUp)
    def arrow_press(self, name):
        if self.busy or not self.min_max_active or name not in ARROWS:
            return
        start, step = ARROWS[name]
        self.pressed = name
        self.min_max_value, self.active_button = start, step
        self.ticks_since_press = 0
        self.release_pending = False

    def arrow_release(self, name):
        if self.pressed != name:                        # nicht gedrueckt oder schon losgelassen: nicht noch einmal
            return
        self.pressed = None
        if self.ticks_since_press == 0:                 # WaitTimerTriggered: mindestens einen Zeitgeber-Schritt abwarten
            self.release_pending = True
        else:
            self.active_button = 0

    # ---- Zeitgeber (OnTimer), alle 100 ms
    def on_timer(self):
        if self.busy:
            return None
        if not self.min_max_active:
            if self.wig_count > 0 and self.now() >= self.wig_time and not self.tx_idle():  # v2.16: Wackeln wartet, bis die vorige Nachricht draussen ist (kein Stau)
                return None  # v2.16
            if self.wig_count > 0 and self.now() >= self.wig_time:
                self.wig_count -= 1
                if self.wig_count == 0:                 # ResetPostition: ohne Wirkung
                    return None
                value = SRV_WIGG_MIN if self.wig_count % 2 == 0 else SRV_WIGG_MAX
                self.wig_time = self.now() + SRV_WIGG_TIME
                return self.send_value(self.get_current_address(), self.module, value)
            return self.send_keep_alive()
        demo = self.active_button == 0 and self.prog_step == 3  # v2.19
        if not self.tx_idle():  # v2.16: beim Konfigurieren nur senden, wenn die vorige Nachricht draussen ist (Excel sendet blockierend; vorher Stau von Minuten); v2.19: wieder auch beim Pendeln (die Firmware pendelt selbst, es genuegt eine Aenderung des Werts)
            return None  # v2.16
        if demo:  # v2.19: Geschwindigkeit einstellen: ohne Tastendruck pendelt der Servo selbst zwischen min und max
            self.min_max_value = self.next_speed_demo_value()  # v2.19
        elif self.active_button == 0:  # v2.19
            self.min_max_value = SRV_POS_DEFAULT
        else:
            self.min_max_value += self.active_button
            if self.min_max_value < LIMIT_LOW:
                self.min_max_value = LIMIT_LOW
                if self.last_value == self.min_max_value:
                    self.min_max_value += 1
            if self.min_max_value > LIMIT_HIGH:
                self.min_max_value = LIMIT_HIGH
                if self.last_value == self.min_max_value:
                    self.min_max_value -= 1
        message = self.send_value_to_current(self.min_max_value)
        self.last_value = self.min_max_value
        self.ticks_since_press += 1
        if self.release_pending:
            self.active_button = 0
            self.release_pending = False
        return message

    def next_speed_demo_value(self):  # v2.19
        """Geschwindigkeit einstellen ohne gedrueckte Taste: abwechselnd 100 und 101 (beides 'keine Taste', die Geschwindigkeit bleibt). Die Firmware (ServoConfigurator
        processModeServo) ruft readSpeed, das den Servo zwischen den Grenzen pendeln laesst (Wipe), nur bei einer Aenderung des Werts auf; bei dauernd 100 faehrt er nur einmal."""  # v2.19
        self.demo_value = SRV_POS_DEFAULT + 1 if self.demo_value == SRV_POS_DEFAULT else SRV_POS_DEFAULT  # v2.19
        return self.demo_value  # v2.19

    # ---- Ablaeufe mit Pausen
    def _begin(self):  # v2.03
        """Sperre fuer einen Ablauf mit Pausen. Rueckgabe: seine Kennung (epoch) oder None, wenn schon einer laeuft"""  # v2.03
        if self.busy:  # v2.03
            return None  # v2.03
        self.busy = True  # v2.03
        return self._epoch  # v2.03

    def _end(self, epoch):  # v2.03
        if epoch == self._epoch:                       # nach einem Abbruch hat leave() die Sperre schon aufgehoben (und evtl. laeuft ein neuer Ablauf)  # v2.03
            self.busy = False  # v2.03

    async def _pause(self, epoch):  # v2.03
        await self.sleep(srv_wait_time_cmd())  # v2.21 (vorher: SRV_WAIT_TIME_CMD)
        if epoch != self._epoch:                       # der Reiter oder die Seite wurde verlassen: nichts mehr senden  # v2.03
            raise _Aborted()  # v2.03

    async def _send_pause(self, value, epoch):  # v2.03
        self.send_value_to_current(value)
        await self._pause(epoch)  # v2.03

    async def action(self):
        """Taste Servo Konfigurieren / Weiter (Action_Button_Click)"""
        if self.prog_step == 0:
            return await self.set_min()
        if self.prog_step == 1:
            return await self.set_max()
        if self.prog_step == 2:
            return await self.set_speed()

    async def set_min(self):
        epoch = self._begin()  # v2.03
        if epoch is None:  # v2.03
            return False
        try:
            self.stop_wig()
            self.arrows_visible = True
            self.fields_enabled = False
            self.action2_text = BUTTON2_SAVE
            self._enter_step(1, text_min(), "Minimalposition", BUTTON_NEXT)  # v2.06
            self.cancel_text = BUTTON_NO_SAVE
            self.min_max_active = True                  # EnableControl_Buttons True
            self.clear_queue()                          # v2.16: alte Positionen und Wackeln verwerfen
            self.send_select_current_module()
            await self._pause(epoch)  # v2.03
            await self._send_pause(SRV_MIN_MAX, epoch)  # v2.03
            await self._send_pause(SRV_SPECIAL, epoch)  # v2.03
            self.min_max_value = SRV_POS_DEFAULT
            return True
        except _Aborted:  # v2.03
            return False  # v2.03
        finally:
            self._end(epoch)  # v2.03

    async def set_max(self):
        epoch = self._begin()  # v2.03
        if epoch is None:  # v2.03
            return False
        try:
            self._enter_step(2, text_max(), "Maximalposition")  # v2.06
            await self._send_pause(SRV_BUTTON1, epoch)  # v2.03
            return True
        except _Aborted:  # v2.03
            return False  # v2.03
        finally:
            self._end(epoch)  # v2.03

    async def set_speed(self):
        epoch = self._begin()  # v2.03
        if epoch is None:  # v2.03
            return False
        try:
            self._enter_step(3, TEXT_SPEED, "Geschwindigkeit")
            self.action_visible = False
            await self._send_pause(SRV_BUTTON1, epoch)  # v2.03
            await self._send_pause(SRV_SPEED, epoch)  # v2.03
            await self._send_pause(SRV_SPECIAL, epoch)  # v2.03
            self.min_max_active = True
            return True
        except _Aborted:  # v2.03
            return False  # v2.03
        finally:
            self._end(epoch)  # v2.03

    async def _save_steps(self, epoch):  # v2.03
        """Save_Button_Click (ohne die Sperre): die Befehle zum Speichern, dann zurueck in den Zustand Einstellen"""
        if self.prog_step == 1:
            await self._send_pause(SRV_BUTTON1, epoch)  # v2.03
            await self._send_pause(SRV_POS_DEFAULT, epoch)  # v2.03
        if self.prog_step in (1, 2):
            await self._send_pause(SRV_BUTTON1, epoch)  # v2.03
        if self.prog_step == 3:
            await self._send_pause(SRV_BUTTON1, epoch)  # v2.03
        self.reset_buttons()
        await self._send_pause(SRV_SPECIAL, epoch)  # v2.03
        await self._send_pause(SRV_FINISH, epoch)  # v2.03
        self.send_value_to_current(0)
        self.position_changed()                         # ScrollBarPosition_Change: die Position des Reglers senden
        self.start_wig()

    async def save(self):
        """Taste Einstellungen speichern (in jedem Schritt moeglich)"""
        epoch = self._begin()  # v2.03
        if epoch is None:  # v2.03
            return False
        try:
            self.pressed = None
            self.clear_queue()  # v2.16: Speichern wirkt sofort
            await self._save_steps(epoch)  # v2.03
            return True
        except _Aborted:  # v2.03
            return False  # v2.03
        finally:
            self._end(epoch)  # v2.03

    async def reset_servo(self):
        """Servo zurücksetzen (die Rueckfrage stellt die Anzeige): Grundeinstellungen senden (Limits 55 und 110, Geschwindigkeit 58), dann speichern"""
        epoch = self._begin()  # v2.03
        if epoch is None:  # v2.03
            return False
        try:
            self.stop_wig()
            self.send_select_current_module()
            await self._pause(epoch)  # v2.03
            await self._send_pause(SRV_MIN_MAX, epoch)  # v2.03
            await self._send_pause(SRV_DEFAULT_MIN_POS, epoch)  # v2.03
            await self._send_pause(SRV_DEFAULT_MAX_POS, epoch)  # v2.03
            await self._send_pause(SRV_SPEED, epoch)  # v2.03
            await self._send_pause(SRV_DEFAULT_SPEED, epoch)  # v2.03
            await self._save_steps(epoch)  # v2.03
            self.start_wig()
            return True
        except _Aborted:  # v2.03
            return False  # v2.03
        finally:
            self._end(epoch)  # v2.03

    async def cancel_config(self):
        """nicht speichern: das Konfigurieren beenden (Cancel_Button_Click bei prog_step <> 0)"""
        epoch = self._begin()  # v2.03
        if epoch is None:  # v2.03
            return False
        try:
            self.pressed = None
            self.reset_buttons()
            self.clear_queue()  # v2.16: nicht speichern wirkt sofort (vorher hinter Minuten alter Nachrichten)
            self.send_value_to_current(0)
            await self._pause(epoch)  # v2.03
            self.position_changed()
            self.start_wig()
            return True
        except _Aborted:  # v2.03
            return False  # v2.03
        finally:
            self._end(epoch)  # v2.03

    # ---- Seite betreten und verlassen
    def connected(self):  # v2.02
        """Ist die Verbindung zum Arduino offen?"""  # v2.02
        try:  # v2.02
            return bool(self.ctrl.is_connection_open())  # v2.02
        except Exception:                                          # noqa: BLE001  # v2.02
            return False

    def tab_selected(self):
        """ShowDialog: Direktmodus starten, den Zustand Einstellen herstellen, den Servo waehlen und wackeln lassen"""
        _SEQ[0] += 1  # v2.03
        ACTIVE_MODELS[self] = _SEQ[0]  # v2.03
        try:
            self.ctrl.ARDUINO_begin_direct_mode()
        except Exception:                                          # noqa: BLE001
            logger.warning("Direktmodus konnte nicht gestartet werden", exc_info=True)
        self.busy = False
        self.pressed = None
        self.reset_buttons()
        if self.address == 0 and (self.leds_per_channel() or [0])[0] > 1:          # die Heartbeat-LED ueberspringen
            self.address = 1
        self.last_address = None  # v2.19: beim Betreten kein Wert 0 an die vorige LED (leave() hat sie schon auf 0 gesetzt, und die Startbefehle des Direktmodus warten noch in der Warteschlange)
        self.channel_changed(self.channel)

    def leave(self, quiet=False):  # v2.03
        """Reiter oder Seite verlassen (Reiter gewechselt, Browser geschlossen oder neu geladen, Verbindung weg, Programm beendet): laufende Ablaeufe abbrechen,
        Pfeiltaste loslassen, Wert 0 an den Servo senden (wie Abort_Button_Click im Excel-Dialog), Direktmodus beenden. So bleibt nichts haengen.
        Nur einmal: ein zweiter Aufruf (Reiter verlassen, danach Seite geschlossen) sendet nichts mehr. Hat inzwischen eine NEUERE Seite den Servo uebernommen
        (zum Beispiel nach dem Neuladen im Browser, das alte Fenster meldet sich erst spaeter ab), wird nichts gesendet, um sie nicht zu stoeren.
        quiet: nur aufraeumen, nichts senden."""
        self._epoch += 1  # v2.03
        self.busy = False  # v2.03
        self.position_pending = False  # v2.12: keine alte Reglerposition mehr senden
        self.hold_direction = 0  # v2.15: gehaltene Taste neben dem Regler loslassen
        mine = ACTIVE_MODELS.pop(self, None)  # v2.03
        self.stop_wig()  # v2.03
        self.pressed = None  # v2.03
        self.active_button = 0  # v2.03
        self.release_pending = False  # v2.03
        try:
            newer = mine is not None and any(number > mine for number in ACTIVE_MODELS.values())  # v2.03
            if mine is not None and not newer and not quiet:  # v2.03
                self.clear_queue()  # v2.16: Wert 0 und Ende des Direktmodus sofort (vorher hinter alten Nachrichten, beim Beenden des Programms verloren)
                self.send_value_to_current(0)  # v2.03
                self.ctrl.ARDUINO_end_direct_mode()  # v2.03
        except Exception:                                          # noqa: BLE001
            logger.warning("Servo Test beim Verlassen nicht sauber beendet", exc_info=True)
        self.reset_buttons()  # v2.03

    tab_unselected = leave  # v2.03


def srv_wait_time_cmd():  # v2.21
    """Pause nach dem Wert 0 an die vorige LED beim Wechsel der LED Nummer in Sekunden: Parameter ServoLedChangePauseMs der Plattform, Rückfall SRV_WAIT_TIME_CMD."""
    try:
        import serial_transport
        return max(0, int(serial_transport.sheet_value("ServoLedChangePauseMs"))) / 1000.0
    except Exception:                                          # noqa: BLE001
        return SRV_WAIT_TIME_CMD


# --------------------------------------------------------------------------- Oberflaeche (NiceGUI)
class _Timers:  # v2.12
    """Beide Zeitgeber der Seite (100 ms: Wackeln, Keep-Alive, Pfeiltasten; 50 ms: Reglerposition) werden gemeinsam ein- und ausgeschaltet (ServoPage setzt nur active)"""  # v2.12

    def __init__(self, *timers):  # v2.12
        self._timers = timers  # v2.12

    @property  # v2.12
    def active(self):  # v2.12
        return self._timers[0].active  # v2.12

    @active.setter  # v2.12
    def active(self, value):  # v2.12
        for t in self._timers:  # v2.12
            t.active = value  # v2.12


class ServoPage:
    """Rueckgabe von build: tab_selected(), tab_unselected(), model"""

    def __init__(self, model, refresh, timer):
        self.model = model
        self._refresh = refresh
        self._timer = timer

    def tab_selected(self):
        self.model.tab_selected()
        self._timer.active = True
        self._refresh()

    def tab_unselected(self):
        self._timer.active = False
        self.model.leave()  # v2.03
        self._refresh()

    def on_connected(self):  # v2.04
        """Die Verbindung zum Arduino wurde hergestellt (Taste "Mit ARDUINO verbinden" oder Menue): Direktmodus starten und den Servo waehlen"""  # v2.04
        if self.model.connected():  # v2.04
            self.model.tab_selected()  # v2.04
            self._timer.active = True  # v2.04
        self._refresh()  # v2.04

    def page_closed(self):  # v2.03
        """Der Browser hat die Seite verlassen (geschlossen, neu geladen, Verbindung weg): Wert 0 senden, nichts mehr in die Anzeige schreiben"""  # v2.03
        self._timer.active = False  # v2.03
        self.model.leave()  # v2.03


async def _confirm_dialog(title, text):
    from nicegui import ui
    with ui.dialog() as dlg, ui.card().classes("w-[460px] max-w-full"):
        ui.label(title).classes("text-h6")
        ui.label(text)
        with ui.row().classes("justify-end w-full"):
            ui.button("Nein", on_click=lambda: dlg.submit(False)).props("flat no-caps")
            ui.button("Ja", on_click=lambda: dlg.submit(True)).props("color=primary no-caps")
    answer = await dlg
    dlg.delete()
    return bool(answer)


def build(ctrl, is_active=None, connect=None, confirm=None):  # v2.02
    """Baut die Seite "Servo Test 1" in den aktuellen Container.
    is_active: liefert True, solange die Seite sichtbar ist. connect: die Funktion des Menuepunkts ARDUINO -> Verbinden (async, ohne Argumente), die dritte Taste im
    Zustand Einstellen ruft sie auf. confirm: Rueckfrage (async, Titel, Text -> True/False); Voreinstellung ist ein Dialog."""
    from nicegui import ui

    model = ServoModel(ctrl)
    confirm = confirm or _confirm_dialog
    ui.add_head_html("<style>" + CSS + "</style>")
    refs: dict = {"arrow_tips": {}}  # v2.20

    def current(key):
        return {"ServoAddress": model.address, "ServoLEDChannel": model.channel, "ServoChannel": model.module}[key]

    desc = {"open": False}                              # Beschreibung aufgeklappt? (bleibt ueber die Schritte erhalten)  # v2.01

    def refresh_description():  # v2.01
        """Beschreibung: zugeklappt nur die erste Zeile (Smartphone), aufgeklappt der ganze Text"""  # v2.01
        opened = desc["open"]  # v2.01
        # refs["description"].set_text(model.description if opened else model.description.split("\n")[0])  # v2.01 (entfallen)
        description = tr(model.description)  # v2.07: erst uebersetzen, dann die erste Zeile nehmen (der Katalog kennt den ganzen Text, nicht die einzelne Zeile)
        refs["description"].set_text(description if opened else description.split("\n")[0])  # v2.07
        shape = "white-space: pre-line; overflow: visible; text-overflow: clip" if opened else "white-space: nowrap; overflow: hidden; text-overflow: ellipsis"  # v2.01
        refs["description"].style(f"background: {model.description_color}; padding: 6px 10px; border: 1px solid #aaa; min-width: 0; {shape}")  # v2.01
        refs["desc_toggle"].props(f"icon={'expand_less' if opened else 'expand_more'}")  # v2.01

    def toggle_description(_=None):  # v2.01
        desc["open"] = not desc["open"]  # v2.01
        refresh_description()  # v2.01

    def refresh():
        refresh_description()  # v2.01
        refs["guard"] = True                            # die Felder aendern sich durch das Programm, nicht durch den Anwender: kein Servo waehlen, nicht wackeln
        try:
            refs["fields"]["ServoLEDChannel"].set_options(model.channel_options(), value=model.channel)  # v2.11: Ausgaenge der verbundenen Lichtmaschine
            refs["fields"]["ServoAddress"].max = model.address_max()  # v2.11: hoechste LED Nummer des gewaehlten Ausgangs
            for key, field in refs["fields"].items():
                field.set_value(current(key))
                field.update()  # v2.14: auch das Feld, dessen Aenderung gerade behandelt wird (NiceGUI sendet dessen Wert sonst nicht zurueck: ui.number hat LOOPBACK = False)
                field.set_enabled(model.fields_enabled)
        finally:
            refs["guard"] = False
        refs["slider_row"].set_visibility(not model.arrows_visible)
        refs["arrow_row"].set_visibility(model.arrows_visible)
        for arrow_name, tip in refs["arrow_tips"].items():  # v2.20
            tip.set_text(arrow_tip(arrow_name))  # v2.20
        refs["slider"].set_value(model.position)
        refs["position"].set_text(str(model.position))
        refs["mode"].set_text(model.control_mode)
        refs["action"].set_text(model.action_text)
        refs["action"].style("visibility: visible" if model.action_visible else "visibility: hidden")          # der Platz bleibt (wie im Excel-Dialog)  # v2.01
        refs["action2"].set_text(model.action2_text)
        refs["cancel"].set_text(model.cancel_text)
        refs["cancel"].set_visibility(model.prog_step != 0)                  # nur beim Konfigurieren (nicht speichern); verbunden wird in der Kopfzeile  # v2.04
        try:  # v2.08: die Tasten Pfeil und Bild scrollen die Seite nicht, solange die Pfeiltasten aktiv sind
            ui.run_javascript("if (window._mllServoKeys) { window._mllServoKeys.active = %s; }" % ("true" if (model.arrows_visible and model.min_max_active) else "false"))  # v2.08
        except Exception:                                          # noqa: BLE001  # v2.08
            logger.debug("Servo Test: Scroll-Sperre nicht gesetzt", exc_info=True)  # v2.08

    def tick():
        if is_active is not None and not is_active():
            return
        model.on_timer()

    def position_tick():  # v2.12
        if is_active is not None and not is_active():  # v2.12
            return  # v2.12
        if model.hold_tick():  # v2.15: gehaltene Taste < oder >: Regler und Zahl folgen
            refs["slider"].set_value(model.position)  # v2.15
            refs["position"].set_text(str(model.position))  # v2.15
        model.send_pending_position()  # v2.12

    def field_changed(key, value):
        if value is None or refs.get("guard") or _to_int(value, current(key)) == current(key):          # leer, vom Programm gesetzt oder unveraendert
            return
        refs["guard"] = True
        try:
            {"ServoAddress": model.address_changed, "ServoLEDChannel": model.channel_changed, "ServoChannel": model.module_changed}[key](value)
            refresh()
        finally:
            refs["guard"] = False

    def on_slide(e):
        args = e.args
        value = args[0] if isinstance(args, (list, tuple)) and args else args
        model.set_position(value)
        refs["position"].set_text(str(model.position))

    def step_slider(delta):
        model.set_position(model.position + delta)
        refs["slider"].set_value(model.position)
        refs["position"].set_text(str(model.position))

    def hold_button(icon, direction, tip):  # v2.15: Taste neben dem Regler: gedrueckt halten statt klicken
        button = ui.button(icon=icon).props("outline").classes("mll-servo-wide mll-servo-hold")  # v2.15

        def press(_=None, d=direction):  # v2.15
            model.hold_press(d)  # v2.15
            refs["slider"].set_value(model.position)  # v2.15
            refs["position"].set_text(str(model.position))  # v2.15
        button.on("pointerdown", press)  # v2.15
        for event in ("pointerup", "pointercancel", "pointerleave"):  # v2.15: auch wenn der Finger abrutscht: immer loslassen
            button.on(event, lambda e, d=direction: model.hold_release(d))  # v2.15
        button.tooltip(tr(tip) + ". " + tr(TEXT_HOLD))  # v2.15
        return button  # v2.15

    async def on_action():
        await model.action()
        refresh()

    async def on_action2():
        if model.prog_step == 0:
            if not await confirm(CONFIRM_RESET_TITLE, CONFIRM_RESET_TEXT):
                return
            await model.reset_servo()
        else:
            await model.save()
        refresh()

    # async def on_connect():  # v2.04 (entfallen)
        # """Verbinden: wie ARDUINO -> Verbinden; danach den Direktmodus starten und den Servo waehlen (connect meldet nur EFFECT Mode)"""  # v2.04 (entfallen)
        # if connect is not None:  # v2.04 (entfallen)
            # await connect()  # v2.04 (entfallen)
        # if model.connected():  # v2.04 (entfallen)
            # model.tab_selected()  # v2.04 (entfallen)
        # refresh()  # v2.04 (entfallen)
    async def on_cancel():
        # if model.prog_step == 0:                        # Zustand Einstellen: die Taste verbindet  # v2.04 (entfallen)
            # await on_connect()  # v2.04 (entfallen)
        if model.prog_step == 0:                        # Zustand Einstellen: die Taste ist ausgeblendet (verbunden wird mit der Taste "Mit ARDUINO verbinden" in der Kopfzeile)  # v2.04
            return  # v2.02
        await model.cancel_config()                     # nicht speichern  # v2.02
        refresh()

    def arrow_tip(name):  # v2.20
        """Hilfetext der Pfeiltaste mit der Information zum Halten: beim Einstellen der Geschwindigkeit (Schritt 3) stark verlangsamen, verlangsamen, beschleunigen, stark beschleunigen; bei Minimal- und Maximalposition Position stark verringern, verringern, erhoehen, stark erhoehen"""  # v2.20
        if model.prog_step == 3:  # v2.20
            return tr(SPEED_TIPS[name]) + ". " + tr(TEXT_HOLD_SPEED)  # v2.20
        return tr(POSITION_TIPS[name]) + ". " + tr(TEXT_HOLD_POSITION)  # v2.20

    def arrow_button(name):
        button = ui.button(ARROW_LABELS[name]).props("outline no-caps").classes("mll-servo-btn mll-servo-arrow").style("font-size: 20px")
        # button.tooltip(f"Wert {ARROWS[name][0]}, danach {ARROWS[name][1]:+d} je 100 ms")  # v2.05 (entfallen)
        # button.tooltip(tr('Wert {pfeil}, danach {schritt:+d} je 100 ms', pfeil=ARROWS[name][0], schritt=ARROWS[name][1]))  # v2.05  # v2.20 (entfallen)
        with button:  # v2.20: der Hilfetext wechselt mit dem Schritt (Position oder Geschwindigkeit)
            refs["arrow_tips"][name] = ui.tooltip(arrow_tip(name))  # v2.20
        button.on("pointerdown", lambda e, n=name: model.arrow_press(n))
        for event in ("pointerup", "pointercancel", "pointerleave"):       # auch wenn der Finger abrutscht: immer loslassen
            button.on(event, lambda e, n=name: model.arrow_release(n))
        return button

    with ui.column().classes("w-full items-stretch gap-3 mll-servo") as servo_root:  # v2.18
        ui.label("Servo Test und Einstellung").classes("text-h6")
        with ui.row().classes("w-full items-center no-wrap gap-1 mll-servo-desc"):  # v2.01
            refs["description"] = ui.label(model.description).classes("grow").tooltip("Antippen zum Auf- und Zuklappen")  # v2.01
            refs["description"].on("click", toggle_description)  # v2.01
            refs["desc_toggle"] = ui.button(icon="expand_more", on_click=toggle_description).props("flat dense round")  # v2.01
        with ui.card().props("flat bordered").classes("w-full"):
            with ui.row().classes("w-full items-end gap-2 mll-servo-fields"):  # v2.01
                ui.label("Servo Modul Auswahl").classes("text-caption mll-servo-caption")          # in der Zeile der Felder, vor LED Nummer  # v2.01
                refs["fields"] = {}
                for key in ("ServoAddress", "ServoChannel", "ServoLEDChannel"):             # Reihenfolge wie im Excel-Dialog: LED Nummer, Anschluss, LED Kanal
                    text, lo, hi, _, hint = model.definition(key)
                    if key == "ServoLEDChannel":  # v2.11: Auswahlliste statt Zahlenfeld, nur die vorhandenen Ausgaenge
                        field = ui.select(model.channel_options(), label=text, value=current(key),  # v2.11
                                          on_change=lambda e, k=key: field_changed(k, e.value)).props("dense outlined").classes("mll-servo-field")  # v2.11
                        field.tooltip(tr(hint) + ". " + tr(TEXT_CHANNEL_HINT))  # v2.11
                        refs["fields"][key] = field  # v2.11
                        continue  # v2.11
                    if key == "ServoAddress":  # v2.11
                        hi = model.address_max()  # v2.11: hoechste LED Nummer des Ausgangs
                    if key == "ServoChannel":  # v2.13: -1 und 3 erlaubt, damit Pfeil runter bei 0 und Pfeil hoch bei 2 zur vorigen/naechsten LED Nummer gehen
                        lo, hi = lo - 1, hi + 1  # v2.13
                    field = ui.number(label=text, value=current(key), min=lo, max=hi, step=1, precision=0,
                                      on_change=lambda e, k=key: field_changed(k, e.value)).props("dense outlined").classes("mll-servo-field")  # v2.01
                    # field.tooltip(hint)  # v2.13 (entfallen)
                    field.tooltip(tr(hint) + ". " + tr(TEXT_MODULE_WRAP) if key == "ServoChannel" else hint)  # v2.13
                    refs["fields"][key] = field
        with ui.row().classes("w-full items-center no-wrap gap-2") as slider_row:
            # left = ui.button(icon="chevron_left", on_click=lambda: step_slider(-1)).props("outline").classes("mll-servo-wide")  # v2.15 (entfallen)
            # left.tooltip("Position um 1 verringern")  # v2.15 (entfallen)
            left = hold_button("chevron_left", -1, "Position um 1 verringern")  # v2.15
            slider = ui.slider(min=SERVO_SCALE_MIN, max=SERVO_SCALE_MAX, step=1, value=model.position).props("label markers=20").classes("grow")
            slider.tooltip("Position des Servos 10..210. Mit den Pfeiltasten Schritt für Schritt, Pos1 und Ende springen an den Anfang und das Ende.")
            slider.on("update:model-value", on_slide, throttle=SERVO_RATE)
            # right = ui.button(icon="chevron_right", on_click=lambda: step_slider(1)).props("outline").classes("mll-servo-wide")  # v2.15 (entfallen)
            # right.tooltip("Position um 1 erhöhen")  # v2.15 (entfallen)
            right = hold_button("chevron_right", 1, "Position um 1 erhöhen")  # v2.15
            refs["position"] = ui.label(str(model.position)).style("min-width: 3em; text-align: right")
        refs["slider_row"], refs["slider"] = slider_row, slider
        with ui.row().classes("w-full items-center justify-center no-wrap gap-2") as arrow_row:
            arrow_button("minus2")
            arrow_button("minus1")
            refs["mode"] = ui.label(model.control_mode).classes("text-h6 text-center").style("min-width: 9em; flex: 1 1 auto")
            arrow_button("plus1")
            arrow_button("plus2")
        refs["arrow_row"] = arrow_row
        with ui.row().classes("w-full items-stretch no-wrap gap-2 mll-servo-actions"):                  # die drei Tasten in einer Zeile (Einstellen und Konfigurieren)  # v2.01
            refs["action"] = ui.button(model.action_text, on_click=on_action).props("outline no-caps").classes("mll-servo-action")  # v2.01
            refs["action2"] = ui.button(model.action2_text, on_click=on_action2).props("outline no-caps").classes("mll-servo-action")  # v2.01
            refs["cancel"] = ui.button(model.cancel_text, on_click=on_cancel).props("outline no-caps").classes("mll-servo-action")  # v2.01
            # refs["cancel"].tooltip("Verbinden: wie ARDUINO → Verbinden. Beim Konfigurieren: nicht speichern")  # v2.04 (entfallen)
            refs["cancel"].tooltip("Nicht speichern")  # v2.04
    def on_key(e):  # v2.08
        try:  # v2.08
            if is_active is not None and not is_active():  # v2.08
                return  # v2.08
            mods = e.modifiers  # v2.08
            action = "keydown" if e.action.keydown else ("keyup" if e.action.keyup else "")  # v2.08
            handle_servo_key(model, str(getattr(e.key, "name", e.key)), action, bool(mods.shift), bool(mods.ctrl), bool(mods.alt), bool(mods.meta))  # v2.08
        except Exception:                                          # noqa: BLE001  # v2.08
            logger.debug("Servo Test: Taste", exc_info=True)  # v2.08

    ui.add_body_html("<script>if (!window._mllServoKeys) { window._mllServoKeys = {active: false}; window.addEventListener('keydown', function (ev) { if (window._mllServoKeys.active && !ev.shiftKey && !ev.ctrlKey && !ev.altKey && !ev.metaKey && ['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown'].indexOf(ev.key) >= 0) { ev.preventDefault(); } }, {passive: false}); }</script>")  # v2.08
    ui.keyboard(on_key=on_key, repeating=False, ignore=["input", "select", "textarea"])  # v2.08: Tasten auch, wenn ein Knopf den Fokus hat
    timer = ui.timer(TICK, tick)
    timer.active = False
    position_timer = ui.timer(POSITION_TICK, position_tick)  # v2.12: sendet die wartende Reglerposition, sobald die Sendewarteschlange leer ist
    position_timer.active = False  # v2.12
    for _el in servo_root.descendants():  # v2.18: Hilfetexte erst nach 0,8 s und unter dem Element mit Abstand: sie verdeckten die Beschriftung der Knoepfe daneben und fingen Mausklicks ab
        if isinstance(_el, ui.tooltip):  # v2.18
            _el.props("delay=800 anchor='bottom middle' self='top middle' :offset='[0, 14]'").style("pointer-events: none")  # v2.18
    refresh()
    return ServoPage(model, refresh, _Timers(timer, position_timer))  # v2.12
