
// Google Analytics 4 + Cache Local para Offline
class AnalyticsManager {
    constructor() {
        this.GA4_ID = 'G-L37E5YR6P3'; // Google Analytics 4 ID
        this.localStorageKey = 'hr_magazine_analytics_queue';
        this.sessionId = this.generateSessionId();
        this.userId = this.getUserId();
        this.pageStartTime = Date.now();
        this.currentPage = 1;
        this.totalPagesViewed = 0;
        this.dragCount = 0;
        this.sessionStartTime = Date.now();
        
        this.init();
    }

    init() {
        // Carregar GA4 script
        this.loadGA4Script();
        
        // Inicializar eventos
        this.setupEventListeners();
        
        // Sincronizar fila offline
        this.syncOfflineQueue();
        
        // Detectar quando voltar online
        window.addEventListener('online', () => {
            console.log('🌐 Voltou online - sincronizando analytics...');
            this.syncOfflineQueue();
        });
        
        // Rastrear saída da página
        window.addEventListener('beforeunload', () => {
            this.trackSessionEnd();
        });
        
        console.log('✅ Analytics Manager inicializado!');
    }

    loadGA4Script() {
        // Script do GA4
        const script = document.createElement('script');
        script.async = true;
        script.src = 'https://www.googletagmanager.com/gtag/js?id=' + this.GA4_ID;
        document.head.appendChild(script);
        
        // Configurar gtag
        window.dataLayer = window.dataLayer || [];
        function gtag() { dataLayer.push(arguments); }
        window.gtag = gtag;
        gtag('js', new Date());
        gtag('config', this.GA4_ID, {
            'session_id': this.sessionId,
            'user_id': this.userId,
            'anonymize_ip': true,
            'allow_google_signals': false,
            'allow_ad_personalization_signals': false
        });
    }

    setupEventListeners() {
        // Rastrear quando página é carregada
        window.addEventListener('flipbookReady', () => {
            this.trackEvent('flipbook_loaded', {
                'total_pages': 300,
                'session_id': this.sessionId
            });
        });
        
        // Rastrear mudança de página
        window.addEventListener('pageChanged', (e) => {
            this.currentPage = e.detail.page;
            this.totalPagesViewed++;
            this.trackPageView(e.detail.page);
        });
        
        // Rastrear arrasto
        window.addEventListener('pageDragged', (e) => {
            this.dragCount++;
            this.trackEvent('page_drag', {
                'drag_count': this.dragCount,
                'direction': e.detail.direction,
                'distance': e.detail.distance
            });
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
                'user_id': this.userId,
                'url': window.location.href,
                'referrer': document.referrer,
                'language': navigator.language,
                'timezone': Intl.DateTimeFormat().resolvedOptions().timeZone
            }
        };
        
        // Enviar para GA4
        if (window.gtag) {
            window.gtag('event', eventName, event.data);
        }
        
        // Salvar em fila local (para offline)
        this.queueEvent(event);
        
        console.log(`📊 Evento rastreado: ${eventName}`, event.data);
    }

    queueEvent(event) {
        try {
            const queue = JSON.parse(localStorage.getItem(this.localStorageKey) || '[]');
            queue.push(event);
            
            // Manter apenas últimos 100 eventos
            if (queue.length > 100) {
                queue.shift();
            }
            
            localStorage.setItem(this.localStorageKey, JSON.stringify(queue));
        } catch (error) {
            console.error('Erro ao salvar evento em fila:', error);
        }
    }

    syncOfflineQueue() {
        try {
            const queue = JSON.parse(localStorage.getItem(this.localStorageKey) || '[]');
            
            if (queue.length === 0) return;
            
            // Enviar eventos em lote
            fetch('/api/analytics/batch', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    events: queue,
                    ga4_id: this.GA4_ID
                })
            }).then((response) => {
                if (response.ok) {
                    // Limpar fila após sucesso
                    localStorage.removeItem(this.localStorageKey);
                    console.log(`✅ ${queue.length} eventos sincronizados!`);
                }
            }).catch((error) => {
                console.error('Erro ao sincronizar fila:', error);
            });
        } catch (error) {
            console.error('Erro ao processar fila offline:', error);
        }
    }

    trackSessionEnd() {
        const sessionDuration = Math.round((Date.now() - this.sessionStartTime) / 1000);
        
        this.trackEvent('session_end', {
            'session_duration': sessionDuration,
            'total_pages_viewed': this.totalPagesViewed,
            'total_drags': this.dragCount,
            'pages_per_minute': (this.totalPagesViewed / (sessionDuration / 60)).toFixed(2)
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

    // Métodos públicos para rastreamento customizado
    trackCustomEvent(eventName, eventData = {}) {
        this.trackEvent(eventName, eventData);
    }

    trackError(errorMessage, errorStack = '') {
        this.trackEvent('error', {
            'error_message': errorMessage,
            'error_stack': errorStack,
            'page_number': this.currentPage
        });
    }

    trackPerformance(metricName, metricValue) {
        this.trackEvent('performance_metric', {
            'metric_name': metricName,
            'metric_value': metricValue
        });
    }
}

// Inicializar Analytics Manager globalmente
const analyticsManager = new AnalyticsManager();
window.analyticsManager = analyticsManager;

console.log('✅ Google Analytics 4 + Cache Local carregado!');

