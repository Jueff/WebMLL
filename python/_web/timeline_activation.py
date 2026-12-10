# Datei-Version: 1.00 (2026-12-10) - timeline_activation.py
# Name: timeline_activation.py
# Path: _web/timeline_activation.py
# Version: 1.00
# Last Update: 2026-12-10
# Author: Michael (raily74), moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-10 moosbewohner: Unveränderte Fachlogik aus Michaels v38-Demo als WebMLL-Modul eingebunden.
# -*- coding: utf-8 -*-
"""Timeline Editor: Aktivierungszeilen fuer den Programm Generator.

Reine Fachlogik ohne Oberflaeche und ohne Anbindung an andere Studio-Dateien.
Erzeugt aus der gewaehlten Goto-Aktivierung die Zeilen ueber dem PatternT-Aufruf
(Excel-Referenz: Goto_aktivierungen.xlsx) und prueft die Zeiteingaben der
Aktivierung (Abschaltzeit, min/max) wie der Excel-Dialog.

Autor:   Michael (raily74)
Datei:   timeline_activation_v38.py
Version: 1.02

History:
  v1.00  Erste Fassung: activation_lines(), normalize_time(),
         mark_pattern_placeholders(), program_generator_text().
  v1.01  generator_columns(): Spalten LEDs, InCnt und Loc InCh der Programm-
         Generator-Zeile (belegt durch Excel-Screenshot und Michaels LED-Regel).
  v1.02  Abgleich mit M11_To_Prog_Gen.py / M13_Goto_Act.py: bei nur einem Startpunkt
         keine Aktivierung (InCnt 1, Loc InCh 0); Binary1 = Bits(n) - 1 wie im
         Excel-Code (nicht gegen Excel geprueft).
"""
import re  # v1.00
from decimal import Decimal, InvalidOperation  # v1.00

# Werte der GotoActivation-Auswahl (wie im Timeline Editor v37)
KIND_NONE = ''  # v1.00
KIND_BUTTONS = 'N_Buttons'  # v1.00
KIND_ONE_TIME = 'N_OneTimeBut'  # v1.00
KIND_BINARY = 'Binary'  # v1.00
KIND_COUNTER = 'Counter'  # v1.00
KIND_RAND_BUTTON = 'RandButton'  # v1.00
KIND_RANDOM_TIME = 'RandomTime'  # v1.00
KIND_RANDOM_COUNT = 'RandomCount'  # v1.00
KIND_RANDOM_PINGPONG = 'RandomPingPong'  # v1.00
KIND_NOTHING = 'Nothing'  # v1.00

# Feste Reihenfolge der Counter-Flags (wie im Excel-Dialog)
FLAG_ORDER = ('CF_INV_INPUT', 'CF_RESET_LONG', 'CF_ROTATE', 'CF_PINGPONG', 'CF_SKIP0')  # v1.00

MAX_TIME_MS = 1048560          # 65535 * 16 ms, Grenze des Excel-Dialogs  # v1.00
DEFAULT_TIMEOUT = '30 Sek'     # Vorgabe "Abschaltzeit"  # v1.00
ACTIVATION_COMMENT = '// Activation: '  # v1.00
ATTENTION_COMMENT = '// Attention: State 0 is used if input is disabled'  # v1.00

_MS_UNITS = ('ms',)  # v1.00
_SEC_UNITS = ('s', 'sec', 'sek')  # v1.00
_MIN_UNITS = ('min',)  # v1.00
_RANDOM_FLAG = {KIND_RANDOM_TIME: 'CF_RANDOM',  # v1.00
                KIND_RANDOM_COUNT: 'CF_ROTATE',  # v1.00
                KIND_RANDOM_PINGPONG: 'CF_PINGPONG'}  # v1.00


