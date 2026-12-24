// Datei-Version: 1.00 (2026-12-24) - drop.js
// ----------------------------------------------------------------------------------------------
// Name:           drop.js
// Path:           _web/mll_js/drop.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// MLL_PGF-Datei auf die Tabelle ziehen.
// Drag and Drop einer MLL_PGF-Datei auf die Tabelle: Rahmen und Hinweis beim Ziehen, beim Loslassen Upload und Meldung an den Server

(function () {
  var depth = 0;
  function wrap() { return document.querySelector('.mll-grid-wrap'); }
  function hasFiles(e) { var t = e.dataTransfer && e.dataTransfer.types; return !!t && Array.prototype.indexOf.call(t, 'Files') >= 0; }
  function overGrid(e) { return !!(e.target && e.target.closest && e.target.closest('.mll-grid-wrap')); }
  function setOn(on) { var w = wrap(); if (w) w.classList.toggle('mll-dropping', on); }
  document.addEventListener('dragenter', function (e) {
    if (!hasFiles(e)) return;
    e.preventDefault();
    if (overGrid(e)) { depth++; setOn(true); }
  }, true);
  document.addEventListener('dragover', function (e) {
    if (!hasFiles(e)) return;
    e.preventDefault();                                           // sonst oeffnet der Browser die Datei selbst
    e.dataTransfer.dropEffect = overGrid(e) ? 'copy' : 'none';
  }, true);
  document.addEventListener('dragleave', function (e) {
    if (!hasFiles(e) || !overGrid(e)) return;
    depth = Math.max(0, depth - 1);
    if (depth === 0) setOn(false);
  }, true);
  document.addEventListener('drop', function (e) {
    if (!hasFiles(e)) return;
    e.preventDefault();
    depth = 0; setOn(false);
    if (!overGrid(e)) return;                                      // ausserhalb der Tabelle: nichts tun (nicht navigieren)
    e.stopPropagation();
    var files = e.dataTransfer.files;
    if (!files || !files.length) return;
    var f = files[0];
    if (!/[.]mll_pgf$/i.test(f.name)) { emitEvent('mll_drop', {error: 'type', name: f.name}); return; }
    fetch('/mll_drop', {method: 'POST', headers: {'X-File-Name': encodeURIComponent(f.name)}, body: f})
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) { emitEvent('mll_drop', {token: j.token, name: f.name, size: f.size, count: files.length}); })
      .catch(function (err) { emitEvent('mll_drop', {error: 'upload', name: f.name, msg: String(err)}); });
  }, true);
})();
