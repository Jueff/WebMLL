# Datei-Version: 1.01 (2026-12-26) - multiplexer_core.py
# Name: multiplexer_core.py
# Path: multiplexer_core.py
# Version: 1.01
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01 2026-12-26 moosbewohner: PF_SLOW mit Faktor 16 einschließlich numerischer Flags; geteilte Zeiten vor der Skalierung nicht runden.
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
from __future__ import annotations  # v1.00

import colorsys  # v1.00
import configparser  # v1.00
import io  # v1.00
import math  # v1.00
import re  # v1.00
from dataclasses import dataclass, field  # v1.00
from pathlib import Path  # v1.00
from pattern_timebase import time_value, timer_factor, encoded_times  # v1.01


class ValidationError(ValueError):  # v1.00
    pass  # v1.00


def integer(value, label, low=0, high=65535):  # v1.00
    try:  # v1.00
        n = int(str(value).strip())  # v1.00
    except (ValueError, TypeError):  # v1.00
        raise ValidationError(f'{label}: Bitte eine ganze Zahl eingeben.') from None  # v1.00
    if not low <= n <= high:  # v1.00
        raise ValidationError(f'{label}: Erlaubt sind {low} bis {high}.')  # v1.00
    return n  # v1.00


# def time_ms(value):  # v1.00  # v1.01 (entfallen)
#     text = str(value).strip().replace(',', '.')  # v1.00  # v1.01 (entfallen)
#     match = re.fullmatch(r'(\d+(?:\.\d+)?)\s*(ms|sek|sec|s|min)?', text, re.I)  # v1.00  # v1.01 (entfallen)
#     if not match:  # v1.00  # v1.01 (entfallen)
#         raise ValidationError(f'Ungültige Zeit: {value!r}. Beispiel: 500 ms oder 3 Sek.')  # v1.00  # v1.01 (entfallen)
#     factor = {'ms': 1, 's': 1000, 'sec': 1000, 'sek': 1000, 'min': 60000, '': 1}  # v1.00  # v1.01 (entfallen)
#     result = round(float(match[1]) * factor[(match[2] or '').lower()])  # v1.00  # v1.01 (entfallen)
#     if not 0 <= result <= 1048560:  # v1.00  # v1.01 (entfallen)
#         raise ValidationError('Die Zeit muss zwischen 0 und 1048560 ms liegen.')  # v1.00  # v1.01 (entfallen)
#     return result  # v1.00  # v1.01 (entfallen)
def time_ms(value):  # v1.00
    try:result=time_value(value)  # v1.01
    except ValueError:  # v1.01
        raise ValidationError(f'Ungültige Zeit: {value!r}. Beispiel: 500 ms oder 3 Sek.')  # v1.00
    return int(round(result))  # v1.01

def raw_time(value):  # v1.01
    try:result=time_value(value)  # v1.01
    except ValueError:raise ValidationError(f'Ungültige Zeit: {value!r}. Beispiel: 500 ms oder 3 Sek.') from None  # v1.01
    return int(result) if result==int(result) else float(result)  # v1.01


def decode_text(data):  # v1.00
    try:  # v1.00
        return data.decode('utf-8-sig')  # v1.00
    except UnicodeDecodeError:  # v1.00
        return data.decode('cp1252')  # v1.00


