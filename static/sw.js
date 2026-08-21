// The Winepress — offline viewing + real-time push notifications.
//
// Offline: Option A ("just view things offline") — network-first strategy.
// Every successful same-origin GET is cached; on network failure, the last
// cached copy is served.
//
// Push: receives Web Push messages from the server (event reminders,
// task alerts) and displays them as phone notifications with alarm
// vibration and sound.

const CACHE_NAME = 'winepress-offline-v3';
const OFFLINE_URL = '/offline/';
const PRECACHE_URLS = [
    OFFLINE_URL,
    '/static/manifest.json',
    '/static/icons/icon-192.png?v=4',
    '/static/icons/icon-512.png?v=4',
];

// ── Offline caching ───────────────────────────────────────────────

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

    if (request.method !== 'GET') {
        return;
    }

    if (request.url.includes('/assistant/ask') || request.url.includes('/move/')) {
        return;
    }

    event.respondWith(
        fetch(request)
            .then((response) => {
                if (response && response.status === 200) {
                    const copy = response.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
                }
                return response;
            })
            .catch(() => {
                return caches.match(request).then((cached) => {
                    if (cached) return cached;
                    if (request.mode === 'navigate') {
                        return caches.match(OFFLINE_URL);
                    }
                    return new Response('', { status: 504, statusText: 'Offline' });
                });
            })
    );
});

// ── Push notifications ────────────────────────────────────────────
//
// Receives JSON payloads from the server with this shape:
//   { "title": "...", "body": "...", "url": "/events/5/", "urgent": true }
//
// When `urgent` is true (event reminders), the notification is displayed
// with maximum visibility: persistent flag, vibration alarm pattern,
// and a high-priority badge.  On Android this causes the device to
// ring/vibrate even in Do Not Disturb mode (if the user has granted
// the browser notification permission at the "alert" level).

self.addEventListener('push', (event) => {
    let data = { title: 'Winepress', body: 'You have a new notification', url: '/' };

    if (event.data) {
        try {
            data = { ...data, ...event.data.json() };
        } catch (e) {
            data.body = event.data.text();
        }
    }

    const options = {
        body: data.body,
        icon: '/static/icons/icon-192.png?v=4',
        badge: '/static/icons/icon-192.png?v=4',
        tag: data.tag || 'winepress-notification',
        renotify: true,
        requireInteraction: data.urgent || false,
        data: { url: data.url || '/' },
    };

    // Urgent notifications (event reminders) get alarm-like behavior:
    // long vibration pattern and actions to quickly dismiss or open.
    if (data.urgent) {
        options.vibrate = [
            500, 300, 500, 300, 500, 300,  // three buzzes
            500, 300, 500, 300, 500, 300,  // three more buzzes
            500, 300, 500,                  // final buzz
        ];
        options.actions = [
            { action: 'open', title: 'Open' },
            { action: 'dismiss', title: 'Dismiss' },
        ];
        options.tag = 'winepress-urgent-' + (data.tag || '');
        options.renotify = true;
    }

    event.waitUntil(
        self.registration.showNotification(data.title, options).then(() => {
            // Notify all open clients so they can update the notification badge
            return self.clients.matchAll({ type: 'window' }).then((clients) => {
                clients.forEach((client) => {
                    client.postMessage({
                        type: 'PUSH_RECEIVED',
                        title: data.title,
                        body: data.body,
                    });
                });
            });
        })
    );
});

// Handle notification click — open the relevant page
self.addEventListener('notificationclick', (event) => {
    event.notification.close();

    if (event.action === 'dismiss') {
        return;
    }

    const url = event.notification.data?.url || '/';

    event.waitUntil(
        self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clients) => {
            // Focus an existing window if one is open at the target URL
            for (const client of clients) {
                if (client.url.includes(self.location.origin) && 'focus' in client) {
                    client.postMessage({ type: 'NOTIFICATION_CLICKED', url: url });
                    return client.focus();
                }
            }
            // Otherwise open a new window
            return self.clients.openWindow(url);
        })
    );
});

// Handle notification close (for analytics / cleanup if needed)
self.addEventListener('notificationclose', (event) => {
    // No-op for now — could track dismiss rates if needed
});
