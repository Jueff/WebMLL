// Datei-Version: 1.00 (2026-12-24) - hotkeys.js
// ----------------------------------------------------------------------------------------------
// Name:           hotkeys.js
// Path:           _web/mll_js/hotkeys.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Tastenkuerzel der ganzen Seite.
// Tastenkuerzel ueberall auf der Seite (Issue 49): Strg+Z Rueckgaengig, Strg+Y / Strg+Umschalt+Z Wiederholen, Strg+S Speichern.
// Nicht in Eingabefeldern und Zellen im Bearbeitungsmodus (dort gilt Rueckgaengig des Browsers) und nicht, solange ein Dialog offen ist.

(function () {
  document.addEventListener('keydown', function (e) {
    // F5 (wie Visual Studio): Setup uebertragen. Die Taste laedt nie die Seite neu (Strg+F5 und Umschalt+F5 bleiben dem Browser).  // v5.73
    if (e.key === 'F5' && !(e.ctrlKey || e.metaKey || e.altKey || e.shiftKey)) {  // v5.73
      e.preventDefault(); e.stopPropagation();  // v5.73
      var t5 = e.target, tag5 = t5 && t5.tagName ? t5.tagName.toUpperCase() : '';  // v5.73
      if (e.repeat || tag5 === 'INPUT' || tag5 === 'TEXTAREA' || tag5 === 'SELECT' || (t5 && t5.isContentEditable) || document.querySelector('.q-dialog')) { return; }  // v5.73
      if (typeof emitEvent === 'function') { emitEvent('mll_hotkey', {op: 'transfer'}); }  // v5.73
      return;  // v5.73
    }  // v5.73
    if (!e.key || !(e.ctrlKey || e.metaKey) || e.altKey) { return; }
    var key = e.key.toLowerCase(), op = null;
    if (key === 'z' && !e.shiftKey) { op = 'undo'; }
    else if (key === 'y' || (key === 'z' && e.shiftKey)) { op = 'redo'; }
    else if (key === 's' && !e.shiftKey) { op = 'save'; }
    if (!op) { return; }
    var t = e.target, tag = t && t.tagName ? t.tagName.toUpperCase() : '';
    var editing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable);
    if (op === 'save') { e.preventDefault(); }      // nie der Browser-Dialog 'Seite speichern'
    if (editing || document.querySelector('.q-dialog')) { return; }
    e.preventDefault(); e.stopPropagation();
    if (typeof emitEvent === 'function') { emitEvent('mll_hotkey', {op: op}); }
  }, true);
})();
