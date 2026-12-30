// Datei-Version: 1.00 (2026-12-30) - app_offline.js
// Name: app_offline.js    Path: _web/mll_js/app_offline.js    Version: 1.00    Last Update: 2026-12-30
// Author: Harold Linke    Licence: LGPL V2.1
// History of Change:
//   1.00  2026-12-30  Neu (Version 7.20): Service Worker. Laeuft das Programm nicht, erscheint statt der Fehlerseite des Browsers die eigene Seite (OFFLINE_PAGE, web_app_offline.py)

const PAGE = OFFLINE_PAGE;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  // nur die Startadresse der App und die Abschlussseite; alles andere (Downloads, Rahmen, Bilder) geht unveraendert an den Browser
  const path = new URL(e.request.url).pathname;
  if (e.request.mode !== 'navigate' || e.request.destination !== 'document' || e.request.method !== 'GET' || (path !== '/' && path !== '/beendet')) return;
  e.respondWith(fetch(e.request).catch(() => new Response(PAGE, {headers: {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'}})));
});
