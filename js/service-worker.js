const CACHE_NAME = 'hr-magazine-v1';
self.addEventListener('install', (event) => {
    console.log('✅ Service Worker instalado!');
    event.waitUntil(self.skipWaiting());
});
self.addEventListener('activate', (event) => {
    event.waitUntil(self.clients.claim());
});
