// The Winepress — offline viewing support.
//
// Scope: Option A ("just view things offline") — NOT full offline sync.
// No writes happen here, nothing is queued for later. This purely lets
// pages you've already visited keep loading (from a saved copy) if you
// lose connection, e.g. checking your tasks or the event schedule at a
// venue with bad WiFi.
//
// Strategy: network-first. Always try the real network first (so you get
// fresh data when online), and only fall back to the last-seen cached copy
// of that exact page if the network request fails. Every successful
// same-origin GET response is cached as you browse, so pages become
// available offline automatically just by visiting them once while online.

const CACHE_NAME = 'winepress-offline-v2';
const OFFLINE_URL = '/offline/';
const PRECACHE_URLS = [
    OFFLINE_URL,
    '/static/manifest.json',
    '/static/icons/icon-192.png',
    '/static/icons/icon-512.png',
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS))
    );
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key)))
        )
    );
    self.clients.claim();
});

self.addEventListener('fetch', (event) => {
    const request = event.request;

    // Only handle GET requests — never intercept POST/PUT/DELETE (task
    // updates, form submissions, etc. always go straight to the network,
    // exactly as normal, with no offline queuing).
    if (request.method !== 'GET') {
        return;
    }

    // Skip API/AJAX calls (e.g. the AI assistant, Kanban drag moves) —
    // those should fail normally offline, not silently serve stale data.
    if (request.url.includes('/assistant/ask') || request.url.includes('/move/')) {
        return;
    }

    event.respondWith(
        fetch(request)
            .then((response) => {
                // Got a real response — cache a copy for offline use later,
                // then return the fresh version.
                if (response && response.status === 200) {
                    const copy = response.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
                }
                return response;
            })
            .catch(() => {
                // Network failed (offline). Serve the last cached copy of
                // this exact page if we have one.
                return caches.match(request).then((cached) => {
                    if (cached) return cached;
                    // Nothing cached for this page — for a page navigation,
                    // show a friendly offline notice instead of a browser error.
                    if (request.mode === 'navigate') {
                        return caches.match(OFFLINE_URL);
                    }
                    return new Response('', { status: 504, statusText: 'Offline' });
                });
            })
    );
});
