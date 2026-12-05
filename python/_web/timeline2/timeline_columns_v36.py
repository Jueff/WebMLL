# Datei-Version: 1.00 (2026-12-05) - timeline_columns_v36.py
# ----------------------------------------------------------------------------------------------
# Name:           timeline_columns_v36.py
# Path:           _web/timeline2/timeline_columns_v36.py
# Version:        1.00
# Last Update:    2026-12-05
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-05  Aus der neuen Implementierung des Timeline Editors (TimelineEditor_v37_komplett.zip) unveraendert uebernommen (Reiter Timeline Editor2)
# ----------------------------------------------------------------------------------------------
"""Pure, testable column deletion and Goto target reconciliation."""
from dataclasses import dataclass
from typing import Any, Callable

@dataclass
class DeleteImpact:
    index: int
    has_start: bool
    has_end: bool
    has_position: bool
    incoming_jumps: int


def inspect_delete(steps: list[Any], index: int, parse: Callable) -> DeleteImpact:
    if not 0 <= index < len(steps):
        raise IndexError(index)
    target_columns=[i for i,s in enumerate(steps) if parse(s.goto)['position']]
    refs=[(i,parse(s.goto)['jump']) for i,s in enumerate(steps)]
    refs=[(i,target_columns[n-1]) for i,n in refs if n is not None and 1 <= n <= len(target_columns)]
    state=parse(steps[index].goto)
    return DeleteImpact(index,state['start'],state['end'],state['position'],sum(i!=index and target==index for i,target in refs))


def delete_step(steps: list[Any], index: int, parse: Callable, serialize: Callable, new_step: Callable, append_blank: bool = True) -> list[Any]:
    """Remove one step, preserving surviving jump destinations by stable step ID.

    The caller must checkpoint before invoking. Jumps to a deleted target are removed.
    An optional blank replacement preserves compatibility with the 18-column prototype.
    """
    if not 0 <= index < len(steps):
        raise IndexError(index)
    target_steps=[s for s in steps if parse(s.goto)['position']]
    jump_destinations={s.step_id: target_steps[n-1].step_id for s in steps
                       if (n:=parse(s.goto)['jump']) is not None and 1<=n<=len(target_steps)}
    surviving=[s for i,s in enumerate(steps) if i!=index]
    new_targets=[s.step_id for s in surviving if parse(s.goto)['position']]
    for step in surviving:
        state=parse(step.goto)
        if state['jump'] is None:
            continue
        destination=jump_destinations.get(step.step_id)
        state['jump']=new_targets.index(destination)+1 if destination in new_targets else None
        step.goto=serialize(**state)
    if append_blank:
        surviving.append(new_step())
    return surviving
