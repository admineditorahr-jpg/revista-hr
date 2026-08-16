export function registrarTelemetria(evento, detalhes = {}) {
  try {
    fetch('/api/telemetria', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ evento, detalhes, timestamp: new Date().toISOString() })
    }).catch(() => {});
  } catch (e) {
    // Falhas silenciosas para não atrapalhar a leitura
  }
}
