// Datei-Version: 1.00 (2026-12-24) - scroll.js
// ----------------------------------------------------------------------------------------------
// Name:           scroll.js
// Path:           _web/mll_js/scroll.js
// Version:        1.00
// Last Update:    2026-12-24
// Author:         Harold Linke
// Licence:        LGPL V2.1
// History of Change:
//   1.00  2026-12-24  Neu (Version 6.67, Issue 234): aus webmobaledlib.py herausgelöst, Inhalt unverändert
// ----------------------------------------------------------------------------------------------
// Bildlaufposition der Tabelle, Fehler im Browser melden.
// Bildlaufposition der Tabelle: wird das Grid neu befuellt (Haken gesetzt, Zelle geaendert ...), springt AG Grid sonst an den
// Anfang. mllFreeze merkt sich die Position VOR der Aktualisierung, mllRestore stellt sie danach wieder her. Beim Wechsel auf
// ein anderes Blatt gilt die zuletzt dort gemerkte Position (neues Blatt: ganz oben).

// JavaScript-Fehler im Browser (zum Beispiel ein AG-Grid-Aufruf, den die Version nicht kennt) ins Protokoll des Servers melden
window.mllErrCount = 0;
window.mllReportError = function (msg) {
  if (window.mllErrCount < 20 && typeof emitEvent === 'function') { window.mllErrCount++; emitEvent('mll_jserror', String(msg)); }
};
window.addEventListener('error', function (e) { window.mllReportError(e.message + ' (' + (e.filename || '?') + ':' + (e.lineno || '?') + ')'); });
window.addEventListener('unhandledrejection', function (e) {
  var r = e.reason; window.mllReportError('Promise: ' + (r && (r.stack || r.message) ? (r.stack || r.message) : r));
});
window.mllScroll = {}; window.mllCur = ''; window.mllFrozen = false; window.mllFrozenTop = 0;
window.mllGuard = {el: null, top: 0, until: 0};
window.mllLast = new WeakMap(); window.mllSeen = new WeakSet();
window.mllTrace = {until: 0, n: 0, t0: 0};
window.mllTraceLog = function (msg) {
  var tr = window.mllTrace;
  if (window.mllDebugOn && Date.now() < tr.until && tr.n < 80) { tr.n++; window.mllDebug('t=' + (Date.now() - tr.t0) + 'ms ' + msg); }
};
window.mllTops = function () {
  var s = window.mllScrollers().map(function (el) { return el.className.split(' ')[0] + '=' + el.scrollTop; });
  var sc = document.scrollingElement, nc = document.querySelector('.nicegui-content');
  s.push('Seite=' + (sc ? sc.scrollTop : '?')); s.push('nicegui-content=' + (nc ? nc.scrollTop : '?'));
  return s.join(', ');
};
window.mllDebugOn = false;
window.mllDebug = function (msg) { if (window.mllDebugOn && typeof emitEvent === 'function') emitEvent('mll_debug', msg); };
window.mllDescribe = function (el) {
  return el.tagName.toLowerCase() + '.' + String(el.className).split(' ').join('.') +
         ' (scrollHeight ' + el.scrollHeight + ', clientHeight ' + el.clientHeight + ')';
};
// Alle senkrecht scrollbaren Elemente im Grid. Je nach AG-Grid-Version scrollt .ag-body-viewport oder ein eigener Bereich fuer
// die senkrechte Bildlaufleiste: deshalb nicht ein bestimmtes Element annehmen, sondern danach suchen.
window.mllScrollers = function () {
  var root = document.querySelector('.ag-root-wrapper'), out = [];
  if (!root) return out;
  var all = root.querySelectorAll('*');
  for (var i = 0; i < all.length; i++) {
    var el = all[i];
    if (el.scrollHeight > el.clientHeight + 4) {
      var oy = getComputedStyle(el).overflowY;
      if (oy === 'auto' || oy === 'scroll') out.push(el);
    }
  }
  return out;
};
window.mllVp = function () {
  var best = null;
  window.mllScrollers().forEach(function (el) { if (!best || el.scrollHeight > best.scrollHeight) best = el; });
  return best;
};
(function () {
  // Bildlaufereignisse bubbeln nicht: im Capture-Modus am document abfangen, egal welches Element im Grid scrollt
  document.addEventListener('scroll', function (e) {
    var t = e.target;
    var isDoc = (t === document || t === document.documentElement || t === document.body);
    if (window.mllDebugOn && t) {
      var inG = !isDoc && t.closest && t.closest('.ag-root-wrapper');
      var cls = String(t.className || '');
      if (isDoc || inG || /nicegui-content|q-page|q-layout/.test(cls)) {
        var cv = isDoc ? (document.scrollingElement ? document.scrollingElement.scrollTop : 0) : t.scrollTop;
        window.mllTraceLog('Bildlauf ' + (isDoc ? 'Seite' : window.mllDescribe(t)) + ' auf ' + cv + ' (vorher ' + (window.mllLast.get(t) || 0) +
                           ') frozen=' + window.mllFrozen);
      }
    }
    if (!t || !t.closest || !t.closest('.ag-root-wrapper')) return;
    var cur = t.scrollTop, prev = window.mllLast.get(t) || 0, g = window.mllGuard;
    if (window.mllDebugOn && !window.mllSeen.has(t) && t.scrollHeight > t.clientHeight + 4) {
      window.mllSeen.add(t); window.mllDebug('Bildlauf-Element: ' + window.mllDescribe(t));
    }
    if (cur < 5 && prev > 100) {
      window.mllDebug('Sprung nach oben: ' + window.mllDescribe(t) + ' von ' + prev + ' auf ' + cur + ' | frozen=' + window.mllFrozen +
                      ' | Wachposten aktiv=' + (Date.now() < g.until) + ' clickTop=' + g.top);
      // Unerwarteter Sprung an den Anfang kurz nach einem Klick oder einer Taste in der Tabelle: rueckgaengig machen
      if (Date.now() < g.until && g.top > 100 && !window.mllFrozen && t === g.el) { t.scrollTop = g.top; cur = t.scrollTop; }
    }
    if (!window.mllFrozen && t.scrollHeight > t.clientHeight + 4) window.mllScroll[window.mllCur] = cur;
    window.mllLast.set(t, cur);
  }, true);
  function arm(e) {
    var t = e.target;
    if (t && t.closest && t.closest('.ag-root-wrapper')) {
      window.mllTrace = {until: Date.now() + 3000, n: 0, t0: Date.now()};
      window.mllTraceLog(e.type + ' im Grid, Positionen: ' + window.mllTops());
      var vp = window.mllVp();
      window.mllGuard.el = vp; window.mllGuard.top = vp ? vp.scrollTop : 0;
      window.mllGuard.until = Date.now() + 2500;
      var a = window.mllAnchor();
      if (a && typeof emitEvent === 'function') emitEvent('mll_anchor', {idx: a.idx, off: a.off, sheet: window.mllCur});
    }
  }
  document.addEventListener('focusin', function (e) {
    window.mllTraceLog('Fokus auf ' + (e.target && e.target.tagName ? e.target.tagName.toLowerCase() + '.' + String(e.target.className).split(' ')[0] : '?'));
  }, true);
  document.addEventListener('pointerdown', arm, true);
  document.addEventListener('keydown', arm, true);
  // v4.84: Ankerzeile auch beim Druck auf einen Knopf ausserhalb der Tabelle (Zeile einfuegen) und nach jedem Bildlauf melden, damit sie nie veraltet ist
  function sendAnchor() {
    var a = window.mllAnchor();
    if (a && typeof emitEvent === 'function') emitEvent('mll_anchor', {idx: a.idx, off: a.off, sheet: window.mllCur});
  }
  document.addEventListener('pointerdown', function (e) {
    if (!(e.target && e.target.closest && e.target.closest('.ag-root-wrapper'))) sendAnchor();
  }, true);
  var anchorTimer = null;
  document.addEventListener('scroll', function (e) {
    var t = e.target;
    if (!t || !t.closest || !t.closest('.ag-root-wrapper') || window.mllFrozen) return;
    if (anchorTimer) clearTimeout(anchorTimer);
    anchorTimer = setTimeout(sendAnchor, 200);
  }, true);
  // Bewusstes Scrollen (Mausrad, Touch) beendet den Wachposten sofort
  ['wheel', 'touchmove'].forEach(function (t) {
    document.addEventListener(t, function () { window.mllGuard.until = 0; }, {capture: true, passive: true});
  });
})();
// Fehlersuche (MLL_DEBUG_SCROLL): meldet, wer im Grid scrollt (scrollTop, scrollTo, scrollBy, scrollIntoView)
window.mllInstallDebugHook = function () {
  function inGrid(el) { return el && el.closest && el.closest('.ag-root-wrapper'); }
  function where() { return (new Error().stack || '').split('\n').slice(2, 8).join(' <- '); }
  var d = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollTop');
  Object.defineProperty(Element.prototype, 'scrollTop', {
    get: d.get, configurable: true,
    set: function (v) {
      if (inGrid(this) && v < 5 && d.get.call(this) > 100) {
        window.mllDebug('scrollTop = ' + v + ' gesetzt auf ' + window.mllDescribe(this) + ' (vorher ' + d.get.call(this) + ') von: ' + where());
      }
      d.set.call(this, v);
    }
  });
  ['scrollTo', 'scrollBy', 'scrollIntoView'].forEach(function (name) {
    var orig = Element.prototype[name];
    Element.prototype[name] = function () {
      if (inGrid(this)) window.mllDebug(name + '(' + Array.prototype.slice.call(arguments).map(function (a) { return JSON.stringify(a); }).join(', ') +
                                         ') auf ' + window.mllDescribe(this) + ' von: ' + where());
      return orig.apply(this, arguments);
    };
  });
};
// Ankerzeile: erste sichtbare Zeile der Tabelle (AG-Grid-Zeilenindex) und Abstand ihres Oberrands zum sichtbaren Bereich.
// Die Pixelposition taugt zum Wiederherstellen nicht, wenn sich Zeilenhoehen oder der Aufbau aendern; ueber den Zeilenindex
// findet AG Grid die Stelle selbst (ensureIndexVisible auf dem Server).
window.mllAnchor = function () {
  var vp = window.mllVp();
  if (!vp) return null;
  var vr = vp.getBoundingClientRect(), best = null;
  document.querySelectorAll('.ag-root-wrapper .ag-center-cols-container .ag-row').forEach(function (row) {
    var r = row.getBoundingClientRect(), idx = parseInt(row.getAttribute('row-index'), 10);
    if (r.bottom > vr.top + 1 && !isNaN(idx) && (best === null || idx < best.idx)) best = {idx: idx, off: Math.max(0, vr.top - r.top)};
  });
  return best;
};
window.mllAdjust = function (off) {
  setTimeout(function () {
    window.mllScrollers().forEach(function (el) { el.scrollTop = el.scrollTop + off; });
    window.mllTraceLog('mllAdjust(' + off + ') Positionen: ' + window.mllTops());
  }, 40);
};
window.mllFreeze = function (name) {
  window.mllTraceLog('mllFreeze(' + name + ') Positionen: ' + window.mllTops());
  var vp = window.mllVp();
  // Zielposition = die zuletzt VOM BENUTZER erreichte Position (aus den Bildlaufereignissen). Die aktuelle Position des Elements
  // taugt nicht: Der Browser setzt sie ohne Ereignis auf 0, wenn AG Grid die Zeilen neu aufbaut, und das passiert hier schon,
  // bevor dieser Aufruf beim Browser ankommt (Protokoll Version 1.02: Klick bei 1400, mllFreeze liest 0).
  var seen = window.mllScroll[name], live = vp ? vp.scrollTop : 0;
  window.mllFrozenTop = (name === window.mllCur) ? (seen !== undefined ? seen : live) : (seen || 0);
  window.mllCur = name; window.mllFrozen = true;
};
window.mllRestore = function () {
  var tries = 0, top = window.mllFrozenTop, stop = false;
  var halt = function () { stop = true; };
  // Greift der Benutzer waehrend der Wiederherstellung selbst ein, wird sie sofort beendet
  ['wheel', 'touchmove', 'mousedown', 'keydown'].forEach(function (t) { window.addEventListener(t, halt, {once: true, capture: true}); });
  var done = function () {
    ['wheel', 'touchmove', 'mousedown', 'keydown'].forEach(function (t) { window.removeEventListener(t, halt, true); });
    var vp = window.mllVp();
    var skipped = window.mllSkipRestore; window.mllSkipRestore = false;   // v3.34: die Suche hat die Wiederherstellung abgebrochen (Sprung zum Treffer auf einem anderen Blatt)
    window.mllScroll[window.mllCur] = (stop || skipped) ? (vp ? vp.scrollTop : top) : top;  // v3.34
    window.mllFrozen = false;
    window.mllTraceLog('Wiederherstellung beendet (Ziel ' + top + ', abgebrochen=' + stop + ') Positionen: ' + window.mllTops());
  };
  var apply = function () {
    if (window.mllSkipRestore) { stop = true; }   // v3.34: nicht auf die alte Position zurueckstellen
    if (!stop) {
      window.mllScrollers().forEach(function (el) { if (Math.abs(el.scrollTop - top) > 1) el.scrollTop = top; });
    }
    if (!stop && ++tries < 30) { setTimeout(apply, 50); } else { done(); }     // bis zu 1,5 s nachfuehren
  };
  setTimeout(apply, 0);
};
