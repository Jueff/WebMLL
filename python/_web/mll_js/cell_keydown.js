// Datei-Version: 1.00 (2026-12-24) - cell_keydown.js
// ----------------------------------------------------------------------------------------------
// Name:           cell_keydown.js
// Path:           _web/mll_js/cell_keydown.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Tastenkuerzel in der Tabelle.
// Tastenkuerzel in der Tabelle (nicht beim Bearbeiten): Strg+C/X/V und Entf wie im Kontextmenue.

e => { if (e.editing || !e.event || !e.node || !e.node.data) return; const k = e.event;
  const ctrl = k.ctrlKey || k.metaKey; const col = e.column.getColId(); const r = e.node.data._r;
  if (k.key === 'Delete' || (ctrl && ['x', 'v', 'd', 'z', 'y'].includes(k.key.toLowerCase()))) window.mllRefocusLater();  // v5.27: nach dem Neuzeichnen der Tabelle den Fokus zurueck
  const txt = window.mllCopyText(e.api, e.node, col, e.value);
  if (ctrl && k.key.toLowerCase() === 'c') { window.mllClipSet(txt);  // v4.55: Text und Feldfarben (Server merkt sich die Farben zum Text)
  emitEvent('mll_cell_op', {op: 'copy', r: r, col: col, text: txt, meta: window.mllCopyMeta(e.api, e.node, col)}); }  // v4.55
  else if (ctrl && k.key.toLowerCase() === 'x') { window.mllClipSet(txt);  // v3.57
  emitEvent('mll_cell_op', {op: 'cut', r: r, col: col, text: txt, meta: window.mllCopyMeta(e.api, e.node, col)}); }  // v4.55
  else if (ctrl && k.key.toLowerCase() === 'v') { k.preventDefault();  // v4.55: mit Umschalt nur der Text
  window.mllClipGet().then(t => emitEvent('mll_cell_op', {op: 'paste', r: r, col: col, text: t, text_only: !!k.shiftKey})); }  // v4.55
  else if (ctrl && !k.shiftKey && k.key.toLowerCase() === 'd') { k.preventDefault();  // v3.93: Nach unten ausfuellen
  emitEvent('mll_cell_op', {op: 'filldown', r: r, col: col}); }  // v3.93
  else if (ctrl && !k.shiftKey && k.key.toLowerCase() === 'z') { k.preventDefault();  // v4.02: Rueckgaengig
  emitEvent('mll_cell_op', {op: 'undo', r: r, col: col}); }  // v4.02
  else if (ctrl && (k.key.toLowerCase() === 'y' || (k.shiftKey && k.key.toLowerCase() === 'z'))) { k.preventDefault();  // v4.02: Wiederholen
  emitEvent('mll_cell_op', {op: 'redo', r: r, col: col}); }  // v4.02
  else if (k.key === 'F3') { k.preventDefault(); emitEvent('mll_cell_op', {op: 'minicolor', r: r, col: col}); }  // v4.58: Mini-Farbtest
  // v5.32: ohne Tastenwiederholung
  else if (k.key === 'Delete' && !k.repeat) { emitEvent('mll_cell_op', {op: 'delete', r: r, col: col}); } }
