// Datei-Version: 1.00 (2026-12-24) - row_drag.js
// ----------------------------------------------------------------------------------------------
// Name:           row_drag.js
// Path:           _web/mll_js/row_drag.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// mehrere Zeilen mit der Maus auf der Zeilennummer markieren.
// v6.19: Wunsch Harold: mehrere Zeilen wie in Excel mit der Maus markieren. Linke Maustaste auf einer Zeilennummer druecken, bis zur letzten
// gewuenschten Zeile ziehen und loslassen. Am oberen und unteren Rand rollt die Tabelle mit. Waehrend des Ziehens setzt der Browser die Auswahl
// (Quelle 'mllRowDrag', on_selection_changed uebergeht sie), beim Loslassen meldet er die Zeilen einmal mit 'mll_row_drag' an den Server.

window.mllRowDrag = null;
window.mllRowDragEnd = 0;
window.mllRowDragApi = function (el) {
  const g = el && el.closest ? el.closest('.nicegui-aggrid') : null;
  // const id = g ? parseInt(String(g.id).replace('ng-', ''), 10) : NaN;  // v6.20 (entfallen)
  const id = g ? parseInt(String(g.id).replace(/^\D+/, ''), 10) : NaN;  // v6.20: auch 'c143' (NiceGUI 3)
  try { const c = isNaN(id) ? null : getElement(id); if (c && c.api) return c.api; } catch (err) { /* Element noch nicht da */ }
  return window.mllGetApi ? window.mllGetApi() : null;
};
// Bereich der Datenzeilen auf dem Bildschirm (ohne Kopfzeile und angeheftete Zeilen). AG Grid 35 (NiceGUI 4) hat .ag-grid-viewport mit Kopf und
// angehefteten Zeilen darin, AG Grid 34 (NiceGUI 3, Python 3.10) .ag-body-viewport.
window.mllRowDragArea = function (d) {
  const r = d.vp.getBoundingClientRect();
  let top = r.top, bottom = r.bottom;
  d.grid.querySelectorAll('.ag-header, .ag-grid-pinned-top-rows, .ag-floating-top').forEach(e => { const b = e.getBoundingClientRect(); if (b.height > 0) top = Math.max(top, b.bottom); });
  d.grid.querySelectorAll('.ag-grid-pinned-bottom-rows, .ag-floating-bottom').forEach(e => { const b = e.getBoundingClientRect(); if (b.height > 0) bottom = Math.min(bottom, b.top); });
  return {top: top, bottom: bottom};
};
window.mllRowDragUpdate = function () {
  const d = window.mllRowDrag;
  if (!d) return;
  const r = window.mllRowDragArea(d);
  const y = Math.max(r.top + 2, Math.min(r.bottom - 2, d.y));
  const el = document.elementFromPoint(d.x, y);
  const rowEl = el && el.closest ? el.closest('.ag-row') : null;
  if (!rowEl || !d.grid.contains(rowEl) || rowEl.classList.contains('ag-row-pinned') || rowEl.closest('.ag-floating-top, .ag-floating-bottom')) return;
  const node = d.api.getRowNode(rowEl.getAttribute('row-id'));
  if (!node || node.rowPinned || node.rowIndex === null || node.rowIndex === undefined) return;
  if (node.rowIndex === d.end && d.moved) return;
  if (node.rowIndex === d.start && !d.moved) return;
  d.moved = true;
  d.end = node.rowIndex;
  const lo = Math.min(d.start, d.end), hi = Math.max(d.start, d.end);
  const want = [];
  for (let i = lo; i <= hi; i++) { const n = d.api.getDisplayedRowAtIndex(i); if (n && n.data && !n.rowPinned) want.push(n); }
  const off = d.api.getSelectedNodes().filter(n => n.rowIndex === null || n.rowIndex < lo || n.rowIndex > hi);
  if (off.length) d.api.setNodesSelected({nodes: off, newValue: false, source: 'mllRowDrag'});
  d.api.setNodesSelected({nodes: want, newValue: true, source: 'mllRowDrag'});
};
window.mllRowDragStop = function () {
  const d = window.mllRowDrag;
  window.mllRowDrag = null;
  document.body.classList.remove('mll-rowdrag');
  if (!d) return;
  clearInterval(d.timer);
  if (!d.moved) return;
  window.mllRowDragEnd = Date.now();
  const rows = d.api.getSelectedRows().map(x => x._r).filter(x => x !== undefined && x !== null);
  if (typeof emitEvent === 'function') emitEvent('mll_row_drag', {rows: rows, end: (d.api.getDisplayedRowAtIndex(d.end) || {data: {}}).data._r});
};
if (!window.mllRowDragHook) {
  window.mllRowDragHook = true;
  document.addEventListener('mousedown', ev => {
    if (ev.button !== 0 || ev.shiftKey || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    const cell = ev.target && ev.target.closest ? ev.target.closest('.mll-grid-wrap .ag-cell[col-id="_rn"]') : null;
    if (!cell) return;
    const rowEl = cell.closest('.ag-row');
    if (!rowEl || rowEl.classList.contains('ag-row-pinned') || rowEl.closest('.ag-floating-top, .ag-floating-bottom')) return;
    const grid = cell.closest('.ag-root-wrapper');
    const vp = grid ? grid.querySelector('.ag-grid-viewport, .ag-body-viewport') : null;
    const api = window.mllRowDragApi(cell);
    if (!api || !vp) return;
    const node = api.getRowNode(rowEl.getAttribute('row-id'));
    if (!node || node.rowIndex === null || node.rowIndex === undefined) return;
    const cr = cell.getBoundingClientRect();
    const d = {api: api, grid: grid, vp: vp, start: node.rowIndex, end: node.rowIndex, moved: false, x: cr.left + cr.width / 2, y: ev.clientY, timer: null};
    d.timer = setInterval(() => {
      const r = window.mllRowDragArea(d);
      let step = 0;
      if (d.y < r.top + 12) step = -Math.min(60, 6 + (r.top + 12 - d.y));
      else if (d.y > r.bottom - 12) step = Math.min(60, 6 + (d.y - r.bottom + 12));
      if (step) { vp.scrollTop += step; window.mllRowDragUpdate(); }
    }, 50);
    window.mllRowDrag = d;
    document.body.classList.add('mll-rowdrag');
  }, true);
  document.addEventListener('mousemove', ev => {
    const d = window.mllRowDrag;
    if (!d) return;
    if (!(ev.buttons & 1)) { window.mllRowDragStop(); return; }
    d.y = ev.clientY;
    window.mllRowDragUpdate();
  }, true);
  document.addEventListener('mouseup', ev => { if (window.mllRowDrag && ev.button === 0) window.mllRowDragStop(); }, true);
  window.addEventListener('blur', () => window.mllRowDragStop());
  // nach dem Ziehen keinen Klick auf die Zelle unter der Maus auswerten (sonst bliebe nur diese Zeile markiert)
  document.addEventListener('click', ev => {
    if (Date.now() - window.mllRowDragEnd < 300 && ev.target && ev.target.closest && ev.target.closest('.mll-grid-wrap')) {
      ev.stopPropagation(); ev.preventDefault();
    }
  }, true);
}
