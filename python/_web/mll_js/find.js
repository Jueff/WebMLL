// Datei-Version: 1.00 (2026-12-24) - find.js
// ----------------------------------------------------------------------------------------------
// Name:           find.js
// Path:           _web/mll_js/find.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Strg+F, Enter und Esc im Suchfeld.
// Skript fuer Strg+F, Enter, Esc im Suchfeld

window.mllFind = window.mllFind || {};
(function () {
  function send(step) { var a = {step: step}; if (typeof emitEvent === 'function') { emitEvent('mll_find', a); } }
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && (e.key === 'f' || e.key === 'F')) {
      var inp = document.querySelector('.mll-find-input input');
      if (inp && inp.offsetParent !== null) { e.preventDefault(); inp.focus(); inp.select(); }   // Strg+F: Suchfeld statt Suche des Browsers (nur wenn das Feld sichtbar ist)
      return;
    }
    if (e.target && e.target.closest && e.target.closest('.mll-find-input')) {
      if (e.key === 'Enter') { e.preventDefault(); e.stopPropagation(); send(e.shiftKey ? -1 : 1); }
      else if (e.key === 'Escape') { send(0); e.target.blur(); }
    }
  }, true);
})();
