// Datei-Version: 1.00 (2026-12-24) - cell_context.js
// ----------------------------------------------------------------------------------------------
// Name:           cell_context.js
// Path:           _web/mll_js/cell_context.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Rechtsklick auf eine Zelle.
// Rechtsklick auf eine Zelle: merkt sich die Zelle (fuer die Menueeintraege im Browser) und meldet sie dem Server.

e => { if (!e.node || !e.node.data) return;
  window.mllCtxApi = e.api;
  window.mllCtx = {r: e.node.data._r, col: e.column.getColId(), rowIndex: e.rowIndex,
  pinned: e.node.rowPinned || null, text: window.mllCopyText(e.api, e.node, e.column.getColId(), e.value),
  meta: window.mllCopyMeta(e.api, e.node, e.column.getColId())};  // v4.55
  emitEvent('mll_ctx', window.mllCtx); }
