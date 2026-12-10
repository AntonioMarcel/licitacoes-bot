# Assistente de Licitações MG · Lei nº 14.133/2021

Chatbot e portal web para servidores públicos de Minas Gerais tirarem dúvidas sobre a
**Lei de Licitações e Contratos Administrativos (Lei nº 14.133/2021)**. As respostas são
geradas a partir do texto da lei (RAG) e sempre citam o fundamento legal.

**Produção:** https://licitacoes-bot-q3bl.onrender.com

> ⚠️ **Situação em dezembro de 2026: o chat está fora do ar.** O n8n Cloud e a chave da OpenAI eram
> licenças do treinamento e foram desativadas. O código está completo, mas o assistente só volta a
> responder com contas próprias nesses serviços. Veja [docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md).

> Projeto final do treinamento Le Wagon. Conteúdo informativo: não substitui a análise da
> assessoria jurídica do órgão.

## Documentação

| Documento | Conteúdo |
| --- | --- |
| [docs/DOCUMENTACAO_TECNICA.md](docs/DOCUMENTACAO_TECNICA.md) | Como o projeto foi construído, etapa por etapa, com as decisões e as lições aprendidas |
| [docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md) | Serviços e licenças necessários em produção, opções gratuitas e suas limitações |
| [SETUP_SUPABASE.md](SETUP_SUPABASE.md) · [SETUP_N8N.md](SETUP_N8N.md) | Passo a passo de configuração |
| [PRODUCT.md](PRODUCT.md) · [DESIGN.md](DESIGN.md) | Definição do produto e sistema de design |
| [ROTEIRO_DEMO.md](ROTEIRO_DEMO.md) | Roteiro da apresentação final |
| [docs/PLANO_BASE_NORMATIVA.md](docs/PLANO_BASE_NORMATIVA.md) | Plano da versão 2 (novas normas na base) |

## Funcionalidades

- **Assistente (chat)**: responde dúvidas com base na lei, cita artigos/incisos, entende siglas
  (ETP, TR, SRP...), distingue requisitos obrigatórios de facultativos e lembra da regulamentação
  estadual de MG quando a lei remete a regulamento. Mantém o contexto da conversa.
- **Home com temas**: 17 cards temáticos (Fase Preparatória, Contratação Direta, Sanções...).
  Cada card abre um resumo didático, o texto integral dos artigos e um atalho para perguntar ao
  assistente sobre o tema.
- **Modelos de documentos**: página com 9 modelos em Word (.docx): ETP, Termo de Referência, Instrução de
  Contratação Direta, Projeto Básico, Anteprojeto, Matriz de Riscos, Estimativa de Preços, Minuta de
  Contrato e Termo de Recebimento, cada seção ligada ao inciso ou alínea da lei. No chat, ao pedir um desses documentos, o
  agente devolve um rascunho com as seções que o servidor descreveu já preenchidas; o resto fica
  marcado como [a preencher]. O catálogo fica em `app/modelos.py`.
- **Contas**: cadastro (nome, órgão), login e logout com Supabase Auth.
- **Registro das conversas**: cada pergunta e resposta é gravada com o tempo de geração. Cada
  usuário só acessa os próprios dados (Row Level Security).

## Arquitetura

```
Navegador (HTML/CSS/JS + supabase-js)
   │  login/cadastro ───────────────────────────► Supabase Auth
   │  /api/chat (token do usuário)
   ▼
Backend FastAPI (Render)
   │  valida o token no Supabase, envia {message, session_id, user_id}
   │  + header X-Api-Key
   ▼
Workflow n8n Cloud
   Webhook → AI Agent (gpt-4.1-mini + memória por sessão)
                ├─ Buscar_Lei     → match_documents (pgvector) ─┐
                └─ Buscar_Artigo  → tabela artigos              ├─► Supabase (Postgres)
   → Responde → grava conversations / messages ─────────────────┘
```

