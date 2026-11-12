"""Catálogo de modelos de documentos e gerador de .docx.

Cada modelo segue o conteúdo que a própria Lei 14.133/2021 enumera. O texto de cada
inciso/alínea vem de data/lei_14133.json, então o documento cita a lei literalmente.
As seções podem chegar preenchidas com o que o servidor informou no chat; as demais
ficam marcadas como [a preencher].
"""
import io
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

ROOT = Path(__file__).resolve().parent.parent
LEI = json.loads((ROOT / "data" / "lei_14133.json").read_text(encoding="utf-8"))
_ART = {a["numero"]: a["paragrafos"] for a in LEI["artigos"] if not a["sufixo"]}

PENDENTE = "[a preencher]"
MAX_CAMPO = 4000


def _bloco(art: int, inicio: str, rotulos: list[str]) -> dict[str, str]:
    """Texto literal dos itens `rotulos` (ex.: 'I', 'a') logo após a linha que começa com `inicio`."""
    linhas = _ART[art]
    i = next(k for k, l in enumerate(linhas) if l.startswith(inicio))
    textos = {}
    for linha in linhas[i + 1:]:
        m = re.match(r"^([IVXLC]+|[a-z])\s*[-)]\s*(.+)$", linha)
        if not m:
            break
        if m.group(1) in rotulos:
            textos[m.group(1)] = m.group(2).strip()
        if len(textos) == len(rotulos):
            break
    return textos


def _secoes(art: int, inicio: str, ref: str, itens: list[tuple], obrigatorios=(), grupo=None) -> list[dict]:
    textos = _bloco(art, inicio, [r for r, *_ in itens])
    secoes = []
    for rotulo, sid, titulo in itens:
        secoes.append({
            "id": sid,
            "titulo": titulo,
            "fundamento": f"{ref}, alínea {rotulo}" if rotulo.islower() else f"{ref} {rotulo}",
            "texto_lei": textos[rotulo],
            "obrigatorio": rotulo in obrigatorios,
            "grupo": grupo,
        })
    return secoes


def _manual(sid: str, titulo: str, fundamento: str, texto_lei: str, grupo=None) -> dict:
    """Seção cujo texto de referência não é um inciso/alínea isolado (ex.: um parágrafo)."""
    return {"id": sid, "titulo": titulo, "fundamento": fundamento, "texto_lei": texto_lei,
            "obrigatorio": False, "grupo": grupo}


def _paragrafo(art: int, inicio: str) -> str:
    linha = next(l for l in _ART[art] if l.startswith(inicio))
    return re.sub(r"^(§ \d+º|Art\. \d+[º°]?\.?)\s*", "", linha).strip()

