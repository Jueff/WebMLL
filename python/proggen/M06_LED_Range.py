# Datei-Version: 1.00 (2026-12-28) - M06_LED_Range.py
# ----------------------------------------------------------------------------------------------
# Name:           M06_LED_Range.py
# Path:           proggen/M06_LED_Range.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Alle Makros, die auf leds[] zugreifen, müssen innerhalb von NUM_LEDS bleiben
# ----------------------------------------------------------------------------------------------
"""Welche LEDs benutzt eine Konfigurationszeile?

Die Firmware prüft zur Laufzeit nichts, und _CHKL() in Macros.h prüft beim Übersetzen nur die erste LED eines Makros.
Auf leds[] greifen nur wenige Grundmakros zu (Const, House, Fire, Welding, CopyLED, Pattern). Alle anderen Makros der Bibliothek
sind daraus zusammengesetzt und werden hier über die #define Zeilen der Header so weit aufgelöst, bis nur noch Grundmakros übrig
sind. Neue zusammengesetzte Makros brauchen deshalb keine Ergänzung."""

import functools
import os
import re

_HEADERS = ('libraries/MobaLedLib/src/MobaLedLib.h', 'libraries/MobaLedLib/src/Macros.h', 'LEDs_AutoProg/MP3.h')

_PRIMITIVE = re.compile(r'Const|Welding(?:Cont)?|Fire|(?:HouseT?|GasLights)(?:_Inv)?|CopyN?LED(?:s)?(?:Ex)?|[AX]?PatternTE?\d+')

_TOKEN = re.compile(r'0[xX][0-9a-fA-F]+[uUlL]*|0[bB][01]+|\d+[uUlL]*|[A-Za-z_]\w*|<<|>>|==|!=|<=|>=|&&|\|\||\S')

_IDENT = re.compile(r'\b[A-Za-z_]\w*')

_MAX_DEPTH = 30


def Strip_Comments(Txt):
    return re.sub(r'//[^\n]*|/\*.*?\*/', ' ', Txt, flags=re.DOTALL)


def _Parse_Defines(Txt, Macros):
    """#define Zeilen nach Macros: Name -> (Parameterliste oder None, Text). Bei mehreren Definitionen gilt die erste."""
    Txt = Strip_Comments(re.sub(r'\\\r?\n', ' ', Txt.replace('\r', '')))
    for Match in re.finditer(r'^[ \t]*#[ \t]*define[ \t]+(\w+)(\([^)\n]*\))?[ \t]*(.*)$', Txt, re.MULTILINE):
        Name, Params, Body = Match.group(1), Match.group(2), Match.group(3).strip()
        if Params is not None:
            Params = [p.strip() for p in Params[1:-1].split(',') if p.strip()]
        Macros.setdefault(Name, (Params, Body))


@functools.lru_cache(maxsize=None)
def Library_Macros():
    Root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    Macros = {}
    for Header in _HEADERS:
        try:
            with open(os.path.join(Root, Header), encoding='latin-1') as f:
                _Parse_Defines(f.read(), Macros)
        except OSError:
            pass                                                        # ohne Bibliothek werden nur die Grundmakros geprüft
    return Macros


def _Macro_Args(Txt, Start):
    """Argumente eines Makroaufrufs und Position hinter der schließenden Klammer; Start zeigt hinter die öffnende. None, wenn sie fehlt."""
    Args = []
    Depth = 0
    Last = Start
    for Pos in range(Start, len(Txt)):
        c = Txt[Pos]
        if c == '(':
            Depth += 1
        elif c == ')' and Depth > 0:
            Depth -= 1
        elif c == ')' or (c == ',' and Depth == 0):
            Args.append(Txt[Last:Pos].strip())
            Last = Pos + 1
            if c == ')':
                return Args, Pos + 1
    return None


