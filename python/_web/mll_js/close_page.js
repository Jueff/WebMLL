// Datei-Version: 1.00 (2026-12-30) - close_page.js
// Name: close_page.js    Path: _web/mll_js/close_page.js    Version: 1.00    Last Update: 2026-12-30
// Author: Harold Linke    Licence: LGPL V2.1
// History of Change:
//   1.00  2026-12-30  Neu (Version 7.21): Abschlussseite "Programm beendet": Fenster der App schliesst sich selbst, sonst Knopf "Diese Seite schliessen"

(function () {
  const button = document.getElementById('close'), info = document.getElementById('info');
  // Ein Browser schliesst nur Fenster ohne Vorgeschichte: quit.py oeffnet diese Seite deshalb mit location.replace
  function close() {
    window.close();
    setTimeout(() => { button.hidden = true; info.hidden = false; }, 700);      // noch da: der Browser erlaubt es nicht
  }
  button.onclick = close;
  button.hidden = false;
  button.focus();
  const app = ['standalone', 'minimal-ui', 'window-controls-overlay'].some(m => matchMedia('(display-mode: ' + m + ')').matches);
  if (app) setTimeout(close, 1500);                                             // die Meldung kurz stehen lassen
})();
