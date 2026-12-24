// Datei-Version: 1.00 (2026-12-24) - cell_renderer.js
// ----------------------------------------------------------------------------------------------
// Name:           cell_renderer.js
// Path:           _web/mll_js/cell_renderer.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Inhalt der Zellen mit Symbol und Testtasten.
// Zellen mit Symbol (Shape vom Typ Bild) und Testtasten: Bild/Tasten plus Text; Text nur als textContent
// (kein HTML aus Zelleninhalten). Die Testtasten melden Maus runter/hoch mit dem Ereignis mll_tb an den Server
// (bridge_id = Element, das das Ereignis annimmt).
// BRIDGE_ID ersetzt web_js.cell_renderer_js durch die Nummer des Elements.

params => { const box = document.createElement('span');
  const u = params.data && params.data._img && params.data._img[params.colDef.field];
  if (u) { const i = document.createElement('img'); i.src = u; i.style.height = Math.round(18 * (window.mllGridScale || 1)) + 'px';  // v2.77
  i.style.flex = 'none'; i.style.marginRight = '3px'; box.style.display = 'flex'; box.style.alignItems = 'center'; box.style.height = '100%';  // v2.77
  i.style.verticalAlign = 'middle'; box.appendChild(i);
  }  // v2.77
  const v = (params.valueFormatted !== undefined && params.valueFormatted !== null) ? params.valueFormatted : params.value;
  const tb = params.data && params.data._tb && params.data._tb[params.colDef.field];  // v3.89: Testtasten in der Spalte Typ, hinter dem vollen Typtext (Pull Request #7 von moosbewohner)
  box.style.whiteSpace = params.node.rowPinned ? 'pre-line' : 'nowrap';  // v3.89
  if (tb) { box.style.display = 'flex'; box.style.alignItems = 'center';
  const label = document.createElement('span'); label.textContent = String(v ?? '');  // v3.89
  label.style.flex = '0 0 ' + ((params.labelWidth || 64)) + 'px'; label.style.whiteSpace = 'nowrap'; box.appendChild(label);  // v3.89: Breite des laengsten Typtextes (cellRendererParams.labelWidth): alle Tasten stehen an derselben Stelle, der Text bleibt ganz lesbar
  const holder = document.createElement('span'); holder.style.whiteSpace = 'nowrap';  // v3.89
  holder.style.display = 'inline-flex'; holder.style.alignItems = 'center';  // v3.27
  tb.forEach((b, k) => { const s = document.createElement('span'); s.className = 'mll-tb';
  s.textContent = b.t; s.style.background = b.c; s.title = b.n;
  const send = (phase) => { const a = {row: params.data._r, k: k, phase: phase};
  if (typeof emitEvent === 'function') { emitEvent('mll_tb', a); }
  else { getElement(BRIDGE_ID).$emit('mll_tb', a); } };
  const stop = ev => { ev.stopPropagation(); };
  ['click', 'dblclick', 'mousedown', 'mouseup'].forEach(t => s.addEventListener(t, stop));
  s.addEventListener('pointerdown', ev => { ev.preventDefault(); ev.stopPropagation();
  try { s.setPointerCapture(ev.pointerId); } catch (e) {} send('down'); });
  s.addEventListener('pointerup', ev => { ev.stopPropagation(); send('up'); });
  holder.appendChild(s); }); box.appendChild(holder); } else if (v !== undefined && v !== null) { box.append(String(v)); }  // v3.89
  return box; }
