
"""
═══════════════════════════════════════════════════════
FATIADOR — HR Magazine
Pipeline: PDF → Imagem → WebP → OCR → TXT → Manifesto
Regra: p0001 até final do PDF
═══════════════════════════════════════════════════════
Requisitos:
    pip install pymupdf pillow
    Tesseract-OCR instalado (já tem)
    ImageMagick instalado (já tem)
═══════════════════════════════════════════════════════
"""

import os
import sys
import json
import subprocess
import time
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("❌ Instale PyMuPDF: pip install pymupdf")
    sys.exit(1)

try:
    from PIL import Image
except ImportError:
    print("❌ Instale Pillow: pip install pillow")
    sys.exit(1)


# ═══ CONFIGURAÇÃO ═══
CONFIG = {
    "pasta_saida": "paginas",
    "pasta_mp4": "mp4",
    "prefixo": "p",
    "digitos": 4,
    "dpi": 200,
    "largura_max": 1400,
    "qualidade_webp": 72,
    "qualidade_jpg": 82,
    "formato_padrao": "webp",
    "tesseract_cmd": "tesseract",
    "idioma_ocr": "por+eng",
    "gerar_jpg_fallback": True,
    "gerar_thumb": True,
    "thumb_largura": 150,
}


def gerar_id(num):
    """Gera ID padronizado: p0001, p0002, etc."""
    return f"{CONFIG['prefixo']}{str(num).padStart(CONFIG['digitos'], '0')}" if hasattr(str, 'padStart') else f"{CONFIG['prefixo']}{str(num).zfill(CONFIG['digitos'])}"


def criar_pastas():
    """Cria estrutura de pastas."""
    os.makedirs(CONFIG["pasta_saida"], exist_ok=True)
    os.makedirs(CONFIG["pasta_mp4"], exist_ok=True)
    print(f"📁 Pastas criadas: {CONFIG['pasta_saida']}/ e {CONFIG['pasta_mp4']}/")


def fatiar_pdf(caminho_pdf):
    """Etapa 1: PDF → Imagens PNG (alta resolução)."""
    print(f"\n{'═'*50}")
    print(f"📄 ETAPA 1: Fatiando PDF → Imagens")
    print(f"{'═'*50}")

    doc = fitz.open(caminho_pdf)
    total = len(doc)
    print(f"   Total de páginas: {total}")
    print(f"   DPI: {CONFIG['dpi']}")
    print(f"   Largura máx: {CONFIG['largura_max']}px")

    imagens = []
    for i, page in enumerate(doc):
        num = i + 1
        id_pagina = f"{CONFIG['prefixo']}{str(num).zfill(CONFIG['digitos'])}"
        caminho_png = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.png")

        # Renderizar página como imagem
        zoom = CONFIG["dpi"] / 72
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        pix.save(caminho_png)

        imagens.append(caminho_png)
        progresso = f"[{num}/{total}]"
        print(f"   ✅ {progresso} {id_pagina}.png ({pix.width}x{pix.height})")

    doc.close()
    print(f"\n   ✅ {total} páginas extraídas!")
    return imagens, total


def processar_imagens(imagens):
    """Etapa 2: Redimensionar + Nitidez (ImageMagick ou Pillow)."""
    print(f"\n{'═'*50}")
    print(f"🖼️ ETAPA 2: Processando Imagens")
    print(f"{'═'*50}")

    for i, caminho in enumerate(imagens):
        num = i + 1
        id_pagina = f"{CONFIG['prefixo']}{str(num).zfill(CONFIG['digitos'])}"

        try:
            img = Image.open(caminho)

            # Redimensionar se maior que largura máxima
            if img.width > CONFIG["largura_max"]:
                ratio = CONFIG["largura_max"] / img.width
                nova_altura = int(img.height * ratio)
                img = img.resize((CONFIG["largura_max"], nova_altura), Image.LANCZOS)

            # Salvar PNG processado
            img.save(caminho, optimize=True)
            print(f"   ✅ [{num}/{len(imagens)}] {id_pagina} → {img.width}x{img.height}")

        except Exception as e:
            print(f"   ❌ [{num}] Erro: {e}")


