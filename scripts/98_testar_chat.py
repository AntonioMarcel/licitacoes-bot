"""Testa o workflow do n8n chamando o webhook como o backend fará.

Uso: python scripts/98_testar_chat.py "o que é um ETP?" ["outra pergunta na mesma sessão" ...]

Usa (e cria, se não existir) um usuário de teste no Supabase Auth, pois
conversations.user_id precisa apontar para um usuário real.
"""
import sys
import time
import uuid

import requests

from common import env, supabase_admin

EMAIL_TESTE = "teste@licitacoes.local"


def usuario_teste(sb) -> str:
    for u in sb.auth.admin.list_users():
        if u.email == EMAIL_TESTE:
            return u.id
    novo = sb.auth.admin.create_user({
        "email": EMAIL_TESTE, "password": str(uuid.uuid4()), "email_confirm": True,
        "user_metadata": {"nome": "Usuário de teste", "orgao": "Teste"},
    })
    return novo.user.id


def main():
    perguntas = sys.argv[1:] or ["Oi!", "O que é um estudo técnico preliminar?", "E o que diz o art. 75, inciso II?"]
    user_id = usuario_teste(supabase_admin())
    session_id = str(uuid.uuid4())
    for pergunta in perguntas:
        inicio = time.time()
        r = requests.post(
            env("N8N_WEBHOOK_URL"),
            headers={"X-Api-Key": env("N8N_WEBHOOK_SECRET")},
            json={"message": pergunta, "session_id": session_id, "user_id": user_id},
            timeout=120,
        )
        print(f"\n>>> {pergunta}  [{r.status_code}, {time.time() - inicio:.1f}s]")
        print(r.json().get("output") if r.ok else r.text)


if __name__ == "__main__":
    main()
