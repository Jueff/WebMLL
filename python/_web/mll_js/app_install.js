// Datei-Version: 1.00 (2026-12-31) - app_install.js
// Name: app_install.js    Path: _web/mll_js/app_install.js    Version: 1.00    Last Update: 2026-12-31
// Author: Harold Linke    Licence: LGPL V2.1
// History of Change:
//   1.00  2026-12-31  Neu (Version 7.28): Knopf "Als App installieren": Installationsfenster von Chrome und Edge, sonst Angaben für die Anleitung (_web/main/app_install.py)

(function () {
  const KEY = 'mll-app-button', root = document.documentElement.classList;      // KEY: 'installed' oder 'hidden', der Knopf in der Kopfzeile bleibt dann weg
  const stored = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const store = v => { try { if (v) localStorage.setItem(KEY, v); else localStorage.removeItem(KEY); } catch (e) { } show(); };
  const modes = ['standalone', 'minimal-ui', 'window-controls-overlay'].map(m => matchMedia('(display-mode: ' + m + ')'));
  const isApp = () => modes.some(m => m.matches) || navigator.standalone === true;
  let offer = null;                                                             // Angebot des Browsers, gilt nur einmal
  function kind() {
    const ua = navigator.userAgent;
    if (/iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return 'ios';
    if (/Android/.test(ua)) return 'android';
    if (/Edg\//.test(ua)) return 'edge';
    if (/Firefox\//.test(ua)) return 'firefox';
    if (/OPR\//.test(ua)) return 'other';
    if (/Chrome\//.test(ua)) return 'chrome';
    return /Safari\//.test(ua) ? 'safari' : 'other';
  }
  function show() {
    root.toggle('mll-app-offer', isSecureContext && !isApp() && !stored() && kind() !== 'ios' && kind() !== 'android');
    root.toggle('mll-app-can', !!offer);
  }
  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault();
    offer = e;
    if (stored() === 'installed') store(null); else show();                     // der Browser bietet sie wieder an: die App wurde entfernt
  });
  window.addEventListener('appinstalled', () => { offer = null; store('installed'); emitEvent('mll_app_installed', location.hostname); });
  const check = () => { if (isApp() && stored() !== 'installed') store('installed'); else show(); };
  modes.forEach(m => m.addEventListener('change', check));
  check();
  window.mllAppHideButton = () => store('hidden');
  // Muss kurz nach dem Klick des Anwenders laufen, sonst zeigt der Browser sein Fenster nicht
  window.mllAppInstall = async function () {
    const info = {prompt: false, app: isApp(), installed: stored() === 'installed', kind: kind(), secure: isSecureContext, host: location.hostname};
    if (!offer || info.app) return info;
    const e = offer;
    offer = null;
    show();
    try { await Promise.race([e.prompt(), new Promise(r => setTimeout(r, 300))]); info.prompt = true; } catch (err) { console.warn('Installation:', err); }
    return info;
  };
})();