def compactar_webp(imagens):
    """Etapa 3: PNG → WebP (compactado) + JPG fallback."""
    print(f"\n{'═'*50}")
    print(f"🗜️ ETAPA 3: Compactando → WebP (q{CONFIG['qualidade_webp']})")
    print(f"{'═'*50}")

    total_original = 0
    total_compactado = 0

    for i, caminho in enumerate(imagens):
        num = i + 1
        id_pagina = f"{CONFIG['prefixo']}{str(num).zfill(CONFIG['digitos'])}"

        try:
            img = Image.open(caminho)
            tam_original = os.path.getsize(caminho)
            total_original += tam_original

            # WebP
            caminho_webp = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.webp")
            img.save(caminho_webp, "WEBP", quality=CONFIG["qualidade_webp"], method=4)
            tam_webp = os.path.getsize(caminho_webp)
            total_compactado += tam_webp

            # JPG fallback
            if CONFIG["gerar_jpg_fallback"]:
                caminho_jpg = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.jpg")
                if img.mode == 'RGBA':
                    img = img.convert('RGB')
                img.save(caminho_jpg, "JPEG", quality=CONFIG["qualidade_jpg"], optimize=True)

            # Thumbnail
            if CONFIG["gerar_thumb"]:
                caminho_thumb = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}_thumb.webp")
                thumb = img.copy()
                thumb.thumbnail((CONFIG["thumb_largura"], CONFIG["thumb_largura"] * 2), Image.LANCZOS)
                thumb.save(caminho_thumb, "WEBP", quality=60)

            reducao = (1 - tam_webp / tam_original) * 100
            print(f"   ✅ [{num}/{len(imagens)}] {id_pagina}.webp — {tam_webp//1024}KB (↓{reducao:.0f}%)")

        except Exception as e:
            print(f"   ❌ [{num}] Erro: {e}")

    print(f"\n   📊 Total: {total_original//1024//1024}MB → {total_compactado//1024//1024}MB")
    print(f"   📊 Redução: {(1-total_compactado/total_original)*100:.1f}%")


