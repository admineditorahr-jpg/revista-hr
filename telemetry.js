'use client';

export type TelemetryEvent = {
  type: "visualização_de_página" | "abertura_de_item_company" | "pergunta_feita" | "clique_no_tópico";
  page?: number;
  topic?: string;
  device?: string;
};

/** Envia um evento de telemetria sem bloquear a interface. */
export function track(event: TelemetryEvent) {
  try {
    const body = JSON.stringify({ ...event, ts: Date.now() });
    if (typeof navigator !== "undefined" && navigator.sendBeacon) {
      navigator.sendBeacon("/api/telemetry", new Blob([body], { type: "application/json" }));
    } else {
      void fetch("/api/telemetry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
        keepalive: true,
      });
    }
  } catch {
    /* telemetria nunca deve quebrar a experiência */
  }
}