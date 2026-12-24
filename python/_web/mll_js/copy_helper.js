// Datei-Version: 1.00 (2026-12-24) - copy_helper.js
// ----------------------------------------------------------------------------------------------
// Name:           copy_helper.js
// Path:           _web/mll_js/copy_helper.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Kopieren, Einfuegen, Fokus und Pfeiltasten der Tabelle.
// Text fuer Kopieren/Ausschneiden: die Zelle; auf der Zeilennummer oder bei mehreren markierten Zeilen die ganzen Zeilen
// (Spalten mit Tabulator, Zeilen mit Zeilenumbruch, wie Excel). Wird vom Rechtsklick und von Strg+C/X benutzt.

window.mllCopyText = function (api, node, colId, value) {
  const cell = (value === undefined || value === null) ? '' : String(value);
  let rows = api.getSelectedRows();
  const inSel = rows.some(d => d._r === node.data._r);
  if (colId === '_rn' || (inSel && rows.length > 1)) {
    if (!inSel) rows = [node.data];
    rows = rows.slice().sort((a, b) => a._r - b._r);
    const cols = api.getAllDisplayedColumns().map(c => c.getColId()).filter(id => /^c\d+$/.test(id));
    return rows.map(d => cols.map(id => (d[id] === undefined || d[id] === null) ? '' : String(d[id])).join('\t')).join('\n');
  }
  return cell;
};
// v4.55: welche Zeilen (_r) und Spalten (Index) der Text enthaelt: der Server ordnet ihnen beim Kopieren die Feldfarben zu
window.mllCopyMeta = function (api, node, colId) {
  let rows = api.getSelectedRows();
  const inSel = rows.some(d => d._r === node.data._r);
  if (colId === '_rn' || (inSel && rows.length > 1)) {
    if (!inSel) rows = [node.data];
    rows = rows.slice().sort((a, b) => a._r - b._r);
    const cols = api.getAllDisplayedColumns().map(c => c.getColId()).filter(id => /^c\d+$/.test(id)).map(id => parseInt(id.slice(1)));
    return {rows: rows.map(d => d._r), cols: cols};
  }
  return {rows: [node.data._r], cols: [parseInt(String(colId).slice(1))]};
};
// v5.27: Eingabemodus wie in Excel: Wurde die Eingabe durch Tippen eines Zeichens begonnen, beenden die Pfeiltasten die Eingabe und wechseln in die Nachbarzelle
// (schnelle Eingabe von Adressen). Nach F2, Doppelklick oder Enter bleibt der Cursor im Text (Bearbeiten-Modus); F2 schaltet im Eingabemodus ebenfalls dorthin um.
// Zelle, die der Anwender zuletzt selbst angesteuert hat (Tastatur, Maus). Der Server setzt die Auswahl auch selbst (zum Beispiel auf die Zelle Typ, wenn er den Dialog
// oeffnet), das geht ueber api.setFocusedCell: solche Aufrufe (mllProgUntil) zaehlen nicht. Nach dem Dialog bekommt diese Zelle den Tastaturfokus zurueck.
window.mllUserCell = null;
window.mllProgUntil = 0;
window.mllWrapApi = function (api) {
  if (api.mllOrigSetFocus) return;
  const orig = api.setFocusedCell.bind(api);
  api.mllOrigSetFocus = orig;
  api.setFocusedCell = function () { window.mllProgUntil = Date.now() + 120; return orig.apply(null, arguments); };
};
window.mllCellFocused = function (e) {
  window.mllApi = e.api;
  window.mllWrapApi(e.api);
  if (Date.now() < window.mllProgUntil || e.rowIndex === null || e.rowIndex === undefined || !e.column || e.rowPinned) return;
  const node = e.api.getDisplayedRowAtIndex(e.rowIndex);
  if (node) window.mllUserCell = {rowId: node.id, colId: e.column.getColId()};
};
// Die Tabelle wird nach Befehlen neu aufgebaut (neue Grid-API): die aktuelle API immer ueber das NiceGUI-Element holen, window.mllApi kann veraltet sein.
window.mllGetApi = function () {
  const el = document.querySelector('.nicegui-aggrid');
  // const id = el ? parseInt(String(el.id).replace('ng-', ''), 10) : NaN;  // v6.20 (entfallen)
  const id = el ? parseInt(String(el.id).replace(/^\D+/, ''), 10) : NaN;  // v6.20: NiceGUI 4 nennt das Element 'ng-143', NiceGUI 3 (Python 3.10) 'c143'
  try { const c = isNaN(id) ? null : getElement(id); if (c && c.api) return c.api; } catch (err) { /* Element noch nicht da */ }
  return window.mllApi;
};
// Befehle, die der Server ausfuehrt und danach die Tabelle neu zeichnet (Entf, Ausschneiden, Einfuegen, Ausfuellen, Rueckgaengig): der Fokus bleibt in der Zelle.
window.mllRefocusLater = function () {
  [300, 700, 1300].forEach(d => setTimeout(() => window.mllRefocus(), d));
};
window.mllRefocus = function () {
  const api = window.mllGetApi();
  if (!api || document.querySelector('.q-dialog')) return;
  window.mllWrapApi(api);
  const a = document.activeElement;
  if (a && a !== document.body && (a.closest('.ag-cell') || a.tagName === 'INPUT' || a.tagName === 'TEXTAREA' || a.tagName === 'SELECT')) return;
  let target = null;
  const uc = window.mllUserCell;
  if (uc) { const node = api.getRowNode(uc.rowId); if (node && node.rowIndex !== null && node.rowIndex !== undefined) target = {rowIndex: node.rowIndex, colId: uc.colId}; }
  if (!target) { const fc = api.getFocusedCell(); if (fc) target = {rowIndex: fc.rowIndex, colId: fc.column.getColId()}; }
  if (target) (api.mllOrigSetFocus || api.setFocusedCell)(target.rowIndex, target.colId, undefined, true);
};
window.mllTypedStart = false;
// Das Flag wird in der Capture-Phase gesetzt (vor AG Grid): AG Grid startet das Bearbeiten schon im keydown, noch vor dem Ereignis cellKeyDown.
if (!window.mllKeyHook) {
  window.mllKeyHook = true;
  document.addEventListener('keydown', ev => {
    const t = ev.target;
    if (t && t.tagName !== 'INPUT' && t.tagName !== 'TEXTAREA' && t.closest && t.closest('.ag-cell')) {
      window.mllTypedStart = !!(ev.key && ev.key.length === 1 && !ev.ctrlKey && !ev.metaKey && !ev.altKey);
    }
  }, true);
}
window.mllArrowNav = function (api, ev) {
  const inp = ev.target;
  if (!inp || inp.dataset.mllNav !== '1') return;
  if (ev.key === 'F2') { inp.dataset.mllNav = '0'; return; }
  const dirs = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]};
  const d = dirs[ev.key];
  if (!d || ev.shiftKey || ev.ctrlKey || ev.altKey || ev.metaKey) return;
  const fc = api.getFocusedCell();
  if (!fc) return;
  ev.preventDefault(); ev.stopPropagation();
  api.stopEditing(false);
  let colKey = fc.column.getColId();
  if (d[1]) {
    const cols = api.getAllDisplayedColumns().filter(c => c.getColId() !== '_rn');
    const i = cols.findIndex(c => c.getColId() === colKey) + d[1];
    if (i >= 0 && i < cols.length) colKey = cols[i].getColId();
  }
  const rowIndex = Math.max(0, Math.min(api.getDisplayedRowCount() - 1, fc.rowIndex + d[0]));
  (api.mllOrigSetFocus || api.setFocusedCell)(rowIndex, colKey, undefined, true);
};
window.mllEditStarted = function (e) {
  if (!window.mllTypedStart) return;
  setTimeout(() => {
    const inp = document.querySelector('.ag-cell-inline-editing input');
    if (!inp || inp.dataset.mllNav) return;
    inp.dataset.mllNav = '1';
    inp.addEventListener('keydown', ev => window.mllArrowNav(e.api, ev), true);
  }, 0);
};