def normalize_time(raw):  # v1.00
    """Zeiteingabe pruefen und in die Zielschreibweise bringen.

    Erlaubt: Zahl, Zahl+ms, Zahl+Sek/Sec/s, Zahl+Min (Gross-/Kleinschreibung egal,
    Leerzeichen vor der Einheit optional, Komma oder Punkt als Dezimaltrenner).
    Ausgabe: 'N Sek', 'N Min' oder N (Millisekunden ohne Einheit), Punkt als
    Dezimaltrenner. Liefert None bei ungueltiger Eingabe oder wenn der Wert
    in ms groesser als MAX_TIME_MS ist.
    """
    txt = str(raw if raw is not None else '').strip().lower().replace(',', '.')  # v1.00
    m = re.fullmatch(r'(\d+(?:\.\d+)?|\.\d+)\s*([a-z]*)', txt)  # v1.00
    if not m:  # v1.00
        return None  # v1.00
    try:  # v1.00
        value = Decimal(m.group(1))  # v1.00
    except InvalidOperation:  # v1.00
        return None  # v1.00
    unit = m.group(2)  # v1.00
    if unit in ('',) + _MS_UNITS:  # v1.00
        factor, suffix = 1, ''  # v1.00
    elif unit in _SEC_UNITS:  # v1.00
        factor, suffix = 1000, ' Sek'  # v1.00
    elif unit in _MIN_UNITS:  # v1.00
        factor, suffix = 60000, ' Min'  # v1.00
    else:  # v1.00
        return None  # v1.00
    if value * factor > MAX_TIME_MS:  # v1.00
        return None  # v1.00
    if factor == 1:  # v1.00
        # nicht gegen Excel geprueft: Dezimalwerte bei ms werden gerundet
        return str(int(value.to_integral_value()))  # v1.00
    return _number(value) + suffix  # v1.00


def _number(value):  # v1.00
    text = format(value.normalize(), 'f')  # v1.00
    return text if text else '0'  # v1.00


def _flag_text(flags):  # v1.00
    chosen = [f for f in FLAG_ORDER if f in set(flags or ())]  # v1.00
    return ' | '.join(chosen) if chosen else 'CM_NORMAL'  # v1.00


def _binary_bits(count):  # v1.00
    # Get_BinSize(): Aufrunden von log2(count); belegt nur fuer 8 Startpunkte = 3
    return max(0, (max(1, count) - 1).bit_length())  # v1.00


def _binary_incnt(n, ignore_zero):  # v1.00
    # M13_Goto_Act: Binary = Bits(n), Binary1 = Bits(n) - 1 (nicht gegen Excel geprueft)
    bits = _binary_bits(n)  # v1.00
    return bits - 1 if ignore_zero else bits  # v1.00


def activation_lines(kind, start_points, *, ignore_zero=False, flags=(),  # v1.00
                     timeout=DEFAULT_TIMEOUT, min_time='5 Sek', max_time='120 Sek'):  # v1.00
    """Zeilen ueber dem PatternT-Aufruf (leere Liste bei 'Nothing').

    Wirft ValueError bei ungueltiger Zeit oder unbekannter Aktivierung.
    ignore_zero ("Startpunkt 0 ignorieren") ist nur bei N_Buttons gegen Excel
    belegt; bei N_OneTimeBut und Binary ist es uebertragen, aber ungeprueft.
    """
    n = int(start_points)  # v1.00
    one = '1' if ignore_zero else ''  # v1.00
    if kind in (KIND_NONE, KIND_NOTHING) or n <= 1:  # v1.00
        return []   # M13: bei nur einem Startpunkt wird keine Aktivierung erzeugt  # v1.00
    if kind == KIND_BUTTONS:  # v1.00
        return [ACTIVATION_COMMENT + 'N_Buttons' + one,  # v1.00
                'InCh_to_TmpVar%s(#InCh, %d)' % (one, n - 1 if ignore_zero else n)]  # v1.00
    if kind == KIND_ONE_TIME:  # v1.00
        return [ACTIVATION_COMMENT + 'N_OneTimeBut' + one,  # v1.00
                'InCh_to_LocalVar%s(#InCh, %d)' % (one, n - 1 if ignore_zero else n)]  # v1.00
    if kind == KIND_BINARY:  # v1.00
        return [ACTIVATION_COMMENT + 'Binary' + one,  # v1.00
                'Bin_InCh_to_TmpVar%s(#InCh, %d)' % (one, _binary_incnt(n, ignore_zero))]  # v1.00
    if kind in (KIND_COUNTER, KIND_RAND_BUTTON):  # v1.00
        t = normalize_time(timeout)  # v1.00
        if t is None:  # v1.00
            raise ValueError('Ungueltige Abschaltzeit: %r' % (timeout,))  # v1.00
        ftxt = _flag_text(flags)  # v1.00
        rnd = 'CF_RANDOM | ' if kind == KIND_RAND_BUTTON else ''  # v1.00
        return ['%s%s(%s, %s)' % (ACTIVATION_COMMENT, kind, ftxt, t),  # v1.00
                'New_Local_Var()',  # v1.00
                'Counter(CF_ONLY_LOCALVAR | %s%s, #InCh, SI_1,  %s, %d)' % (rnd, ftxt, t, n)]  # v1.00
    if kind in _RANDOM_FLAG:  # v1.00
        lo, hi = normalize_time(min_time), normalize_time(max_time)  # v1.00
        if lo is None or hi is None:  # v1.00
            raise ValueError('Ungueltige Zufallszeit: %r / %r' % (min_time, max_time))  # v1.00
        return ['%s%s(%s, %s)' % (ACTIVATION_COMMENT, kind, lo, hi),  # v1.00
                'Random(#LocInCh, #InCh, RM_NORMAL, %s,  %s, 1 ms, 1 ms)' % (lo, hi),  # v1.00
                'New_Local_Var()',  # v1.00
                ATTENTION_COMMENT,  # v1.00
                'Counter(CF_ONLY_LOCALVAR | %s | CF_SKIP0, #LocInCh, #InCh, 0 Sec, %d)'  # v1.00
                % (_RANDOM_FLAG[kind], n)]  # v1.00
    raise ValueError('Unbekannte Aktivierung: %r' % (kind,))  # v1.00