MODELOS = {
    "etp": {
        "nome": "Estudo Técnico Preliminar",
        "sigla": "ETP",
        "arquivo": "estudo-tecnico-preliminar",
        "fundamento": "art. 6º, XX, e art. 18, §§ 1º e 2º, da Lei nº 14.133/2021",
        "descricao": "Primeira etapa do planejamento: evidencia o problema e a melhor solução. "
                     "Os elementos dos incisos I, IV, VI, VIII e XIII são obrigatórios; "
                     "a ausência dos demais deve ser justificada (art. 18, § 2º).",
        "secoes": _secoes(18, "§ 1º", "Art. 18, § 1º, inciso", [
            ("I", "necessidade", "Descrição da necessidade da contratação"),
            ("II", "pca", "Previsão no plano de contratações anual"),
            ("III", "requisitos", "Requisitos da contratação"),
            ("IV", "quantidades", "Estimativa das quantidades"),
            ("V", "mercado", "Levantamento de mercado e escolha da solução"),
            ("VI", "valor", "Estimativa do valor da contratação"),
            ("VII", "solucao", "Descrição da solução como um todo"),
            ("VIII", "parcelamento", "Justificativa para o parcelamento ou não"),
            ("IX", "resultados", "Resultados pretendidos"),
            ("X", "providencias", "Providências prévias à celebração do contrato"),
            ("XI", "correlatas", "Contratações correlatas ou interdependentes"),
            ("XII", "ambientais", "Impactos ambientais e medidas mitigadoras"),
            ("XIII", "viabilidade", "Posicionamento conclusivo sobre a adequação da contratação"),
        ], obrigatorios=("I", "IV", "VI", "VIII", "XIII")),
    },
    "tr": {
        "nome": "Termo de Referência",
        "sigla": "TR",
        "arquivo": "termo-de-referencia",
        "fundamento": "art. 6º, XXIII, e art. 40, § 1º, da Lei nº 14.133/2021",
        "descricao": "Documento necessário para a contratação de bens e serviços. "
                     "Nas compras, inclui também os elementos do art. 40, § 1º.",
        "secoes": _secoes(6, "XXIII -", "Art. 6º, XXIII", [
            ("a", "objeto", "Definição do objeto"),
            ("b", "fundamentacao", "Fundamentação da contratação"),
            ("c", "solucao", "Descrição da solução como um todo"),
            ("d", "requisitos", "Requisitos da contratação"),
            ("e", "execucao", "Modelo de execução do objeto"),
            ("f", "gestao", "Modelo de gestão do contrato"),
            ("g", "pagamento", "Critérios de medição e de pagamento"),
            ("h", "selecao", "Forma e critérios de seleção do fornecedor"),
            ("i", "valor", "Estimativas do valor da contratação"),
            ("j", "orcamento", "Adequação orçamentária"),
        ]) + _secoes(40, "§ 1º", "Art. 40, § 1º, inciso", [
            ("I", "especificacao", "Especificação do produto"),
            ("II", "entrega", "Locais de entrega e regras de recebimento"),
            ("III", "garantia", "Garantia, manutenção e assistência técnica"),
        ], grupo="Para compras (art. 40, § 1º)"),
    },
    "contratacao-direta": {
        "nome": "Instrução de Contratação Direta",
        "sigla": "Contratação direta",
        "arquivo": "instrucao-contratacao-direta",
        "fundamento": "art. 72 da Lei nº 14.133/2021",
        "descricao": "Documentos que devem instruir o processo de dispensa ou inexigibilidade, "
                     "com espaço para o enquadramento legal da hipótese.",
        "campos_extra": [("enquadramento", "Enquadramento legal (dispensa ou inexigibilidade, artigo e inciso)")],
        "secoes": _secoes(72, "Art. 72.", "Art. 72, inciso", [
            ("I", "demanda", "Formalização de demanda e estudos"),
            ("II", "despesa", "Estimativa de despesa"),
            ("III", "pareceres", "Parecer jurídico e pareceres técnicos"),
            ("IV", "orcamento", "Compatibilidade orçamentária"),
            ("V", "habilitacao", "Habilitação e qualificação do contratado"),
            ("VI", "escolha", "Razão da escolha do contratado"),
            ("VII", "preco", "Justificativa de preço"),
            ("VIII", "autorizacao", "Autorização da autoridade competente"),
        ]),
    },
    "projeto-basico": {
        "nome": "Projeto Básico",
        "sigla": "Projeto básico",
        "arquivo": "projeto-basico",
        "fundamento": "art. 6º, XXV, da Lei nº 14.133/2021",
        "descricao": "Elementos necessários e suficientes para definir e dimensionar a obra ou o serviço "
                     "de engenharia, com base nas indicações dos estudos técnicos preliminares.",
        "secoes": _secoes(6, "XXV -", "Art. 6º, XXV", [
            ("a", "levantamentos", "Levantamentos, sondagens e estudos"),
            ("b", "solucoes", "Soluções técnicas globais e localizadas"),
            ("c", "servicos", "Serviços, materiais e equipamentos"),
            ("d", "metodos", "Métodos construtivos e condições organizacionais"),
            ("e", "plano", "Subsídios para o plano de licitação e gestão da obra"),
            ("f", "orcamento", "Orçamento detalhado do custo global"),
        ]),
    },
    "anteprojeto": {
        "nome": "Anteprojeto",
        "sigla": "Anteprojeto",
        "arquivo": "anteprojeto",
        "fundamento": "art. 6º, XXIV, da Lei nº 14.133/2021",
        "descricao": "Peça técnica com os subsídios necessários à elaboração do projeto básico, usada "
                     "sobretudo na contratação integrada. A lei lista os elementos mínimos.",
        "secoes": _secoes(6, "XXIV -", "Art. 6º, XXIV", [
            ("a", "necessidades", "Programa de necessidades e justificativa"),
            ("b", "solidez", "Solidez, segurança e durabilidade"),
            ("c", "prazo", "Prazo de entrega"),
            ("d", "estetica", "Estética, traçado e área de influência"),
            ("e", "parametros", "Parâmetros de adequação ao interesse público"),
            ("f", "concepcao", "Proposta de concepção da obra ou serviço"),
            ("g", "estudos", "Projetos anteriores e estudos preliminares"),
            ("h", "topografia", "Levantamento topográfico e cadastral"),
            ("i", "sondagem", "Pareceres de sondagem"),
            ("j", "memorial", "Memorial descritivo"),
        ]),
    },
    "matriz-de-riscos": {
        "nome": "Matriz de Riscos",
        "sigla": "Matriz de riscos",
        "arquivo": "matriz-de-riscos",
        "fundamento": "art. 6º, XXVII, e art. 22 da Lei nº 14.133/2021",
        "descricao": "Cláusula que define riscos e responsabilidades entre as partes e caracteriza o "
                     "equilíbrio econômico-financeiro do contrato.",
        "secoes": _secoes(6, "XXVII -", "Art. 6º, XXVII", [
            ("a", "eventos", "Eventos supervenientes e responsabilidades"),
            ("b", "resultado", "Obrigações de resultado: liberdade para inovar"),
            ("c", "meio", "Obrigações de meio: frações sem liberdade para inovar"),
        ]),
    },
    "estimativa-de-precos": {
        "nome": "Estimativa de Preços",
        "sigla": "Pesquisa de preços",
        "arquivo": "estimativa-de-precos",
        "fundamento": "art. 23 da Lei nº 14.133/2021",
        "descricao": "Registro da pesquisa de preços: os parâmetros usados, os resultados e a definição "
                     "do valor estimado. Os parâmetros podem ser combinados ou não (art. 23, § 1º).",
        "secoes": [_manual("valor", "Valor estimado e memória de cálculo", "Art. 23, caput",
                           _paragrafo(23, "Art. 23"))]
        + _secoes(23, "§ 1º", "Art. 23, § 1º, inciso", [
            ("I", "painel", "Painel de preços ou banco de preços em saúde"),
            ("II", "similares", "Contratações similares da Administração"),
            ("III", "midia", "Mídia especializada, tabelas de referência e sítios eletrônicos"),
            ("IV", "fornecedores", "Pesquisa direta com fornecedores"),
            ("V", "notas", "Base nacional de notas fiscais eletrônicas"),
        ], grupo="Bens e serviços em geral (art. 23, § 1º)")
        + _secoes(23, "§ 2º", "Art. 23, § 2º, inciso", [
            ("I", "sinapi", "Sicro ou Sinapi"),
            ("II", "midia_obras", "Mídia especializada e tabelas de referência"),
            ("III", "similares_obras", "Contratações similares da Administração"),
            ("IV", "notas_obras", "Base nacional de notas fiscais eletrônicas"),
        ], grupo="Obras e serviços de engenharia (art. 23, § 2º)"),
    },
    "minuta-de-contrato": {
        "nome": "Minuta de Contrato",
        "sigla": "Contrato",
        "arquivo": "minuta-de-contrato",
        "fundamento": "art. 92 da Lei nº 14.133/2021",
        "descricao": "Cláusulas necessárias em todo contrato. As marcadas na lei com \"quando for o caso\" "
                     "podem não se aplicar ao seu objeto.",
        "campos_extra": [("contratado", "Contratado (razão social e CNPJ)")],
        "secoes": _secoes(92, "Art. 92.", "Art. 92, inciso", [
            ("I", "objeto", "Objeto e seus elementos característicos"),
            ("II", "vinculacao", "Vinculação ao edital ou ao ato de contratação direta"),
            ("III", "legislacao", "Legislação aplicável"),
            ("IV", "regime", "Regime de execução ou forma de fornecimento"),
            ("V", "preco", "Preço, pagamento e reajuste"),
            ("VI", "medicao", "Medição, liquidação e pagamento"),
            ("VII", "prazos", "Prazos de execução e recebimento"),
            ("VIII", "credito", "Crédito orçamentário"),
            ("IX", "matriz", "Matriz de riscos"),
            ("X", "repactuacao", "Prazo para resposta à repactuação"),
            ("XI", "equilibrio", "Prazo para resposta ao reequilíbrio"),
            ("XII", "garantias", "Garantias de execução"),
            ("XIII", "garantia_objeto", "Garantia mínima do objeto"),
            ("XIV", "direitos", "Direitos, responsabilidades e penalidades"),
            ("XV", "importacao", "Condições de importação e câmbio"),
            ("XVI", "habilitacao", "Manutenção das condições de habilitação"),
            ("XVII", "reserva", "Reserva de cargos"),
            ("XVIII", "gestao", "Modelo de gestão do contrato"),
            ("XIX", "extincao", "Casos de extinção"),
        ]),
    },
    "termo-de-recebimento": {
        "nome": "Termo de Recebimento",
        "sigla": "Recebimento",
        "arquivo": "termo-de-recebimento",
        "fundamento": "art. 140 da Lei nº 14.133/2021",
        "descricao": "Termo de recebimento provisório ou definitivo do objeto. Preencha o grupo que "
                     "corresponde ao objeto (obras e serviços, ou compras).",
        "campos_extra": [("contrato", "Número do contrato"), ("contratado", "Contratado"),
                         ("tipo", "Recebimento (provisório ou definitivo)")],
        "secoes": _secoes(140, "I -", "Art. 140, I", [
            ("a", "provisorio_obras", "Recebimento provisório"),
            ("b", "definitivo_obras", "Recebimento definitivo"),
        ], grupo="Obras e serviços (art. 140, I)")
        + _secoes(140, "II -", "Art. 140, II", [
            ("a", "provisorio_compras", "Recebimento provisório"),
            ("b", "definitivo_compras", "Recebimento definitivo"),
        ], grupo="Compras (art. 140, II)")
        + [_manual("rejeicao", "Rejeição e pendências", "Art. 140, § 1º", _paragrafo(140, "§ 1º"),
                   grupo="Conclusão")],
    },
}