| Camada | Tecnologia |
| --- | --- |
| Front-end | HTML, CSS e JavaScript puro; `supabase-js`, `marked` e `DOMPurify` via CDN |
| Back-end | Python 3.14 + FastAPI (serve as páginas e faz a ponte com o n8n) |
| Banco | Supabase: Postgres + pgvector + Auth + RLS |
| Chatbot | n8n Cloud: AI Agent com OpenAI `gpt-4.1-mini` |
| Embeddings | OpenAI `text-embedding-3-small` (1536 dimensões) |
| Deploy | Render (plano free) |

**Segurança**: o navegador só recebe a chave *publishable* do Supabase. A chave secreta, a URL do
webhook e o segredo do n8n ficam no servidor. O backend envia ao n8n apenas o `user_id` extraído
de um token válido, então ninguém consegue gravar mensagens em nome de outro usuário.

## Decisões sobre os dados (RAG)

- **Fonte**: HTML compilado do Planalto, não o PDF, porque preserva a hierarquia (Título > Capítulo > Seção > Artigo)
  e as alterações posteriores. O parser remove texto revogado (tachado), notas editoriais e
  redações de MP caducada, e ignora artigos de outras leis citados dentro da 14.133 (Código Penal no art. 178).
- **Chunking jurídico**: 1 trecho por artigo, com o caminho hierárquico no início. Artigos
  longos são divididos por grupos de incisos, repetindo o *caput* e nunca separando um inciso
  das suas alíneas.
- **Definições (art. 6º)**: 1 trecho por definição. Assim, "o que é ETP?" encontra o art. 6º, XX
  em 1º lugar (antes ficava fora do top 6).
- **Siglas**: a lei não usa ETP, TR, SRP etc. Os trechos recebem uma linha de siglas, e o prompt
  orienta o agente a expandi-las antes de buscar.
- **Busca exata**: a ferramenta `Buscar_Artigo` complementa a busca semântica, que falha em
  perguntas como "o que diz o art. 75?".

Resultado: 196 artigos, 55 itens de estrutura e 267 trechos vetorizados.

## Estrutura do projeto

```
app/main.py                    Backend FastAPI (API + páginas)
app/modelos.py                 Catálogo dos 9 modelos de documentos e gerador .docx
web/                           Front-end: index, login, cadastro, chat, CSS e JS
schema.sql                     Tabelas, função match_documents e políticas RLS
scripts/
  01_parse_lei.py              HTML da lei → data/lei_14133.json
  02_carregar_base.py          normas, estrutura e artigos → Supabase
  03_gerar_embeddings.py       chunks + embeddings → documents
  04_gerar_temas.py            cards da home + resumos gerados pelo LLM
  98_testar_chat.py            testa o workflow do n8n de ponta a ponta
  99_testar_busca.py           testa a busca semântica
  gerar_workflow_n8n.py        gera n8n_workflow_licitacoes.json
n8n_workflow_licitacoes.json   Workflow para importar no n8n
prompts/system_prompt_agente.md  Prompt de sistema do agente
render.yaml                    Configuração de deploy no Render
SETUP_SUPABASE.md · SETUP_N8N.md  Guias de configuração
docs/                          Documentação técnica, infraestrutura e licenças, plano da v2
PRODUCT.md · DESIGN.md         Produto e sistema de design (gerados com a skill impeccable)
.impeccable/                   Tokens de design e briefing da interface
```

### Banco de dados

| Tabela | Conteúdo | Acesso |
| --- | --- | --- |
| `normas` | Normas cadastradas (hoje: Lei 14.133) | leitura pública |
| `estrutura` | Títulos, capítulos, seções e subseções | leitura pública |
| `artigos` | Texto canônico de cada artigo | leitura pública |
| `temas_home` | Cards da home e resumos | leitura pública |
| `documents` | Trechos + embeddings (RAG) | só service role |
| `profiles` | Nome e órgão do usuário (criado no cadastro) | só o próprio usuário |
| `conversations` / `messages` | Histórico de conversas | só o próprio usuário |

## Como rodar localmente

