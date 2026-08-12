
// Service Worker - PWA + Cache de Imagens
const CACHE_NAME = 'hr-magazine-v1';
const RUNTIME_CACHE = 'hr-magazine-runtime-v1';
const IMAGE_CACHE = 'hr-magazine-images-v1';

// Arquivos essenciais para cache
const ESSENTIAL_FILES = [
    '/',
    '/index.html',
    '/js/config.js',
    '/js/viewer.js',
    '/js/analytics.js',
    '/css/style.css',
    '/manifest.json'
];

// Instalar Service Worker
self.addEventListener('install', (event) => {
    console.log('🔧 Service Worker instalando...');
    
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            console.log('📦 Cacheando arquivos essenciais...');
            return cache.addAll(ESSENTIAL_FILES);
        }).then(() => {
            console.log('✅ Service Worker instalado com sucesso!');
            return self.skipWaiting();
        }).catch((error) => {
            console.error('❌ Erro ao instalar Service Worker:', error);
        })
    );
});

// Ativar Service Worker
self.addEventListener('activate', (event) => {
    console.log('🚀 Service Worker ativando...');
    
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.map((cacheName) => {
                    // Remover caches antigos
                    if (cacheName !== CACHE_NAME && 
                        cacheName !== RUNTIME_CACHE && 
                        cacheName !== IMAGE_CACHE) {
                        console.log('🗑️ Removendo cache antigo:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        }).then(() => {
            console.log('✅ Service Worker ativado!');
            return self.clients.claim();
        })
    );
});

// Estratégia de Fetch - Network First para HTML/JS/CSS, Cache First para Imagens
self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);
    
    // Ignorar requisições de outros domínios (exceto CDNs)
    if (url.origin !== location.origin && 
        !url.hostname.includes('cdn.babylonjs.com') &&
        !url.hostname.includes('googleapis.com')) {
        return;
    }
    
    // Estratégia para imagens (Cache First)
    if (request.destination === 'image' || url.pathname.includes('/jpg/')) {
        event.respondWith(
            caches.open(IMAGE_CACHE).then((cache) => {
                return cache.match(request).then((response) => {
                    if (response) {
                        console.log('📸 Imagem do cache:', url.pathname);
                        return response;
                    }
                    
                    // Se não estiver em cache, buscar da rede
                    return fetch(request).then((networkResponse) => {
                        // Clonar resposta para cache
                        if (networkResponse && networkResponse.status === 200) {
                            cache.put(request, networkResponse.clone());
                            console.log('📸 Imagem cacheada:', url.pathname);
                        }
                        return networkResponse;
                    }).catch(() => {
                        // Se falhar, retornar imagem placeholder
                        console.warn('⚠️ Imagem não disponível:', url.pathname);
                        return new Response(
                            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1536"><rect fill="#ddd" width="1024" height="1536"/><text x="512" y="768" font-size="48" fill="#999" text-anchor="middle" dominant-baseline="middle">Imagem não disponível</text></svg>',
                            { headers: { 'Content-Type': 'image/svg+xml' } }
                        );
                    });
                });
            })
        );
        return;
    }
    
    // Estratégia para HTML/JS/CSS (Network First)
    event.respondWith(
        fetch(request)
            .then((networkResponse) => {
                // Se sucesso, cachejar e retornar
                if (networkResponse && networkResponse.status === 200) {
                    const cacheName = request.destination === 'document' ? RUNTIME_CACHE : CACHE_NAME;
                    caches.open(cacheName).then((cache) => {
                        cache.put(request, networkResponse.clone());
                    });
                }
                return networkResponse;
            })
            .catch(() => {
                // Se falhar, tentar cache
                return caches.match(request).then((cachedResponse) => {
                    if (cachedResponse) {
                        console.log('📦 Usando cache offline:', url.pathname);
                        return cachedResponse;
                    }
                    
                    // Se não houver cache, retornar página offline
                    if (request.destination === 'document') {
                        return caches.match('/index.html');
                    }
                    
                    return new Response('Recurso não disponível offline', {
                        status: 503,
                        statusText: 'Service Unavailable'
                    });
                });
            })
    );
});

// Sincronização em background (para analytics offline)
self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-analytics') {
        event.waitUntil(
            // Sincronizar dados de analytics quando voltar online
            fetch('/api/sync-analytics', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            }).then(() => {
                console.log('✅ Analytics sincronizado!');
            }).catch((error) => {
                console.error('❌ Erro ao sincronizar analytics:', error);
            })
        );
    }
});

// Notificações Push (opcional)
self.addEventListener('push', (event) => {
    const data = event.data ? event.data.json() : {};
    const options = {
        body: data.body || 'Nova edição da HR Magazine disponível!',
        icon: '/icon-192x192.png',
        badge: '/badge-72x72.png',
        tag: 'hr-magazine-notification',
        requireInteraction: false
    };
    
    event.waitUntil(
        self.registration.showNotification('HR Magazine', options)
    );
});

// Clique em notificação
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    event.waitUntil(
        clients.matchAll({ type: 'window' }).then((clientList) => {
            // Se já houver janela aberta, focar nela
            for (let client of clientList) {
                if (client.url === '/' && 'focus' in client) {
                    return client.focus();
                }
            }
            // Caso contrário, abrir nova janela
            if (clients.openWindow) {
                return clients.openWindow('/');
            }
        })
    );
});

console.log('✅ Service Worker carregado e pronto!');

