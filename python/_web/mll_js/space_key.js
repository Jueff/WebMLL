// Datei-Version: 1.00 (2026-12-24) - space_key.js
// ----------------------------------------------------------------------------------------------
// Name:           space_key.js
// Path:           _web/mll_js/space_key.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Leertaste schaltet die Haken.

// Leertaste in der Tabelle (nur die Zelle hat den Fokus, kein Eingabefeld, kein Dialog offen): Haken der markierten Zeilen umschalten (Server: mll_space).
// Die Capture-Phase faengt die Taste vor AG Grid ab, sonst schaltet AG Grid die Auswahl der Zeile um.
document.addEventListener('keydown', function (e) {
  if (e.key !== ' ' || e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) return;
  if (document.querySelector('.q-dialog')) return;
  const cell = e.target;
  // if (!cell || !cell.classList || !cell.classList.contains('ag-cell') || cell.classList.contains('ag-cell-inline-editing')) return;  // v6.47 (entfallen)
  if (!cell || !cell.classList || !cell.classList.contains('ag-cell') || !cell.closest('.mll-proggen-grid') || cell.classList.contains('ag-cell-inline-editing')) return; // v6.47 (Pull Request 247): andere Editoren nicht abfangen
  const col = cell.getAttribute('col-id');
  const row = cell.closest('.ag-row');
  const r = row ? parseInt(row.getAttribute('row-id'), 10) : NaN;
  if (!col || isNaN(r)) return;
  e.stopPropagation(); e.stopImmediatePropagation(); e.preventDefault();
  emitEvent('mll_space', {r: r, col: col});
}, true);
