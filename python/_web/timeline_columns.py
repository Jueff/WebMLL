# Datei-Version: 1.00 (2026-12-04) - timeline_columns.py
# Name: timeline_columns.py
# Path: _web/timeline_columns.py
# Version: 1.00
# Last Update: 2026-12-04
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-04 moosbewohner: Bereitgestellten Timeline-Editor v0.37 in WebMLL integriert.
"""Pure, testable column deletion and Goto target reconciliation."""  # v1.00
from dataclasses import dataclass  # v1.00
from typing import Any, Callable  # v1.00

@dataclass  # v1.00
class DeleteImpact:  # v1.00
    index: int  # v1.00
    has_start: bool  # v1.00
    has_end: bool  # v1.00
    has_position: bool  # v1.00
    incoming_jumps: int  # v1.00


def inspect_delete(steps: list[Any], index: int, parse: Callable) -> DeleteImpact:  # v1.00
    if not 0 <= index < len(steps):  # v1.00
        raise IndexError(index)  # v1.00
    target_columns=[i for i,s in enumerate(steps) if parse(s.goto)['position']]  # v1.00
    refs=[(i,parse(s.goto)['jump']) for i,s in enumerate(steps)]  # v1.00
    refs=[(i,target_columns[n-1]) for i,n in refs if n is not None and 1 <= n <= len(target_columns)]  # v1.00
    state=parse(steps[index].goto)  # v1.00
    return DeleteImpact(index,state['start'],state['end'],state['position'],sum(i!=index and target==index for i,target in refs))  # v1.00


def delete_step(steps: list[Any], index: int, parse: Callable, serialize: Callable, new_step: Callable, append_blank: bool = True) -> list[Any]:  # v1.00
    """Remove one step, preserving surviving jump destinations by stable step ID.

    The caller must checkpoint before invoking. Jumps to a deleted target are removed.
    An optional blank replacement preserves compatibility with the 18-column prototype.
    """
    if not 0 <= index < len(steps):  # v1.00
        raise IndexError(index)  # v1.00
    target_steps=[s for s in steps if parse(s.goto)['position']]  # v1.00
    jump_destinations={s.step_id: target_steps[n-1].step_id for s in steps  # v1.00
                       if (n:=parse(s.goto)['jump']) is not None and 1<=n<=len(target_steps)}  # v1.00
    surviving=[s for i,s in enumerate(steps) if i!=index]  # v1.00
    new_targets=[s.step_id for s in surviving if parse(s.goto)['position']]  # v1.00
    for step in surviving:  # v1.00
        state=parse(step.goto)  # v1.00
        if state['jump'] is None:  # v1.00
            continue  # v1.00
        destination=jump_destinations.get(step.step_id)  # v1.00
        state['jump']=new_targets.index(destination)+1 if destination in new_targets else None  # v1.00
        step.goto=serialize(**state)  # v1.00
    if append_blank:  # v1.00
        surviving.append(new_step())  # v1.00
    return surviving  # v1.00
