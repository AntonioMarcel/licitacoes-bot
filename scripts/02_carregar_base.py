"""Carrega norma, estrutura e artigos no Supabase (idempotente: apaga e recria).

Uso: python scripts/02_carregar_base.py
"""
import json

from common import LEI_JSON, supabase_admin, norma_id


def main():
    lei = json.loads(LEI_JSON.read_text(encoding="utf-8"))
    sb = supabase_admin()
    nid = norma_id(sb)

    # Recria do zero os dados desta norma
    sb.table("artigos").delete().eq("norma_id", nid).execute()
    sb.table("estrutura").delete().eq("norma_id", nid).execute()

    ids = {}  # ordem -> id
    for e in lei["estrutura"]:  # já em ordem: pai sempre antes do filho
        row = sb.table("estrutura").insert({
            "norma_id": nid,
            "parent_id": ids.get(e["parent_ordem"]),
            "tipo": e["tipo"],
            "rotulo": e["rotulo"],
            "nome": e["nome"],
            "ordem": e["ordem"],
        }).execute().data[0]
        ids[e["ordem"]] = row["id"]

    linhas = [{
        "norma_id": nid,
        "estrutura_id": ids.get(a["estrutura_ordem"]),
        "numero": a["numero"],
        "sufixo": a["sufixo"],
        "rotulo": a["rotulo"],
        "texto": a["texto"],
        "caminho": a["caminho"],
        "vetado": a["vetado"],
        "ordem": a["ordem"],
    } for a in lei["artigos"]]
    for i in range(0, len(linhas), 100):
        sb.table("artigos").insert(linhas[i:i + 100]).execute()

    total = sb.table("artigos").select("id", count="exact").eq("norma_id", nid).execute().count
    print(f"norma_id={nid}: {len(ids)} itens de estrutura, {total} artigos carregados")


if __name__ == "__main__":
    main()
