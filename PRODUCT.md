# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

**Primário:** servidores públicos do Estado de Minas Gerais que conduzem processos de contratação (agentes de contratação, pregoeiros, equipes de planejamento) e precisam consultar a Lei nº 14.133/2021 enquanto montam um processo: o que é um ETP, o que vai no termo de referência, quando cabe dispensa ou inexigibilidade.

**Secundário:** o produto é aberto ao público. Servidores de prefeituras, de outros estados e da União podem usá-lo como referência sobre a lei federal. Eles devem perceber que os avisos sobre regulamentação estadual se referem a MG.

## Product Purpose

Responder dúvidas sobre a Lei de Licitações e Contratos Administrativos com base no próprio texto da lei, sempre citando o fundamento legal (artigo, inciso, parágrafo). Hoje o servidor procura a resposta no PDF da lei ou pergunta a um colega. O sucesso é ele chegar à resposta certa e ao artigo que a sustenta, com confiança para usá-los no processo.

## Positioning

As respostas vêm apenas da lei (RAG sobre o texto compilado do Planalto, recortado por artigo, com cada definição do art. 6º como um trecho próprio), nunca de conhecimento geral do modelo. Cada afirmação traz o artigo. A resposta separa o que é obrigatório do que é facultativo e avisa quando a lei remete a regulamento estadual de MG. A home organiza a lei por assunto, não pela ordem dos artigos.

## Operating Context

- Uso no computador do trabalho, ao lado do SEI e dos documentos do processo, e também consulta rápida no celular (em reuniões ou sessões de pregão, por exemplo).
- As sessões são curtas e têm um objetivo: tirar uma dúvida, conferir um artigo, achar um fundamento.
- O servidor copia o fundamento legal para despachos, ETPs, TRs e pareceres. A citação precisa ser exata e legível.

## Capabilities and Constraints

- **Chat:** responde com base na lei, cita artigos, entende siglas (ETP, TR, PCA, SRP, ARP, PNCP, DFD, BDI…), mantém o contexto da conversa e renderiza as respostas em Markdown (`marked` + `DOMPurify`).
- **Home com temas:** 17 cards temáticos com filtro. Cada um abre um resumo didático gerado por IA, o texto integral dos artigos e o atalho "Tirar dúvidas sobre este tema", que leva ao chat com a pergunta pronta.
- **Contas:** cadastro (nome, órgão), login e logout pelo Supabase Auth. O chat exige login. Os temas são públicos.
- **Registro:** cada pergunta e resposta é gravada com o tempo de geração. RLS garante que cada usuário veja só os próprios dados.
- **Stack existente:** HTML, CSS e JS puros em `web/`, com bibliotecas via CDN, servidos por FastAPI (`app/main.py`) no Render (plano free). O primeiro acesso pode levar de 30 a 60 s.
- **Latência:** a resposta vem de um workflow no n8n (gpt-4.1-mini com ferramentas) e leva alguns segundos. A interface precisa lidar bem com essa espera.
- **Limites conhecidos:** a base contém só a Lei 14.133/2021. Decretos e normas estaduais de MG (SEPLAG) ainda não fazem parte dela. Os valores monetários da lei são os originais e são atualizados por decreto. Hoje, perguntas fora do tema recebem resposta de conhecimento geral.
- **Terminologia:** "Lei nº 14.133/2021", "art. X, inciso Y, § Z". As siglas são expandidas na primeira menção quando possível.

## Brand Commitments

- Nome: **Assistente de Licitações**, com o complemento "Lei nº 14.133/2021 · Minas Gerais".
- Projeto **independente** (projeto final do treinamento Le Wagon), **sem vínculo oficial** com o Governo de MG, a SEPLAG ou qualquer órgão. A interface não pode usar brasão, selo, identidade visual de governo ou qualquer coisa que sugira canal oficial.
- Voz: português do Brasil, claro e técnico, adequado a servidores públicos. Preciso, sem jargão de marketing.
- Aviso obrigatório: o conteúdo é informativo e não substitui a análise da assessoria jurídica do órgão.

## Evidence on Hand

- O texto da lei, compilado e estruturado (`L14133.html`, `data/`, tabelas `artigos` e `estrutura`): 196 artigos, 55 itens de estrutura e 267 trechos vetorizados.
- Os 17 temas com resumos (`temas_home`, gerados por `scripts/04_gerar_temas.py`).
- Respostas de exemplo validadas no roteiro da demo (`ROTEIRO_DEMO.md`).
- Produção: https://licitacoes-bot-q3bl.onrender.com
- **Não existem:** depoimentos, números de usuários, órgãos parceiros, métricas de uso público ou endossos institucionais. Nada disso pode ser inventado.

## Product Principles

1. **A lei é a fonte, e a citação é a prova.** Toda resposta remete ao artigo. O fundamento legal é conteúdo de primeira classe, nunca uma nota de rodapé.
2. **Precisão vale mais que fluidez.** É melhor dizer "não encontrei na lei" do que completar com conhecimento externo. A interface não deve aparentar mais certeza do que a resposta tem.
3. **Feito para quem está no meio de um processo.** Respostas e textos de interface rápidos de ler, de conferir e de copiar para um documento.
4. **Honestidade sobre o alcance.** Os limites (só a lei federal, sem a regulamentação de MG, valores sujeitos a atualização, caráter informativo) ficam sempre claros, sem esconder nem dramatizar.
5. **Independente, não oficial.** Credibilidade pelo rigor no uso do texto legal, não por aparência institucional.

## Accessibility & Inclusion

- Deve funcionar bem em desktop e celular.
- O público inclui servidores de todas as idades e níveis de familiaridade digital. O texto da lei e as respostas devem ter leitura confortável (tamanho, contraste, largura de linha), e não deve haver dependência de interações escondidas.
- Nenhum padrão formal (ex.: e-MAG/WCAG AA) foi definido como requisito. Fica como decisão em aberto, com WCAG AA como piso razoável para um serviço voltado a servidores públicos.
