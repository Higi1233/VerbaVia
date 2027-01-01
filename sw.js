/* VerbaVia Hardened SPA Service Worker (Offline PWA + Safe Supabase Bypass) */
const CACHE_VERSION = 'verbavia-20261231b15c';
const PRECACHE_URLS = [
  '/',
  '/index.html',
  '/manifest.json',
  '/favicon.svg',
  '/css/app.css?v=20261231b15c',
  '/js/id-migration-v7d.js?v=20261231b15c',
  '/js/retention-engine.js?v=20261231b15c',
  '/js/state.js?v=20261231b15c',
  '/js/data-vocab.js?v=20261231b15c',
  '/js/analytics-pro.js?v=20261231b15c',
  '/js/daily-review.js?v=20261231b15c',
  '/js/error-log-gate.js?v=20261231b15c',
  '/js/cloze-traps.js?v=20261231b15c',
  '/js/shadowing-coach.js?v=20261231b15c',
  '/js/units-confusables.js?v=20261231b15c',
  '/js/exam-coach.js?v=20261231b15c',
  '/js/graded-readers.js?v=20261231b15c',
  '/js/active-drills.js?v=20261231b15c',
  '/js/conj-translator.js?v=20261231b15c',
  '/js/verb-conjugator.js?v=20261231b15c',
  '/js/grammar-pro.js?v=20261231b15c',
  '/js/grammar-data-de.js?v=20261231b15c',
  '/js/grammar-data-es.js?v=20261231b15c',
  '/js/grammar-data-fr.js?v=20261231b15c',
  '/js/lazy-loader.js?v=20261231b15c',
  '/js/data-verbs.js?v=20261231b15c',
  '/js/data-exams.js?v=20261231b15c',
  '/js/app-core.js?v=20261231b15c',
  '/js/app-exams.js?v=20261231b15c'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) =>
      Promise.allSettled(PRECACHE_URLS.map((url) => cache.add(url)))
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  let url;
  try {
    url = new URL(req.url);
  } catch (_err) {
    return;
  }

  // CRITICAL: Never intercept cross-origin requests (Supabase auth/sync, CDNs, fonts)
  if (url.origin !== self.location.origin) return;

  // 1. SPA HTML navigations (/french/a1, /german/b2, /spanish/exams/b1): Network-first, fallback to cached app shell
  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const clone = res.clone();
            caches.open(CACHE_VERSION).then((c) => c.put('/index.html', clone)).catch(() => {});
          }
          return res;
        })
        .catch(() => caches.match('/index.html').then((cached) => cached || caches.match('/')))
    );
    return;
  }

  // 2. Static CEFR deck JSONs: Versioned Cache-First (auto-invalidated on every CACHE_VERSION bump)
  if (url.pathname.startsWith('/decks/') && !url.pathname.endsWith('manifest.json')) {
    event.respondWith(
      caches.match(req).then((cached) => {
        if (cached) return cached;
        return fetch(req).then((res) => {
          if (res && res.ok) {
            const clone = res.clone();
            caches.open(CACHE_VERSION).then((c) => c.put(req, clone)).catch(() => {});
          }
          return res;
        });
      })
    );
    return;
  }

  // 3. App assets (JS, CSS, manifest, favicon): Network-First so deploys apply immediately, cache fallback offline
  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res && res.ok) {
          const clone = res.clone();
          caches.open(CACHE_VERSION).then((c) => c.put(req, clone)).catch(() => {});
        }
        return res;
      })
      .catch(() => caches.match(req))
  );
});
