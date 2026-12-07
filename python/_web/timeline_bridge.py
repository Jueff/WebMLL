# Datei-Version: 1.00 (2026-12-04) - timeline_bridge.py
# Name: timeline_bridge.py
# Path: _web/timeline_bridge.py
# Version: 1.00
# Last Update: 2026-12-04
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-04 moosbewohner: Timeline v37 an die originale Pattern-Arbeitsmappe angebunden.
from dataclasses import asdict  # v1.00
import json  # v1.00
import re  # v1.00
from _web.timeline_editor import Pattern, Step, Channel, StartChannel, PlaybackMode, GotoActivation  # v1.00

PARAMETERS = {'start':3, 'channels':5, 'bits':6, 'minimum':7, 'maximum':8, 'inactive':9, 'name':22}  # v1.00
FLAGS = {'hsv':'PM_HSV', 'ease':'PF_EASEINOUT', 'slow':'PF_SLOW', 'invert':'PF_INVERT_INP', 'no_off':'PF_NO_SWITCH_OFF'}  # v1.00
MAX_STEPS = 148  # v1.00

def number(value, default=0):  # v1.00
    try:  # v1.00
        return int(float(str(value)))  # v1.00
    except (ValueError, TypeError):  # v1.00
        return default  # v1.00

def fingerprint(pattern):  # v1.00
    return json.dumps(asdict(pattern), ensure_ascii=False, sort_keys=True)  # v1.00

def read_pattern(page, ws):  # v1.00
    with page.activated():  # v1.00
        page.use(ws)  # v1.00
        def cell(row, col=5):  # v1.00
            value = ws.Cells(row, col).Value  # v1.00
            if isinstance(value,(list,tuple)) and not any(str(v or '').strip() for v in value):  # v1.00
                return ''  # v1.00
            return '' if value is None else value  # v1.00
        p = Pattern()  # v1.00
        for name, row in PARAMETERS.items():  # v1.00
            value = cell(row)  # v1.00
            setattr(p, name, str(value) if name=='name' else number(value, getattr(p,name)))  # v1.00
        p.channels = max(1,min(255,p.channels))  # v1.00
        p.bits = max(1,min(8,p.bits))  # v1.00
        p.start = StartChannel(max(0,min(2,p.start)))  # v1.00
        mode = str(cell(10))  # v1.00
        modes = mode.split('+')  # v1.00
        p.mode = next((v for v in PlaybackMode if v.value in modes), PlaybackMode.NORMAL)  # v1.00
        for name, token in FLAGS.items():  # v1.00
            setattr(p,name,token in modes)  # v1.00
        p.source['mode'] = mode  # v1.00
        p.source['mode_fields'] = [p.mode.value]+[getattr(p,k) for k in FLAGS]  # v1.00
        analog = str(cell(11)).strip().upper()  # v1.00
        p.fade = analog in ('1','X')  # v1.00
        p.from_current = analog=='X'  # v1.00
        raw = str(cell(13)).strip()  # v1.00
        base = raw.split('(')[0]  # v1.00
        p.ignore_zero = base in ('N_Buttons1','N_OneTimeBut1','Binary1')  # v1.00
        if p.ignore_zero:  # v1.00
            base=base[:-1]  # v1.00
        p.goto_mode = next((v for v in GotoActivation if v.value==base),GotoActivation.NONE)  # v1.00
        times=re.fullmatch(r'Random(?:Time|Count|PingPong)\(([^,]+),([^,]+)\)',raw)  # v1.00
        if times:  # v1.00
            p.min_time,p.max_time=(number(x) for x in times.groups())  # v1.00
        p.source['activation']=raw  # v1.00
        p.source['goto_fields']=[p.goto_mode.value,p.ignore_zero,p.min_time,p.max_time]  # v1.00
        p.source['goto_enabled']=str(cell(12))=='1'  # v1.00
        p.graphic = str(cell(14)) not in ('','0')  # v1.00
        p.rgb_together=bool(ws.RGB_LED_CheckBox.Value)  # v1.00
        last=0  # v1.00
        for i in range(MAX_STEPS):  # v1.00
            if cell(28,i+6)!='' or cell(47,i+6)!='' or any(cell(50+r,i+6)!='' for r in range(p.channels)):  # v1.00
                last=i+1  # v1.00
        count=max(18,last)  # v1.00
        p.steps=[Step(duration=str(cell(28,i+6)),goto=str(cell(47,i+6)),values=[str(cell(50+r,i+6)) for r in range(p.channels)]) for i in range(count)]  # v1.00
        for r in range(p.channels):  # v1.00
            row=49+r  # v1.00
            hl=ws.tksheet.get_highlighted_cells().get((row,4))  # v1.00
            bg=ws.tksheet.getColorAt(row,4) or '#FFFFFF'  # v1.00
            fg=getattr(hl,'fg',None) or '#000000'  # v1.00
            p.channel_defs.append(Channel(name=str(cell(row+1)),background=bg,foreground=fg,row_height=str(ws.tksheet.data_row_height(row))))  # v1.00
        return p  # v1.00

