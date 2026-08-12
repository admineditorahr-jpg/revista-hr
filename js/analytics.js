class AnalyticsManager {
    constructor() {
        this.GA4_ID = 'G-L37E5YR6P3';
        console.log('✅ Analytics Manager inicializado!');
    }
}
const analyticsManager = new AnalyticsManager();
window.analyticsManager = analyticsManager;
