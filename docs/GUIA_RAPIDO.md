# Guia Rápido - HR Magazine Edição 47

## 🚀 Início em 5 Minutos

### 1. Abrir o Flipbook
\\\
https://hr-magazine-worker.hfvr1960.workers.dev/
\\\

### 2. Navegar pelas Páginas
- Clique em "Próxima" ou "Anterior"
- Use as setas do teclado (← →)
- Digite o número da página e clique "Ir"

### 3. Ver o Dashboard
\\\
https://hr-magazine-worker.hfvr1960.workers.dev/api/dashboard
\\\

### 4. Exportar Dados
\\\
https://hr-magazine-worker.hfvr1960.workers.dev/api/export?format=json
\\\

## 📊 Endpoints Principais

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| / | GET | Flipbook 3D |
| /api/telemetry/track | POST | Rastrear evento |
| /api/dashboard | GET | Dashboard Analytics |
| /api/export | GET | Exportar dados |
| /api/config | GET | Configuração |

## 🎯 Casos de Uso

### Caso 1: Rastrear Visualização de Página
\\\ash
curl -X POST https://hr-magazine-worker.hfvr1960.workers.dev/api/telemetry/track \\
  -H "Content-Type: application/json" \\
  -d '{
    "type": "page_viewed",
    "page": 1,
    "timestamp": "2026-08-13T10:00:00Z"
  }'
\\\

### Caso 2: Exportar Dados
\\\ash
curl https://hr-magazine-worker.hfvr1960.workers.dev/api/export?format=json
\\\

## 🔧 Troubleshooting

### Problema: Flipbook não carrega
**Solução:** Verifique se o Worker está online em https://dash.cloudflare.com/

### Problema: Imagens não aparecem
**Solução:** Coloque as imagens em \public/images\ com nomes p0001.jpg até p0060.jpg

### Problema: Alertas não funcionam
**Solução:** Verifique se os webhooks estão configurados corretamente

---

**Última atualização:** 13/08/2026 08:10:17
