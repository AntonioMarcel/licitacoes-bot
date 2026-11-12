"""Converte o HTML do Planalto da Lei 14.133/2021 em JSON estruturado.

Uso: python scripts/01_parse_lei.py
Saída: data/lei_14133.json  ({"estrutura": [...], "artigos": [...]})

Regras de limpeza:
- remove texto tachado (<strike>/<s>/<del>) = redações revogadas;
- descarta parágrafos marcados "Vigência encerrada" (MP 1.167/2023 caducada);
- remove notas editoriais: (Incluído pela...), (Redação dada...), (Vide...), etc.;
- ignora artigos de outras leis citados entre aspas (ex.: arts. 337-E a 337-P
  do Código Penal dentro do art. 178), exigindo numeração sequencial;
- para no primeiro "Brasília, ..." (fim da lei; o restante é a promulgação
  das partes vetadas, já incorporadas ao texto compilado).
"""
import json
import re

from bs4 import BeautifulSoup

from common import LEI_JSON, NORMA, ROOT, env

NOTA = re.compile(
    r"\((?:Inclu[íi]d[oa]|Reda[çc][ãa]o dada|Vide|Regulamento|Vig[êe]ncia|Promulga[çc][ãa]o|"
    r"Revogad[oa]|Produ[çc][ãa]o de efeitos?|Convers[ãa]o)[^)]*\)",
    re.I,
)
ART = re.compile(r"^Art\.\s*(\d+)\s*[º°o]?\s*(?:-\s*([A-Z]))?\s*\.?\s+")
HEAD = re.compile(r"^(T[ÍI]TULO|CAP[ÍI]TULO|Se[çc][ãa]o|Subse[çc][ãa]o)\s+([IVXLC]+)$", re.I)
TIPO = {"t": "titulo", "c": "capitulo", "s": "secao"}
NIVEL = {"titulo": 0, "capitulo": 1, "secao": 2, "subsecao": 3}


def limpar(texto: str) -> str:
    texto = NOTA.sub("", texto)
    texto = re.sub(r"\s+", " ", texto)
    texto = re.sub(r"\s+([,.;:)])", r"\1", texto)
    return texto.replace("( ", "(").strip()


def tipo_de(rotulo: str) -> str:
    r = rotulo.lower()
    return "subsecao" if r.startswith("subse") else TIPO[r[0]]


def paragrafos(caminho):
    soup = BeautifulSoup(caminho.read_text(encoding="cp1252"), "html.parser")
    for tag in soup(["strike", "s", "del"]):
        tag.decompose()
    for p in soup.find_all("p"):
        bruto = re.sub(r"\s+", " ", p.get_text(" ")).strip()
        if not bruto or "Vigência encerrada" in bruto:
            continue
        if bruto.startswith("Brasília,"):
            return
        texto = limpar(bruto)
        if texto and re.search(r"\w", texto):
            yield texto


def main():
    caminho = ROOT / env("LEI_HTML_PATH")
    paras = list(paragrafos(caminho))

    estrutura, artigos = [], []
    pilha = {}  # nivel -> item de estrutura aberto
    esperando_nome = None
    ultimo = (0, "")
    atual = None

    for texto in paras:
        if esperando_nome is not None:
            esperando_nome["nome"] = texto
            esperando_nome = None
            continue

        m = HEAD.match(texto)
        if m:
            tipo = tipo_de(m.group(1))
            nivel = NIVEL[tipo]
            pai = next((pilha[n] for n in range(nivel - 1, -1, -1) if n in pilha), None)
            item = {
                "ordem": len(estrutura) + 1,
                "tipo": tipo,
                "rotulo": texto.upper() if tipo in ("titulo", "capitulo") else texto,
                "nome": None,
                "parent_ordem": pai["ordem"] if pai else None,
            }
            estrutura.append(item)
            pilha = {n: v for n, v in pilha.items() if n < nivel}
            pilha[nivel] = item
            esperando_nome = item
            continue

        a = ART.match(texto)
        if a:
            num, suf = int(a.group(1)), f"-{a.group(2)}" if a.group(2) else ""
            sequencial = (num == ultimo[0] + 1 and not suf) or (num == ultimo[0] and suf > ultimo[1])
            if sequencial:
                ultimo = (num, suf)
                caminho_hier = [pilha[n] for n in sorted(pilha)]
                atual = {
                    "numero": num,
                    "sufixo": suf,
                    "rotulo": f"Art. {num}{'º' if num < 10 and not suf else ''}{suf}",
                    "estrutura_ordem": caminho_hier[-1]["ordem"] if caminho_hier else None,
                    "hierarquia": {i["tipo"]: i["ordem"] for i in caminho_hier},
                    "paragrafos": [texto],
                }
                artigos.append(atual)
                continue

        if atual is not None:
            atual["paragrafos"].append(texto)

    # Caminho legível e texto final
    por_ordem = {e["ordem"]: e for e in estrutura}
    for i, art in enumerate(artigos, 1):
        partes = [por_ordem[o] for o in art.pop("hierarquia").values()]
        art["caminho"] = " > ".join(f"{p['rotulo']} - {p['nome']}" for p in partes)
        art["hierarquia"] = {p["tipo"]: f"{p['rotulo']} - {p['nome']}" for p in partes}
        art["texto"] = "\n".join(art["paragrafos"])
        art["vetado"] = bool(re.fullmatch(r"Art\.[^.]*\.?\s*\(VETADO\)\.?", art["texto"].strip(), re.I))
        art["ordem"] = i

    LEI_JSON.write_text(
        json.dumps({"norma": NORMA, "estrutura": estrutura, "artigos": artigos}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"{len(estrutura)} itens de estrutura, {len(artigos)} artigos -> {LEI_JSON}")
    print("Primeiro:", artigos[0]["rotulo"], "| Último:", artigos[-1]["rotulo"])
    print("Vetados:", sum(a["vetado"] for a in artigos))
    maiores = sorted(artigos, key=lambda a: -len(a["texto"]))[:5]
    print("Maiores:", [(a["rotulo"], len(a["texto"])) for a in maiores])


if __name__ == "__main__":
    main()
