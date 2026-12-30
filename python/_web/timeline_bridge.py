# Datei-Version: 1.06 (2026-12-30) - timeline_bridge.py
# Name: timeline_bridge.py
# Path: _web/timeline_bridge.py
# Version: 1.06
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.06 2026-12-30 Akzeptierte Zeitangaben vor der originalen Blattberechnung normalisieren; Betriebsarten-Erkennung aus main erhalten.
#   1.05  2026-12-30  Issue 530: Betriebsarten, die mit | verknüpft sind, werden erkannt. Zeilen mit '# v1.05'
#   1.04 2026-12-25 moosbewohner: Einmalige Originalberechnung ohne alte Grafikereignisse; Blattformatierung erhalten und Kompatibilitätsgrafik bei Bedarf nachladen.
#   1.03  2026-12-24  Version 6.65 (Issue 241, Schritt C): TIME_UNITS aus forms/pattern_params.py
#   1.02 2026-12-11 moosbewohner: Gemischte LED-Darstellung pro Timeline speichern und wiederherstellen.
#   1.01 2026-12-10 moosbewohner: Originalberechnung nach Übernahme aller Eingaben explizit abschließen.
#   1.01 2026-12-10 moosbewohner: Aktivierungszeiten der v38-Eingabe für das Original normalisieren. Goto-Zeitparameter aus Originaldialogen mit Sekunden/Minuten lesen. Goto-Flags und Timeout einlesen und verlustfrei übertragen. Bezeichnungsschriftfarbe in originaler Zellformatierung speichern.
#   1.00 2026-12-04 moosbewohner: Timeline v37 an die originale Pattern-Arbeitsmappe angebunden.
from dataclasses import asdict  # v1.00
import json  # v1.00
import re  # v1.00
# from _web.timeline_editor import Pattern, Step, Channel, StartChannel, PlaybackMode, GotoActivation  # v1.06 (entfallen)
from _web.timeline_editor import Pattern, Step, Channel, StartChannel, PlaybackMode, GotoActivation, TimelineEditor  # v1.06

PARAMETERS = {'start':3, 'channels':5, 'bits':6, 'minimum':7, 'maximum':8, 'inactive':9, 'name':22}  # v1.00
FLAGS = {'hsv':'PM_HSV', 'ease':'PF_EASEINOUT', 'slow':'PF_SLOW', 'invert':'PF_INVERT_INP', 'no_off':'PF_NO_SWITCH_OFF'}  # v1.00
MAX_STEPS = 148  # v1.00

def number(value, default=0):  # v1.00
    try:  # v1.00
        return int(float(str(value)))  # v1.00
    except (ValueError, TypeError):  # v1.00
        return default  # v1.00

def goto_time(value):  # v1.01
    from _web.forms.pattern_params import TIME_UNITS  # v1.01
    match=re.fullmatch(r'\s*(\d+(?:[.,]\d+)?)\s*(Min|Sek|sek|Sec|sec|Ms|ms)?\s*',str(value))  # v1.01
    if match:  # v1.01
        return int(float(match[1].replace(',','.'))*TIME_UNITS.get(match[2],1))  # v1.01
    return number(value)  # v1.01

def fingerprint(pattern):  # v1.00
    return json.dumps(asdict(pattern), ensure_ascii=False, sort_keys=True)  # v1.00

