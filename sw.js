// Sube el número de versión cuando cambies archivos
const CACHE_NAME = 'apuntes-v7';
const PRECACHE = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  // Las llamadas a la API de sincronización nunca se cachean
  if (url.pathname.indexOf('/api/') !== -1) return;

  // Navegación: primero caché para abrir al instante; actualiza en segundo plano
  if (event.request.mode === 'navigate') {
    const cachePromise = caches.open(CACHE_NAME);
    const network = fetch(event.request).then((response) => {
      if (response && response.ok) {
        const copy = response.clone();
        cachePromise.then((cache) => Promise.all([
          cache.put('./index.html', copy.clone()),
          cache.put(event.request, copy.clone())
        ])).catch(() => {});
      }
      return response;
    }).catch(() => null);
    event.waitUntil(network);
    event.respondWith((async () => {
      const cache = await cachePromise;
      const cached = await cache.match('./index.html') || await cache.match(event.request);
      if (cached) return cached;
      return (await network) || cache.match('./index.html');
    })());
    return;
  }

  // Recursos propios: caché primero
  if (url.origin === self.location.origin) {
    event.respondWith(
      caches.match(event.request).then((cached) => {
        if (cached) return cached;
        return fetch(event.request).then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          }
          return response;
        });
      })
    );
  }
});
