"""Backend FastAPI: serve o front-end e faz a ponte segura com o n8n.

Rodar: .venv\\Scripts\\python -m uvicorn app.main:app --reload --port 8000
"""
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from supabase import create_client

from app import modelos

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
load_dotenv(ROOT / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_PUBLISHABLE_KEY = os.environ["SUPABASE_PUBLISHABLE_KEY"]
N8N_WEBHOOK_URL = os.environ["N8N_WEBHOOK_URL"]
N8N_WEBHOOK_SECRET = os.environ["N8N_WEBHOOK_SECRET"]

# Cliente com chave secreta: só no servidor (valida tokens e lê a base da lei)
sb = create_client(SUPABASE_URL, os.environ["SUPABASE_SERVICE_ROLE_KEY"])

app = FastAPI(title="Assistente de Licitações - Lei 14.133/2021")


# ---------------------------------------------------------------- API
@app.get("/api/config")
def config():
    """Dados públicos para o supabase-js do navegador (nunca a chave secreta)."""
    return {"supabaseUrl": SUPABASE_URL, "supabaseKey": SUPABASE_PUBLISHABLE_KEY}


@app.get("/api/temas")
def listar_temas():
    return (sb.table("temas_home")
            .select("slug,titulo,descricao_curta,icone,artigo_inicio,artigo_fim")
            .order("ordem").execute().data)


@app.get("/api/temas/{slug}")
def detalhar_tema(slug: str):
    tema = sb.table("temas_home").select("*").eq("slug", slug).limit(1).execute().data
    if not tema:
        raise HTTPException(404, "Tema não encontrado")
    tema = tema[0]
    tema["artigos"] = (sb.table("artigos").select("rotulo,texto,caminho,vetado")
                       .eq("norma_id", tema["norma_id"])
                       .gte("numero", tema["artigo_inicio"]).lte("numero", tema["artigo_fim"])
                       .order("ordem").execute().data)
    return tema


@app.get("/api/artigos/{numero}")
def obter_artigo(numero: int):
    """Texto de um artigo da Lei 14.133 (usado ao clicar numa citação)."""
    norma = sb.table("temas_home").select("norma_id").limit(1).execute().data
    consulta = sb.table("artigos").select("numero,rotulo,texto,caminho,vetado").eq("numero", numero)
    if norma:
        consulta = consulta.eq("norma_id", norma[0]["norma_id"])
    artigo = consulta.order("ordem").limit(1).execute().data
    if not artigo:
        raise HTTPException(404, "Artigo não encontrado")
    return artigo[0]


@app.get("/api/modelos")
def listar_modelos():
    return modelos.catalogo()


class DocumentoIn(BaseModel):
    campos: dict[str, str] = Field(default_factory=dict, max_length=30)
    cabecalho: dict[str, str] = Field(default_factory=dict, max_length=10)


def _docx(slug: str, corpo: DocumentoIn | None = None):
    if slug not in modelos.MODELOS:
        raise HTTPException(404, "Modelo não encontrado")
    dados, nome = modelos.gerar_docx(slug, corpo.campos if corpo else None, corpo.cabecalho if corpo else None)
    return Response(dados, media_type=DOCX, headers={"Content-Disposition": f'attachment; filename="{nome}"'})


@app.get("/api/modelos/{slug}/docx")
def baixar_modelo(slug: str):
    """Modelo em branco (página Modelos)."""
    return _docx(slug)


@app.post("/api/modelos/{slug}/docx")
def gerar_documento(slug: str, corpo: DocumentoIn):
    """Modelo preenchido com o que o servidor informou no chat (bloco gerado pelo agente)."""
    return _docx(slug, corpo)


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=8, max_length=100)


@app.post("/api/chat")
def chat(body: ChatIn, authorization: str = Header(default="")):
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(401, "Faça login para usar o assistente.")
    try:
        user = sb.auth.get_user(token).user
    except Exception:
        raise HTTPException(401, "Sessão expirada. Faça login novamente.")

    try:
        r = requests.post(
            N8N_WEBHOOK_URL,
            headers={"X-Api-Key": N8N_WEBHOOK_SECRET},
            json={"message": body.message, "session_id": body.session_id, "user_id": user.id},
            timeout=120,
        )
        r.raise_for_status()
        return {"output": r.json().get("output", ""), "session_id": body.session_id}
    except requests.Timeout:
        raise HTTPException(504, "O assistente demorou demais para responder. Tente novamente.")
    except Exception:
        raise HTTPException(502, "Não foi possível falar com o assistente agora. Tente novamente.")


# ---------------------------------------------------------------- Páginas
PAGINAS = {"/": "index.html", "/login": "login.html", "/cadastro": "cadastro.html", "/chat": "chat.html",
           "/modelos": "modelos.html"}

for rota, arquivo in PAGINAS.items():
    app.add_api_route(rota, (lambda f=arquivo: FileResponse(WEB / f)), include_in_schema=False)

app.mount("/static", StaticFiles(directory=WEB / "static"), name="static")