def split_modes(mode):  # v1.05
    """Einzelne Angaben der Betriebsart, verknüpft mit + oder |"""  # v1.05
    return [x.strip() for x in str(mode).replace('|','+').split('+')]  # v1.05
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
        # modes = mode.split('+')  # v1.00  # v1.05 (entfallen)
        modes = split_modes(mode)  # v1.00  # v1.05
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
#             p.min_time,p.max_time=(number(x) for x in times.groups())  # v1.01 (entfallen)
            p.min_time,p.max_time=(goto_time(x) for x in times.groups())  # v1.01
        counter=re.fullmatch(r'(?:Counter|RandButton)\((.*),(.*)\)',raw)  # v1.01
        if counter:p.activation_flags,p.activation_timeout=(part.strip() for part in counter.groups())  # v1.01
        p.source['activation']=raw  # v1.00
        p.source['goto_fields']=[p.goto_mode.value,p.ignore_zero,p.min_time,p.max_time,p.activation_flags,p.activation_timeout]  # v1.01
        p.source['goto_enabled']=str(cell(12))=='1'  # v1.00
        p.graphic = str(cell(14)) not in ('','0')  # v1.00
        p.rgb_together=bool(ws.RGB_LED_CheckBox.Value)  # v1.00
        selected=(getattr(ws,'persistent_controls_dict',None) or {}).get('timeline_rgb_shared_leds',[])  # v1.02
        p.rgb_shared_leds=sorted({n for n in selected if isinstance(n,int) and not isinstance(n,bool) and n>0}) if isinstance(selected,list) else []  # v1.02
        separate=(getattr(ws,'persistent_controls_dict',None) or {}).get('timeline_rgb_separate_leds',[])  # v1.02
        p.rgb_separate_leds=sorted({n for n in separate if isinstance(n,int) and not isinstance(n,bool) and n>0}) if isinstance(separate,list) else []  # v1.02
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
            if fg.upper()=='#000000' and re.fullmatch(r'#[0-9A-Fa-f]{6}',bg) and bg.upper() not in ('#00FF00','#00D200','#FFE100'):  # v1.01
                red,green,blue=(int(bg[i:i+2],16) for i in (1,3,5))  # v1.01
                fg='#000000' if (299*red+587*green+114*blue)>=160000 else '#FFFFFF'  # v1.01
            p.channel_defs.append(Channel(name=str(cell(row+1)),background=bg,foreground=fg,row_height=str(ws.tksheet.data_row_height(row))))  # v1.00
        return p  # v1.00

def activation(pattern):  # v1.00
    fields=[pattern.goto_mode.value,pattern.ignore_zero,pattern.min_time,pattern.max_time,pattern.activation_flags,pattern.activation_timeout]  # v1.01
    if fields==pattern.source.get('goto_fields'):  # v1.00
        return pattern.source.get('activation','')  # v1.00
    name=pattern.goto_mode.value  # v1.00
    if pattern.ignore_zero and name in ('N_Buttons','N_OneTimeBut','Binary'):  # v1.00
        name+='1'  # v1.00
    if name.startswith('Random'):  # v1.00
        from _web.timeline_activation import normalize_time  # v1.01
        return f'{name}({normalize_time(pattern.min_time)},{normalize_time(pattern.max_time)})'  # v1.01
    from _web.timeline_activation import normalize_time  # v1.01
    if name=='Counter':  # v1.00
#         return 'Counter(,0)'  # v1.01 (entfallen)
        return f'Counter({pattern.activation_flags},{normalize_time(pattern.activation_timeout)})'  # v1.01
    if name=='RandButton':  # v1.00
