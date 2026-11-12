"""Gera os chunks da lei, calcula embeddings e grava em public.documents.

Estratégia de chunking (jurídica, não por tokens):
- 1 chunk por artigo, com o caminho hierárquico no início do texto;
- artigos longos (> MAX_CHARS, ex.: art. 6º e art. 75) são divididos em grupos
  de dispositivos (incisos/parágrafos), repetindo o caput em cada parte e
  nunca separando um inciso das suas alíneas.

Uso: python scripts/03_gerar_embeddings.py [--dry-run]
"""
import json
import re
import sys

from common import EMBEDDING_MODEL, LEI_JSON, NORMA, openai_client, supabase_admin

MAX_CHARS = 3500
ALINEA = re.compile(r"^[a-z]\)\s")
ITEM = re.compile(r"^\d+(\.\d+)*\.?\s")


# Artigos de definições: 1 chunk por definição (inciso + alíneas), para que
# cada conceito tenha um vetor "puro" e seja encontrado com precisão.
ARTIGOS_DEFINICOES = {6}
INCISO = re.compile(r"^([IVXLC]+)\s*-\s*(.+?):")

# Siglas usadas no dia a dia que NÃO aparecem no texto da lei. São anexadas ao
# chunk quando o termo por extenso aparece, para a busca entender a sigla.
SIGLAS = {
    "estudo técnico preliminar": "ETP",
    "termo de referência": "TR",
    "plano de contratações anual": "PCA",
    "sistema de registro de preços": "SRP",
    "ata de registro de preços": "ARP",
    "portal nacional de contratações públicas": "PNCP",
    "procedimento de manifestação de interesse": "PMI",
    "benefícios e despesas indiretas": "BDI",
    "documento de formalização de demanda": "DFD",
    "microempresas e empresas de pequeno porte": "ME/EPP",
}


def com_siglas(content: str) -> str:
    baixo = content.lower()
    achadas = [f"{sigla} ({termo})" for termo, sigla in SIGLAS.items() if termo in baixo]
    return content + ("\nSiglas: " + "; ".join(achadas) if achadas else "")


def chunks_de_definicoes(art, cabecalho, base_meta):
    caput, *resto = blocos(art["paragrafos"])
    out = []
    for i, bloco in enumerate(resto, 1):
        m = INCISO.match(bloco)
        if m:
            inciso, termo = m.group(1), m.group(2).strip()
            sigla = SIGLAS.get(termo.lower())
            titulo = f"Definição legal de {termo}" + (f" ({sigla})" if sigla else "")
            ref = f"{art['rotulo']}, inciso {inciso}"
        else:  # parágrafos do artigo (§)
            titulo, ref, inciso, termo = f"{art['rotulo']} - disposição complementar às definições", art["rotulo"], None, None
        content = f"{cabecalho} ({ref})\n{titulo}\n{caput}\n{bloco}"
        out.append((com_siglas(content), {**base_meta, "parte": i, "total_partes": len(resto),
                                          "inciso": inciso, "termo_definido": termo}))
    return out


def blocos(paragrafos):
    """Agrupa cada inciso/parágrafo com suas alíneas e itens."""
    out = []
    for p in paragrafos:
        if out and (ALINEA.match(p) or ITEM.match(p)):
            out[-1] += "\n" + p
        else:
            out.append(p)
    return out


def chunks_do_artigo(art):
    h = art["hierarquia"]
    cabecalho = f"{NORMA['nome']} > {art['caminho']}" if art["caminho"] else NORMA["nome"]
    base_meta = {
        "norma": NORMA["sigla"],
        "norma_nome": NORMA["nome"],
        "artigo": art["numero"],
        "artigo_rotulo": art["rotulo"],
        "titulo": h.get("titulo"),
        "capitulo": h.get("capitulo"),
        "secao": h.get("secao"),
        "subsecao": h.get("subsecao"),
        "url": f"{NORMA['url_fonte']}#art{art['numero']}",
    }
    texto = art["texto"]
    if art["numero"] in ARTIGOS_DEFINICOES and not art["sufixo"]:
        return chunks_de_definicoes(art, cabecalho, base_meta)
    if len(texto) <= MAX_CHARS:
        return [(com_siglas(f"{cabecalho}\n{texto}"), {**base_meta, "parte": 1, "total_partes": 1})]

    caput, *resto = blocos(art["paragrafos"])
    grupos, atual = [], []
    for b in resto:
        if atual and sum(len(x) for x in atual) + len(b) > MAX_CHARS - len(caput):
            grupos.append(atual)
            atual = []
        atual.append(b)
    if atual:
        grupos.append(atual)

    n = len(grupos)
    return [
        (com_siglas(f"{cabecalho} ({art['rotulo']}, parte {i}/{n})\n{caput}\n" + "\n".join(g)),
         {**base_meta, "parte": i, "total_partes": n})
        for i, g in enumerate(grupos, 1)
    ]


def main():
    lei = json.loads(LEI_JSON.read_text(encoding="utf-8"))
    chunks = [c for a in lei["artigos"] if not a["vetado"] for c in chunks_do_artigo(a)]
    tamanhos = sorted(len(c[0]) for c in chunks)
    print(f"{len(chunks)} chunks | menor {tamanhos[0]} | mediana {tamanhos[len(tamanhos)//2]} | maior {tamanhos[-1]} chars")
    if "--dry-run" in sys.argv:
        for content, meta in chunks:
            if meta["artigo"] == 6 and meta["parte"] <= 2:
                print("-" * 60, "\n", content[:600])
        return

    oa, sb = openai_client(), supabase_admin()
    sb.table("documents").delete().eq("metadata->>norma", NORMA["sigla"]).execute()

    for i in range(0, len(chunks), 50):
        lote = chunks[i:i + 50]
        resp = oa.embeddings.create(model=EMBEDDING_MODEL, input=[c[0] for c in lote])
        sb.table("documents").insert([
            {"content": c, "metadata": m, "embedding": e.embedding}
            for (c, m), e in zip(lote, resp.data)
        ]).execute()
        print(f"  {min(i + 50, len(chunks))}/{len(chunks)}")
    print(f"Embeddings gravados com {EMBEDDING_MODEL}.")


if __name__ == "__main__":
    main()
