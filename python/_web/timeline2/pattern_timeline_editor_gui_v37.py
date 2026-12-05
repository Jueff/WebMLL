# Datei-Version: 1.00 (2026-12-05) - pattern_timeline_editor_gui_v37.py
# ----------------------------------------------------------------------------------------------
# Name:           pattern_timeline_editor_gui_v37.py
# Path:           _web/timeline2/pattern_timeline_editor_gui_v37.py
# Version:        1.00
# Last Update:    2026-12-05
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-05  Neue Implementierung des Timeline Editors (Stand v37, TimelineEditor_v37_komplett.zip) zum Testen als Reiter Timeline Editor2 uebernommen.
#                     Aenderungen gegenueber der ZIP: Importe relativ (Paket _web.timeline2), CSS als _CSS, Aufbau der Oberflaeche in build() statt beim Import,
#                     ui.run entfallen (die Seite /timeline2 meldet web_timeline2 an). Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import List
import re
from copy import deepcopy
# from timeline_columns_v36 import inspect_delete, delete_step  # v1.00 (entfallen)
from .timeline_columns_v36 import inspect_delete, delete_step  # v1.00
# from timeline_history_v32 import new_id, History, EditorSnapshot, build_references  # v1.00 (entfallen)
from .timeline_history_v32 import new_id, History, EditorSnapshot, build_references  # v1.00
# from timeline_validation_v33 import validate_times  # v1.00 (entfallen)
from .timeline_validation_v33 import validate_times  # v1.00
from nicegui import ui

class StartChannel(IntEnum):
    ROT=0; GRUEN=1; BLAU=2
class PlaybackMode(str, Enum):
    NORMAL='PM_NORMAL'; RESTART='PM_SEQUENZ_W_RESTART'; ABORT='PM_SEQUENZ_W_ABORT'; NO_RESTART='PM_SEQUENZ_NO_RESTART'; PINGPONG='PM_PINGPONG'
class GotoActivation(str, Enum):
    NONE=''; BUTTONS='N_Buttons'; ONE_TIME='N_OneTimeBut'; BINARY='Binary'; COUNTER='Counter'; RAND_BUTTON='RandButton'; RANDOM_TIME='RandomTime'; RANDOM_COUNT='RandomCount'; RANDOM_PINGPONG='RandomPingPong'; NOTHING='Nothing'

@dataclass
class Step:
    step_id:str=field(default_factory=new_id)
    target_id:str|None=None
    duration:str=''
    goto:str=''
    values:List[str]=field(default_factory=list)
@dataclass
class Channel:
    name:str=''
    background:str='#FFFFFF'
    foreground:str='#000000'
    bold:bool=False
    row_height:str='15'
    raw_led_attr:str=''

@dataclass
class Pattern:
    name:str='Wechselblinker'
    start:StartChannel=StartChannel.ROT
    channels:int=3
    bits:int=8
    minimum:int=0
    maximum:int=128
    inactive:int=0
    hsv:bool=False
    mode:PlaybackMode=PlaybackMode.NORMAL
    fade:bool=False
    from_current:bool=False
    ease:bool=False
    slow:bool=False
    invert:bool=False
    no_off:bool=False
    goto_mode:GotoActivation=GotoActivation.NONE
    ignore_zero:bool=False
    min_time:int=5000
    max_time:int=120000
    graphic:bool=True
    rgb_together:bool=False
    steps:List[Step]=field(default_factory=list)
    channel_defs:List[Channel]=field(default_factory=list)

p=Pattern()
p.steps=[Step(values=['','','']) for _ in range(18)]
p.channel_defs=[Channel() for _ in range(3)]
START={'Rot':StartChannel.ROT,'Grün':StartChannel.GRUEN,'Blau':StartChannel.BLAU}
LEVELS={'2':1,'4':2,'8':3,'16':4,'32':5,'64':6,'128':7,'256':8}
MODES={'Ein/Aus':PlaybackMode.NORMAL,'Einmalig, Neustart möglich':PlaybackMode.RESTART,'Einmalig, Abbruch möglich':PlaybackMode.ABORT,'Einmalig, unterbrechungsfrei':PlaybackMode.NO_RESTART,'Richtungswechsel, endlos':PlaybackMode.PINGPONG}
GOTOS={'ohne (nur eine Sequenz)':GotoActivation.NONE,'Taster':GotoActivation.BUTTONS,'Einmal-Taster':GotoActivation.ONE_TIME,'Schalter':GotoActivation.BINARY,'Zähler':GotoActivation.COUNTER,'Zufallstaste':GotoActivation.RAND_BUTTON,'Zufallssprung':GotoActivation.RANDOM_TIME,'Zufallstakt':GotoActivation.RANDOM_COUNT,'Zufallstakt-Pendel':GotoActivation.RANDOM_PINGPONG,'Zielspeicher':GotoActivation.NOTHING}
GOTO_HELP={'ohne (nur eine Sequenz)':'Durchgehender Ablauf als eine einzelne Sequenz.','Taster':'Der zuletzt gedrückte Taster wählt den Startpunkt; erneutes Drücken startet erneut.','Einmal-Taster':'Wie Taster, aber wiederholtes Drücken wird ignoriert. Benötigt 2 Byte RAM.','Schalter':'Fasst mehrere Zustände auf einer Adresse zusammen.','Zähler':'Steuert Startpunkte über einen Zähler; ein Timeout setzt ihn auf 0.','Zufallstaste':'Ein Tastendruck aktiviert einen zufälligen Startpunkt. Keine Schaltzeiten nötig.','Zufallssprung':'Aktiviert nach einer zufälligen Zeit einen zufälligen Startpunkt.','Zufallstakt':'Aktiviert nach einer zufälligen Zeit den nächsten Startpunkt.','Zufallstakt-Pendel':'Wie Zufallstakt, mit Richtungswechsel am Ende.','Zielspeicher':'Springt zu den gespeicherten Zielen der darüberliegenden TmpVar-Zeile.'}

def integer(value,lo,hi,old):
    try:return max(lo,min(hi,int(value)))
    except:return old

def color_input(ui_module, **kwargs):
    """Same picker positioning as MobaLedLib Studio web_dialogs.color_input."""
    entry=ui_module.color_input(**kwargs)
    picker=getattr(entry,'picker',None)
    if picker is not None and hasattr(picker,'props'):
        picker.props('anchor="top right" self="top left"')
    return entry


def normalize_hex(color):
    value=str(color or '#FFFFFF').strip().upper()
    if not value.startswith('#'):
        value='#'+value
    if len(value)==4:
        value='#'+''.join(ch*2 for ch in value[1:])
    return value if len(value)==7 else '#FFFFFF'


