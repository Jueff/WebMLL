// Datei-Version: 1.00 (2026-12-24) - dblclick.js
// ----------------------------------------------------------------------------------------------
// Name:           dblclick.js
// Path:           _web/mll_js/dblclick.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Doppelklick auf Name, Beleuchtung, Typ und Symbol.

// Doppelklick auf Name und Beleuchtung (Spalten und erste Datenzeile setzt der Server in window.mllDbl): Makroauswahl statt Bearbeiten. Mit Umschalt: Bearbeiten.
// Schalter in den Programm Einstellungen (Standard an seit 5.27). Die Capture-Phase faengt das Ereignis vor AG Grid ab, sonst startet das Bearbeiten.
window.mllDbl = {on: false, cols: [], typeCol: null, iconCol: null, first: 0};  // v5.73
document.addEventListener('dblclick', function (e) {
  const d = window.mllDbl;
  if (!d) return;   // v3.71
  const cell = e.target && e.target.closest ? e.target.closest('.ag-cell') : null;
  // if (!cell || cell.classList.contains('ag-cell-inline-editing')) return;          // im Editor selbst nichts abfangen  // v6.47 (entfallen)
  if (!cell || !cell.closest('.mll-proggen-grid') || cell.classList.contains('ag-cell-inline-editing')) return; // v6.47 (Pull Request 247): nur die Tabelle des Programm Generators, im Editor selbst nichts abfangen
  const col = cell.getAttribute('col-id');
  const isIcon = !!col && col === d.iconCol;   // v5.73: Doppelklick auf das Makro-Symbol: gleich der Dialog des Makros (immer, auch mit Umschalt)
  if (e.shiftKey && !isIcon) return;   // v5.27: Umschalt + Doppelklick bearbeitet den Text (Experten)  // v5.73
  if (!col || (!isIcon && col !== d.typeCol && (!d.on || !d.cols.includes(col)))) return;   // v3.71: die Spalte Typ oeffnet immer die Typauswahl  // v5.73
  const row = cell.closest('.ag-row');
  const r = row ? parseInt(row.getAttribute('row-id'), 10) : NaN;
  if (isNaN(r) || r < d.first) return;
  e.stopPropagation(); e.stopImmediatePropagation(); e.preventDefault();
  emitEvent('mll_dblmacro', {r: r, col: col, quick: isIcon});  // v5.73
}, true);
