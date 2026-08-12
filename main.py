import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse

app = FastAPI(title="HR Magazine - Leitor Definitivo", version="11.0")

PASTA_IMAGENS = r"D:\REVISTAHRMAGAZINE\EDITOR\PROG_PRONTO\jpg"

@app.get("/api/imagens")
def listar_imagens():
    if not os.path.exists(PASTA_IMAGENS):
        return []
    return sorted([
        f for f in os.listdir(PASTA_IMAGENS) 
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
    ], key=lambda x: [int(c) if c.isdigit() else c.lower() for c in __import__('re').split(r'(\d+)', x)])

@app.get("/imagem/{nome}")
def pegar_imagem(nome: str):
    caminho = os.path.join(PASTA_IMAGENS, nome)
    if os.path.exists(caminho):
        return FileResponse(caminho)
    raise HTTPException(status_code=404)

@app.get("/", response_class=HTMLResponse)
def home():
    caminho_html = "index.html"
    if os.path.exists(caminho_html):
        with open(caminho_html, "r", encoding="utf-8") as f:
            return f.read()
    return "<h3>Arquivo index.html não encontrado na pasta.</h3>"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=5000, reload=True)