def contrast_text_color(background):
    """Automatic black/white text for colored cells.
    Weighted YIQ brightness matches the desired MLL Studio behavior for strong colors
    such as #FF0000 (white text) and #FFFF00 (black text).
    """
    bg=normalize_hex(background)
    r,g,b=(int(bg[i:i+2],16) for i in (1,3,5))
    brightness=(r*299 + g*587 + b*114) / 1000
    return '#000000' if brightness >= 160 else '#FFFFFF'


def rgb_hex_to_excel_int(color):
    bg=normalize_hex(color)
    r,g,b=(int(bg[i:i+2],16) for i in (1,3,5))
    return r+(g<<8)+(b<<16)


def led_attr_text(channel):
    attrs=[]
    if normalize_hex(channel.foreground)!='#000000':
        attrs.append(f'c{rgb_hex_to_excel_int(channel.foreground)}')
    attrs.append(f'i{rgb_hex_to_excel_int(channel.background)}')
    if channel.bold:
        attrs.append('B')
    return f"LED_Attr¯{channel.row_height}¯"+','.join(attrs)


async def choose_channel_color(index):
    channel=p.channel_defs[index]
    with ui.dialog() as dialog, ui.card().classes('w-80'):
        ui.label('Hintergrundfarbe der Bezeichnung').classes('text-lg font-bold')
        picker=color_input(ui,label='Farbe',value=channel.background).classes('w-full')
        with ui.row().classes('w-full justify-end'):
            ui.button('Farbe entfernen',on_click=lambda:dialog.submit('__REMOVE__')).props('flat no-caps')
            ui.button('Abbrechen',on_click=dialog.close).props('flat no-caps')
            ui.button('Übernehmen',on_click=lambda:dialog.submit(picker.value)).props('unelevated no-caps color=primary')
    selected=await dialog
    if selected is None:
        return
    channel.background=normalize_hex('#FFFFFF' if selected=='__REMOVE__' else selected)
    channel.foreground=contrast_text_color(channel.background)
    channel.bold=channel.background!='#FFFFFF'
    channel.raw_led_attr=led_attr_text(channel)
    timeline.refresh()

def remove_channel_color(index):
    channel=p.channel_defs[index]
    channel.background='#FFFFFF'
    channel.foreground='#000000'
    channel.bold=False
    channel.raw_led_attr=led_attr_text(channel)
    timeline.refresh()


def mode_text():
    x=[p.mode.value]
    if p.hsv:x.append('PM_HSV')
    if p.ease:x.append('PF_EASEINOUT')
    if p.slow:x.append('PF_SLOW')
    if p.invert:x.append('PF_INVERT_INP')
    if p.no_off:x.append('PF_NO_SWITCH_OFF')
    return '+'.join(x)

def pattern_cell_value(raw):
    """Excel-compatible Pattern cell semantics for the confirmed special tokens."""
    txt=str(raw if raw is not None else '').strip().upper()
    if txt in ('', '.'):
        return 0
    if txt == 'X':
        return (1 << p.bits) - 1
    try:
        return int(txt)
    except ValueError:
        return 0

def parse_duration(raw):
    """Milliseconds or seconds, with or without a space before the unit."""
    txt=str(raw if raw is not None else '').strip().lower().replace(',', '.')
    if not txt:
        return None
    match=re.fullmatch(r'(\d+(?:\.\d+)?)\s*([a-z]*)',txt)
    if not match:
        return None
    value=float(match.group(1))
    unit=match.group(2)
    if unit in ('','ms','msec','millisek','millisekunde','millisekunden'):
        return int(round(value))
    if unit in ('s','sec','sek','sekunde','sekunden','second','seconds'):
        return int(round(value*1000))
    return None

def duration_issues():
    return validate_times([step.duration for step in p.steps], used_step_count(), parse_duration)


def explicit_duration_pattern():
    count=used_step_count()
    last_explicit=-1
    parsed=[]
    for i,step in enumerate(p.steps[:count]):
        value=parse_duration(step.duration)
        parsed.append(value)
        if value is not None:
            last_explicit=i
    if last_explicit<0:
        return []
    rhythm=parsed[:last_explicit+1]
    # Gaps inside the explicitly defined rhythm are invalid/undefined, not inherited.
    return rhythm if all(v is not None for v in rhythm) else []


def effective_durations():
    count=used_step_count()
    rhythm=explicit_duration_pattern()
    if not rhythm:
        return [None]*count
    return [rhythm[i % len(rhythm)] for i in range(count)]

def used_step_count():
    last=0
    for i,step in enumerate(p.steps):
        if any(pattern_cell_value(v)!=0 or str(v or '').strip()=='.' for v in step.values[:p.channels]) or (step.goto or '').strip():
            last=i+1
    return last

def packed_pattern():
    count=used_step_count()
    values=[]
    for step in p.steps[:count]:
        vals=(step.values+[0]*p.channels)[:p.channels]
        values.extend(pattern_cell_value(v) for v in vals)
    if not values:
        return [],0
    max_value=(1<<p.bits)-1
    out=[]; acc=0; used=0
    for raw in values:
        value=max(0,min(int(raw),max_value))
        acc |= value << used
        used += p.bits
        while used>=8:
            out.append(acc & 255); acc >>= 8; used -= 8
    if used:
        out.append(acc & 255)
    return out,(-len(values)*p.bits)%8

