# Datei-Version: 1.00 (2026-12-10) - test_timeline_activation_v38.py
# Name: test_timeline_activation_v38.py
# Path: test_timeline_activation_v38.py
# Version: 1.00
# Last Update: 2026-12-10
# Author: Michael (raily74), moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-10 moosbewohner: Mitgelieferte v38-Referenztests gegen das integrierte Modul.
# -*- coding: utf-8 -*-
"""Tests zu timeline_activation_v38.py.

Referenz: Goto_aktivierungen.xlsx (Excel/Programm Generator) und zwei
Nachlieferungen (Counter mit 2 Flags, N_Buttons1).
Nicht gegen Excel geprueft: ignore_zero bei OneTimeBtn/Binary, Bitzahl bei Binary
ausser 8 Startpunkten, Dezimalwerte bei ms.
"""
import sys, os  # v1.00
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # v1.00
from _web.timeline_activation import (generator_columns, led_text, activation_lines, normalize_time,  # v1.00
    mark_pattern_placeholders, program_generator_text)  # v1.00

PAT = ('PatternT10(#LED,128,SI_LocalVar,2,0,255,0,0,20,20,500,600,600,1,1,1,1,1,196,168,10  ,'  # v1.00
       '63,192,1,192,2,191,191,191,191,191)')  # v1.00
PAT_RAW = PAT.replace('(#LED,', '(LED,')  # v1.00
ALL = ['CF_INV_INPUT', 'CF_RESET_LONG', 'CF_ROTATE', 'CF_PINGPONG', 'CF_SKIP0']  # v1.00
RND = ('Random(#LocInCh, #InCh, RM_NORMAL, 5 Sek,  120 Sek, 1 ms, 1 ms)\nNew_Local_Var()\n'  # v1.00
       '// Attention: State 0 is used if input is disabled\n')  # v1.00

CASES = [  # v1.00
    ('N_Buttons', dict(kind='N_Buttons'),  # v1.00
     '// Activation: N_Buttons\nInCh_to_TmpVar(#InCh, 8)\n'),  # v1.00
    ('OneTimeBtn', dict(kind='N_OneTimeBut'),  # v1.00
     '// Activation: N_OneTimeBut\nInCh_to_LocalVar(#InCh, 8)\n'),  # v1.00
    ('Binary', dict(kind='Binary'),  # v1.00
     '// Activation: Binary\nBin_InCh_to_TmpVar(#InCh, 3)\n'),  # v1.00
    ('Counter', dict(kind='Counter'),  # v1.00
     '// Activation: Counter(CM_NORMAL, 30 Sek)\nNew_Local_Var()\n'  # v1.00
     'Counter(CF_ONLY_LOCALVAR | CM_NORMAL, #InCh, SI_1,  30 Sek, 8)\n'),  # v1.00
    ('Counter alle aktiv', dict(kind='Counter', flags=ALL),  # v1.00
     '// Activation: Counter(CF_INV_INPUT | CF_RESET_LONG | CF_ROTATE | CF_PINGPONG | CF_SKIP0, 30 Sek)\n'  # v1.00
     'New_Local_Var()\nCounter(CF_ONLY_LOCALVAR | CF_INV_INPUT | CF_RESET_LONG | CF_ROTATE | '  # v1.00
     'CF_PINGPONG | CF_SKIP0, #InCh, SI_1,  30 Sek, 8)\n'),  # v1.00
    ('RandButton', dict(kind='RandButton'),  # v1.00
     '// Activation: RandButton(CM_NORMAL, 30 Sek)\nNew_Local_Var()\n'  # v1.00
     'Counter(CF_ONLY_LOCALVAR | CF_RANDOM | CM_NORMAL, #InCh, SI_1,  30 Sek, 8)\n'),  # v1.00
    ('RandButton alle aktiv', dict(kind='RandButton', flags=ALL),  # v1.00
     '// Activation: RandButton(CF_INV_INPUT | CF_RESET_LONG | CF_ROTATE | CF_PINGPONG | CF_SKIP0, 30 Sek)\n'  # v1.00
     'New_Local_Var()\nCounter(CF_ONLY_LOCALVAR | CF_RANDOM | CF_INV_INPUT | CF_RESET_LONG | '  # v1.00
     'CF_ROTATE | CF_PINGPONG | CF_SKIP0, #InCh, SI_1,  30 Sek, 8)\n'),  # v1.00
    ('RandomTime', dict(kind='RandomTime'),  # v1.00
     '// Activation: RandomTime(5 Sek, 120 Sek)\n' + RND +  # v1.00
     'Counter(CF_ONLY_LOCALVAR | CF_RANDOM | CF_SKIP0, #LocInCh, #InCh, 0 Sec, 8)\n'),  # v1.00
    ('RandomCount', dict(kind='RandomCount'),  # v1.00
     '// Activation: RandomCount(5 Sek, 120 Sek)\n' + RND +  # v1.00
     'Counter(CF_ONLY_LOCALVAR | CF_ROTATE | CF_SKIP0, #LocInCh, #InCh, 0 Sec, 8)\n'),  # v1.00
    ('RandomPingPong', dict(kind='RandomPingPong'),  # v1.00
     '// Activation: RandomPingPong(5 Sek, 120 Sek)\n' + RND +  # v1.00
     'Counter(CF_ONLY_LOCALVAR | CF_PINGPONG | CF_SKIP0, #LocInCh, #InCh, 0 Sec, 8)\n'),  # v1.00
    ('Nothing', dict(kind='Nothing'), ''),  # v1.00
    ('Counter 2 Flags 10 Sek',  # v1.00
     dict(kind='Counter', flags=['CF_ROTATE', 'CF_RESET_LONG'], timeout='10 sek'),  # v1.00
     '// Activation: Counter(CF_RESET_LONG | CF_ROTATE, 10 Sek)\nNew_Local_Var()\n'  # v1.00
     'Counter(CF_ONLY_LOCALVAR | CF_RESET_LONG | CF_ROTATE, #InCh, SI_1,  10 Sek, 8)\n'),  # v1.00
    ('N_Buttons1', dict(kind='N_Buttons', ignore_zero=True),  # v1.00
     '// Activation: N_Buttons1\nInCh_to_TmpVar1(#InCh, 7)\n'),  # v1.00
]  # v1.00


