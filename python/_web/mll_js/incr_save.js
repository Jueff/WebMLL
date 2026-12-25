// Datei-Version: 1.00 (2026-12-24) - incr_save.js
// ----------------------------------------------------------------------------------------------
// Name:           incr_save.js
// Path:           _web/mll_js/incr_save.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Tastenkombination fuers inkrementelle Speichern (Issue 21): einstellbar in den Programm Einstellungen (IncrSaveKey), Vorgabe Strg+Umschalt+S.
// window.mllIncrKey = {ctrl, shift, alt, key} wird vom Server gesetzt (Seitenaufbau und nach jeder Aenderung der Einstellung).
// Die Tastenkombination kann vom Betriebssystem oder von einem Programm (zum Beispiel Greenshot) belegt sein: dann eine andere einstellen.  # v4.17

window.mllIncrKey = window.mllIncrKey || null;
(function () {
  document.addEventListener('keydown', function (e) {
    var k = window.mllIncrKey;
    if (!k || !e.key) { return; }
    if (((e.ctrlKey || e.metaKey) === !!k.ctrl) && (e.shiftKey === !!k.shift) && (e.altKey === !!k.alt) && e.key.toLowerCase() === k.key) {
      e.preventDefault(); e.stopPropagation();
      if (typeof emitEvent === 'function') { emitEvent('mll_incr_save', {}); }
    }
  }, true);
})();