def metadata_byte(free_bits):
    return ((free_bits//2)<<6) | ((p.bits-1)<<2) | int(p.start)

def parse_goto_token(token):
    t=str(token or '').strip().upper()
    jump=None
    if 'G' in t:
        pos=t.find('G')
        digits=''.join(ch for ch in t[pos+1:] if ch.isdigit())
        if digits:
            jump=int(digits)
    return {
        'start': 'S' in t,
        'position': 'P' in t,
        'end': 'E' in t,
        'jump': jump,
    }


# v0.32: IDs and undo/redo machinery are ready for the future column editor.
# Deliberately no UI Undo button yet: checkpoints will be connected to atomic edits in v34/v35.
editor_history = History(limit=50)


def editor_snapshot():
    targets, jumps = build_references(p.steps, parse_goto_token)
    return EditorSnapshot(pattern=p, target_refs=targets, jump_refs=jumps)


def goto_token(start=False, position=False, end=False, jump=None):
    if jump is not None:
        return ('S' if start else '') + f'G{jump}'
    return ('S' if start else '') + ('P' if position else '') + ('E' if end else '')


def set_goto_action(index, action):
    state=parse_goto_token(p.steps[index].goto)
    if action=='start':
        state['start']=not state['start']
    elif action=='position':
        state['position']=not state['position']
        if state['position']:
            state['jump']=None
    elif action=='end':
        state['end']=not state['end']
        if state['end']:
            state['jump']=None
    elif action=='clear_jump':
        state['jump']=None
    p.steps[index].goto=goto_token(**state)
    timeline.refresh(); result.refresh()


def jump_targets():
    targets=[]
    number=0
    for index,step in enumerate(p.steps):
        if parse_goto_token(step.goto)['position']:
            number+=1
            targets.append((number,index))
    return targets


async def choose_jump_target(index):
    targets=jump_targets()
    current=parse_goto_token(p.steps[index].goto)['jump']
    if not targets:
        ui.notify('Noch kein Sprungziel vorhanden. Markiere zuerst eine Spalte als Sprungziel.',type='warning')
        return
    with ui.dialog() as dialog, ui.card().classes('w-96'):
        ui.label('Springen zu …').classes('text-lg font-bold')
        ui.label('Es werden nur vorhandene Sprungziele angeboten.').classes('text-sm text-grey-7')
        with ui.column().classes('w-full gap-1'):
            for number,column in targets:
                marker='radio_button_checked' if current==number else 'radio_button_unchecked'
                ui.button(f'Sprungziel {number}  ·  Spalte {column+1}',icon=marker,on_click=lambda n=number:dialog.submit(n)).props('flat no-caps align=left').classes('w-full')
            if current is not None:
                ui.separator()
                ui.button('Kein Sprung',icon='close',on_click=lambda:dialog.submit(0)).props('flat no-caps align=left').classes('w-full')
        with ui.row().classes('w-full justify-end'):
            ui.button('Abbrechen',on_click=dialog.close).props('flat no-caps')
    selected=await dialog
    if selected is None:
        return
    state=parse_goto_token(p.steps[index].goto)
    state['jump']=None if selected==0 else int(selected)
    if state['jump'] is not None:
        state['position']=False
        state['end']=False
    p.steps[index].goto=goto_token(**state)
    timeline.refresh(); result.refresh()


def menu_row(label,shortcut=''):
    with ui.row().classes('w-full items-center justify-between no-wrap gap-8'):
        ui.label(label)
        if shortcut:
            ui.label(shortcut).classes('text-grey-6 text-xs')


def sequence_numbers():
    """Human numbering: implicit first/ground state is not labelled 0; explicit starts are 1..n."""
    result={}
    number=0
    for i,step in enumerate(p.steps):
        if parse_goto_token(step.goto)['start']:
            # The first-column implicit S is the ground state and gets no numeric badge.
            if i==0:
                result[i]='Grundzustand'
            else:
                number+=1
                result[i]=str(number)
    return result


def target_numbers():
    result={}
    number=0
    for i,step in enumerate(p.steps):
        if parse_goto_token(step.goto)['position']:
            number+=1
            result[i]=number
    return result


def goto_visual_html(index):
    state=parse_goto_token(p.steps[index].goto)
    seq=sequence_numbers().get(index)
    target=target_numbers().get(index)
    top=[]; line=[]; bottom=[]
    # First Goto column is the implicit state 0. Show it as a monochrome crescent, not as "0".
    if index==0:
        top.append('<span class="ground-mark">⚐</span>')
    elif seq:
        top.append(f'<span class="seq-dot">⚑</span> <span class="seq-nr">{seq}</span>')
    # The center line is always present, including empty cells.
    if state['start'] or index==0:
        line.append('<span class="play-mark material-icons">play_arrow</span>')
    if state['end']:
        line.append('<span class="stop-mark material-icons">stop</span>')
    # Jump targets live below the line so future return arcs can point directly at them.
    if target:
        bottom.append(f'<span class="target-dot">⦿</span> <span class="target-nr">{target}</span>')
    if state['jump'] is not None:
        bottom.append(f'<span class="jump-mark">⤶ {state["jump"]}</span>')
    return (f'<div class="goto-vis">'
            f'<div class="goto-top">{" &nbsp; ".join(top)}</div>'
            f'<div class="goto-line">{"".join(line)}</div>'
            f'<div class="goto-bottom">{" &nbsp; ".join(bottom)}</div></div>')


def goto_context_menu(index):
    state=parse_goto_token(p.steps[index].goto)
    with ui.context_menu():
        with ui.menu_item(on_click=lambda i=index:set_goto_action(i,'start')):
            menu_row(('✓ ' if state['start'] else '⚑ ')+'Neuer Startpunkt','S')
        with ui.menu_item(on_click=lambda i=index:set_goto_action(i,'position')):
            menu_row(('✓ ' if state['position'] else '⦿ ')+'Sprungziel','P')
        with ui.menu_item(on_click=lambda i=index:choose_jump_target(i)):
            jump_label=f"Springen zu Sprungziel {state['jump']}" if state['jump'] else 'Springen zu …'
            menu_row('⤶ '+jump_label,'G')
        with ui.menu_item(on_click=lambda i=index:set_goto_action(i,'end')):
            menu_row(('✓ ' if state['end'] else '■ ')+'Sequenz beenden','E')

def goto_value(token,index):
    t=(token or '').strip().upper()
    if not t:return 0
    value=0
    if 'P' in t:value|=64
    if 'E' in t:value|=63
    else:
        g=t.find('G')
        if g>=0:
            digits=''.join(c for c in t[g+1:] if c.isdigit())
            if digits:
                n=int(digits); value|=(0 if n==63 else max(1,min(62,n)))
    if 'S' in t and index!=0:value|=128
    return value

def encoded_goto():
    if p.goto_mode==GotoActivation.NONE:return []
    return [goto_value(step.goto,i) for i,step in enumerate(p.steps[:used_step_count()])]

def output_times():
    return explicit_duration_pattern()


def time_definition_count():
    return len(explicit_duration_pattern())

def format_time(ms):
    return str(int(ms))

def result_text():
    if duration_issues():
        return 'Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.'
    pattern,free=packed_pattern()
    times=output_times()
    family='XPatternT' if p.from_current else ('APatternT' if p.fade else 'PatternT')
    inp='SI_LocalVar' if p.goto_mode!=GotoActivation.NONE else 'SI_1'
    args=['0',str(metadata_byte(free)),inp,str(p.channels),str(p.minimum),str(p.maximum),str(p.inactive),mode_text()]
    args += [format_time(t) for t in times]
    args += [str(v) for v in pattern]
    time_count=time_definition_count()
    goto=encoded_goto()
    # Excel places a visual separator before the Goto block.
    body=','.join(args)
    if goto:
        body += ' ,' + ','.join(str(v) for v in goto)
    return f"{family}{time_count}("+body+f") // {p.name}"

def flash():
    # Noch nicht aus Excel hergeleitet; bewusst nur als vorlaeufige Datenbyte-Anzeige.
    pattern,_=packed_pattern()
    return len(pattern)+len(encoded_goto())

def refresh_all(): result.refresh(); timeline.refresh()
def ensure_values():
    while len(p.channel_defs)<p.channels:
        p.channel_defs.append(Channel())
    del p.channel_defs[p.channels:]
    for s in p.steps:
        s.values=(s.values+['']*p.channels)[:p.channels]

def set_channels(v):
    p.channels=integer(v,1,100,p.channels); ensure_values(); refresh_all()
def set_fade(v):
    p.fade=bool(v)
    if not p.fade:p.from_current=p.ease=False
    flags.refresh(); result.refresh(); timeline.refresh()
def visual_level(raw):
    """Normalize a pattern cell to 0..1 using the selected bits-per-value."""
    value=pattern_cell_value(raw)
    maximum=max(1,(1 << p.bits)-1)
    return max(0.0,min(1.0,value/maximum))


def rgba(hex_color, alpha):
    color=normalize_hex(hex_color)
    r,g,b=(int(color[i:i+2],16) for i in (1,3,5))
    return f'rgba({r},{g},{b},{alpha:.3f})'


def is_sequence_start(index):
    return index==0 or parse_goto_token(p.steps[index].goto)['start']


def rgb_group(channel_index):
    """Return (R,G,B) channel indexes only for complete WS2811 groups."""
    physical=(int(p.start)+channel_index)//3
    first=3*physical-int(p.start)
    indices=(first,first+1,first+2)
    if first<0 or indices[-1]>=p.channels:
        return None
    return indices


def rgb_at(group, step_index):
    step=p.steps[step_index]
    return tuple(round(255*visual_level(step.values[c] if c<len(step.values) else '')) for c in group)


def rgb_fill(channel_index, step_index):
    """Actual RGB mixture for each full group, with linear color interpolation for fades."""
    group=rgb_group(channel_index)
    if group is None:
        return None
    end=rgb_at(group,step_index)
    begin=(0,0,0) if is_sequence_start(step_index) else rgb_at(group,step_index-1)
    def rgb(c): return f'rgb({c[0]},{c[1]},{c[2]})'
    if p.fade:
        # Color is mixed per position, not derived from the Bezeichnung color.
        return f'linear-gradient(90deg,{rgb(begin)} 0%,{rgb(end)} 100%)'
    return rgb(end)


def pattern_visual_html(channel_index, step_index):
    """First browser renderer: Pattern=step, APattern=linear ramp,
    XPattern=linear ramp plus the symbolic 100→0 wedge at sequence starts.
    """
    if not p.graphic or channel_index>=len(p.channel_defs):
        return ''
    group=rgb_group(channel_index) if p.rgb_together and not p.hsv else None
    base=p.channel_defs[channel_index].background
    if group and channel_index != group[0]:
        return ''  # The shared graphic belongs to the first row only.
    if group:
        # One shared RGB preview across the three channel rows; values remain editable separately.
        current=max(visual_level(p.steps[step_index].values[c]) for c in group)
        previous=0.0 if is_sequence_start(step_index) else max(visual_level(p.steps[step_index-1].values[c]) for c in group)
        mixed=rgb_fill(channel_index,step_index)
        # White background is still rendered as white when RGB is (0,0,0), not skipped.
        main_bg=mixed
    else:
        if normalize_hex(base)=='#FFFFFF':
            return ''
        current=visual_level(p.steps[step_index].values[channel_index])
        previous=0.0
        if step_index>0 and not is_sequence_start(step_index):
            previous=visual_level(p.steps[step_index-1].values[channel_index])
        main_bg=rgba(base,.504 if p.fade else .378)
    # PatternT is a constant step. A/XPattern connect the previous programmed level to the current level.
    if not p.fade:
        y=100-current*100
        main=f'<div class="pattern-fill" style="background:{main_bg};opacity:{0.378 if group else 1};clip-path:polygon(0 {y:.2f}%,100% {y:.2f}%,100% 100%,0 100%)"></div>'
    else:
        y0=100-previous*100; y1=100-current*100
        main=f'<div class="pattern-fill" style="background:{main_bg};opacity:{0.504 if group else 1};clip-path:polygon(0 {y0:.2f}%,100% {y1:.2f}%,100% 100%,0 100%)"></div>'
    possible=''
    if p.from_current and is_sequence_start(step_index):
        possible=f'<div class="pattern-fill x-possible" style="background:{main_bg if group else rgba(base,.23)};opacity:{0.23 if group else 1};clip-path:polygon(0 0,100% 100%,0 100%)"></div>'
    return f'<div class="pattern-visual{" rgb-shared-visual" if group else ""}">{possible}{main}</div>'

def focus_cell_below(kind, row_index, col_index=None):
    """Move focus one visual row down after Enter; no-op at the bottom."""
    if kind=='goto':
        # Goto is directly above the first designation/channel row: focus its designation input.
        ui.run_javascript("setTimeout(() => { const el=document.querySelector('[data-designation=\"0\"] input'); if(el){el.focus();el.select();}}, 0)")
    elif kind=='value' and col_index is not None:
        nxt=row_index+1
        ui.run_javascript(f"setTimeout(() => {{ const el=document.querySelector('[data-cell=\\\"{nxt}-{col_index}\\\"] input'); if(el){{el.focus();el.select();}}}}, 0)")

def set_goto(label):
    p.goto_mode=GOTOS[label]
    if p.goto_mode not in {GotoActivation.BUTTONS,GotoActivation.ONE_TIME,GotoActivation.BINARY}:p.ignore_zero=False
    goto_panel.refresh(); timeline.refresh(); result.refresh()
def set_step(si,ch,v):
    ensure_values(); p.steps[si].values[ch]=str(v if v is not None else '').strip(); result.refresh()

# ui.add_head_html('''<style>  # v1.00 (entfallen: CSS steht in _CSS, build() setzt es)
_CSS = '''<style>
:root{--blue:#1976c9;--line:#b3b6ba;--pale:#dfe7f1}body{background:#f7f8fa;color:#17191c}.q-page{padding:12px 14px 22px}.title{font-size:20px;font-weight:800;margin:0 0 7px 4px}.top{display:grid;grid-template-columns:1.18fr .83fr 1fr 1fr;gap:12px;width:100%;align-items:stretch}.cardx{border:1px solid #8c9094;border-radius:9px;background:white;box-shadow:0 2px 5px #0002;padding:8px 12px 7px;height:248px;min-height:248px;max-height:248px;overflow:hidden;position:relative}.heading{font-size:17px;font-weight:750;line-height:1;margin:0 0 4px}.subhead{font-size:17px;font-weight:750;line-height:1;margin:12px 0 5px}.subhead.tight{margin-top:7px}.subhead.gap-before{margin-top:16px}.cardx .q-field__native,.cardx .q-field__input{font-size:16px}.cardx .q-field--dense .q-field__control,.cardx .q-field--dense .q-field__marginal{height:36px;min-height:36px}.cardx .q-field--dense .q-field__label{font-size:13px;top:7px}.cardx .q-field--dense.q-field--float .q-field__label{transform:translateY(-36%) scale(.82)}.cardx .q-field__native,.cardx .q-field__input{padding-top:10px!important;padding-bottom:0!important;line-height:20px!important}.cardx .q-field__append,.cardx .q-field__prepend{height:36px;align-items:center}.field{margin-bottom:5px}.flags{gap:0!important}.flag{min-height:25px;margin:-2px 0}.flag .q-checkbox__label{font-size:14px;line-height:1.05}.child{margin-left:25px}.child .q-checkbox__label{font-size:13px}.dim{opacity:.45}.cardx .q-checkbox__inner{font-size:32px;min-width:32px;width:32px;height:32px}.cardx .q-checkbox{height:27px;min-height:27px}.cardx .q-field{padding-bottom:0;margin-bottom:2px}.cardx .q-field__bottom{display:none}.cardx .q-field--dense .q-field__control-container{padding-top:0}.buildtag{font-size:11px;color:#79828d;margin-left:5px;margin-top:-6px;margin-bottom:5px}.headerbar{width:100%;display:flex;align-items:center;justify-content:space-between;margin:0 0 7px}.headerbar .title{margin:0}.controlbar{display:flex;justify-content:flex-end;margin:0}.controlbar .q-btn{font-size:13px;color:#52606d}.section-gap{margin-top:13px!important}.duration-cell{min-height:25px!important;height:25px!important}.duration-invalid{background:#ffe0e0!important;box-shadow:inset 0 0 0 1px #d64545}.duration-invalid .q-field__native{color:#9b1c1c!important}.duration-note{grid-column:3 / span 18;min-height:24px!important;height:24px!important;justify-content:flex-start!important;color:#4e5660;font-size:12px;padding-left:5px!important}.note-spacer{grid-column:span 2;min-height:24px!important;height:24px!important;border-bottom:1px solid var(--line)}.goto-label,.goto-space{min-height:72px!important;height:72px!important}.goto-space{background:#fff;position:relative;cursor:context-menu;padding:0!important;overflow:visible}.goto-space:hover{background:#f7fbff}.goto-raw{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:700;color:#245b85;font-size:13px;pointer-events:none}.goto-editor{position:absolute;inset:2px;opacity:0;z-index:3;width:calc(100% - 4px);height:calc(100% - 4px)}.goto-editor:focus-within{opacity:1;background:#fff}.goto-editor .q-field__control,.goto-editor .q-field__control-container{height:100%!important;min-height:100%!important;display:flex!important;align-items:center!important;justify-content:center!important;padding:0!important}.goto-editor .q-field__native,.goto-editor .q-field__input{height:100%!important;min-height:100%!important;text-align:center!important;line-height:68px!important;padding:0!important;font-weight:700;color:#245b85!important;-webkit-text-fill-color:#245b85!important}.goto-vis{position:absolute;inset:1px 0;display:grid;grid-template-rows:23px 24px 23px;align-items:center;text-align:center;pointer-events:none;font-size:12px}.goto-top{white-space:nowrap;color:#174f7d;align-self:end}.ground-mark{font-size:15px;color:#52606d}.seq-dot{font-size:15px}.seq-nr{font-weight:700}.goto-line{border-top:1px solid #aeb9c4;position:relative;height:20px;line-height:1;margin-top:10px}.play-mark{color:#1976c9;font-size:17px;position:relative;top:-9px;display:inline-block;line-height:16px}.stop-mark{color:#39434c;font-size:17px;position:relative;top:-9px;margin-left:3px;display:inline-block;line-height:16px}.goto-bottom{white-space:nowrap;color:#d64545;align-self:start;position:relative;top:-4px}.target-dot{font-size:18px;color:#d64545}.target-nr{font-weight:700;color:#d64545}.jump-mark{font-weight:700;margin-left:3px;color:#d64545;font-size:14px;line-height:1;display:inline-block;position:relative;top:7px}.goto-space{z-index:1}.goto-vis{z-index:2}.data-cell{min-height:25px!important;height:25px!important}.channel-head{min-height:31px!important;height:31px!important}.timelinebox .q-field--dense .q-field__control,.timelinebox .q-field--dense .q-field__marginal{height:24px;min-height:24px}.timelinebox .q-field__native,.timelinebox .q-field__input{font-size:12px;padding:0 2px!important;line-height:22px!important}.timelinebox .q-field__bottom{display:none}.designation-cell{padding:0 3px!important;gap:3px;justify-content:stretch!important}.designation-input{flex:1;min-width:0}.designation-input .q-field__native,.designation-input .q-field__input{font-weight:inherit!important;color:var(--designation-fg)!important;-webkit-text-fill-color:var(--designation-fg)!important;opacity:1!important}.pattern-data-cell{position:relative;padding:0!important;overflow:hidden}.pattern-data-cell.rgb-shared-anchor{overflow:visible!important;z-index:2}.pattern-data-cell.rgb-shared-member{overflow:visible!important;z-index:3;background:transparent!important}.pattern-visual.rgb-shared-visual{height:300%!important;bottom:auto!important;right:-1px!important;z-index:1;pointer-events:none}.rgb-shared-anchor .q-field,.rgb-shared-member .q-field{z-index:4!important}.pattern-visual{position:absolute;inset:0;z-index:0;pointer-events:none}.pattern-fill{position:absolute;inset:0}.pattern-data-cell .q-field{position:relative;z-index:2;width:100%;height:100%}.pattern-data-cell .q-field__native,.pattern-data-cell .q-field__input{text-align:center!important;color:#20252a!important;-webkit-text-fill-color:#20252a!important;font-weight:600}.color-dot{min-width:20px!important;width:20px!important;height:20px!important;border:1px solid #7d8790;border-radius:4px;padding:0!important}.result{width:94%;margin:18px auto 0}.resultbar{display:grid;grid-template-columns:235px 1fr auto;border:1px solid var(--line);background:white;align-items:center}.resultlabel{background:var(--pale);font-size:21px;font-weight:750;text-align:center;padding:5px;border-right:1px solid var(--line)}.code{font-family:Consolas,monospace;font-size:14px;font-weight:650;padding:4px 10px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.flash{font-size:13px;color:#46505a;padding-left:245px}.timeline-tools{height:29px;min-width:1500px;padding-left:312px;background:#fff}.timeline-tools .q-btn{min-height:25px!important;height:25px!important}.timelinebox{width:94%;margin:16px auto 0;overflow-x:auto;border:1px solid var(--line);background:white}.grid{display:grid;position:relative;min-width:1500px;grid-template-columns:82px 230px repeat(18,66px)}.cell{min-height:34px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:center;padding:2px 4px}.head{background:var(--blue);color:white;font-weight:750;font-size:14px}.rowlabel{background:var(--pale);font-weight:750;font-size:14px;justify-content:flex-end;padding-right:12px}.note{width:94%;margin:3px auto 12px;padding-left:245px;color:#4e5660;font-size:13px}.q-expansion-item{border:1px solid var(--line);background:white;margin-top:8px}@media(max-width:1400px){.top{grid-template-columns:1fr 1fr}.cardx{min-height:0}}@media(max-width:760px){.top{grid-template-columns:1fr}.result,.timelinebox,.note{width:100%}}
</style>'''

pattern_expanded = {'value': False}

@ui.refreshable
def result():
    with ui.column().classes('result gap-0'):
        expansion = ui.expansion(
            'Erzeugtes MobaLedLib Pattern',
            icon='code',
            value=pattern_expanded['value'],
            on_value_change=lambda e: pattern_expanded.__setitem__('value', bool(e.value)),
        ).classes('w-full')
        issues=duration_issues()
        if issues:
            ui.label(f'⚠ {len(issues)} Zeitfehler: Bitte rot markierte Felder korrigieren.').classes('text-red-8 text-sm px-2')
        with expansion:
            with ui.row().classes('w-full items-center no-wrap'):
                ui.code(result_text()).classes('grow text-sm')
                ui.button(icon='content_copy',on_click=lambda:ui.run_javascript(f'navigator.clipboard.writeText({result_text()!r})')).props('flat dense' + (' disable' if issues else '')).tooltip('Ergebnis kopieren' if not issues else 'Zeitfehler zuerst korrigieren')
        ui.label(f'Datenbytes (vorläufig): {flash()}').classes('flash').style('padding-left: 10px; margin-top: 3px')

@ui.refreshable
def flags():
    ui.checkbox('Weicher Übergang',value=p.fade,on_change=lambda e:set_fade(e.value)).classes('flag')
    state='flag child'+('' if p.fade else ' dim')
    ui.checkbox('Vom aktuellen Wert beginnen',value=p.from_current,on_change=lambda e:(setattr(p,'from_current',bool(e.value)),result.refresh(),timeline.refresh())).props('disable' if not p.fade else '').classes(state)
    ui.checkbox('Sanft beschleunigen und abbremsen',value=p.ease,on_change=lambda e:(setattr(p,'ease',bool(e.value)),result.refresh())).props('disable' if not p.fade else '').classes(state).tooltip('Beginnt langsam, wird in der Mitte schneller und läuft am Ende weich aus.')
    ui.checkbox('¼ Geschwindigkeit',value=p.slow,on_change=lambda e:(setattr(p,'slow',bool(e.value)),result.refresh())).classes('flag')
    ui.checkbox('Schaltzustand umkehren',value=p.invert,on_change=lambda e:(setattr(p,'invert',bool(e.value)),result.refresh())).classes('flag').tooltip('Kehrt die Wirkung des Steuereingangs um: Aus wird zu Ein und Ein wird zu Aus.')
    ui.checkbox('Abschaltung blockieren',value=p.no_off,on_change=lambda e:(setattr(p,'no_off',bool(e.value)),result.refresh())).classes('flag')

@ui.refreshable
def goto_panel():
    label=next(k for k,v in GOTOS.items() if v==p.goto_mode)
    ui.select(list(GOTOS),value=label,label='Startpunkte aktivieren',on_change=lambda e:set_goto(e.value)).props('outlined dense').classes('w-full field').tooltip(GOTO_HELP[label])
    allow=p.goto_mode in {GotoActivation.BUTTONS,GotoActivation.ONE_TIME,GotoActivation.BINARY}
    ui.checkbox('Startpunkt 0 ignorieren',value=p.ignore_zero,on_change=lambda e:(setattr(p,'ignore_zero',bool(e.value)),result.refresh())).props('disable' if not allow else '').classes('flag').tooltip('Nur für Taster, Einmal-Taster und Schalter.')
    if p.goto_mode in {GotoActivation.RANDOM_TIME,GotoActivation.RANDOM_COUNT,GotoActivation.RANDOM_PINGPONG}:
        ui.label('Schaltzeiten').classes('subhead gap-before')
        ui.label('Für Zufallssprung, Zufallstakt und Zufallstakt-Pendel').classes('text-xs text-grey-7 -mt-1 mb-1')
        ui.number('Minimale Zeit (ms)',value=p.min_time,min=0,on_change=lambda e:setattr(p,'min_time',integer(e.value,0,1020000,5000))).props('outlined dense').classes('w-full field')
        ui.number('Maximale Zeit (ms)',value=p.max_time,min=0,on_change=lambda e:setattr(p,'max_time',integer(e.value,0,1020000,120000))).props('outlined dense').classes('w-full field')

def goto_connector_html(step_count):
    """Orthogonal red return paths with rounded 8px corner, Rams-style."""
    if p.goto_mode==GotoActivation.NONE or not p.graphic or step_count<=0:
        return ''
    target_map={number:column for number,column in jump_targets()}
    cell_w=66
    y=111
    pieces=[]
    level=0
    for src,step in enumerate(p.steps[:step_count]):
        jump=parse_goto_token(step.goto)['jump']
        if jump is None or jump not in target_map:
            continue
        dst=target_map[jump]
        x_src=src*cell_w + cell_w/2
        x_dst=dst*cell_w + cell_w/2
        left=min(x_src,x_dst)
        width=max(10,abs(x_src-x_dst))
        top=y + 4 + (level%3)*7
        level+=1
        direction='backward' if dst<src else 'forward'
        pieces.append(f'<div class="goto-connector {direction}" style="left:{left}px;top:{top}px;width:{width}px"></div>')
        if direction=='backward':
            pieces.append(f'<div class="goto-arrow backward" style="left:{x_dst-7}px;top:{top+18}px"></div>')
        else:
            pieces.append(f'<div class="goto-arrow forward" style="left:{x_dst}px;top:{top+18}px"></div>')
    return '<div class="goto-connectors">'+''.join(pieces)+'</div>' if pieces else ''


def insert_column(position):
    """Insert a new, genuinely blank timeline column without discarding any data."""
    if not (0 <= position <= len(p.steps)):
        return
    editor_history.checkpoint(editor_snapshot())
    p.steps.insert(position, Step(values=[''] * p.channels))
    history_controls.refresh()
    timeline.refresh()
    result.refresh()


def restore_snapshot(snapshot):
    # Preserve the shared Pattern object referenced by all existing UI callbacks.
    p.__dict__.clear()
    p.__dict__.update(deepcopy(snapshot.pattern.__dict__))
    timeline.refresh(); result.refresh(); history_controls.refresh()


def undo_edit():
    previous=editor_history.undo(editor_snapshot())
    if previous is not None:
        restore_snapshot(previous)


def redo_edit():
    next_state=editor_history.redo(editor_snapshot())
    if next_state is not None:
        restore_snapshot(next_state)


@ui.refreshable
def history_controls():
    with ui.row().classes('items-center gap-1'):
        ui.button(icon='undo',on_click=undo_edit).props('flat dense round' + ('' if editor_history.undo_stack else ' disable')).tooltip('Letzte Spaltenoperation rückgängig')
        ui.button(icon='redo',on_click=redo_edit).props('flat dense round' + ('' if editor_history.redo_stack else ' disable')).tooltip('Spaltenoperation wiederholen')


async def confirm_delete_column(index):
    if len(p.steps)<=1:
        ui.notify('Mindestens eine Timeline-Spalte muss erhalten bleiben.',type='warning')
        return
    impact=inspect_delete(p.steps,index,parse_goto_token)
    warnings=[]
    if impact.has_start:
        warnings.append('Die Spalte enthält einen Sequenzstart.')
    if impact.has_end:
        warnings.append('Die Spalte enthält ein Sequenzende.')
    if impact.has_position:
        warnings.append(f'Die Spalte enthält ein Sprungziel. {impact.incoming_jumps} andere Sprünge verweisen darauf.')
    if warnings:
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label(f'Spalte {index+1} löschen?').classes('text-lg font-bold')
            for warning in warnings:
                ui.label(warning)
            ui.label('Sprünge zu einem gelöschten Ziel werden entfernt. Andere Sprünge behalten ihr Ziel.')
            with ui.row().classes('justify-end w-full'):
                ui.button('Abbrechen',on_click=lambda:dialog.submit(False)).props('flat no-caps')
                ui.button('Spalte löschen',on_click=lambda:dialog.submit(True)).props('color=negative no-caps')
        if not await dialog:
            return
    editor_history.checkpoint(editor_snapshot())
    p.steps=delete_step(p.steps,index,parse_goto_token,goto_token,lambda:Step(values=['']*p.channels),append_blank=False)
    timeline.refresh(); result.refresh(); history_controls.refresh()


def column_context_menu(index):
    with ui.context_menu():
        with ui.menu_item(on_click=lambda i=index:insert_column(i)):
            menu_row('Spalte davor einfügen','+')
        with ui.menu_item(on_click=lambda i=index:insert_column(i+1)):
            menu_row('Spalte danach einfügen','+')
        ui.separator()
        with ui.menu_item(on_click=lambda i=index:confirm_delete_column(i)):
            menu_row('Spalte löschen','−')


@ui.refreshable
def timeline():
    with ui.element('div').classes('timelinebox'):
        # Compact editing toolbar aligned with the first duration input (82 + 230 px).
        with ui.row().classes('timeline-tools items-center gap-1').style(f'min-width:{312+66*len(p.steps)}px;border-top:1px solid var(--line)'):
            history_controls()
        with ui.element('div').classes('grid').style(f'min-width:{312+66*len(p.steps)}px;grid-template-columns:82px 230px repeat({len(p.steps)},66px)'):
            ui.label('Dauer (ms)').classes('cell rowlabel duration-cell').style('grid-column:span 2')
            durations=effective_durations()
            issues_by_col={issue.column:issue.message for issue in duration_issues()}
            for i,s in enumerate(p.steps):
                inherited = durations[i] if i < len(durations) and not str(s.duration or '').strip() else None
                placeholder = str(inherited) if inherited is not None else ''
                field = ui.input(value=str(s.duration),placeholder=placeholder,on_change=lambda e,j=i:(setattr(p.steps[j],'duration',str(e.value or '').strip()),result.refresh())).props('dense borderless').classes('cell duration-cell' + (' duration-invalid' if i in issues_by_col else ''))
                if inherited is not None:
                    field.style('--q-field-placeholder-color:#9aa3ab;color:#9aa3ab').props('input-class=text-grey-5')
                field.on('blur', lambda e: timeline.refresh())
                field.tooltip(issues_by_col.get(i, 'Zeit in ms oder z. B. 1 Sec / 1 Sek. Leere Folgefelder wiederholen den Rhythmus.'))
            ui.element('div').classes('note-spacer')
            ui.label('Ein einmalig eingegebener Ablauf setzt sich automatisch im selben Rhythmus fort. Das spart Eingabearbeit und Flash-Speicher bei wiederkehrenden Takten.').classes('cell duration-note').style(f'grid-column:3 / span {len(p.steps)}')
            if p.goto_mode!=GotoActivation.NONE:
                ui.label('Startpunkte').classes('cell rowlabel goto-label').style('grid-column:span 2')
                for i,s in enumerate(p.steps):
                    with ui.element('div').classes('cell goto-space') as goto_cell:
                        ui.html(goto_visual_html(i) if p.graphic else f'<div class="goto-raw">{s.goto or ""}</div>',sanitize=False)
                        goto_input=ui.input(value=s.goto).props('dense borderless').classes('goto-editor')
                        def store_goto(j=i, field=goto_input):
                            p.steps[j].goto=str(field.value or '').strip().upper()
                            result.refresh()
                        def commit_goto_enter(e=None, j=i, field=goto_input):
                            store_goto(j, field)
                            timeline.refresh()
                        # IMPORTANT: a right-click opens the context menu by blurring the invisible expert input.
                        # Rebuilding the timeline on blur would destroy the menu immediately. Therefore blur only
                        # stores the value; Enter performs the visual rebuild. Context-menu actions rebuild as usual.
                        goto_input.on('keydown.enter', commit_goto_enter)
                        goto_input.on('keydown.tab', commit_goto_enter)
                        goto_input.on('blur', lambda e,j=i,field=goto_input: store_goto(j,field))
                        goto_input.on('keydown.enter', lambda e,j=i: focus_cell_below('goto', j))
                        with goto_cell:
                            goto_context_menu(i)
            ui.label('Kanal-Nr.').classes('cell head channel-head');ui.label('Bezeichnung').classes('cell head channel-head')
            for i in range(len(p.steps)):
                with ui.element('div').classes('cell head channel-head').style('cursor:context-menu') as column_header:
                    ui.label(str(i+1))
                    with column_header:
                        column_context_menu(i)
            for ch in range(p.channels):
                ui.label(str(ch+1)).classes('cell data-cell')
                hint=('H','S','V')[ch] if p.hsv and ch<3 else ''
                channel=p.channel_defs[ch]
                with ui.row().classes('cell data-cell designation-cell').style(f'background:{channel.background};color:{channel.foreground};--designation-fg:{channel.foreground};font-weight:{"700" if channel.bold else "400"}'):
                    name_input=ui.input(value=channel.name,placeholder=hint,on_change=lambda e,c=ch:setattr(p.channel_defs[c],'name',str(e.value or ''))).props(f'dense borderless data-designation={ch}').classes('designation-input')
                    name_input.on('keydown.enter', lambda e,c=ch: ui.run_javascript(f"setTimeout(() => {{ const el=document.querySelector('[data-designation=\"{c+1}\"] input'); if(el){{el.focus();el.select();}}}}, 0)"))
                    with ui.context_menu():
                        with ui.menu_item(on_click=lambda c=ch:choose_channel_color(c)):
                            menu_row('Farbe setzen','')
                        with ui.menu_item(on_click=lambda c=ch:remove_channel_color(c)):
                            menu_row('Farbe entfernen','')
                for i,s in enumerate(p.steps):
                    v=s.values[ch] if ch<len(s.values) else ''
                    group=rgb_group(ch) if p.rgb_together and not p.hsv else None
                    group_class=(' rgb-shared-anchor' if ch==group[0] else ' rgb-shared-member') if group else ''
                    with ui.element('div').classes('cell data-cell pattern-data-cell'+group_class):
                        visual=pattern_visual_html(ch,i)
                        if visual:
                            ui.html(visual,sanitize=False)
                        value_input=ui.input(value=str(v),on_change=lambda e,si=i,c=ch:set_step(si,c,e.value)).props(f'dense borderless data-cell={ch}-{i}')
                        # Never rebuild while typing: the old handler destroyed the focused input after every digit.
                        # Update the visualization only after leaving the field, or on Enter.
                        value_input.on('blur', lambda e: timeline.refresh())
                        value_input.on('keydown.enter', lambda e: timeline.refresh())
                        value_input.on('keydown.enter', lambda e,r=ch,c=i: focus_cell_below('value',r,c))


top_hidden = {'value': False}

def set_top_hidden(hidden: bool):
    top_hidden['value'] = hidden
    ui.run_javascript("document.getElementById('topcards').style.display = %s;" % ("'none'" if hidden else "'grid'"))
    control_bar.refresh()

@ui.refreshable
def control_bar():
    text = 'Einstellungen einblenden' if top_hidden['value'] else 'Einstellungen ausblenden'
    icon = 'visibility' if top_hidden['value'] else 'visibility_off'
    with ui.row().classes('controlbar'):
        ui.button(text, icon=icon, on_click=lambda: set_top_hidden(not top_hidden['value'])).props('flat dense no-caps')

def build():  # v1.00
    """Oberflaeche des Editors auf der aktuellen Seite aufbauen (vorher beim Import; Aufruf aus web_timeline2, Seite /timeline2)"""  # v1.00
    ui.add_head_html(_CSS)  # v1.00
    global p, editor_history  # v1.00
    p = Pattern()  # v1.00: jede neu geladene Seite beginnt mit dem Vorgabe-Muster, passend zu den Vorgaben der Eingabefelder unten
    p.steps = [Step(values=['', '', '']) for _ in range(18)]  # v1.00
    p.channel_defs = [Channel() for _ in range(3)]  # v1.00
    editor_history = History(limit=50)  # v1.00
    pattern_expanded['value'] = False  # v1.00
    top_hidden['value'] = False  # v1.00
    with ui.row().classes('headerbar'):
        with ui.row().classes('items-center gap-2'):
            ui.label('Timeline-Editor').classes('title')
            ui.label('v0.37 Beta').style('font-size:13px;font-weight:400;color:#65717d')
        control_bar()
    with ui.element('div').classes('top').props('id=topcards'):
        with ui.element('section').classes('cardx'):
            ui.label('Bezeichnung').classes('heading')
            ui.input('Makroname',value=p.name,on_change=lambda e:(setattr(p,'name',e.value or ''),result.refresh())).props('outlined dense').classes('w-full field')
            ui.html('RGB-LED <span style="font-weight:400">(WS2811 oder WS2812)</span>').classes('heading section-gap')
            with ui.row().classes('w-full gap-2 no-wrap'):
                ui.select(list(START),value='Rot',label='Start-Kanal',on_change=lambda e:(setattr(p,'start',START[e.value]),result.refresh())).props('outlined dense').classes('w-1/2')
                ui.number('Ausgabekanäle',value=3,min=1,max=100,on_change=lambda e:set_channels(e.value)).props('outlined dense').classes('w-1/2').tooltip('Anzahl der benötigten Ausgabekanäle. Jeweils drei pro WS2811/WS2812; 1 bis 100 zulässig.')
            ui.label('Darstellung').classes('heading section-gap')
            with ui.row().classes('w-full gap-2 no-wrap'):
                ui.select(['Ein','Aus'],value='Ein',label='Grafische Anzeige',on_change=lambda e:(setattr(p,'graphic',e.value=='Ein'),timeline.refresh())).props('outlined dense').classes('w-1/2')
                ui.select(['separat','gemeinsam'],value='separat',label='RGB-Kanäle darstellen',on_change=lambda e:(setattr(p,'rgb_together',e.value=='gemeinsam'),timeline.refresh())).props('outlined dense').classes('w-1/2')
        with ui.element('section').classes('cardx'):
            ui.label('Helligkeit').classes('heading')
            ui.select(list(LEVELS),value='256',label='Helligkeitswerte',on_change=lambda e:(setattr(p,'bits',LEVELS[e.value]),result.refresh(),timeline.refresh())).props('outlined dense').classes('w-full field').tooltip('Mehr Stufen ermöglichen feinere Übergänge, benötigen aber mehr Speicher. 2 = Ein/Aus; 4 = 25-%-Schritte; 256 = maximale Feinheit.')
            for label,attr,val in [('Minimale Helligkeit','minimum',0),('Maximale Helligkeit','maximum',128),('Helligkeit inaktiv','inactive',0)]:
                ui.number(label,value=val,min=0,max=255,on_change=lambda e,a=attr,d=val:(setattr(p,a,integer(e.value,0,255,d)),result.refresh())).props('outlined dense').classes('w-full field')
            ui.select(['Aus','Ein'],value='Aus',label='HSV-Werte statt RGB-Werte verwenden',on_change=lambda e:(setattr(p,'hsv',e.value=='Ein'),refresh_all())).props('outlined dense').classes('w-full field').tooltip('Profioption: Die drei Kanäle stehen für H, S und V, jeweils 0 bis 255.')
        with ui.element('section').classes('cardx'):
            ui.html('Art des Ablaufs <span style="font-weight:400">(Mode)</span>').classes('heading')
            ui.select(list(MODES),value='Ein/Aus',label='Wiedergabemodus',on_change=lambda e:(setattr(p,'mode',MODES[e.value]),result.refresh())).props('outlined dense').classes('w-full field')
            ui.html('Steuerung des Ablaufs <span style="font-weight:400">(Flags)</span>').classes('heading section-gap')
            with ui.column().classes('flags w-full'):flags()
        with ui.element('section').classes('cardx'):
            ui.html('Startpunkte im Ablauf <span style="font-weight:400">(Goto)</span>').classes('heading')
            goto_panel()
    result();timeline()
# ui.run(title='MobaLedLib Studio – Timeline-Editor v37',port=8116,reload=False)  # v1.00 (entfallen: die Seite /timeline2 meldet web_timeline2 an)
