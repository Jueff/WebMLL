# Datei-Version: 1.00 (2026-12-17) - multiplexer_parallel.py
# Name: multiplexer_parallel.py
# Path: multiplexer_parallel.py
# Version: 1.00
# Last Update: 2026-12-17
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
import hashlib  # v1.00
import json  # v1.00
import random  # v1.00
from multiplexer_core import ValidationError, encode_pattern, read_ini, write_ini, Group, Option  # v1.00

MODE = 'MLL_PLAYLISTS'  # v1.00


class Layout:  # v1.00
    def __init__(self, groups, name=''):  # v1.00
        self.name = name.strip()  # v1.00
        if self.name:  # v1.00
            Group(name=self.name).validate()  # v1.00
        self.groups = list(groups)  # v1.00
        if len(self.groups) < 2:  # v1.00
            raise ValidationError('Bitte mindestens zwei Gruppen auswählen.')  # v1.00
        self.kind = self.groups[0].led_type  # v1.00
        self.rgb = self.kind == 'RGB LEDs'  # v1.00
        self.count = self.inputs = 0  # v1.00
        self.rows = []  # v1.00
        names = set()  # v1.00
        for g in self.groups:  # v1.00
            g.validate(require_active=True)  # v1.00
            if g.name.casefold() in names or g.name.casefold() == 'multiplexer_macro':  # v1.00
                raise ValidationError('Bitte eindeutige Gruppennamen verwenden.')  # v1.00
            names.add(g.name.casefold())  # v1.00
            if g.led_type != self.kind:  # v1.00
                raise ValidationError('Bitte nur Gruppen mit demselben LED-Typ kombinieren.')  # v1.00
            active = g.active()  # v1.00
            channels = g.leds * (3 if self.rgb else 1)  # v1.00
            if any(p.channels != channels or p.start for _, _, p in active):  # v1.00
                raise ValidationError(f'{g.name}: Kanalzahl oder Startkanal passt nicht zur Gruppe.')  # v1.00
            self.rows.append((g, self.count, self.inputs, active))  # v1.00
            self.count += g.leds * g.repeats  # v1.00
            self.inputs += len(active) + 1  # v1.00
        if self.inputs > 255:  # v1.00
            raise ValidationError('Zu viele lokale Eingänge für den Multiplexer.')  # v1.00

    def summary(self):  # v1.00
        return '  ·  '.join(f'{g.name.removeprefix("Multiplexer_")} ({start+1}–{start+g.leds*g.repeats})' for g,start,_,_ in self.rows)  # v1.00

    def commands(self, led, local, enable):  # v1.00
        for g, offset, first, active in self.rows:  # v1.00
            mode = 'RF_SEQ' if g.mode == 'sequenziell' else '0'  # v1.00
            yield f'RandMux({local}+{first}, {local}+{first+len(active)}, {enable}, {mode}, {g.min_ms} ms, {g.max_ms} ms)'  # v1.00
            channels = g.leds * (3 if self.rgb else 1)  # v1.00
            stop = encode_pattern([[0]*channels]*2, [1000], bits=1, maximum=0, family='XPattern')  # v1.00
            for repeat in range(g.repeats):  # v1.00
                address = offset + repeat*g.leds  # v1.00
                delta,start = (address,0) if self.rgb else divmod(address,3)  # v1.00
                for n,p in enumerate([stop]+[p for _,_,p in active]):  # v1.00
                    args = p.args.copy()  # v1.00
                    args[0] = str(led+delta)  # v1.00
                    args[1] = str(int(args[1])-p.start+start)  # v1.00
                    args[2] = f'{local}+{first+n}'  # v1.00
                    if n:  # v1.00
                        args[5] = str(g.brightness)  # v1.00
                    yield f'{p.family}({",".join(args)})'  # v1.00

    def section(self):  # v1.00
        payload = write_ini(read_ini(write_ini(self.groups))).decode('utf-8-sig')  # v1.00
        digest = hashlib.sha256(payload.encode()).hexdigest()  # v1.00
        name = self.name or 'Multiplexer_Parallel_' + digest[:12]  # v1.00
        entry = dict(Playlists=json.dumps(payload,ensure_ascii=False), LED_Type=self.kind,  # v1.00
                          Number_Of_LEDs=str(self.count), Enable_DCC_Button='1',  # v1.00
                          Description=self.summary(), ControlNr=str(int(digest[:7],16)))  # v1.00
        if self.name:  # v1.00
            entry['LayoutName'] = self.name  # v1.00
        return name, entry  # v1.00

    @classmethod  # v1.00
    def load(cls, parser, section):  # v1.00
        payload = json.loads(parser.get(section,'Playlists'))  # v1.00
        if not isinstance(payload,str):  # v1.00
            raise ValueError('Playlists')  # v1.00
        plan = cls(read_ini(payload.encode('utf-8-sig')), parser.get(section, 'LayoutName', fallback=''))  # v1.00
        name, meta = plan.section()  # v1.00
        if section != name or any(parser.get(section,k,fallback='') != meta[k] for k in ('ControlNr','Number_Of_LEDs','LED_Type')):  # v1.00
            raise ValueError('Playlists')  # v1.00
        return plan  # v1.00

    def macro(self, channel):  # v1.00
        if not 0 <= channel <= 255:  # v1.00
            raise ValueError('LED')  # v1.00
        control = self.section()[1]['ControlNr']  # v1.00
        return f'Multiplexer(#LED, #InCh, #LocInCh, 255, 1, {self.inputs}, 0 ms, 0 ms, {MODE}, {control}, {self.count})${channel}'  # v1.00


class Player:  # v1.00
    def __init__(self,row,rand=random):  # v1.00
        self.group,_,_,self.active = row  # v1.00
        self.rand = rand  # v1.00
        self.index = -1  # v1.00
        self.deadline = 0  # v1.00

    def frame(self, now, excel):  # v1.00
        g = self.group  # v1.00
        if now >= self.deadline:  # v1.00
            self.index = self.rand.randrange(len(self.active)) if g.mode == 'zufällig' else (self.index+1)%len(self.active)  # v1.00
            self.started = now  # v1.00
            self.deadline = now + max(1,self.rand.randint(g.min_ms,g.max_ms))  # v1.00
        _,opt,p = self.active[self.index]  # v1.00
        colors,step = p.frame(now-self.started,g.led_type,g.brightness,excel=excel)  # v1.00
        return opt.name,step,colors*g.repeats  # v1.00


def example():  # v1.00
    groups = []  # v1.00
    for i,(size,interval) in enumerate([(3,3000),(6,5000),(10,7000)]):  # v1.00
        g = Group(name=f'Multiplexer_G{i+1}',leds=size,min_ms=interval,max_ms=interval,  # v1.00
                  brightness=255-35*i,mode='zufällig' if i==1 else 'sequenziell')  # v1.00
        for n in range(3):  # v1.00
            values = []  # v1.00
            for step in range(size):  # v1.00
                line = [0]*(size*3)  # v1.00
                line[3*((step*(1 if n!=1 else -1))%size)+(i+n)%3] = 1  # v1.00
                if n==2:  # v1.00
                    line[3*((step+1)%size)+(i+n)%3] = 1  # v1.00
                values.append(line)  # v1.00
            pattern = encode_pattern(values,[180+40*n],bits=1)  # v1.00
            g.options[n] = Option('Timeline '+chr(65+3*i+n),pattern.code,True)  # v1.00
        groups.append(g)  # v1.00
    return groups  # v1.00
