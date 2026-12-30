// Datei-Version: 1.00 (2026-12-30) - column_fit.js
// ----------------------------------------------------------------------------------------------
// Name:           column_fit.js
// Path:           _web/mll_js/column_fit.js
// Version:        1.00
// Last Update:    2026-12-30
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-30  Neu (Version 7.22, Issue 560)
// ----------------------------------------------------------------------------------------------
// Spaltenbreiten der Haupttabelle an die Fensterbreite anpassen, sobald sich diese ändert.

// NiceGUI verteilt die Spalten nur beim Aufbau der Tabelle (autoSizeStrategy fitGridWidth). sizeColumnsToFit verteilt sie erneut, geht dabei
// aber von den Breiten der Spaltendefinition aus. Eine von Hand gezogene Breite wird deshalb dort eingetragen, sonst ginge sie verloren.
(function () {
  var DELAY = 120;                       // ms ohne weitere Größenänderung, bevor verteilt wird
  var known = new WeakMap();             // je Tabelle: zuletzt verteilte Breite und laufender Timer (ein Blattwechsel legt eine neue Tabelle an)
  window.mllGridSized = function (e) {
    var width = e.clientWidth, state = known.get(e.api);
    if (!state) { known.set(e.api, {width: width, timer: null}); return; }   // erste Meldung nach dem Aufbau: AG Grid verteilt selbst
    clearTimeout(state.timer);
    if (!width || width === state.width) return;                             // Reiter ausgeblendet, wieder eingeblendet oder nur die Höhe geändert
    state.timer = setTimeout(function () {
      if (e.api.isDestroyed()) return;
      state.width = width;
      e.api.sizeColumnsToFit();
    }, DELAY);
  };
  window.mllColumnSized = function (e) {
    if (!e.finished || (e.source !== 'uiColumnResized' && e.source !== 'autosizeColumns')) return;
    (e.api.getColumns() || []).forEach(function (c) { c.getColDef().width = c.getActualWidth(); });
  };
})();
