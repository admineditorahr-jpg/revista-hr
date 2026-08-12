
@echo off
chcp 65001 >nul
title HR Magazine — Deploy Cloudflare

echo ═══════════════════════════════════════════════════════
echo 🚀 HR MAGAZINE — DEPLOY CLOUDFLARE PAGES
echo    Quick + Helio • IA do Bem
echo ═══════════════════════════════════════════════════════
echo.

:: Configuração
set PASTA=D:\upload-revista
set PROJETO=revista-hr

:: Verificar pasta
if not exist "%PASTA%" (
    echo ❌ Pasta não encontrada: %PASTA%
    pause
    exit /b 1
)

cd /d "%PASTA%"

:: Verificar arquivos essenciais
echo 📋 Verificando arquivos...
echo.

if exist "index.html" (echo    ✅ index.html) else (echo    ❌ index.html FALTANDO! & goto :erro)
if exist "flip.html" (echo    ✅ flip.html) else (echo    ❌ flip.html FALTANDO! & goto :erro)
if exist "rotinas.html" (echo    ✅ rotinas.html) else (echo    ❌ rotinas.html FALTANDO! & goto :erro)
if exist "manifesto.json" (echo    ✅ manifesto.json) else (echo    ❌ manifesto.json FALTANDO! & goto :erro)
if exist "paginas\p0001.webp" (echo    ✅ paginas/p0001.webp) else (
    if exist "paginas\p0001.jpg" (echo    ✅ paginas/p0001.jpg) else (echo    ⚠️ Nenhuma página encontrada!)
)

echo.

:: Contar arquivos
set /a count=0
for %%f in (paginas\*.webp) do set /a count+=1
for %%f in (paginas\*.jpg) do set /a count+=1
echo    📄 Imagens encontradas: %count%

set /a txts=0
for %%f in (paginas\*.txt) do set /a txts+=1
echo    🔤 Arquivos OCR (.txt): %txts%

set /a mp4s=0
for %%f in (mp4\*.mp4) do set /a mp4s+=1
echo    🎬 Vídeos (.mp4): %mp4s%

echo.
echo ═══════════════════════════════════════════════════════

:: Calcular tamanho total
echo.
echo 📊 Calculando tamanho...
set size=0
for /r "%PASTA%" %%f in (*) do set /a size+=%%~zf 2>nul
echo    💾 Tamanho total da pasta: verificar manualmente
echo.

:: Confirmação
echo ═══════════════════════════════════════════════════════
echo.
echo    🌐 Destino: %PROJETO%.pages.dev
echo    📁 Origem: %PASTA%
echo.
echo ═══════════════════════════════════════════════════════
echo.
set /p confirma="🚀 Confirma deploy? (S/N): "
if /i not "%confirma%"=="S" (
    echo.
    echo ❌ Deploy cancelado.
    pause
    exit /b 0
)

echo.
echo 🚀 Iniciando deploy...
echo.

:: Deploy via Wrangler
npx wrangler pages deploy . --project-name=%PROJETO%

if %errorlevel%==0 (
    echo.
    echo ═══════════════════════════════════════════════════════
    echo 🎉 DEPLOY CONCLUÍDO COM SUCESSO!
    echo.
    echo    🌐 https://%PROJETO%.pages.dev
    echo    📅 %date% %time%
    echo ═══════════════════════════════════════════════════════
    echo.
    echo    Abrindo no navegador...
    start https://%PROJETO%.pages.dev
) else (
    echo.
    echo ❌ Erro no deploy! Verifique o terminal acima.
)

echo.
pause
exit /b 0

:erro
echo.
echo ❌ Arquivos essenciais faltando! Corrija antes de subir.
echo.
pause
exit /b 1

