'use client';

/**
 * Módulo de Telemetria e Contexto Regional da IA do Bem
 * Precisão total para adaptação de dialetos, culinária e cultura local.
 */
export function track(event) {
  try {
    if (typeof window === 'undefined') return;

    const payload = JSON.stringify({
      ...event,
      timestamp: event.timestamp || Date.now(),
      viewport: `${window.innerWidth}x${window.innerHeight}`,
      userAgent: navigator.userAgent || 'unknown',
    });

    // Envio prioritário sem bloquear a interface de leitura
    if (navigator.sendBeacon) {
      const blob = new Blob([payload], { type: 'application/json' });
      const success = navigator.sendBeacon('/api/telemetry', blob);
      if (success) return;
    }

    // Fallback de alta resiliência
    if (typeof fetch !== 'undefined') {
      void fetch('/api/telemetry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: payload,
        keepalive: true,
      }).catch((error) => {
        console.debug('Telemetry fallback exception:', error);
      });
    }
  } catch (error) {
    // Blindagem total: nenhuma falha de telemetria afeta o leitor ou a IA
    console.debug('Telemetry core safeguard:', error);
  }
}