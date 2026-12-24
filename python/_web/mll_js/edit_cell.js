// Datei-Version: 1.00 (2026-12-24) - edit_cell.js
// ----------------------------------------------------------------------------------------------
// Name:           edit_cell.js
// Path:           _web/mll_js/edit_cell.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Kontextmenue "Zelle bearbeiten".
// Kontextmenue "Zelle bearbeiten": Das Bearbeiten wird im Browser gestartet, ERST NACHDEM sich das Menue geschlossen hat. Gibt das Menue beim Schliessen
// (Ausblenden nach etwa 300 ms) den Fokus an die vorherige Stelle zurueck, verliert der gerade geoeffnete Editor ihn sofort und das Bearbeiten endet
// (stopEditingWhenCellsLoseFocus). Deshalb ein Versuch nach 400 ms und, falls dann noch nichts bearbeitet wird, ein zweiter nach 800 ms. F2 geht
// direkt, weil dort kein Menue beteiligt ist.

() => { const c = window.mllCtx, api = window.mllCtxApi; if (!c || !api || c.pinned) return;
  const go = () => { try { api.setFocusedCell(c.rowIndex, c.col); api.startEditingCell({rowIndex: c.rowIndex, colKey: c.col}); }
  catch (err) { console.error('Zelle bearbeiten:', err); } };
  setTimeout(go, 400);
  setTimeout(() => { if (!api.getEditingCells || api.getEditingCells().length === 0) go(); }, 800); }
