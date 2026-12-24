// Datei-Version: 1.00 (2026-12-24) - dialog_keys.js
// ----------------------------------------------------------------------------------------------
// Name:           dialog_keys.js
// Path:           _web/mll_js/dialog_keys.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Tasten in Dialogen (Enter, Esc, Pfeile, Buchstaben).

// Enter = Standardknopf (mll-default), Esc = Abbrechen (mll-cancel) des obersten Dialogs.
document.addEventListener('keydown', function (e) {
  const dialogs = document.querySelectorAll('.q-dialog');
  if (!dialogs.length) return;
  const dlg = dialogs[dialogs.length - 1];
  if (!dlg.querySelector('.mll-default, .mll-cancel')) return;
  const t = e.target;
  if (e.key === 'Enter') {
    if (t && (t.tagName === 'BUTTON' || t.tagName === 'A')) return;      // Enter auf einem Knopf: der Knopf selbst
    if (t && t.tagName === 'TEXTAREA' && !e.ctrlKey) return;            // mehrzeilig: Strg+Enter bestaetigt
    if (t && t.closest && t.closest('.q-select, .q-menu')) return;      // Auswahlliste bedienen
    const b = dlg.querySelector('.mll-default');
    if (b && !b.disabled) { e.preventDefault(); b.click(); }
  } else if (e.key === 'Escape') {
    if (document.querySelector('.q-menu')) return;                       // erst die offene Auswahlliste schliessen
    const b = dlg.querySelector('.mll-cancel');
    if (b && !b.disabled) { e.preventDefault(); e.stopPropagation(); b.click(); }
  } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    if (t && t.tagName === 'BUTTON') {                                   // zwischen den Knoepfen einer Reihe wechseln
      const row = [...t.parentElement.querySelectorAll('button')].filter(x => !x.disabled);
      const i = row.indexOf(t);
      if (i >= 0 && row.length > 1) {
        e.preventDefault();
        row[(i + (e.key === 'ArrowRight' ? 1 : row.length - 1)) % row.length].focus();
      }
    }
  } else if (e.key.length === 1 && !e.ctrlKey && !e.altKey && !e.metaKey) {
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return;
    const b = dlg.querySelector('[data-key="' + e.key.toUpperCase() + '"]');
    if (b && !b.disabled) { e.preventDefault(); b.click(); }
  }
}, true);