def executar_ocr(total):
    """Etapa 4: OCR → .txt (Tesseract)."""
    print(f"\n{'═'*50}")
    print(f"🔤 ETAPA 4: OCR → Texto (.txt)")
    print(f"{'═'*50}")

    for num in range(1, total + 1):
        id_pagina = f"{CONFIG['prefixo']}{str(num).zfill(CONFIG['digitos'])}"
        caminho_img = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.png")
        caminho_txt = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.txt")

        if not os.path.exists(caminho_img):
            # Tentar com webp
            caminho_img = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.webp")

        if not os.path.exists(caminho_img):
            print(f"   ⚠️ [{num}] Imagem não encontrada, pulando...")
            continue

        try:
            cmd = [
                CONFIG["tesseract_cmd"],
                caminho_img,
                caminho_txt.replace('.txt', ''),  # Tesseract adiciona .txt
                "-l", CONFIG["idioma_ocr"],
                "--psm", "6"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

            if os.path.exists(caminho_txt):
                tamanho = os.path.getsize(caminho_txt)
                print(f"   ✅ [{num}/{total}] {id_pagina}.txt — {tamanho} bytes")
            else:
                print(f"   ⚠️ [{num}] Tesseract não gerou saída")

        except subprocess.TimeoutExpired:
            print(f"   ⚠️ [{num}] Timeout no OCR")
        except FileNotFoundError:
            print(f"   ❌ Tesseract não encontrado! Instale: https://github.com/tesseract-ocr/tesseract")
            return
        except Exception as e:
            print(f"   ❌ [{num}] Erro: {e}")


def gerar_manifesto(total):
    """Etapa 5: Gerar manifesto.json."""
    print(f"\n{'═'*50}")
    print(f"📋 ETAPA 5: Gerando manifesto.json")
    print(f"{'═'*50}")

    paginas = []
    for num in range(1, total + 1):
        id_pagina = f"{CONFIG['prefixo']}{str(num).zfill(CONFIG['digitos'])}"

        # Detectar formato
        formato = CONFIG["formato_padrao"]
        caminho_html = os.path.join(CONFIG["pasta_saida"], f"{id_pagina}.html")
        if os.path.exists(caminho_html):
            formato = "html"

        # Detectar tipo
        tipo = "conteudo"
        if num == 1:
            tipo = "capa"
        elif num == 2:
            tipo = "indice"
        elif num == total:
            tipo = "contracapa"

        # Detectar vídeo
        video = None
        caminho_mp4 = os.path.join(CONFIG["pasta_mp4"], f"{id_pagina}.mp4")
        if os.path.exists(caminho_mp4):
            video = f"{CONFIG['pasta_mp4']}/{id_pagina}.mp4"

        pagina = {"num": num, "formato": formato, "tipo": tipo}
        if video:
            pagina["video"] = video

        paginas.append(pagina)

    manifesto = {
        "revista": "HR Magazine",
        "edicao": 47,
        "mes": "Agosto",
        "ano": 2026,
        "direcao": "Comendador Dom Helio Reis",
        "ia": "Quick — IA do Bem",
        "totalPaginas": total,
        "pasta": f"{CONFIG['pasta_saida']}/",
        "prefixo": CONFIG["prefixo"],
        "digitos": CONFIG["digitos"],
        "formatos": ["webp", "jpg", "html"],
        "preload": 3,
        "somAtivo": True,
        "velocidadeFlip": 0.9,
        "paginas": paginas
    }

    with open("manifesto.json", "w", encoding="utf-8") as f:
        json.dump(manifesto, f, ensure_ascii=False, indent=2)

    print(f"   ✅ manifesto.json gerado ({total} páginas)")


def limpar_png():
    """Remove PNGs intermediários (mantém só WebP/JPG)."""
    pasta = CONFIG["pasta_saida"]
    removidos = 0
    for f in os.listdir(pasta):
        if f.endswith('.png'):
            os.remove(os.path.join(pasta, f))
            removidos += 1
    if removidos:
        print(f"   🧹 {removidos} PNGs intermediários removidos")


def resumo_final(total, inicio):
    """Mostra resumo do processamento."""
    tempo = time.time() - inicio
    pasta = CONFIG["pasta_saida"]

    webp_count = len([f for f in os.listdir(pasta) if f.endswith('.webp') and '_thumb' not in f])
    txt_count = len([f for f in os.listdir(pasta) if f.endswith('.txt')])
    jpg_count = len([f for f in os.listdir(pasta) if f.endswith('.jpg')])

    # Tamanho total
    tamanho_total = sum(os.path.getsize(os.path.join(pasta, f)) for f in os.listdir(pasta))

    print(f"\n{'═'*50}")
    print(f"🎉 PROCESSAMENTO CONCLUÍDO!")
    print(f"{'═'*50}")
    print(f"   ⏱️ Tempo: {tempo:.1f} segundos")
    print(f"   📄 Páginas: {total}")
    print(f"   🖼️ WebP: {webp_count} arquivos")
    print(f"   📷 JPG: {jpg_count} arquivos (fallback)")
    print(f"   🔤 TXT: {txt_count} arquivos (OCR)")
    print(f"   💾 Tamanho total: {tamanho_total//1024//1024} MB")
    print(f"   📋 manifesto.json: ✅")
    print(f"\n   📁 Tudo em: {os.path.abspath(pasta)}/")
    print(f"   🚀 Pronto para deploy!")
    print(f"{'═'*50}\n")


# ═══ MAIN ═══
def main():
    print(f"""
{'═'*50}
🛠️ FATIADOR — HR Magazine
   Quick + Helio • IA do Bem
{'═'*50}
    """)

    # Argumentos
    if len(sys.argv) < 2:
        print("Uso:")
        print("  python fatiador.py revista.pdf          → Processa tudo")
        print("  python fatiador.py revista.pdf --so-imagens  → Só fatia imagens")
        print("  python fatiador.py --so-ocr             → Só roda OCR nos PNGs existentes")
        print("")
        # Procurar PDFs na pasta
        pdfs = [f for f in os.listdir('.') if f.endswith('.pdf')]
        if pdfs:
            print(f"📄 PDFs encontrados na pasta:")
            for p in pdfs:
                print(f"   → {p}")
        sys.exit(0)

    arg1 = sys.argv[1]
    so_imagens = '--so-imagens' in sys.argv
    so_ocr = '--so-ocr' in sys.argv or arg1 == '--so-ocr'

    inicio = time.time()
    criar_pastas()

    if so_ocr:
        # Só OCR
        total = len([f for f in os.listdir(CONFIG["pasta_saida"]) if f.endswith('.webp') and '_thumb' not in f])
        if total == 0:
            total = len([f for f in os.listdir(CONFIG["pasta_saida"]) if f.endswith('.png')])
        if total == 0:
            print("❌ Nenhuma imagem encontrada na pasta. Fatie o PDF primeiro.")
            sys.exit(1)
        executar_ocr(total)
        gerar_manifesto(total)
    else:
        # Pipeline completo
        if not os.path.exists(arg1):
            print(f"❌ Arquivo não encontrado: {arg1}")
            sys.exit(1)

        imagens, total = fatiar_pdf(arg1)
        processar_imagens(imagens)
        compactar_webp(imagens)

        if not so_imagens:
            executar_ocr(total)

        gerar_manifesto(total)
        limpar_png()
        resumo_final(total, inicio)


if __name__ == "__main__":
    main()

