# Datei-Version: 1.00 (2026-12-05) - test_timeline2.py
# ----------------------------------------------------------------------------------------------
# Name:           test_timeline2.py
# Path:           test_timeline2.py
# Version:        1.00
# Last Update:    2026-12-05
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-05  Neu: Regressionstest der neuen Implementierung des Timeline Editors (timeline_regression_v37.py aus TimelineEditor_v37_komplett.zip),
#                     angepasst an den Ort _web/timeline2. Zeilen mit '# v1.00'
# ----------------------------------------------------------------------------------------------
"""Regression tests for the Timeline Editor core, no NiceGUI installation required.
Run with: py test_timeline2.py  (im Ordner python)
"""
import ast
import re
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
import sys  # v1.00

sys.path.insert(0, str(Path(__file__).resolve().parent))  # v1.00: Paket _web auch bei Aufruf aus einem anderen Ordner
# from timeline_columns_v36 import delete_step, inspect_delete  # v1.00 (entfallen)
from _web.timeline2.timeline_columns_v36 import delete_step, inspect_delete  # v1.00
# from timeline_history_v32 import History, EditorSnapshot  # v1.00 (entfallen)
from _web.timeline2.timeline_history_v32 import History, EditorSnapshot  # v1.00
# from timeline_validation_v33 import validate_times  # v1.00 (entfallen)
from _web.timeline2.timeline_validation_v33 import validate_times  # v1.00

ROOT = Path(__file__).resolve().parent
# SOURCE = ROOT / 'pattern_timeline_editor_gui_v37.py'  # v1.00 (entfallen)
SOURCE = ROOT / '_web' / 'timeline2' / 'pattern_timeline_editor_gui_v37.py'  # v1.00


def core_functions():
    tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
    names = {'parse_duration', 'pattern_cell_value', 'used_step_count',
             'packed_pattern', 'metadata_byte', 'parse_goto_token', 'goto_token',
             'goto_value', 'explicit_duration_pattern', 'effective_durations'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    scope = {'re': re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), 'exec'), scope)
    return scope


@dataclass
class Step:
    step_id: str
    goto: str = ''
    duration: str = ''
    values: list[str] = field(default_factory=list)


def check():
    c = core_functions()
    p = SimpleNamespace(bits=8, channels=3, start=0, steps=[])
    c['p'] = p
    # All eight original Excel bit-packing reference vectors.
    reference = {
        1: ([15], 64), 2: ([249, 0], 132), 3: ([209, 8, 0], 200),
        4: ([33, 67, 0], 12), 5: ([65, 12, 2, 0], 80),
        6: ([129, 48, 16, 0, 0], 148),
        7: ([1, 193, 128, 0, 0, 0], 216),
        8: ([1, 2, 3, 4, 0, 0], 28),
    }
    for bits, (bytes_expected, meta_expected) in reference.items():
        p.bits = bits
        p.steps = [Step('a', values=['1', '2', '3']), Step('b', values=['4', '0', '0'])]
        packed, free = c['packed_pattern']()
        assert packed == bytes_expected, (bits, packed)
        assert c['metadata_byte'](free) == meta_expected, bits
    # Goto examples including implicit start 0 and combined markers.
    for token, position, expected in [
        ('S', 0, 0), ('SE', 0, 63), ('SP', 0, 64), ('SPE', 0, 127),
        ('SE', 1, 191), ('SP', 1, 192), ('SPE', 1, 255),
        ('SG1', 1, 129), ('SG2', 2, 130), ('G3', 4, 3),
    ]:
        assert c['goto_value'](token, position) == expected, (token, position)
    # Time normalization, explicit definitions, cyclic gray display and gap detection.
    for raw in ['1000', '1 Sec', '1Sec', '1 sek', '1Sek']:
        assert c['parse_duration'](raw) == 1000
    p.steps = [Step(str(i), values=['1', '', '']) for i in range(7)]
    for i, value in enumerate(['1000', '2000', '500']):
        p.steps[i].duration = value
    assert c['explicit_duration_pattern']() == [1000, 2000, 500]
    assert c['effective_durations']() == [1000, 2000, 500, 1000, 2000, 500, 1000]
    p.steps[1].duration = ''
    assert [x.column for x in validate_times([s.duration for s in p.steps], 7, c['parse_duration'])] == [1]
    # Insert before a Goto target: target stays the same physical step.
    p.steps = [Step('a', 'P'), Step('b', ''), Step('c', 'P'), Step('d', 'G2')]
    p.steps.insert(1, Step('new'))
    assert p.steps[3].step_id == 'c'
    assert c['goto_value'](p.steps[4].goto, 4) == 2
    # Delete first P: surviving second P becomes G1, never points to another step.
    p.steps = [Step('a', 'P'), Step('b', 'P'), Step('c', 'G2')]
    after = delete_step(deepcopy(p.steps), 0, c['parse_goto_token'], c['goto_token'], lambda: Step('blank'), append_blank=False)
    assert [s.goto for s in after] == ['P', 'G1']
    assert inspect_delete(p.steps, 1, c['parse_goto_token']).incoming_jumps == 1
    after = delete_step(deepcopy(p.steps), 1, c['parse_goto_token'], c['goto_token'], lambda: Step('blank'), append_blank=False)
    assert [s.goto for s in after] == ['P', '']
    # Undo/redo returns independent copies, not live mutable references.
    history = History()
    history.checkpoint(EditorSnapshot(deepcopy(p.steps)))
    p.steps.pop()
    original = history.undo(EditorSnapshot(deepcopy(p.steps)))
    assert len(original.pattern) == 3
    repeated = history.redo(original)
    assert len(repeated.pattern) == 2
    return len(reference), 10


if __name__ == '__main__':
    pack, goto = check()
    print(f'OK: {pack} Bit-Packing-Referenzen, {goto} Goto-Fälle, Zeiten, Spalten und Undo/Redo')