CABECALHO = [("orgao", "Órgão ou entidade"), ("processo", "Número do processo"), ("objeto", "Objeto")]


def catalogo() -> list[dict]:
    """Resumo público do catálogo (página Modelos e /api/modelos)."""
    return [{
        "slug": slug, "nome": m["nome"], "sigla": m["sigla"], "fundamento": m["fundamento"],
        "descricao": m["descricao"], "secoes": len(m["secoes"]),
        "obrigatorias": sum(s["obrigatorio"] for s in m["secoes"]),
        "lista": [{"id": s["id"], "titulo": s["titulo"], "fundamento": s["fundamento"],
                   "obrigatorio": s["obrigatorio"], "grupo": s["grupo"]} for s in m["secoes"]],
    } for slug, m in MODELOS.items()]


def resumo_para_prompt() -> str:
    """Lista de tipos e ids de seção para o prompt do agente."""
    linhas = []
    for slug, m in MODELOS.items():
        cab = [c for c, _ in CABECALHO] + [c for c, _ in m.get("campos_extra", [])]
        secs = "; ".join(f"{s['id']} ({s['titulo'].lower()})" for s in m["secoes"])
        linhas.append(f'- "{slug}" = {m["nome"]} ({m["fundamento"]}). Cabeçalho: {", ".join(cab)}. Seções: {secs}.')
    return "\n".join(linhas)


