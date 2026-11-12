"""Cria os cards temáticos da home e gera um resumo de cada um com o LLM,
a partir do texto dos artigos do intervalo (idempotente: upsert por slug).

Uso: python scripts/04_gerar_temas.py [--sem-resumo]
"""
import sys

from common import CHAT_MODEL, NORMA, norma_id, openai_client, supabase_admin

# slug, título, descrição curta, ícone, artigo inicial, artigo final
TEMAS = [
    ("ambito-principios", "Âmbito e Princípios", "A quem a lei se aplica e os princípios que regem as contratações.", "⚖️", 1, 5),
    ("definicoes", "Definições", "Conceitos legais: ETP, termo de referência, obra, serviço comum, sobrepreço...", "📖", 6, 6),
    ("agentes-publicos", "Agentes Públicos", "Agente de contratação, comissão, pregoeiro e segregação de funções.", "👥", 7, 10),
    ("processo-licitatorio", "Processo Licitatório", "Objetivos, fases do processo, plano de contratações anual e quem pode participar.", "🔄", 11, 17),
    ("fase-preparatoria", "Fase Preparatória", "Planejamento: ETP, termo de referência, pesquisa de preços e edital.", "📝", 18, 27),
    ("modalidades", "Modalidades de Licitação", "Pregão, concorrência, concurso, leilão e diálogo competitivo.", "🧭", 28, 32),
    ("criterios-julgamento", "Critérios de Julgamento", "Menor preço, maior desconto, técnica e preço, maior retorno econômico...", "🏆", 33, 39),
    ("disposicoes-setoriais", "Compras, Obras e Serviços", "Regras específicas para compras, obras e engenharia, serviços, locação e licitações internacionais.", "🏗️", 40, 52),
    ("edital-propostas-julgamento", "Edital, Propostas e Julgamento", "Divulgação do edital, prazos, modos de disputa, lances e julgamento.", "📢", 53, 61),
    ("habilitacao-encerramento", "Habilitação e Encerramento", "Documentos de habilitação, adjudicação e homologação.", "✅", 62, 71),
    ("contratacao-direta", "Contratação Direta", "Inexigibilidade e dispensa de licitação: hipóteses e instrução do processo.", "⚡", 72, 75),
    ("instrumentos-auxiliares", "Alienações e Instrumentos Auxiliares", "Alienação de bens, credenciamento, pré-qualificação, PMI e registro de preços.", "🧰", 76, 88),
    ("formalizacao-contratos", "Formalização e Duração dos Contratos", "Cláusulas, garantias, matriz de riscos, prerrogativas e prazos de vigência.", "📄", 89, 114),
    ("execucao-contratos", "Execução e Alteração dos Contratos", "Fiscalização, alterações, reequilíbrio, extinção, recebimento e pagamentos.", "🛠️", 115, 154),
    ("sancoes", "Infrações e Sanções", "Infrações administrativas, sanções e processo de responsabilização.", "🚫", 155, 163),
    ("recursos-controle", "Recursos e Controle", "Impugnações, esclarecimentos, recursos e linhas de defesa do controle.", "🛡️", 164, 173),
    ("pncp-disposicoes-finais", "PNCP e Disposições Finais", "Portal Nacional de Contratações Públicas, alterações legislativas e transição.", "🌐", 174, 194),
]

PROMPT = """Você é especialista em licitações públicas. Com base EXCLUSIVAMENTE nos artigos abaixo da {norma}, \
escreva um resumo didático em português do Brasil para servidores públicos, sobre o tema "{titulo}".

Formato (markdown):
- Um parágrafo introdutório de 2 a 3 frases.
- Uma seção "### Pontos-chave" com 4 a 7 tópicos, cada um citando o(s) artigo(s) entre parênteses, ex.: (art. 18, § 1º).
- Entre 180 e 300 palavras no total. Não invente nada que não esteja no texto.

ARTIGOS:
{texto}"""


def main():
    sb = supabase_admin()
    nid = norma_id(sb)
    oa = None if "--sem-resumo" in sys.argv else openai_client()

    for ordem, (slug, titulo, desc, icone, ini, fim) in enumerate(TEMAS, 1):
        linha = {
            "norma_id": nid, "slug": slug, "titulo": titulo, "descricao_curta": desc,
            "icone": icone, "artigo_inicio": ini, "artigo_fim": fim, "ordem": ordem,
        }
        if oa:
            arts = (sb.table("artigos").select("texto").eq("norma_id", nid)
                    .gte("numero", ini).lte("numero", fim).order("ordem").execute().data)
            texto = "\n\n".join(a["texto"] for a in arts)[:120_000]
            resp = oa.chat.completions.create(
                model=CHAT_MODEL, temperature=0.2,
                messages=[{"role": "user", "content": PROMPT.format(norma=NORMA["nome"], titulo=titulo, texto=texto)}],
            )
            linha["resumo"] = resp.choices[0].message.content.strip()
        sb.table("temas_home").upsert(linha, on_conflict="slug").execute()
        print(f"{ordem:2}. {titulo} (arts. {ini}-{fim})")

    print(f"{len(TEMAS)} temas gravados.")


if __name__ == "__main__":
    main()
