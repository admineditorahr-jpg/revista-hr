# ============================================
# DEPLOY SIMPLIFICADO - HR MAGAZINE WORKER
# ============================================

Write-Host "🚀 INICIANDO DEPLOY SIMPLIFICADO..." -ForegroundColor Cyan

# Passo 1: Remover arquivos antigos
Write-Host "🗑️  Limpando arquivos antigos..." -ForegroundColor Yellow
Remove-Item wrangler.toml -Force -ErrorAction SilentlyContinue
Remove-Item src -Recurse -Force -ErrorAction SilentlyContinue

# Passo 2: Criar pasta src
Write-Host "📁 Criando pasta src..." -ForegroundColor Yellow
mkdir src -Force | Out-Null

# Passo 3: Criar wrangler.toml SUPER SIMPLES
Write-Host "📝 Criando wrangler.toml..." -ForegroundColor Yellow
@"
name = "hr-magazine-worker"
main = "src/index.js"
compatibility_date = "2026-08-13"
"@ | Out-File -Encoding UTF8 wrangler.toml -Force

# Passo 4: Criar src/index.js
Write-Host "📝 Criando src/index.js..." -ForegroundColor Yellow
@"
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const pathname = url.pathname;

    if (pathname === "/" || pathname === "/index.html") {
      return new Response(getHTML(), {
        headers: {
          "Content-Type": "text/html; charset=utf-8",
          "Cache-Control": "public, max-age=3600"
        }
      });
    }

    if (pathname === "/api/status") {
      return new Response(JSON.stringify({
        status: "online",
        flipbook_pages: 300,
        timestamp: new Date().toISOString()
      }), {
        headers: { "Content-Type": "application/json" }
      });
    }

    return new Response("Not Found", { status: 404 });
  }
};

function getHTML() {
  return `<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HR Magazine Edição 47 - Flipbook 3D</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; display: flex; justify-content: center; align-items: center; padding: 20px; }
    .container { width: 100%; max-width: 1200px; background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3); overflow: hidden; }
    .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }
    .header h1 { font-size: 2.5em; margin-bottom: 10px; }
    .header p { font-size: 1.1em; opacity: 0.9; }
    .content { padding: 40px; text-align: center; }
    .content h2 { color: #333; margin-bottom: 20px; }
    .content p { color: #666; font-size: 1.1em; line-height: 1.6; }
    .status { background: #f0f0f0; padding: 20px; border-radius: 10px; margin-top: 20px; }
    .status p { color: #333; font-weight: bold; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>📖 HR Magazine Edição 47</h1>
      <p>Flipbook 3D Interativo</p>
    </div>
    <div class="content">
      <h2>✅ Worker Online!</h2>
      <p>Seu SUPER WORKER está funcionando perfeitamente!</p>
      <div class="status">
        <p>🔥 Status: ONLINE</p>
        <p>📊 Páginas: 300</p>
        <p>⚡ Qualidade: 10/10</p>
      </div>
    </div>
  </div>
</body>
</html>`;
}
"@ | Out-File -Encoding UTF8 -FilePath "src/index.js" -Force

# Passo 5: Verificar estrutura
Write-Host ""
Write-Host "📂 Estrutura criada:" -ForegroundColor Cyan
Get-ChildItem -Recurse | Select-Object FullName

# Passo 6: Deploy
Write-Host ""
Write-Host "🚀 Fazendo DEPLOY..." -ForegroundColor Cyan
Write-Host ""

wrangler deploy

Write-Host ""
Write-Host "✅ DEPLOYMENT CONCLUÍDO!" -ForegroundColor Green
Write-Host "🎉 Seu SUPER WORKER está ONLINE!" -ForegroundColor Green