def activation(pattern):  # v1.00
    fields=[pattern.goto_mode.value,pattern.ignore_zero,pattern.min_time,pattern.max_time]  # v1.00
    if fields==pattern.source.get('goto_fields'):  # v1.00
        return pattern.source.get('activation','')  # v1.00
    name=pattern.goto_mode.value  # v1.00
    if pattern.ignore_zero and name in ('N_Buttons','N_OneTimeBut','Binary'):  # v1.00
        name+='1'  # v1.00
    if name.startswith('Random'):  # v1.00
        return f'{name}({pattern.min_time},{pattern.max_time})'  # v1.00
    if name=='Counter':  # v1.00
        return 'Counter(,0)'  # v1.00
    if name=='RandButton':  # v1.00
        return 'RandButton()'  # v1.00
    return name  # v1.00

def write_pattern(page,ws,pattern,previous):  # v1.00
    from ExcelAPI import XLA_Application as X02  # v1.00
    with page.activated():  # v1.00
        page.use(ws)  # v1.00
        events=X02.Application.EnableEvents  # v1.00
        X02.Application.EnableEvents=False  # v1.00
        try:  # v1.00
            def put(row,col,value):  # v1.00
                if ws.Cells(row,col).Value!=value:  # v1.00
                    ws.Cells(row,col).Value=value  # v1.00
            for name,row in PARAMETERS.items():  # v1.00
                put(row,5,getattr(pattern,name))  # v1.00
            fields=[pattern.mode.value]+[getattr(pattern,k) for k in FLAGS]  # v1.00
            if fields!=pattern.source.get('mode_fields'):  # v1.00
                known={v.value for v in PlaybackMode}|set(FLAGS.values())|{'0',''}  # v1.00
                other=[x for x in pattern.source.get('mode','').split('+') if x not in known]  # v1.00
                put(10,5,'+'.join([pattern.mode.value]+[v for k,v in FLAGS.items() if getattr(pattern,k)]+other))  # v1.00
            put(11,5,'X' if pattern.from_current else (1 if pattern.fade else 0))  # v1.00
            # Keep disabled Goto data and unknown activation expressions until the user changes that setting.  # v1.00
            if [pattern.goto_mode.value,pattern.ignore_zero,pattern.min_time,pattern.max_time]!=pattern.source.get('goto_fields'):  # v1.00
                put(12,5,1 if pattern.goto_mode!=GotoActivation.NONE else '')  # v1.00
                put(13,5,activation(pattern))  # v1.00
            put(14,5,1 if pattern.graphic else 0)  # v1.00
            for i in range(max(len(pattern.steps),len(previous.steps))):  # v1.00
                step=pattern.steps[i] if i<len(pattern.steps) else None  # v1.00
                put(28,i+6,step.duration if step else '')  # v1.00
                put(47,i+6,step.goto if step else '')  # v1.00
                for r in range(max(pattern.channels,previous.channels)):  # v1.00
                    value=step.values[r] if step and r<pattern.channels and r<len(step.values) else ''  # v1.00
                    put(50+r,i+6,value)  # v1.00
            for r,channel in enumerate(pattern.channel_defs[:pattern.channels]):  # v1.00
                put(50+r,5,channel.name)  # v1.00
                ws.tksheet.highlight((49+r,4),bg=channel.background,fg=channel.foreground)  # v1.00
                ws.tksheet.data_row_height(49+r,number(channel.row_height,15))  # v1.00
            ws.RGB_LED_CheckBox.Value=pattern.rgb_together  # v1.00
            page.remember_rgb_mode(ws,pattern.rgb_together)  # v1.00
        finally:  # v1.00
            X02.Application.EnableEvents=events  # v1.00
        # One original calculation updates the result, macro and Goto activation together.  # v1.00
        ws.EventWSchanged(X02.CRange(5,5,ws=ws))  # v1.00