def test_excel_rows():  # v1.00
    for name, opts, head in CASES:  # v1.00
        kind = opts.pop('kind')  # v1.00
        got = program_generator_text(PAT_RAW, kind, 8, **opts)  # v1.00
        assert got == head + PAT, name  # v1.00


def test_time_valid():  # v1.00
    ok = {'2 Min': '2 Min', '2 min': '2 Min', '500 ms': '500', '500 MS': '500', '500': '500',  # v1.00
          '30 sec': '30 Sek', '30Sek': '30 Sek', '1,5 Sek': '1.5 Sek', '1.5 sek': '1.5 Sek',  # v1.00
          '17.476 Min': '17.476 Min', '1048560': '1048560', '10 Sek': '10 Sek'}  # v1.00
    for raw, want in ok.items():  # v1.00
        assert normalize_time(raw) == want, raw  # v1.00


def test_time_invalid():  # v1.00
    for raw in ['2 Min.', '17.4761 Min', '1048561', '', None, 'abc', '5 Std', '-3 Sek']:  # v1.00
        assert normalize_time(raw) is None, raw  # v1.00


def test_invalid_time_raises():  # v1.00
    try:  # v1.00
        activation_lines('Counter', 8, timeout='2 Min.')  # v1.00
    except ValueError:  # v1.00
        return  # v1.00
    raise AssertionError('ValueError erwartet')  # v1.00


def test_placeholders():  # v1.00
    assert mark_pattern_placeholders('PatternT1(LED,4,InCh,3)') == 'PatternT1(#LED,4,#InCh,3)'  # v1.00
    assert mark_pattern_placeholders(PAT) == PAT  # v1.00


# Excel-Screenshot Programm Generator: 2 Kanaele, Startkanal 0, 8 Startpunkte
EXCEL_COLUMNS = [  # (Art, ignore_zero, InCnt, Loc InCh)  # v1.00
    ('N_Buttons', False, '8', '0'), ('N_OneTimeBut', False, '8', '0'),  # v1.00
    ('Binary', False, '3', '0'), ('Counter', False, '1', '0'),  # v1.00
    ('RandButton', False, '1', '0'), ('RandomTime', False, '1', '1'),  # v1.00
    ('RandomCount', False, '1', '1'), ('RandomPingPong', False, '1', '1'),  # v1.00
    ('Nothing', False, '1', '0'), ('N_Buttons', True, '7', '0'),  # v1.00
]  # v1.00


def test_generator_columns_excel():  # v1.00
    for kind, ign, incnt, loc in EXCEL_COLUMNS:  # v1.00
        got = generator_columns(kind, 8, 2, 0, ignore_zero=ign)  # v1.00
        assert got == {'LEDs': 'C1-2', 'InCnt': incnt, 'LocInCh': loc}, (kind, ign, got)  # v1.00


def test_single_start_point_has_no_activation():  # v1.00
    # M13_Goto_Act: bei nur einem Startpunkt keine Aktivierung
    assert activation_lines('Counter', 1) == []  # v1.00
    assert generator_columns('RandomTime', 1, 2) == {'LEDs': 'C1-2', 'InCnt': '1', 'LocInCh': '0'}  # v1.00


def test_binary1_from_excel_code_not_verified_in_excel():  # v1.00
    assert activation_lines('Binary', 8, ignore_zero=True)[1] == 'Bin_InCh_to_TmpVar1(#InCh, 2)'  # v1.00


def test_led_text():  # v1.00
    assert led_text(3) == '1' and led_text(24) == '8'      # Michaels Regel  # v1.00
    assert led_text(1, 2) == 'C3-3' and led_text(4, 0) == 'C1-4'  # v1.00
    assert led_text(2, 0) == 'C1-2'                          # Excel-Screenshot  # v1.00


if __name__ == '__main__':  # v1.00
    for f in [v for k, v in sorted(globals().items()) if k.startswith('test_')]:  # v1.00
        f()  # v1.00
    print('Alle Tests bestanden')  # v1.00