def _Substitute(Params, Body, Args):
    """Text eines Funktionsmakros mit eingesetzten Argumenten oder None, wenn die Anzahl nicht passt."""
    Variadic = bool(Params) and Params[-1] == '...'
    Fixed = Params[:-1] if Variadic else Params
    if len(Args) < len(Fixed) or (not Variadic and len(Args) != max(len(Fixed), 1)):
        return None
    Values = dict(zip(Fixed, Args))
    if Variadic:
        Values['__VA_ARGS__'] = ', '.join(Args[len(Fixed):])
    Body = re.sub(r'[ \t]*##[ \t]*', '\x00', Body)                      # erst einsetzen, dann die Teile verbinden
    Body = _IDENT.sub(lambda m: Values.get(m.group(0), m.group(0)), Body.replace('\x00', ' \x00 '))
    return Body.replace(' \x00 ', '')


def _Calls(Txt, Macros, Depth=0, Outer=None, Active=frozenset()):
    """(Aufruf in der Zeile als (Name, Position), Name des Grundmakros, Argumente) für jeden Zugriff auf leds[]."""
    Pos = 0
    while True:
        Match = _IDENT.search(Txt, Pos)
        if not Match:
            return
        Name = Match.group(0)
        Pos = Match.end()
        Open = re.compile(r'\s*\(').match(Txt, Pos)
        Primitive = _PRIMITIVE.fullmatch(Name) is not None
        Macro = Macros.get(Name)
        if not Primitive and (Macro is None or Name in Active or Depth >= _MAX_DEPTH):
            continue
        if not Primitive and Macro[0] is None:                          # Objektmakro, das wieder Makros aufrufen kann
            if '(' in Macro[1]:
                yield from _Calls(Macro[1], Macros, Depth + 1, Outer or (Name, Match.start()), Active | {Name})
            continue
        if not Open:
            continue
        Found = _Macro_Args(Txt, Open.end())
        if Found is None:
            return                                                      # den Fehler meldet der Compiler
        Args, Pos = Found
        if Primitive:
            yield Outer or (Name, Match.start()), Name, Args
            continue
        Body = _Substitute(Macro[0], Macro[1], Args)
        if Body is not None:
            yield from _Calls(Body, Macros, Depth + 1, Outer or (Name, Match.start()), Active | {Name})


def _Expand(Txt, Macros, Active=frozenset()):
    """Alle Makros in einem Ausdruck ersetzen (für die Argumente der Grundmakros)."""
    Result = []
    Pos = 0
    while True:
        Match = _IDENT.search(Txt, Pos)
        if not Match:
            break
        Name = Match.group(0)
        Result.append(Txt[Pos:Match.start()])
        Pos = Match.end()
        Macro = Macros.get(Name)
        if Macro is None or Name in Active or len(Active) >= _MAX_DEPTH:
            Result.append(Name)
            continue
        Params, Body = Macro
        if Params is not None:
            Open = re.compile(r'\s*\(').match(Txt, Pos)
            Found = _Macro_Args(Txt, Open.end()) if Open else None
            Body = _Substitute(Params, Body, Found[0]) if Found else None
            if Body is None:
                Result.append(Name)
                continue
            Pos = Found[1]
        Result.append(' ' + _Expand(Body, Macros, Active | {Name}) + ' ')
    Result.append(Txt[Pos:])
    return ''.join(Result)


_BINARY = (('||',), ('&&',), ('|',), ('^',), ('&',), ('==', '!='), ('<', '>', '<=', '>='), ('<<', '>>'), ('+', '-'), ('*', '/', '%'))

_CASTS = ('uint8_t', 'int8_t', 'uint16_t', 'int16_t', 'uint32_t', 'int32_t', 'int', 'long', 'byte')


def _Operate(Op, a, b):
    if Op in ('/', '%'):
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)        # C rundet zur Null
        return q if Op == '/' else a - q * b
    return int({'||': lambda: bool(a or b), '&&': lambda: bool(a and b), '|': lambda: a | b, '^': lambda: a ^ b, '&': lambda: a & b,
                '==': lambda: a == b, '!=': lambda: a != b, '<': lambda: a < b, '>': lambda: a > b, '<=': lambda: a <= b,
                '>=': lambda: a >= b, '<<': lambda: a << b, '>>': lambda: a >> b, '+': lambda: a + b, '-': lambda: a - b,
                '*': lambda: a * b}[Op]())