def mark_pattern_placeholders(text):  # v1.00
    """'(LED,' -> '(#LED,' und ',InCh,' -> ',#InCh,' (idempotent)."""  # v1.00
    text = re.sub(r'\(LED,', '(#LED,', text)  # v1.00
    return re.sub(r',InCh,', ',#InCh,', text)  # v1.00


def program_generator_text(pattern_text, kind, start_points, **options):  # v1.00
    """Aktivierungszeilen plus PatternT-Zeile als Text mit Zeilenumbruechen."""  # v1.00
    lines = activation_lines(kind, start_points, **options)  # v1.00
    lines.append(mark_pattern_placeholders(pattern_text))  # v1.00
    return '\n'.join(lines)  # v1.00


def led_text(channels, start_channel=0):  # v1.00
    """Spalte 'LEDs': Anzahl RGB-LEDs, sonst Kanalbereich (C1 = Rot, C2 = Gruen, C3 = Blau)."""  # v1.00
    channels, start = int(channels), int(start_channel)  # v1.00
    if start == 0 and channels % 3 == 0:  # v1.00
        return str(channels // 3)  # v1.00
    return 'C%d-%d' % (start + 1, start + channels)  # v1.00


def generator_columns(kind, start_points, channels, start_channel=0, *, ignore_zero=False):  # v1.00
    """Werte der Spalten LEDs, InCnt und Loc InCh (alle als Text).

    Start LedNr (laufende Nummer) und LM-Ausgang vergibt der Programm Generator
    bzw. der LM-Ausgang-Dialog des Studios, nicht diese Funktion.
    Belegt durch Excel: N_Buttons/OneTimeBut = Startpunkte (bei ignore_zero minus 1),
    Binary = Bits, alle uebrigen Arten (auch Nothing) = 1; Loc InCh = 1 nur bei den
    drei Random-Arten. Nicht gegen Excel geprueft: InCnt bei Binary1.
    """
    n = int(start_points)  # v1.00
    if n <= 1:  # v1.00
        incnt = 1  # v1.00
    elif kind in (KIND_BUTTONS, KIND_ONE_TIME):  # v1.00
        incnt = n - 1 if ignore_zero else n  # v1.00
    elif kind == KIND_BINARY:  # v1.00
        incnt = _binary_incnt(n, ignore_zero)  # v1.00
    else:  # v1.00
        incnt = 1  # v1.00
    return {'LEDs': led_text(channels, start_channel),  # v1.00
            'InCnt': str(incnt),  # v1.00
            'LocInCh': '1' if (kind in _RANDOM_FLAG and n > 1) else '0'}  # v1.00