Pré-requisitos: Python 3.13 ou mais recente, uma conta no Supabase, um n8n (Cloud ou self-hosted) e uma
chave da OpenAI. Todos com contas próprias: veja [docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md).

```powershell
git clone https://github.com/AntonioMarcel/licitacoes-bot.git
cd licitacoes-bot
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env   # preencha os valores
```

1. **Supabase**: siga [SETUP_SUPABASE.md](SETUP_SUPABASE.md) (criar o projeto e rodar o `schema.sql`).
2. **Carregar a lei** (dá para rodar de novo quantas vezes quiser, porque cada execução recria os dados da norma):
   ```powershell
   .venv\Scripts\python scripts\01_parse_lei.py
   .venv\Scripts\python scripts\02_carregar_base.py
   .venv\Scripts\python scripts\03_gerar_embeddings.py
   .venv\Scripts\python scripts\04_gerar_temas.py
   ```
3. **n8n**: siga [SETUP_N8N.md](SETUP_N8N.md) (importar o workflow, ligar as credenciais, ativar e
   copiar a URL de produção para `N8N_WEBHOOK_URL`).
4. **Subir o app**:
   ```powershell
   .venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
   ```
   Depois, abra http://localhost:8000.

### Variáveis de ambiente

| Variável | Usada por | Descrição |
| --- | --- | --- |
| `SUPABASE_URL` | backend, scripts | URL do projeto Supabase |
| `SUPABASE_PUBLISHABLE_KEY` | backend → navegador | Chave pública (login no front) |
| `SUPABASE_SERVICE_ROLE_KEY` | backend, scripts | Chave secreta (nunca no front) |
| `N8N_WEBHOOK_URL` | backend | URL de produção do webhook |
| `N8N_WEBHOOK_SECRET` | backend, n8n | Segredo do header `X-Api-Key` |
| `OPENAI_API_KEY` | só scripts locais | Embeddings e resumos (no n8n fica na credencial dele) |
| `EMBEDDING_MODEL`, `CHAT_MODEL`, `LEI_HTML_PATH` | scripts | Opcionais |

## Deploy (Render)

O `render.yaml` define o serviço. No Render: **New → Blueprint**, conectar este repositório e
preencher as 5 variáveis secretas (`SUPABASE_*`, `N8N_*`). A cada push na branch `main`, o deploy é automático.
No Supabase, adicione a URL do Render em **Authentication → URL Configuration**.

No plano free, o serviço "dorme" após 15 minutos sem acesso, e o primeiro acesso depois disso leva de 30 a 60 segundos.

## Limitações conhecidas

- O chat depende de serviços pagos (provedor de IA e n8n). Sem contas ativas, o site abre, mas o
  assistente não responde.
- Base restrita à Lei 14.133/2021. Decretos de MG, normas da SEPLAG e jurisprudência ainda não fazem parte da base.
- Valores monetários (ex.: limites de dispensa) aparecem com a redação original; a atualização
  anual por decreto é apenas sinalizada.
- O histórico é gravado, mas ainda não é exibido na interface.
- A memória do agente (Simple Memory do n8n) fica em memória e é perdida se o n8n reiniciar.

## Próximos passos

0. **Reativar o chat com contas próprias**, hospedando o n8n numa VM ou levando o agente para dentro do
   FastAPI. Caminho detalhado em [docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md).
1. **Base normativa ampliada (versão 2)**: normas de MG enviadas por administradores, com revisão e
   processamento automático. Plano detalhado em [docs/PLANO_BASE_NORMATIVA.md](docs/PLANO_BASE_NORMATIVA.md).
2. **Jurisprudência** (TCE-MG, TCU).
3. **Histórico na interface**: barra lateral com as conversas do usuário.
4. **Novos modelos de documentos**: edital (art. 25) e, com a regulamentação estadual na base, DFD e PCA.
5. **Avaliação contínua**: bateria de perguntas com o artigo esperado, rodada a cada mudança no prompt.
