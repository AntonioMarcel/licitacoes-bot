"""Configuração compartilhada pelos scripts de ingestão."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
load_dotenv(ROOT / ".env")

# Saída UTF-8 no console do Windows
sys.stdout.reconfigure(encoding="utf-8")

NORMA = {
    "sigla": "L14133",
    "nome": "Lei nº 14.133/2021",
    "ementa": "Lei de Licitações e Contratos Administrativos.",
    "url_fonte": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
}
LEI_JSON = DATA / "lei_14133.json"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4.1-mini")


def env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        sys.exit(f"Variável {name} não definida no .env")
    return value


def supabase_admin():
    from supabase import create_client

    return create_client(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"))


def openai_client():
    from openai import OpenAI

    return OpenAI(api_key=env("OPENAI_API_KEY"))


def norma_id(sb) -> int:
    row = sb.table("normas").upsert(NORMA, on_conflict="sigla").execute().data[0]
    return row["id"]
