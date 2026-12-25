// Datei-Version: 1.00 (2026-12-24) - clipboard.js
// ----------------------------------------------------------------------------------------------
// Name:           clipboard.js
// Path:           _web/mll_js/clipboard.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Zwischenablage.
// Zwischenablage (3.57): navigator.clipboard gibt es nur in sicheren Kontexten (https oder localhost). Beim Zugriff ueber http://<raspi>:Port (zum Beispiel
// Edge vom PC auf den Raspberry Pi) fehlt es, Kopieren und Einfuegen schlugen mit "The browser denied access to clipboard" fehl. Deshalb merkt sich die Seite
// den kopierten Text zusaetzlich selbst (window.mllClipText, sessionStorage) und nimmt ihn beim Einfuegen, wenn die System-Zwischenablage nicht lesbar ist.

window.mllClipText = '';
try { window.mllClipText = sessionStorage.getItem('mllClip') || ''; } catch (e) {}
window.mllClipSet = function (t) {
  window.mllClipText = t;
  try { sessionStorage.setItem('mllClip', t); } catch (e) {}
  try {
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).catch(function () {}); return; }
    var a = document.createElement('textarea'); a.value = t; a.style.position = 'fixed'; a.style.opacity = '0';
    document.body.appendChild(a); a.select(); document.execCommand('copy'); document.body.removeChild(a);
  } catch (e) {}
};
window.mllClipGet = async function () {
  try {
    if (navigator.clipboard && window.isSecureContext) { var t = await navigator.clipboard.readText(); if (t !== undefined && t !== null) return t; }
  } catch (e) {}
  return window.mllClipText || '';
};
