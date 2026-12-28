# Datei-Version: 1.00 (2026-12-26) - pattern_timebase.py
# Name: pattern_timebase.py
# Path: pattern_timebase.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Gemeinsame Pattern-Zeitbasis, geteilte Zeitangaben und verlustfreie Vorbereitung langer Schritte.
from decimal import Decimal, InvalidOperation  # v1.00
import re  # v1.00

MAX_TIME_MS=1048560  # v1.00
TIME_UNITS={'':1,'ms':1,'s':1000,'sec':1000,'sek':1000,'min':60000}  # v1.00

def timer_factor(mode):  # v1.00
    for token in re.split(r'[+|()\s]+',str(mode)):  # v1.00
        if token=='PF_SLOW':return 16  # v1.00
        try:number=int(token,16) if token.lower().startswith('0x') else int(token,10)  # v1.00
        except ValueError:continue  # v1.00
        if number & 0x40:return 16  # v1.00
    return 1  # v1.00

def time_value(expression):  # v1.00
    """Begrenzte Zeitgrammatik; keine Ausführung von Python- oder C-Ausdrücken."""  # v1.00
    result=Decimal(0)  # v1.00
    for term in str(expression).strip().replace(',','.').split('+'):  # v1.00
        match=re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*(ms|sek|sec|s|min)?\s*(?:/\s*(\d+))?\s*',term,re.I)  # v1.00
        if not match:raise ValueError(expression)  # v1.00
        denominator=int(match[3] or 1)  # v1.00
        if not denominator:raise ValueError(expression)  # v1.00
        try:result+=Decimal(match[1])*TIME_UNITS[(match[2] or '').lower()]/denominator  # v1.00
        except InvalidOperation:raise ValueError(expression) from None  # v1.00
    if not 0<=result<=MAX_TIME_MS:raise ValueError(expression)  # v1.00
    return result  # v1.00

def encoded_times(times,mode):  # v1.00
    values=[time_value(value) for value in times]  # v1.00
    slow=timer_factor(mode)==16 or any(value>65535 for value in values)  # v1.00
    if slow and timer_factor(mode)!=16:mode='PF_SLOW|'+mode  # v1.00
    return mode,[format(value,'f')+('/16' if slow else '') for value in values]  # v1.00
