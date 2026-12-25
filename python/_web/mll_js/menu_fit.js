// Datei-Version: 1.00 (2026-12-24) - menu_fit.js
// ----------------------------------------------------------------------------------------------
// Name:           menu_fit.js
// Path:           _web/mll_js/menu_fit.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Menues im sichtbaren Bereich halten.
// v4.23: Quasar-Menues (Kontextmenue der Tabelle u.a.) im sichtbaren Bereich halten. Ist das Menue hoeher als das Fenster oder beginnt es ueber dem
// oberen Rand (nicht maximierter Browser), wird es auf Fensterhoehe begrenzt (blaettert dann mit der Maus) und an den oberen Rand geschoben.

(function () {
  function fit(m) {
    try {
      var r = m.getBoundingClientRect(), vh = window.innerHeight, pad = 8;
      if (!r.height) return;
      if (r.height > vh - 2 * pad) { m.style.maxHeight = (vh - 2 * pad) + 'px'; m.style.overflowY = 'auto'; r = m.getBoundingClientRect(); }
      if (r.top < pad) { m.style.top = pad + 'px'; }
      else if (r.bottom > vh - pad) { m.style.top = Math.max(pad, vh - pad - r.height) + 'px'; }
    } catch (e) { }
  }
  function scan(n) {
    if (n.nodeType !== 1) return;
    var menus = n.classList && n.classList.contains('q-menu') ? [n] : (n.querySelectorAll ? n.querySelectorAll('.q-menu') : []);
    Array.prototype.forEach.call(menus, function (m) { [30, 150, 400].forEach(function (ms) { setTimeout(function () { fit(m); }, ms); }); });
  }
  new MutationObserver(function (list) { list.forEach(function (rec) { rec.addedNodes.forEach(scan); }); })
    .observe(document.documentElement, { childList: true, subtree: true });
})();