@dataclass  # v1.00
class Pattern:  # v1.00
    name: str  # v1.00
    family: str  # v1.00
    args: list[str]  # v1.00
    values: list[list[int]]  # v1.00
    # times: list[int]  # v1.00  # v1.01 (entfallen)
    times: list[int | float]  # v1.01
    bits: int  # v1.00
    start: int  # v1.00
    colors: list[tuple[int, int, int]] = field(default_factory=list)  # v1.00

    @property  # v1.00
    def channels(self):  # v1.00
        return int(self.args[3])  # v1.00

    @property  # v1.00
    def code(self):  # v1.00
        return f'{self.family}({",".join(self.args)})'  # v1.00

    @property  # v1.00
    def fades(self):  # v1.00
        return self.family[0] in 'AX'  # v1.00

    def effective_times(self):  # v1.00
        factor=timer_factor(self.args[7])  # v1.01
        return [max(40,round(self.times[i % len(self.times)]*factor)) for i in range(len(self.values))]  # v1.01

    def order(self):  # v1.00
        order = list(range(len(self.values)))  # v1.00
        if 'PM_PINGPONG' in self.args[7] and len(order) > 2:  # v1.00
            order += list(range(len(order) - 2, 0, -1))  # v1.00
        return order  # v1.00

    def rgb_preview_count(self):  # v1.00
        if self.colors or self.start or self.channels % 3:  # v1.00
            return 0  # v1.00
        return self.channels // 3  # v1.00

    def frame(self, elapsed_ms, led_type='RGB LEDs', brightness=255, excel=False):  # v1.00
        order, durations = self.order(), self.effective_times()  # v1.00
        period = sum(durations[i] for i in order)  # v1.00
        position = max(0, elapsed_ms) % period  # v1.00
        for index, step in enumerate(order):  # v1.00
            if position < durations[step]:  # v1.00
                break  # v1.00
            position -= durations[step]  # v1.00
        fraction = position / durations[step]  # v1.00
        previous = order[(index - 1) % len(order)]  # v1.00
        mask = (1 << self.bits) - 1  # v1.00
        minimum = int(self.args[4])  # v1.00

        def level(raw):  # v1.00
            if self.bits == 8:  # v1.00
                return min(raw, brightness)  # v1.00
            return max(0, min(255, round(minimum + (brightness - minimum) * raw / mask)))  # v1.00

        values = [level(x) for x in self.values[step]]  # v1.00
        if self.fades:  # v1.00
            if 'PF_EASEINOUT' in self.args[7]:  # v1.00
                fraction = fraction * fraction * (3 - 2 * fraction)  # v1.00
            values = [round(level(a) + (b - level(a)) * fraction)
                      for a, b in zip(self.values[previous], values)]  # v1.00
        if excel and 'PM_HSV' not in self.args[7]:  # v1.00
            values = [monitor_level(v) for v in values]  # v1.00
        if led_type == 'Single LEDs':  # v1.00
            colors = self.colors or [(255, 255, 255)] * self.channels  # v1.00
            return [[round(v * c / 255) for c in colors[i % len(colors)]] for i, v in enumerate(values)], step  # v1.00
        count = math.ceil((self.start + self.channels) / 3)  # v1.00
        output = [[0, 0, 0] for _ in range(count)]  # v1.00
        for channel, value in enumerate(values):  # v1.00
            physical = self.start + channel  # v1.00
            output[physical // 3][physical % 3] = value  # v1.00
        if 'PM_HSV' in self.args[7]:  # v1.00
            output = [[round(c * 255) for c in colorsys.hsv_to_rgb(h / 255, s / 255, v / 255)]
                      for h, s, v in output]  # v1.00
            if excel:  # v1.00
                output = [[monitor_level(v) for v in rgb] for rgb in output]  # v1.00
        return output, step  # v1.00


def monitor_level(value):  # v1.00
    return round(150 + value * 105 / 255) if value else 0  # v1.00


def parse_pattern(text, name='Timeline', colors=None):  # v1.00
    matches = list(re.finditer(r'\b([AX]?PatternT(\d+))\s*\(([^()]*)\)', text, re.I))  # v1.00
    if len(matches) != 1:  # v1.00
        raise ValidationError('Genau einen PatternT-, APatternT- oder XPatternT-Aufruf einfügen.')  # v1.00
    match = matches[0]  # v1.00
    family = match[1]  # v1.00
    if not re.fullmatch(r'[AX]?PatternT\d+', family):  # v1.00
        raise ValidationError('Die Groß-/Kleinschreibung des Pattern-Makros ist ungültig.')  # v1.00
    args = [x.strip() for x in match[3].split(',')]  # v1.00
    time_count = integer(match[2], 'Anzahl Zeiten', 1, 255)  # v1.00
    if len(args) <= 8 + time_count:  # v1.00
        raise ValidationError('Der Pattern-Aufruf enthält keine vollständigen Musterdaten.')  # v1.00
    flags = integer(args[1], 'Kanal-/Bitparameter', 0, 255)  # v1.00
    start, bits, free = flags % 4, 1 + (flags // 4) % 8, flags // 32  # v1.00
    if start == 3:  # v1.00
        raise ValidationError('Der Startkanal darf nur Rot, Grün oder Blau sein.')  # v1.00
    channels = integer(args[3], 'Ausgabekanäle', 1, 255)  # v1.00
    for i, label in [(4, 'Minimale Helligkeit'), (5, 'Maximale Helligkeit'), (6, 'Helligkeit inaktiv')]:  # v1.00
        integer(args[i], label, 0, 255)  # v1.00
    if 'localvar' in args[2].lower():  # v1.00
        raise ValidationError('Goto-Muster werden nicht unterstützt.')  # v1.00
    if 'PM_SEQUENZ' in args[7] or 'PM_SEQUENCE' in args[7]:  # v1.00
        raise ValidationError('Einmalige Abläufe werden in diesem ersten Multiplexer-Prototyp noch nicht unterstützt.')  # v1.00
    times = [raw_time(x) for x in args[8:8 + time_count]]  # v1.01
    raw = bytes(integer(x, 'Pattern-Datenbyte', 0, 255) for x in args[8 + time_count:])  # v1.00
    total = len(raw) * 8 - free  # v1.00
    if total < bits * channels or total % (bits * channels):  # v1.00
        raise ValidationError('Datenlänge, Kanalzahl und freie Bits passen nicht zusammen.')  # v1.00
    steps = total // (bits * channels)  # v1.00
    if steps > 4096:  # v1.00
        raise ValidationError('Das Muster hat mehr als 4096 Schritte.')  # v1.00
    packed, mask = int.from_bytes(raw, 'little'), (1 << bits) - 1  # v1.00
    values = [[(packed >> ((step * channels + ch) * bits)) & mask for ch in range(channels)]
              for step in range(steps)]  # v1.00
    return Pattern(name.strip() or 'Timeline', family, args, values, times, bits, start, colors or [])  # v1.00


def encode_pattern(values, times, name='Timeline', bits=8, start=0, family='Pattern', mode='PM_NORMAL', minimum=0, maximum=255, off=0):  # v1.00
    if not values or not values[0] or any(len(row) != len(values[0]) for row in values):  # v1.00
        raise ValidationError('Das Muster benötigt gleich lange Kanalzeilen je Schritt.')  # v1.00
    channels = len(values[0])  # v1.00
    bits, start = integer(bits, 'Bits', 1, 8), integer(start, 'Startkanal', 0, 2)  # v1.00
    mask = (1 << bits) - 1  # v1.00
    packed = 0  # v1.00
    for s, row in enumerate(values):  # v1.00
        for c, value in enumerate(row):  # v1.00
            packed |= integer(value, 'Helligkeitsstufe', 0, mask) << ((s * channels + c) * bits)  # v1.00
    length = (len(values) * channels * bits + 7) // 8  # v1.00
    free = length * 8 - len(values) * channels * bits  # v1.00
    args = ['#LED', str(start + (bits - 1) * 4 + free * 32), '#InCh', str(channels),
            str(minimum), str(maximum), str(off), mode]  # v1.00
    # args += [f'{time_ms(t)} ms' for t in times]  # v1.00  # v1.01 (entfallen)
    args += [f'{raw_time(t) if timer_factor(mode)==16 else time_ms(t)} ms' for t in times]  # v1.01
    args += [str(x) for x in packed.to_bytes(length, 'little')]  # v1.00
    return parse_pattern(f'{family}T{len(times)}({",".join(args)})', name)  # v1.00


@dataclass  # v1.00
class Option:  # v1.00
    name: str = ''  # v1.00
    code: str = ''  # v1.00
    selected: bool = True  # v1.00
    colors: list = field(default_factory=list)  # v1.00

    def pattern(self):  # v1.00
        return parse_pattern(self.code, self.name, self.colors)  # v1.00


@dataclass  # v1.00
class Group:  # v1.00
    name: str = 'Multiplexer_Neu'  # v1.00
    description: str = ''  # v1.00
    leds: int = 4  # v1.00
    led_type: str = 'RGB LEDs'  # v1.00
    options: list[Option] = field(default_factory=lambda: [Option() for _ in range(8)])  # v1.00
    brightness: int = 255  # v1.00
    repeats: int = 1  # v1.00
    min_ms: int = 3000  # v1.00
    max_ms: int = 5000  # v1.00
    mode: str = 'sequenziell'  # v1.00
    extra: dict = field(default_factory=dict)  # v1.00

    def active(self):  # v1.00
        return [(i, o, o.pattern()) for i, o in enumerate(self.options) if o.code.strip() and o.selected]  # v1.00

    def check_pattern(self, pattern):  # v1.00
        count = math.ceil((pattern.start + pattern.channels) / 3) if self.led_type == 'RGB LEDs' else pattern.channels  # v1.00
        if count != self.leds:  # v1.00
            raise ValidationError(f'Das Muster benötigt {count} LEDs, die Gruppe ist für {self.leds} eingestellt.')  # v1.00
        baseline = next((o.pattern() for o in self.options if o.code.strip()), None)  # v1.00
        if baseline and (baseline.channels, baseline.start) != (pattern.channels, pattern.start):  # v1.00
            raise ValidationError('Alle Optionen einer Gruppe müssen dieselbe Kanalzahl und denselben Startkanal haben.')  # v1.00

    def validate(self, require_active=False):  # v1.00
        if self.name.casefold() == 'multiplexer_macro':  # v1.00
            raise ValidationError('Dieser Gruppenname ist für die INI-Verwaltung reserviert.')  # v1.00
        if not re.fullmatch(r'Multiplexer_[A-Za-z0-9_ÄÖÜäöüß-]+(?: [A-Za-z0-9_ÄÖÜäöüß-]+)*', self.name):  # v1.00
            raise ValidationError('Gruppenname: Multiplexer_ gefolgt von Buchstaben, Zahlen, Leerzeichen, Bindestrich oder Unterstrich.')  # v1.00
        self.validate_simulation(require_active=require_active)  # v1.00

    def validate_simulation(self, require_active=True):  # v1.00
        integer(self.leds, 'LED-Anzahl', 1, 255)  # v1.00
        integer(self.brightness, 'Helligkeit', 0, 255)  # v1.00
        integer(self.repeats, 'Gruppenanzahl', 1, 50)  # v1.00
        if self.led_type not in ('RGB LEDs', 'Single LEDs'):  # v1.00
            raise ValidationError('Bitte RGB-LEDs oder Einzel-LEDs auswählen.')  # v1.00
        if not 0 <= self.min_ms <= self.max_ms <= 1048560:  # v1.00
            raise ValidationError('Umschaltzeiten: Minimum muss kleiner oder gleich Maximum sein.')  # v1.00
        if self.mode not in ('sequenziell', 'zufällig'):  # v1.00
            raise ValidationError('Ungültiger Wechselmodus.')  # v1.00
        for option in self.options:  # v1.00
            if option.code.strip():  # v1.00
                p = option.pattern()  # v1.00
                self.check_pattern(p)  # v1.00
                if self.brightness < int(p.args[4]):  # v1.00
                    raise ValidationError(f'{option.name}: Gruppenhelligkeit liegt unter dem Minimalwert des Musters.')  # v1.00
        if require_active and not self.active():  # v1.00
            raise ValidationError('Mindestens ein ausgefülltes Muster auswählen.')  # v1.00


def read_ini(data):  # v1.00
    parser = configparser.ConfigParser(interpolation=None, allow_no_value=True, strict=False,
                                       comment_prefixes=(';', '#', '*'))  # v1.00
    parser.optionxform = str  # v1.00
    try:  # v1.00
        parser.read_string(decode_text(data))  # v1.00
    except configparser.Error as e:  # v1.00
        raise ValidationError(f'Die INI-Datei kann nicht gelesen werden: {e}') from None  # v1.00
    groups = []  # v1.00
    for section in parser.sections():  # v1.00
        if not section.startswith('Multiplexer_') or section == 'Multiplexer_Macro':  # v1.00
            continue  # v1.00
        values = {k.lower(): (v or '') for k, v in parser[section].items()}  # v1.00
        def get(key, default=''):  # v1.00
            return values.get(key.lower(), default)  # v1.00
        group = Group(name=section, description=get('Description'),
                      leds=integer(get('Number_Of_LEDs', '4'), 'LED-Anzahl', 1, 255),
                      led_type=get('LED_Type').strip(), extra=dict(parser[section]))  # v1.00
        mask = integer(get('Preview_Selected', '255'), 'Optionsauswahl', 0, 255)  # v1.00
        for i in range(8):  # v1.00
            name, code = get(f'Option {i+1} Name'), get(f'Option {i+1} Pattern')  # v1.00
            if code.strip() in ('To be filled!', ''):  # v1.00
                name, code = '', ''  # v1.00
            colors = []  # v1.00
            color_text = get(f'Option {i+1} SingleLED_Colors')  # v1.00
            if color_text:  # v1.00
                parts = [integer(x, 'Einzel-LED-Farbe', 0, 255) for x in color_text.split(',') if x.strip()]  # v1.00
                if parts and parts[0] == 0:  # v1.00
                    parts = parts[1:]  # v1.00
                if len(parts) % 3:  # v1.00
                    raise ValidationError(f'{section}: Unvollständige Einzel-LED-Farben.')  # v1.00
                colors = [tuple(parts[j:j+3]) for j in range(0, len(parts), 3)]  # v1.00
            group.options[i] = Option(name, code, bool(mask & (1 << i)), colors)  # v1.00
        if not group.led_type:  # v1.00
            kinds = set()  # v1.00
            for option in group.options:  # v1.00
                if not option.code:  # v1.00
                    continue  # v1.00
                try:  # v1.00
                    channels = option.pattern().channels  # v1.00
                except ValidationError:  # v1.00
                    continue  # v1.00
                if channels in (group.leds, 3 * group.leds):  # v1.00
                    kinds.add('Single LEDs' if channels == group.leds else 'RGB LEDs')  # v1.00
            group.led_type = kinds.pop() if len(kinds) == 1 else 'RGB LEDs'  # v1.00
        group.brightness = integer(get('Preview_Brightness', '255'), 'Helligkeit', 0, 255)  # v1.00
        group.repeats = integer(get('Preview_Repeats', '1'), 'Gruppenanzahl', 1, 50)  # v1.00
        group.min_ms = time_ms(get('Preview_MinTime', '3000'))  # v1.00
        group.max_ms = time_ms(get('Preview_MaxTime', '5000'))  # v1.00
        group.mode = get('Preview_Mode', 'sequenziell')  # v1.00
        groups.append(group)  # v1.00
    if not groups:  # v1.00
        raise ValidationError('Keine Multiplexer-Gruppen in der Datei gefunden.')  # v1.00
    return groups  # v1.00


def write_ini(groups, excel=False):  # v1.00
    names = [g.name.casefold() for g in groups]  # v1.00
    if len(set(names)) != len(names):  # v1.00
        raise ValidationError('Gruppennamen müssen eindeutig sein.')  # v1.00
    parser = configparser.ConfigParser(interpolation=None)  # v1.00
    parser.optionxform = str  # v1.00
    parser['Multiplexer_Macro'] = {'Version': 'v1.00', 'Number_Of_Multiplexers': str(len(groups)),
                                  'ThreeD': '0', 'LED_Nrs_OnOff': '1', 'DisplayLEDs': '1',
                                  'WiKi_URL': 'https://wiki.mobaledlib.de/anleitungen/spezial/multiplexing'}  # v1.00
    for g in groups:  # v1.00
        g.validate()  # v1.00
        values = {k: v for k, v in g.extra.items() if not k.lower().startswith(('option ', 'preview_'))}  # v1.00
        values.update(Description=g.description.replace('\n', ' '), Number_Of_LEDs=str(g.leds), LED_Type=g.led_type,
                      Enable_DCC_Button='1', ControlNr=str(control_number(g)))  # v1.00
        for i, option in enumerate(g.options, 1):  # v1.00
            values[f'Option {i} Name'] = option.name.replace('\n', ' ') if option.code else 'To be filled!'  # v1.00
            values[f'Option {i} Pattern'] = option.pattern().code if option.code else 'To be filled!'  # v1.00
            values[f'Option {i} SingleLED_Colors'] = ('0,' + ','.join(str(c) for rgb in option.colors for c in rgb)) if option.colors else ''  # v1.00
        values.update(Preview_Selected=str(sum(1 << i for i, o in enumerate(g.options) if o.code and o.selected)),
                      Preview_Brightness=str(g.brightness), Preview_Repeats=str(g.repeats),
                      Preview_MinTime=str(g.min_ms), Preview_MaxTime=str(g.max_ms), Preview_Mode=g.mode)  # v1.00
        parser[g.name] = values  # v1.00
    stream = io.StringIO()  # v1.00
    parser.write(stream)  # v1.00
    try:  # v1.00
        return stream.getvalue().encode('cp1252' if excel else 'utf-8-sig')  # v1.00
    except UnicodeEncodeError:  # v1.00
        raise ValidationError('Ein Name enthält Zeichen, die das alte Excel-Dateiformat nicht darstellen kann.') from None  # v1.00


def control_number(group):  # v1.00
    result = sum(ord(c) for c in group.name)  # v1.00
    for option in group.options:  # v1.00
        if not option.code:  # v1.00
            continue  # v1.00
        p = option.pattern()  # v1.00
        result += sum(int(p.args[i]) for i in (1, 3, 4, 5, 6))  # v1.00
        result += sum(int(x) for x in p.args[8+len(p.times):])  # v1.00
    return result  # v1.00


def generate_code(group):  # v1.00
    group.validate(require_active=True)  # v1.00
    active = group.active()  # v1.00
    base = active[0][2]  # v1.00
    mode = 'RF_SEQ' if group.mode == 'sequenziell' else '0'  # v1.00
    lines = [f'// {group.name}: {group.description.replace(chr(10), " ")}',
             f'// {len(active)+1} lokale Eingänge; {group.repeats} LED-Gruppen',
             f'RandMux(#LocInCh+0, #LocInCh+{len(active)}, #InCh, {mode}, {group.min_ms} ms, {group.max_ms} ms)']  # v1.00
    for repetition in range(group.repeats):  # v1.00
        offset_channels = repetition * (group.leds * 3 if group.led_type == 'RGB LEDs' else base.channels)  # v1.00
        absolute_start = base.start + offset_channels  # v1.00
        led, start = absolute_start // 3, absolute_start % 3  # v1.00
        prefix = '#LED' if led == 0 else f'#LED+{led}'  # v1.00
        stop = encode_pattern([[0]*base.channels]*2, [1000], bits=1, start=start, maximum=0)  # v1.00
        stop.args[0], stop.args[2] = prefix, '#LocInCh+0'  # v1.00
        lines += [f'// LED-Gruppe {repetition+1}: Zustand 0 = aus', stop.code]  # v1.00
        for local, (_, option, pattern) in enumerate(active, 1):  # v1.00
            args = pattern.args.copy()  # v1.00
            args[0], args[2], args[5] = prefix, f'#LocInCh+{local}', str(group.brightness)  # v1.00
            args[1] = str(int(args[1]) - pattern.start + start)  # v1.00
            lines += [f'// Muster {local}: {option.name.replace(chr(10), " ")}', f'{pattern.family}({",".join(args)})']  # v1.00
    return '\n'.join(lines)  # v1.00


def patterns_from_pcf(data):  # v1.00
    sheets, current = [], None  # v1.00
    for line in decode_text(data).splitlines():  # v1.00
        parts = line.split(chr(175))  # v1.00
        key = parts[0].strip().rstrip(':').strip()  # v1.00
        if key == 'SheetName':  # v1.00
            current = {'name': parts[1] if len(parts) > 1 else 'Timeline', 'rows': []}  # v1.00
            sheets.append(current)  # v1.00
        elif current is not None:  # v1.00
            if key == 'LED_Tab':  # v1.00
                current['rows'].append(parts[1:])  # v1.00
            else:  # v1.00
                current[key] = parts[1:]  # v1.00
    result, errors = [], []  # v1.00
    for sheet in sheets:  # v1.00
        def value(key, default=''):  # v1.00
            return (sheet.get(key) or [default])[0].strip()  # v1.00
        try:  # v1.00
            if value('Goto Mode') == '1':  # v1.00
                raise ValidationError('Goto-Muster werden nicht unterstützt.')  # v1.00
            channels = integer(value('Anzahl der Ausgabe Kanäle', '3'), 'Ausgabekanäle', 1, 255)  # v1.00
            bits = integer(value('Bits pro Wert', '8'), 'Bits', 1, 8)  # v1.00
            rows = sheet['rows']  # v1.00
            nsteps = max([i+1 for row in rows for i, v in enumerate(row[1:]) if v.strip()] or [2])  # v1.00
            if any(any(x.strip() for x in row[1:]) for row in rows[channels:]):  # v1.00
                raise ValidationError('Die Datei enthält mehr belegte Zeilen als eingestellte Ausgabekanäle.')  # v1.00
            values = [[0]*channels for _ in range(nsteps)]  # v1.00
            mask = (1 << bits)-1  # v1.00
            for c, row in enumerate(rows[:channels]):  # v1.00
                for s, v in enumerate(row[1:nsteps+1]):  # v1.00
                    text = v.strip()  # v1.00
                    values[s][c] = mask if text.lower() == 'x' else 0 if text in ('', '.') else integer(text, 'Tabellenwert', 0, mask)  # v1.00
            durations = sheet.get('Dauer', [])  # v1.00
            # Das Original wiederholt die eingetragene Zeitenfolge zyklisch.
            while durations and not durations[-1].strip():  # v1.00
                durations = durations[:-1]  # v1.00
            if any(not x.strip() for x in durations):  # v1.00
                raise ValidationError('Die Zeitenfolge enthält eine Lücke; bitte im Timeline-Editor berechnen und erneut exportieren.')  # v1.00
            times = [time_ms(x) for x in durations] or [500]  # v1.00
            mode,times=encoded_times(times,value('Mode','PM_NORMAL') or 'PM_NORMAL')  # v1.01
            fade = value('Analoges Überblenden').upper()  # v1.00
            family = 'XPattern' if fade == 'X' else 'APattern' if fade == '1' else 'Pattern'  # v1.00
            p = encode_pattern(values, times, value('Makro Name', sheet['name']), bits,
                               integer(value('Startkanal der RGB LED', '0'), 'Startkanal', 0, 2), family,
                               mode, integer(value('Wert Min', '0'), 'Minimum', 0, 255),  # v1.01
                               integer(value('Wert Max', '255'), 'Maximum', 0, 255), integer(value('Wert ausgeschaltet', '0'), 'Aus', 0, 255))  # v1.00
            result.append(p)  # v1.00
        except ValidationError as e:  # v1.00
            errors.append(f'{sheet["name"]}: {e}')  # v1.00
    return result, errors  # v1.00


def demo_groups():  # v1.00
    red, green, blue, off = [255, 0, 0], [0, 255, 0], [0, 0, 255], [0, 0, 0]  # v1.00
    chase = [sum((red if led == step else off for led in range(4)), []) for step in range(4)]  # v1.00
    rainbow = [color * 4 for color in [red, [255, 210, 0], green, [0, 210, 255], blue, [255, 0, 150]]]  # v1.00
    blink = [([255, 210, 0] * 4), off * 4]  # v1.00
    patterns = [encode_pattern(chase, [220], 'Rotes Lauflicht'),
                encode_pattern(rainbow, [700], 'Sanfter Farbwechsel', family='APattern'),
                encode_pattern(blink, [450], 'Gelbes Blinklicht')]  # v1.00
    group = Group(name='Multiplexer_Demo', description='Drei Lichtmuster auf denselben vier RGB-LEDs')  # v1.00
    for i, p in enumerate(patterns):  # v1.00
        group.options[i] = Option(p.name, p.code)  # v1.00
    return [group]  # v1.00


def save_atomic(path, groups):  # v1.00
    data = write_ini(groups)  # v1.00
    path = Path(path)  # v1.00
    path.parent.mkdir(parents=True, exist_ok=True)  # v1.00
    temporary = path.with_suffix('.tmp')  # v1.00
    temporary.write_bytes(data)  # v1.00
    temporary.replace(path)  # v1.00
