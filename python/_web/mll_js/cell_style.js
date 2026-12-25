// Datei-Version: 1.00 (2026-12-24) - cell_style.js
// ----------------------------------------------------------------------------------------------
// Name:           cell_style.js
// Path:           _web/mll_js/cell_style.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Hintergrund- und Schriftfarbe der Zellen (Feld _st), Treffer der Suche.

params => { const st = (params.data && params.data._st) ? params.data._st[params.colDef.field] : null;  // v2.25
  const style = Object.assign({backgroundColor: '', color: ''}, st || {});  // v3.28
  const hit = (window.mllFind && params.data) ? window.mllFind[params.data._r + ':' + params.colDef.field] : 0;  // v3.28: Treffer der Suche (1 = Treffer, 2 = aktueller Treffer)
  if (hit) { style.backgroundColor = (hit === 2) ? '#FF9800' : '#FFEB3B'; style.color = '#000000'; }  // v3.28
  // v3.28
  return style; }