def Value(Txt, Macros):
    """Wert eines ganzzahligen C-Ausdrucks mit Makros oder None, wenn er unbekannte Namen enthält."""
    Tokens = _TOKEN.findall(_Expand(Txt, Macros))
    Pos = 0

    def Peek():
        return Tokens[Pos] if Pos < len(Tokens) else None

    def Take(Expected=None):
        nonlocal Pos
        Token = Peek()
        if Token is None or (Expected and Token != Expected):
            raise ValueError(Txt)
        Pos += 1
        return Token

    def Ternary():
        Cond = Binary(0)
        if Peek() != '?':
            return Cond
        Take()
        a = Ternary()
        Take(':')
        b = Ternary()
        return a if Cond else b

    def Binary(Level):
        if Level == len(_BINARY):
            return Unary()
        a = Binary(Level + 1)
        while Peek() in _BINARY[Level]:
            Op = Take()
            b = Binary(Level + 1)
            if Op in ('/', '%') and b == 0:
                raise ValueError(Txt)
            a = _Operate(Op, a, b)
        return a

    def Unary():
        Token = Take()
        if Token == '-':
            return -Unary()
        if Token == '+':
            return Unary()
        if Token == '~':
            return ~Unary()
        if Token == '!':
            return int(not Unary())
        if Token == '(':
            if Peek() in _CASTS:
                Take()
                Take(')')
                return Unary()
            a = Ternary()
            Take(')')
            return a
        Number = Token.rstrip('uUlL')
        if len(Number) > 1 and Number.isdigit() and Number[0] == '0':
            return int(Number, 8)
        return int(Number, 0)                                           # ValueError bei Namen

    try:
        Result = Ternary()
    except (ValueError, IndexError, RecursionError):
        return None
    return Result if Pos == len(Tokens) else None


def _Room_Channel(Room, Macros):
    """Kanal 0..2 eines Raumtyps, der nur einen Kanal eines WS281x benutzt, sonst None (ganze RGB LED). Entspricht Get_RawNr() in House.cpp."""
    Single = re.compile(r'(?:GAS_LIGHT|NEON_LIGHT|NEON_DEF|SINGLE_LED|CANDLE)([123])[DML]?')
    for _ in range(_MAX_DEPTH):                                         # eigene #define Namen für Raumtypen
        Match = Single.fullmatch(Room)
        if Match:
            return int(Match.group(1)) - 1
        Macro = Macros.get(Room)
        if Macro is None or Macro[0] is not None:
            break
        Room = Macro[1]
    Nr = Value(Room, Macros)
    if Nr is not None:
        for Name in Macros:
            Match = Single.fullmatch(Name)
            if Match and Value(Name, Macros) == Nr:
                return int(Match.group(1)) - 1
    return None


def _House_Count(Rooms, Macros):
    """LEDs, die House() ab der Start LED beschreibt (Proc_House()). SKIP_ROOM am Ende wird nicht beschrieben."""
    Led = 0
    Count = 0
    for Nr, Room in enumerate(Rooms):
        if Nr > 0 and _Room_Channel(Room, Macros) in (None, 0):
            Led += 1
        if Room != 'SKIP_ROOM':
            Count = Led + 1
    return Count