#         return 'RandButton()'  # v1.01 (entfallen)
        return f'RandButton({pattern.activation_flags},{normalize_time(pattern.activation_timeout)})'  # v1.01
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
            if fields!=[previous.mode.value]+[getattr(previous,k) for k in FLAGS]:  # v1.00
                known={v.value for v in PlaybackMode}|set(FLAGS.values())|{'0',''}  # v1.00
                # other=[x for x in pattern.source.get('mode','').split('+') if x not in known]  # v1.00  # v1.05 (entfallen)
                other=[x for x in split_modes(pattern.source.get('mode','')) if x not in known]  # v1.00  # v1.05
                put(10,5,'+'.join([pattern.mode.value]+[v for k,v in FLAGS.items() if getattr(pattern,k)]+other))  # v1.00
            put(11,5,'X' if pattern.from_current else (1 if pattern.fade else 0))  # v1.00
            # Keep disabled Goto data and unknown activation expressions until the user changes that setting.  # v1.00
            if [pattern.goto_mode.value,pattern.ignore_zero,pattern.min_time,pattern.max_time,pattern.activation_flags,pattern.activation_timeout]!=[previous.goto_mode.value,previous.ignore_zero,previous.min_time,previous.max_time,previous.activation_flags,previous.activation_timeout]:  # v1.01
                put(12,5,1 if pattern.goto_mode!=GotoActivation.NONE else '')  # v1.00
                put(13,5,activation(pattern))  # v1.00
            put(14,5,1 if pattern.graphic else 0)  # v1.00
            for i in range(max(len(pattern.steps),len(previous.steps))):  # v1.00
                step=pattern.steps[i] if i<len(pattern.steps) else None  # v1.00
                # put(28,i+6,step.duration if step else '')  # v1.06 (entfallen)
                put(28,i+6,TimelineEditor.engine_duration(step.duration) if step else '')  # v1.06
                put(47,i+6,step.goto if step else '')  # v1.00
                for r in range(max(pattern.channels,previous.channels)):  # v1.00
                    value=step.values[r] if step and r<pattern.channels and r<len(step.values) else ''  # v1.00
                    put(50+r,i+6,value)  # v1.00
            for r,channel in enumerate(pattern.channel_defs[:pattern.channels]):  # v1.00
                put(50+r,5,channel.name)  # v1.00
                ws.Cells(50+r,5).Font.Color=channel.foreground  # v1.01
                ws.tksheet.highlight((49+r,4),bg=channel.background,fg=channel.foreground)  # v1.00
                ws.tksheet.data_row_height(49+r,number(channel.row_height,15))  # v1.00
            ws.RGB_LED_CheckBox.Value=pattern.rgb_together  # v1.00
            page.remember_rgb_mode(ws,pattern.rgb_together)  # v1.00
            controls=ws.persistent_controls_dict  # v1.02
            controls['timeline_rgb_shared_leds']=list(pattern.rgb_shared_leds)  # v1.02
            controls['timeline_rgb_separate_leds']=list(pattern.rgb_separate_leds)  # v1.02
            ws.tksheet.persistent_controls_dict=controls  # v1.02
        finally:  # v1.00
            X02.Application.EnableEvents=events  # v1.00
        # ws.EventWSchanged(X02.CRange(5 if pattern.channels!=previous.channels else 10,5,ws=ws))  # v1.01  # v1.04 (entfallen)
        # Der TLE zeichnet selbst. Das allgemeine Ereignis berechnet doppelt und zeichnet zusätzlich Excel-Formen.  # v1.04
        # Die Ausgabe darf nicht vom Zustand der automatischen Ereignisberechnung abhängen.  # v1.01
        from ExcelAPI.P01_Worksheetcalc import Calc_Worksheet  # v1.01
        enabled=X02.Application.EnableEvents  # v1.01
        X02.Application.EnableEvents=False  # v1.01
        try:  # v1.04
            target=X02.CRange(5 if pattern.channels!=previous.channels else 10,5,ws=ws)  # v1.04
            Calc_Worksheet(ws,cell=target)  # v1.04: E5-Formatierung auch bei abgeschalteter Automatik erhalten.
            from pattgen import M02_Main, M06_Goto_Graph  # v1.04
            M02_Main.Hide_Show_Check_Goto_Activation(False)  # v1.04
            M06_Goto_Graph.Hide_Show_GotoLines_If_Enabled()  # v1.04
            M06_Goto_Graph.Hide_Show_Special_ModeLines_If_Enabled()  # v1.04
            ws._timeline_graphics_dirty=True  # v1.04: Erst beim Öffnen der alten Tabellenansicht nachzeichnen.
        finally:X02.Application.EnableEvents=enabled  # v1.01

        # Die originale bedingte Formatierung setzt die Textspalte auf Schwarz zurück.  # v1.01
        for r,channel in enumerate(pattern.channel_defs[:pattern.channels]):  # v1.01
            # ws.tksheet.highlight((49+r,4),fg=channel.foreground)  # v1.01  # v1.04 (entfallen)
            ws.tksheet.highlight((49+r,4),bg=channel.background,fg=channel.foreground)  # v1.04

# Ersetzte Zeilen beim Übergang von v37 auf v38.
#         return f'{name}({pattern.min_time},{pattern.max_time})'  # v1.01  # v1.01 (entfallen)
#         return f'Counter({pattern.activation_flags},{pattern.activation_timeout})'  # v1.01  # v1.01 (entfallen)
#         return f'RandButton({pattern.activation_flags},{pattern.activation_timeout})'  # v1.01  # v1.01 (entfallen)
