# Datei-Version: 1.00 (2026-12-04) - timeline_history.py
# Name: timeline_history.py
# Path: _web/timeline_history.py
# Version: 1.00
# Last Update: 2026-12-04
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-04 moosbewohner: Bereitgestellten Timeline-Editor v0.37 in WebMLL integriert.
"""v0.32 foundation: stable identities and undo/redo snapshots.

This module does not alter MobaLedLib's encoded Goto tokens.  Its target IDs
are an internal mapping for later column operations; no renumbering yet.
"""
from __future__ import annotations  # v1.00

from copy import deepcopy  # v1.00
from dataclasses import dataclass, field  # v1.00
from typing import Any  # v1.00
from uuid import uuid4  # v1.00


def new_id() -> str:  # v1.00
    return uuid4().hex  # v1.00


@dataclass  # v1.00
class TargetRef:  # v1.00
    target_id: str  # v1.00
    step_id: str  # v1.00


@dataclass  # v1.00
class EditorSnapshot:  # v1.00
    pattern: Any  # v1.00
    target_refs: list[TargetRef] = field(default_factory=list)  # v1.00
    jump_refs: dict[str, str] = field(default_factory=dict)  # source step ID -> target ID  # v1.00


class History:  # v1.00
    """Bounded undo/redo snapshots, with explicit checkpoints for future edits."""  # v1.00

    def __init__(self, limit: int = 50):  # v1.00
        self.limit = limit  # v1.00
        self.undo_stack: list[EditorSnapshot] = []  # v1.00
        self.redo_stack: list[EditorSnapshot] = []  # v1.00

    def checkpoint(self, snapshot: EditorSnapshot) -> None:  # v1.00
        self.undo_stack.append(deepcopy(snapshot))  # v1.00
        if len(self.undo_stack) > self.limit:  # v1.00
            self.undo_stack.pop(0)  # v1.00
        self.redo_stack.clear()  # v1.00

    def undo(self, current: EditorSnapshot) -> EditorSnapshot | None:  # v1.00
        if not self.undo_stack:  # v1.00
            return None  # v1.00
        self.redo_stack.append(deepcopy(current))  # v1.00
        return self.undo_stack.pop()  # v1.00

    def redo(self, current: EditorSnapshot) -> EditorSnapshot | None:  # v1.00
        if not self.redo_stack:  # v1.00
            return None  # v1.00
        self.undo_stack.append(deepcopy(current))  # v1.00
        return self.redo_stack.pop()  # v1.00


def build_references(steps: list[Any], parse_goto) -> tuple[list[TargetRef], dict[str, str]]:  # v1.00
    """Bind existing G1/G2/... to the corresponding P markers by stable ID."""  # v1.00
    targets = []  # v1.00
    for step in steps:  # v1.00
        if parse_goto(step.goto)['position']:  # v1.00
            if not step.target_id:  # v1.00
                step.target_id = new_id()  # v1.00
            targets.append(TargetRef(step.target_id, step.step_id))  # v1.00
    jumps = {}  # v1.00
    for step in steps:  # v1.00
        number = parse_goto(step.goto)['jump']  # v1.00
        if number is not None and 1 <= number <= len(targets):  # v1.00
            jumps[step.step_id] = targets[number - 1].target_id  # v1.00
    return targets, jumps  # v1.00