def _limpar(valores: dict | None, permitidos: set[str]) -> dict[str, str]:
    saida = {}
    for k, v in (valores or {}).items():
        if k in permitidos and isinstance(v, str) and v.strip():
            saida[k] = v.strip()[:MAX_CAMPO]
    return saida


def _sombrear(celula, cor: str):
    tc = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    tc.append(shd)


def _texto(par, texto: str, pendente_destacado=True, **fmt):
    """Escreve o texto destacando cada [a preencher] em amarelo."""
    for parte in re.split(r"(\[a preencher[^\]]*\])", texto):
        if not parte:
            continue
        run = par.add_run(parte)
        for k, v in fmt.items():
            if k == "color":
                run.font.color.rgb = v
            else:
                setattr(run.font, k, v)
        if pendente_destacado and parte.startswith("[a preencher"):
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            run.bold = True


CINZA = RGBColor(0x59, 0x59, 0x55)
VERMELHO = RGBColor(0xA3, 0x26, 0x0F)


def gerar_docx(slug: str, campos: dict | None = None, cabecalho: dict | None = None) -> tuple[bytes, str]:
    m = MODELOS[slug]
    campos = _limpar(campos, {s["id"] for s in m["secoes"]})
    extra = m.get("campos_extra", [])
    cabecalho = _limpar(cabecalho, {c for c, _ in CABECALHO + extra})

    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Arial"
    estilo.font.size = Pt(11)
    estilo.paragraph_format.space_after = Pt(6)
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Cm(2.5)
        sec.top_margin = sec.bottom_margin = Cm(2)

    titulo = doc.add_paragraph()
    run = titulo.add_run(m["nome"].upper())
    run.bold = True
    run.font.size = Pt(16)
    sub = doc.add_paragraph()
    _texto(sub, f"Fundamento: {m['fundamento']}", color=CINZA, size=Pt(10))

    tabela = doc.add_table(rows=0, cols=2)
    tabela.style = "Table Grid"
    for chave, rotulo in CABECALHO + extra:
        linha = tabela.add_row().cells
        linha[0].text = rotulo
        linha[0].paragraphs[0].runs[0].bold = True
        _sombrear(linha[0], "F2F1EB")
        _texto(linha[1].paragraphs[0], cabecalho.get(chave, PENDENTE))
    for linha in tabela.rows:
        linha.cells[0].width = Cm(5.5)
        linha.cells[1].width = Cm(10.5)

    if campos:
        aviso = doc.add_paragraph()
        aviso.paragraph_format.space_before = Pt(10)
        _texto(aviso, f"Rascunho: {len(campos)} de {len(m['secoes'])} seções foram preenchidas com informações "
                      "dadas na conversa com o assistente. Revise todo o conteúdo antes de juntá-lo ao processo.",
               italic=True, size=Pt(9.5), color=CINZA)

    grupo_atual = None
    for n, s in enumerate(m["secoes"], 1):
        if s["grupo"] and s["grupo"] != grupo_atual:
            grupo_atual = s["grupo"]
            g = doc.add_paragraph()
            g.paragraph_format.space_before = Pt(16)
            r = g.add_run(grupo_atual.upper())
            r.bold = True
            r.font.size = Pt(10)
            r.font.color.rgb = CINZA
        h = doc.add_heading(level=2)
        h.paragraph_format.space_before = Pt(14)
        rh = h.add_run(f"{n}. {s['titulo']}")
        rh.font.name = "Arial"
        rh.font.size = Pt(12)
        rh.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
        if s["obrigatorio"]:
            ro = h.add_run("  (obrigatório, art. 18, § 2º)")
            ro.font.size = Pt(9.5)
            ro.font.name = "Arial"
            ro.font.color.rgb = VERMELHO
            ro.bold = False

        lei = doc.add_paragraph()
        lei.paragraph_format.left_indent = Cm(0.6)
        _texto(lei, f"{s['fundamento']}: “{s['texto_lei']}”", italic=True, size=Pt(9.5), color=CINZA)

        for paragrafo in campos.get(s["id"], PENDENTE).split("\n"):
            if paragrafo.strip():
                _texto(doc.add_paragraph(), paragrafo.strip())

    rodape = doc.sections[0].footer.paragraphs[0]
    _texto(rodape, "Modelo gerado pelo Assistente de Licitações, projeto independente sem vínculo oficial. "
                   "Conteúdo informativo: observe também a regulamentação estadual aplicável e os modelos "
                   "do órgão, e submeta à análise da assessoria jurídica.", size=Pt(8), color=CINZA)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue(), f"{m['arquivo']}.docx"