def Accesses(Name, Args, Macros):
    """Zugriffe eines Grundmakros als Liste (schreibend?, erste LED, Anzahl). Unbekannte Werte werden nicht geprüft."""
    Result = []

    def Add(Write, First, Count):
        if First is not None and Count is not None and Count > 0:
            Result.append((Write, First, Count))

    if 'PatternT' in Name:
        Enable = 'PatternTE' in Name
        if len(Args) > 4 + Enable:
            Start = Value(Args[1], Macros)                              # NStru: die unteren zwei Bit sind der erste Kanal
            Channels = Value(Args[3 + Enable], Macros)
            if Start is not None and Channels is not None and Channels > 0:
                Add(True, Value(Args[0], Macros), ((Start & 0x03) + Channels - 1) // 3 + 1)
    elif Name.startswith('Copy'):
        Multi = Name.startswith('CopyNLED')
        Ex = Name.endswith('Ex')
        if len(Args) == 3 + Multi + Ex:
            Count = Value(Args[0], Macros) if Multi else 1
            Led, Src = Value(Args[Multi], Macros), Value(Args[2 + Multi], Macros)
            if Ex and Src is not None:
                Offset = Value(Args[3 + Multi], Macros)
                Src = None if Offset is None else Src + Offset
            if Count is not None and Count != 0:
                Add(True, Led, abs(Count))
                Add(False, Src, -Count if Count < 0 else 1)             # bei positiver Anzahl wird nur eine Quell LED gelesen
    elif Name.startswith(('House', 'GasLights')):
        First = 2 if Name.startswith('GasLights') else 6 if Name.startswith('HouseT') else 4
        if len(Args) > First:
            Add(True, Value(Args[0], Macros), _House_Count([Room for Room in Args[First:] if Room], Macros))
    elif Name == 'Fire':
        if len(Args) == 4:
            Add(True, Value(Args[0], Macros), Value(Args[2], Macros))
    elif Args:                                                          # Const, Welding, WeldingCont: eine LED
        Add(True, Value(Args[0], Macros), 1)
    return Result


def _LED_to_Var(Cell_Txt, LEDNr, Macros):
    """LED_to_Var(Variable, Offset, Typ, Wert) liest die LED LEDNr + Offset // 3 (M06_Write_Header_LED2Var.Add_LED2Var_Entry)."""
    for Match in re.finditer(r'\bLED_to_Var\s*\(', Cell_Txt):
        Found = _Macro_Args(Cell_Txt, Match.end())
        if Found and len(Found[0]) == 4:
            Offset = Value(Found[0][1].replace('#LED', str(LEDNr)), Macros)
            if Offset is not None:
                yield 'LED_to_Var', False, LEDNr + Offset // 3, 1


def Check(Config_Txt, Cell_Txt, Previous_Txt, LEDNr, NumLeds):
    """Zugriffe einer Zeile außerhalb von leds[0 .. NumLeds-1].
    Config_Txt: erzeugte Zeilen, Cell_Txt: Inhalt der Zelle, Previous_Txt: bisherige Konfiguration (eigene #define), LEDNr: LED Nummer der Zeile.
    Liefert Fehler (Art, Makro, erste LED, letzte LED bzw. Anzahl); Art ist 'count', 'write' oder 'read'."""
    Library = Library_Macros()
    Macros = dict(Library)
    User = {}
    _Parse_Defines(Previous_Txt + '\n' + Config_Txt, User)
    Macros.update(User)
    Code = re.sub(r'^[ \t]*#[^\n]*', ' ', Strip_Comments(Config_Txt), flags=re.MULTILINE)

    Found = []
    for Outer, Name, Args in _Calls(Code, Macros):
        if Name.startswith('CopyNLED') and Args:
            Count = Value(Args[0], Macros)
            if Count is not None and not -127 <= Count <= 127:         # die Anzahl wird als int8_t gelesen
                Found.append(('count', Outer, Count, Count))
                continue
        Found += [('write' if Write else 'read', Outer, First, First + Count - 1) for Write, First, Count in Accesses(Name, Args, Macros)]
    Found += [('write' if Write else 'read', (Name, -1 - Nr), First, First + Count - 1)
              for Nr, (Name, Write, First, Count) in enumerate(_LED_to_Var(Strip_Comments(Cell_Txt), LEDNr, Macros))]

    Errors = {}                                                         # je Makroaufruf der Zeile und Art ein Fehler über den ganzen Bereich
    for Kind, Call, First, Last in Found:
        if Kind != 'count' and First >= 0 and Last < NumLeds:
            continue
        Old = Errors.get((Kind, Call))
        Errors[(Kind, Call)] = (First, Last) if Old is None else (min(First, Old[0]), max(Last, Old[1]))
    return [(Kind, Call[0], First, Last) for (Kind, Call), (First, Last) in Errors.items()]
