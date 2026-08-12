
// ============================================
// TELEMETRIA.JS - Google Analytics 4
// ============================================
// Rastreamento de eventos, sessões e comportamento do usuário
// Com suporte a offline e sincronização automática

class AnalyticsManager {
    constructor() {
        this.GA4_ID = 'G-L37E5YR6P3';
        this.localStorageKey = 'hr_magazine_analytics_queue';
        this.sessionId = this.generateSessionId();
        this.userId = this.getUserId();
        this.currentPage = 1;
        this.totalPagesViewed = 0;
        this.dragCount = 0;
        this.sessionStartTime = Date.now();
        this.init();
    }

    init() {
        this.loadGA4Script();
        this.setupEventListeners();
        this.syncOfflineQueue();
        
        window.addEventListener('online', () => {
            console.log('🌐 Voltou online - sincronizando analytics...');
            this.syncOfflineQueue();
        });
        
        window.addEventListener('beforeunload', () => {
            this.trackSessionEnd();
        });
        
        console.log('✅ Analytics Manager inicializado!');
    }

    loadGA4Script() {
        const script = document.createElement('script');
        script.async = true;
        script.src = 'https://www.googletagmanager.com/gtag/js?id=' + this.GA4_ID;
        document.head.appendChild(script);
        
        window.dataLayer = window.dataLayer || [];
        function gtag() { dataLayer.push(arguments); }
        window.gtag = gtag;
        gtag('js', new Date());
        gtag('config', this.GA4_ID, {
            'session_id': this.sessionId,
            'user_id': this.userId,
            'anonymize_ip': true
        });
    }

    setupEventListeners() {
        window.addEventListener('flipbookReady', () => {
            this.trackEvent('flipbook_loaded', {
                'total_pages': 300,
                'session_id': this.sessionId
            });
        });
        
        window.addEventListener('pageChanged', (e) => {
            this.currentPage = e.detail.page;
            this.totalPagesViewed++;
            this.trackPageView(e.detail.page);
        });
    }

    trackPageView(pageNumber) {
        const eventData = {
            'page_number': pageNumber,
            'total_pages_viewed': this.totalPagesViewed,
            'session_duration': Math.round((Date.now() - this.sessionStartTime) / 1000),
            'device_type': this.getDeviceType(),
            'browser': this.getBrowserInfo()
        };
        this.trackEvent('page_view', eventData);
        console.log(`📊 Página ${pageNumber} visualizada`);
    }

    trackEvent(eventName, eventData = {}) {
        const event = {
            name: eventName,
            data: {
                ...eventData,
                'timestamp': new Date().toISOString(),
                'session_id': this.sessionId,
                'user_id': this.userId
            }
        };
        
        if (window.gtag) {
            window.gtag('event', eventName, event.data);
        }
        
        this.queueEvent(event);
        console.log(`📊 Evento rastreado: ${eventName}`, event.data);
    }

    queueEvent(event) {
        try {
            const queue = JSON.parse(localStorage.getItem(this.localStorageKey) || '[]');
            queue.push(event);
            if (queue.length > 100) queue.shift();
            localStorage.setItem(this.localStorageKey, JSON.stringify(queue));
        } catch (error) {
            console.error('Erro ao salvar evento:', error);
        }
    }

    syncOfflineQueue() {
        try {
            const queue = JSON.parse(localStorage.getItem(this.localStorageKey) || '[]');
            if (queue.length === 0) return;
            
            fetch('/api/analytics/batch', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ events: queue, ga4_id: this.GA4_ID })
            }).then((response) => {
                if (response.ok) {
                    localStorage.removeItem(this.localStorageKey);
                    console.log(`✅ ${queue.length} eventos sincronizados!`);
                }
            }).catch((error) => {
                console.error('Erro ao sincronizar:', error);
            });
        } catch (error) {
            console.error('Erro ao processar fila:', error);
        }
    }

    trackSessionEnd() {
        const sessionDuration = Math.round((Date.now() - this.sessionStartTime) / 1000);
        this.trackEvent('session_end', {
            'session_duration': sessionDuration,
            'total_pages_viewed': this.totalPagesViewed,
            'total_drags': this.dragCount
        });
    }

    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    getUserId() {
        let userId = localStorage.getItem('hr_magazine_user_id');
        if (!userId) {
            userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('hr_magazine_user_id', userId);
        }
        return userId;
    }

    getDeviceType() {
        const ua = navigator.userAgent;
        if (/mobile|android|iphone|ipad|phone/i.test(ua.toLowerCase())) {
            return /ipad/i.test(ua) ? 'tablet' : 'mobile';
        }
        return 'desktop';
    }

    getBrowserInfo() {
        const ua = navigator.userAgent;
        if (ua.indexOf('Firefox') > -1) return 'Firefox';
        if (ua.indexOf('Chrome') > -1) return 'Chrome';
        if (ua.indexOf('Safari') > -1) return 'Safari';
        if (ua.indexOf('Edge') > -1) return 'Edge';
        return 'Unknown';
    }
}

// Inicializar
const analyticsManager = new AnalyticsManager();
window.analyticsManager = analyticsManager;
console.log('✅ Google Analytics 4 carregado!');

