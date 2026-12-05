# Datei-Version: 1.00 (2026-12-05) - timeline_history_v32.py
# ----------------------------------------------------------------------------------------------
# Name:           timeline_history_v32.py
# Path:           _web/timeline2/timeline_history_v32.py
# Version:        1.00
# Last Update:    2026-12-05
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-05  Aus der neuen Implementierung des Timeline Editors (TimelineEditor_v37_komplett.zip) unveraendert uebernommen (Reiter Timeline Editor2)
# ----------------------------------------------------------------------------------------------
"""v0.32 foundation: stable identities and undo/redo snapshots.

This module does not alter MobaLedLib's encoded Goto tokens.  Its target IDs
are an internal mapping for later column operations; no renumbering yet.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4


def new_id() -> str:
    return uuid4().hex


@dataclass
class TargetRef:
    target_id: str
    step_id: str


@dataclass
class EditorSnapshot:
    pattern: Any
    target_refs: list[TargetRef] = field(default_factory=list)
    jump_refs: dict[str, str] = field(default_factory=dict)  # source step ID -> target ID


class History:
    """Bounded undo/redo snapshots, with explicit checkpoints for future edits."""

    def __init__(self, limit: int = 50):
        self.limit = limit
        self.undo_stack: list[EditorSnapshot] = []
        self.redo_stack: list[EditorSnapshot] = []

    def checkpoint(self, snapshot: EditorSnapshot) -> None:
        self.undo_stack.append(deepcopy(snapshot))
        if len(self.undo_stack) > self.limit:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self, current: EditorSnapshot) -> EditorSnapshot | None:
        if not self.undo_stack:
            return None
        self.redo_stack.append(deepcopy(current))
        return self.undo_stack.pop()

    def redo(self, current: EditorSnapshot) -> EditorSnapshot | None:
        if not self.redo_stack:
            return None
        self.undo_stack.append(deepcopy(current))
        return self.redo_stack.pop()


def build_references(steps: list[Any], parse_goto) -> tuple[list[TargetRef], dict[str, str]]:
    """Bind existing G1/G2/... to the corresponding P markers by stable ID."""
    targets = []
    for step in steps:
        if parse_goto(step.goto)['position']:
            if not step.target_id:
                step.target_id = new_id()
            targets.append(TargetRef(step.target_id, step.step_id))
    jumps = {}
    for step in steps:
        number = parse_goto(step.goto)['jump']
        if number is not None and 1 <= number <= len(targets):
            jumps[step.step_id] = targets[number - 1].target_id
    return targets, jumps
