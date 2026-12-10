# Documentação técnica: como o Assistente de Licitações foi construído

Este documento registra **o que foi feito, como e por quê**. Ele serve de referência para quem for
construir uma ferramenta parecida: um assistente que responde com base num texto normativo, cita a fonte
e roda com serviços em nuvem de baixo custo.

> **Situação em dezembro de 2026:** o chat está fora do ar. O n8n Cloud e a chave da OpenAI eram
> licenças cedidas durante o treinamento e foram desativadas. O código, a base no Supabase e o deploy no
> Render continuam como estavam. Para reativar o chat é preciso contratar ou hospedar esses serviços
> (veja a seção 11 e o [INFRAESTRUTURA_E_LICENCAS.md](INFRAESTRUTURA_E_LICENCAS.md)).

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Arquitetura](#2-arquitetura)
3. [Linha do tempo da construção](#3-linha-do-tempo-da-construção)
4. [Etapa 1: preparar o texto da lei](#4-etapa-1-preparar-o-texto-da-lei)
5. [Etapa 2: banco de dados e base do RAG no Supabase](#5-etapa-2-banco-de-dados-e-base-do-rag-no-supabase)
6. [Etapa 3: carga dos dados com scripts Python](#6-etapa-3-carga-dos-dados-com-scripts-python)
7. [Etapa 4: o fluxo do chatbot no n8n](#7-etapa-4-o-fluxo-do-chatbot-no-n8n)
8. [Etapa 5: backend FastAPI e front-end](#8-etapa-5-backend-fastapi-e-front-end)
9. [Etapa 6: modelos de documentos em Word](#9-etapa-6-modelos-de-documentos-em-word)
10. [Etapa 7: design da interface com a skill impeccable](#10-etapa-7-design-da-interface-com-a-skill-impeccable)
11. [Etapa 8: publicação no Render](#11-etapa-8-publicação-no-render)
12. [Testes e validação](#12-testes-e-validação)
13. [Segurança](#13-segurança)
14. [Como reproduzir do zero](#14-como-reproduzir-do-zero)
15. [Lições aprendidas](#15-lições-aprendidas)
16. [Limitações e próximos passos](#16-limitações-e-próximos-passos)

---

## 1. Visão geral

**Problema.** Servidores públicos que conduzem contratações precisam consultar a Lei nº 14.133/2021
o tempo todo (o que é um ETP, o que vai num termo de referência, quando cabe dispensa). Hoje eles
procuram no PDF da lei ou perguntam a um colega.

**Solução.** Um site com três partes:

- **Assistente (chat):** responde em linguagem natural usando **só o texto da lei**, sempre com o
  fundamento legal (artigo, inciso, parágrafo). Separa o que é obrigatório do que é facultativo e avisa
  quando a lei remete a regulamento estadual (MG). Recusa perguntas fora do tema.
- **Home com temas:** a lei organizada em 17 assuntos, cada um com resumo didático e o texto integral
  dos artigos.
- **Modelos de documentos:** 9 modelos em Word (ETP, TR, contratação direta, projeto básico, anteprojeto,
  matriz de riscos, estimativa de preços, minuta de contrato, termo de recebimento). No chat, o agente
  devolve um rascunho já preenchido com o que o usuário contou.

**Princípio central:** *a lei é a fonte, e a citação é a prova.* Toda decisão técnica abaixo (recorte por
artigo, busca exata, prompt restritivo) serve a esse princípio. Detalhes de produto em
[PRODUCT.md](../PRODUCT.md).

Projeto final do treinamento Le Wagon. Projeto independente, sem vínculo oficial com o Governo de MG.

## 2. Arquitetura

```
Navegador (HTML/CSS/JS puro + supabase-js)
   │  cadastro/login ─────────────────────────────► Supabase Auth
   │  /api/chat (com o token do usuário)
   ▼
Backend FastAPI (Render)
   │  valida o token no Supabase
   │  envia {message, session_id, user_id} + header X-Api-Key
   ▼
Workflow n8n (n8n Cloud)
   Webhook → AI Agent (gpt-4.1-mini + memória por sessão)
               ├─ Buscar_Lei    → embedding da pergunta (OpenAI) → match_documents (pgvector)
               └─ Buscar_Artigo → tabela artigos
   → responde ao backend → grava conversations/messages no Supabase
```

| Camada | Tecnologia | Papel |
| --- | --- | --- |
| Front-end | HTML, CSS e JS puros; `supabase-js`, `marked` e `DOMPurify` via CDN | Páginas, login, chat, citações clicáveis |
| Backend | Python + FastAPI | Serve as páginas, valida o login, faz a ponte com o n8n, gera os `.docx` |
| Banco | Supabase (Postgres + pgvector + Auth + RLS) | Lei estruturada, vetores, usuários, histórico |
| Chatbot | n8n: AI Agent com OpenAI `gpt-4.1-mini` | Decide quais buscas fazer e redige a resposta |
| Embeddings | OpenAI `text-embedding-3-small` (1536 dimensões) | Vetores dos trechos (carga) e das perguntas (a cada consulta) |
| Hospedagem | Render (plano free) | Roda o FastAPI |
| Carga de dados | Scripts Python locais | Parse, carga, embeddings e temas |

**Por que n8n e não tudo em Python?** O treinamento usava n8n para orquestrar agentes. Ele dá um editor
visual, histórico de execuções (ótimo para depurar quais ferramentas o agente chamou) e nós prontos para
Supabase e OpenAI. O custo é mais um serviço para manter e pagar. Numa ferramenta nova, vale pesar a
alternativa de rodar o agente dentro do próprio backend (seção 16).

## 3. Linha do tempo da construção

| Data | Commit | O que entrou |
| --- | --- | --- |
| 12/11/2026 | `8b5adb1` | Base da Lei 14.133, RAG, workflow do n8n e app web (primeira versão completa) |
| 12/11/2026 | `2d80348` | README e roteiro da demo |
| 12/11/2026 | `0548ca7` | Redesenho da interface com a identidade "Vade Mecum" (skill impeccable) |
| 12/11/2026 | `f9fa81d` | Modelos de documentos em Word com rascunho pelo chat |
| 13/11/2026 | `b4fee40` | Acessibilidade, recusa de perguntas fora do tema, roteiro atualizado |
| 13/11/2026 | `d004e3d` | Roteiro da demo para 3 minutos e plano da versão 2 |
| 12/2026 | (este) | Documentação técnica e de infraestrutura |

O projeto foi desenvolvido com o Claude Code como par de programação.

## 4. Etapa 1: preparar o texto da lei

**Fonte escolhida:** o HTML compilado do Planalto (`L14133.html`), e não o PDF. O HTML preserva a
hierarquia (Título > Capítulo > Seção > Artigo) e marca as redações revogadas com tachado, o que permite
removê-las automaticamente. PDF perde essa estrutura e piora muito o recorte.

**Script:** `scripts/01_parse_lei.py` → gera `data/lei_14133.json` com `estrutura` e `artigos`.

Regras de limpeza (todas necessárias, cada uma corrigiu um erro real):

- remove texto tachado (`<strike>`, `<s>`, `<del>`), que são redações revogadas;
- descarta trechos marcados "Vigência encerrada" (MP 1.167/2023, que caducou);
- remove notas editoriais como "(Incluído pela...)", "(Redação dada...)", "(Vide...)";
- ignora artigos de outras leis citados dentro da 14.133 (o art. 178 insere artigos no Código Penal,
  numerados 337-E a 337-P), exigindo numeração sequencial;
- para no primeiro "Brasília, ...", que marca o fim da lei.

Resultado: **196 artigos** e **55 itens de estrutura**.

> **Para outra norma:** o parser é específico do HTML do Planalto e desta lei. Adaptar para decretos
> estaduais (por exemplo, do site da ALMG) exige revisar os seletores e as regras. O
> [PLANO_BASE_NORMATIVA.md](PLANO_BASE_NORMATIVA.md) discute um parser genérico.

## 5. Etapa 2: banco de dados e base do RAG no Supabase

**Por que um banco vetorial?** O modelo de IA não "sabe" a lei com precisão, e colar a lei inteira em
cada pergunta é caro e lento. No **RAG** (*retrieval-augmented generation*), a lei é dividida em trechos,
cada trecho vira um vetor numérico (embedding) e, a cada pergunta, o sistema busca os trechos mais
parecidos e entrega só esses ao modelo. O modelo responde com base no que recebeu, e a citação vem do
próprio trecho.

O Supabase foi escolhido porque junta, num só serviço com plano gratuito, o Postgres, a extensão
**pgvector** (busca vetorial), a autenticação e as regras de acesso por linha (RLS).

**Script:** [`schema.sql`](../schema.sql), executado uma vez no SQL Editor do Supabase (passo a passo em
[SETUP_SUPABASE.md](../SETUP_SUPABASE.md)).

| Tabela | Conteúdo | Acesso |
| --- | --- | --- |
| `normas` | Normas cadastradas (hoje só a Lei 14.133) | leitura pública |
| `estrutura` | Títulos, capítulos, seções | leitura pública |
| `artigos` | Texto canônico de cada artigo (usado pela busca exata e pela tela) | leitura pública |
| `temas_home` | Cards e resumos da home | leitura pública |
| `documents` | Trechos + embedding `vector(1536)` + metadados (o índice do RAG) | só chave secreta |
| `profiles` | Nome e órgão do usuário | só o próprio usuário |
| `conversations`, `messages` | Histórico do chat, com tempo de geração | só o próprio usuário |

A função **`match_documents(query_embedding, match_count, filter)`** faz a busca por similaridade de
cosseno, com índice HNSW. O nó de vector store do n8n chama essa função pelo nome, por isso a assinatura
segue o padrão do LangChain e não deve ser alterada.

**Importante:** a dimensão da coluna (`1536`) é amarrada ao modelo de embeddings
(`text-embedding-3-small`). Trocar de modelo de embeddings exige mudar a dimensão e **regerar todos os
vetores** (etapa 3). O modelo usado na carga e o usado no n8n para vetorizar as perguntas **têm de ser o
mesmo**.

## 6. Etapa 3: carga dos dados com scripts Python

A carga **não** passa pelo n8n. São scripts Python rodados na máquina do desenvolvedor, que leem as
chaves do `.env` (código comum em `scripts/common.py`). O n8n só **consulta** a base.

| Ordem | Script | Faz | Chama IA? |
| --- | --- | --- | --- |
| 1 | `01_parse_lei.py` | HTML da lei → `data/lei_14133.json` | não |
| 2 | `02_carregar_base.py` | Grava `normas`, `estrutura` e `artigos` (apaga e recria a norma) | não |
| 3 | `03_gerar_embeddings.py` | Recorta os trechos, gera os embeddings, grava em `documents` | sim (embeddings) |
| 4 | `04_gerar_temas.py` | Cria os 17 temas e gera os resumos com o LLM | sim (opcional, `--sem-resumo`) |

Os scripts podem ser rodados de novo sem duplicar dados. Os passos 1, 2 e 4 só precisam rodar outra vez
se a lei ou os temas mudarem. O passo 3 roda de novo se o recorte ou o modelo de embeddings mudar
(`--dry-run` mostra os trechos sem chamar a API).

### O recorte jurídico (a decisão que mais melhorou as respostas)

O recorte padrão de tutoriais de RAG (blocos de N tokens) quebra artigos no meio e mistura incisos de
artigos diferentes. Aqui o recorte segue a estrutura da lei:

- **1 trecho por artigo**, com o caminho hierárquico no início
  ("Título II > Capítulo II > Art. 18");
- **artigos longos** (como o art. 75) são divididos por grupos de incisos, repetindo o *caput* em cada
  parte e **nunca separando um inciso das suas alíneas**;
- **definições do art. 6º: 1 trecho por inciso.** Antes disso, "o que é ETP?" não trazia o art. 6º, XX
  entre os 6 primeiros resultados; depois, ele passou a vir em 1º lugar;
- **linha de siglas:** a lei não usa "ETP", "TR", "SRP". Os trechos recebem as siglas correspondentes, e o
  prompt manda o agente expandi-las antes de buscar.

Resultado: **267 trechos vetorizados**.

## 7. Etapa 4: o fluxo do chatbot no n8n

O workflow fica em [`n8n_workflow_licitacoes.json`](../n8n_workflow_licitacoes.json) e é importado no n8n
(passo a passo em [SETUP_N8N.md](../SETUP_N8N.md)).

> **O JSON é gerado por código.** O arquivo é produzido por `scripts/gerar_workflow_n8n.py`, que contém o
> prompt do agente e a definição de todos os nós. Para mudar o prompt, o modelo ou um nó, edite o script
> e rode `python scripts/gerar_workflow_n8n.py n8n_workflow_licitacoes.json`, depois reimporte. Isso
> mantém o workflow versionado no Git, o que o editor visual sozinho não faz. O prompt também fica
> legível em `prompts/system_prompt_agente.md`, e é ele que se cola no nó AI Agent quando só o prompt
> muda.

### Nós do workflow

| Nó | Tipo | Função |
| --- | --- | --- |
| Webhook | Webhook (POST, Header Auth) | Recebe `{message, session_id, user_id}` do backend; rejeita chamadas sem o `X-Api-Key` correto |
| Set_Start_Time | Set | Guarda a hora de início e os campos da requisição |
| AI Agent | Agente LangChain (até 8 iterações) | Lê o prompt, decide quais ferramentas chamar e redige a resposta |
| OpenAI Chat Model | Modelo de linguagem | `gpt-4.1-mini`, temperatura 0,2 |
| Simple Memory | Memória por janela | Últimas 10 mensagens da sessão (contexto da conversa) |
| Buscar_Lei | Supabase Vector Store como ferramenta | Busca semântica em `documents` via `match_documents`, top 6 |
| Embeddings OpenAI | Embeddings | Vetoriza a consulta com `text-embedding-3-small` |
| Buscar_Artigo | Supabase como ferramenta | Busca exata na tabela `artigos` pelo número |
| Respond to Webhook | Resposta | Devolve `{output, session_id}` ao backend **antes** de gravar o histórico (o usuário não espera a gravação) |
| Save_variables → Search_Conversation → If → Create_Conversation / Set_ConvID_* → Create_Message | Supabase + lógica | Cria a conversa se for nova e grava pergunta, resposta e tempo de geração |

### Por que duas ferramentas de busca

A busca semântica falha em perguntas como "o que diz o art. 75?", porque o número do artigo não carrega
significado para o embedding. `Buscar_Artigo` resolve isso com uma consulta exata. O prompt orienta
quando usar cada uma.

### O prompt do agente

Regras principais (texto completo em `prompts/system_prompt_agente.md`):

- é proibido responder com conhecimento próprio; toda resposta passa pelas ferramentas;
- se a lei não trouxer a resposta, dizer que não encontrou, sem inventar artigos, prazos ou valores;
- citar sempre no formato "art. X, inciso Y, § Z, da Lei 14.133/2021";
- distinguir obrigatório de facultativo (por exemplo, dos 13 elementos do ETP, só 5 são obrigatórios);
- quando o trecho fala em "regulamento", avisar sobre a regulamentação estadual de MG;
- recusar com educação perguntas fora do tema;
- valores monetários: avisar que são os originais da lei, atualizados por decreto;
- perguntas conceituais: fazer duas buscas (definição e regras);
- pedidos de documento: preencher só o que o usuário informou e terminar com um bloco
  ` ```documento {json}``` ` que o front-end transforma em botão de download.

O prompt foi ajustado com perguntas reais. Cada regra de "fidelidade ao texto" nasceu de uma resposta
errada observada (por exemplo, o modelo dizer que o registro de preços é "indicado para compras
frequentes", algo que a lei não diz).

## 8. Etapa 5: backend FastAPI e front-end

**Backend** (`app/main.py`), com poucas rotas:

| Rota | Função |
| --- | --- |
| `GET /api/config` | Entrega ao navegador a URL e a chave **publishable** do Supabase (nunca a secreta). Também é o health check do Render |
| `GET /api/temas`, `/api/temas/{slug}` | Temas da home e artigos de cada tema |
| `GET /api/artigos/{numero}` | Texto de um artigo (painel aberto ao clicar numa citação) |
| `GET /api/modelos`, `GET/POST /api/modelos/{slug}/docx` | Catálogo, modelo em branco e modelo preenchido |
| `POST /api/chat` | Valida o token do usuário no Supabase e repassa a pergunta ao n8n com o `user_id` verificado (timeout de 120 s) |
| `/`, `/login`, `/cadastro`, `/chat`, `/modelos` | Páginas estáticas de `web/` |

**Front-end** (`web/`): HTML, CSS e JavaScript puros, sem framework nem build. O `supabase-js` cuida do
login; o `marked` renderiza o Markdown das respostas e o `DOMPurify` limpa o HTML (proteção contra XSS).
Em `web/static/js/app.js`, a função `marcarCitacoes` transforma cada "art. X" da resposta em link que
abre o texto do artigo ao lado.

## 9. Etapa 6: modelos de documentos em Word

`app/modelos.py` define o catálogo e gera os `.docx` com `python-docx`. Cada seção do modelo está ligada
ao inciso ou alínea da lei que a exige, e o documento mostra esse fundamento.

**Decisão de custo × benefício:** foi considerado um formulário guiado em que a IA conduz a elaboração
do TR. A opção escolhida foi mais simples e gasta menos chamadas de IA: o agente preenche **só** as
seções sobre as quais o usuário deu informação na conversa, e o resto fica "[a preencher]". O agente
devolve um bloco JSON; o backend monta o Word, sem nova chamada ao modelo.

Começou com ETP, TR e contratação direta e foi ampliado para 9 modelos. DFD e PCA ficaram de fora porque
o conteúdo deles depende de regulamento estadual, que ainda não está na base.

## 10. Etapa 7: design da interface com a skill impeccable

A primeira interface tinha "cara de IA" (cards arredondados, gradientes, bolhas de chat genéricas). Para o
redesenho foi usada a **impeccable**, uma *skill* do Claude Code voltada a design de interfaces. Uma
skill é um pacote de instruções e scripts que o Claude Code carrega para uma tarefa específica.

Como foi usada:

1. **`/impeccable init`:** entrevista sobre o produto (público, contexto de uso, restrições), que gerou o
   [PRODUCT.md](../PRODUCT.md). Ponto importante registrado ali: a interface não pode parecer canal
   oficial do governo.
2. **Direções visuais:** a skill propôs 7 conceitos. O escolhido foi o **"Vade Mecum"**: cada resposta é
   diagramada como a página de um código anotado, com as citações na margem em vermelhão, abas laterais
   por Título da lei e tipografia serifada. O briefing está em `.impeccable/surfaces/web-chat-html.md`.
3. **Redesenho** das páginas (chat, home, login, cadastro, depois modelos), com a rota
   `/api/artigos/{numero}` criada para as citações clicáveis.
4. **`impeccable detect` e `/impeccable audit`:** verificação automática de padrões de "cara de IA" e
   revisão de acessibilidade (contraste, foco, leitores de tela). As correções de prioridade P1 a P3
   foram aplicadas no commit `b4fee40`.
5. **Sistema de design documentado** em [DESIGN.md](../DESIGN.md) e `.impeccable/design.json` (cores,
   tipografia, espaçamentos, componentes), para que mudanças futuras mantenham a identidade.

> A skill em si (`.claude/skills/impeccable/`) **não** está versionada no repositório. Para usá-la de
> novo, instale-a no Claude Code. Os artefatos que ela gerou (PRODUCT.md, DESIGN.md, `.impeccable/`)
> estão versionados.

## 11. Etapa 8: publicação no Render

O serviço é definido como *blueprint* em [`render.yaml`](../render.yaml): runtime Python,
`pip install -r requirements.txt` no build, `uvicorn app.main:app` no start, health check em
`/api/config` e plano **free**.

Passos: no Render, **New → Blueprint**, conectar o repositório do GitHub e preencher as 5 variáveis
secretas (`SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `N8N_WEBHOOK_URL`,
`N8N_WEBHOOK_SECRET`). Elas ficam marcadas com `sync: false`, ou seja, só existem no painel do Render. A
cada push na `main` o deploy é automático. No Supabase, a URL do Render entra em
**Authentication → URL Configuration**.

No plano free, o serviço **hiberna** após 15 minutos sem acesso, e o primeiro acesso seguinte leva de 30
a 60 segundos. Para uma demo, basta abrir o site alguns minutos antes.

Produção (enquanto ativa): https://licitacoes-bot-q3bl.onrender.com

## 12. Testes e validação

| Script | Verifica |
| --- | --- |
| `scripts/99_testar_busca.py` | A busca semântica direto no Supabase: perguntas de teste e os trechos retornados |
| `scripts/98_testar_chat.py` | O workflow do n8n de ponta a ponta: cumprimento, ETP e art. 75 |
| [ROTEIRO_DEMO.md](../ROTEIRO_DEMO.md) | Perguntas validadas manualmente e o roteiro da apresentação |

Não há testes automatizados. A validação do RAG foi feita com perguntas cujo artigo correto é conhecido
(exemplo: "o que é ETP?" → art. 6º, XX, e art. 18). Transformar isso numa bateria automática, rodada a
cada mudança no prompt ou no recorte, é o próximo passo de qualidade mais valioso.

## 13. Segurança

- **Chaves fora do código:** o `.env` está no `.gitignore`; no Render e no n8n as chaves ficam nos
  painéis. O repositório só tem o `.env.example`, com campos vazios.
- **Chave secreta só no servidor:** o navegador recebe só a chave *publishable* do Supabase. A secreta
  fica no backend, nos scripts e na credencial do n8n.
- **RLS:** cada usuário só lê e grava os próprios perfis, conversas e mensagens. A tabela `documents` não
  tem política pública.
- **Identidade verificada:** o backend valida o token no Supabase e envia ao n8n o `user_id` extraído
  dele, nunca um valor vindo do navegador.
- **Webhook protegido:** o n8n só aceita chamadas com o header `X-Api-Key` igual ao segredo
  compartilhado.
- **XSS:** as respostas do modelo passam pelo `DOMPurify` antes de entrar na página.
- **Ponto de atenção para produção:** não há limite de requisições por usuário. Num site público, alguém
  pode consumir os créditos de IA. Antes de reabrir, adicione rate limiting e um limite de gastos na
  conta do provedor de IA.

## 14. Como reproduzir do zero

Checklist na ordem em que as coisas dependem umas das outras:

1. **Contas e licenças** (veja [INFRAESTRUTURA_E_LICENCAS.md](INFRAESTRUTURA_E_LICENCAS.md)): Supabase,
   provedor de IA (chat + embeddings), n8n (Cloud ou self-hosted), hospedagem do backend, GitHub.
2. **Ambiente local:** Python 3.13+, `python -m venv .venv`, `pip install -r requirements.txt`, copiar
   `.env.example` para `.env`.
3. **Supabase:** criar o projeto, rodar o `schema.sql`, configurar o Auth
   ([SETUP_SUPABASE.md](../SETUP_SUPABASE.md)).
4. **Carga:** baixar o HTML da norma e rodar os scripts 01 a 04 (seção 6).
5. **Validar a busca:** `scripts/99_testar_busca.py`.
6. **n8n:** criar as credenciais, importar o workflow, ativar e copiar a URL de produção para o `.env`
   ([SETUP_N8N.md](../SETUP_N8N.md)). Validar com `scripts/98_testar_chat.py`.
7. **Rodar local:** `python -m uvicorn app.main:app --reload --port 8000`.
8. **Publicar:** blueprint no Render, variáveis secretas, URL no Auth do Supabase.
9. **Antes de divulgar:** limite de gastos no provedor de IA, rate limiting e aviso de que o conteúdo
   não substitui a assessoria jurídica.

## 15. Lições aprendidas

- **O recorte importa mais que o modelo.** Recortar por estrutura jurídica (artigo, inciso, definição)
  melhorou mais as respostas que qualquer ajuste de prompt.
- **Busca semântica precisa de um complemento exato.** Números de artigos, siglas e termos técnicos não
  são bem capturados por embeddings.
- **Prompt restritivo, com exemplos de erro.** Regras genéricas ("seja fiel à lei") não bastam; regras
  com o exemplo do erro observado funcionam.
- **Versionar o workflow como código.** Gerar o JSON do n8n a partir de um script evita perder mudanças
  feitas só no editor visual.
- **Planos gratuitos servem para demo, não para produção.** A ferramenta parou quando as licenças do
  treinamento acabaram. Um projeto que precisa continuar no ar deve ter, desde o início, contas próprias
  e um responsável pelos custos.
- **Menos dependências, menos pontos de falha.** Cada serviço externo (n8n, provedor de IA, banco,
  hospedagem) é uma licença a renovar e uma chave a gerenciar.

## 16. Limitações e próximos passos

Limitações atuais:

- a base contém só a Lei 14.133/2021; decretos e normas de MG não estão nela;
- valores monetários aparecem com a redação original da lei;
- o histórico é gravado, mas não aparece na interface;
- a memória do agente (Simple Memory) fica na RAM do n8n e se perde quando ele reinicia;
- não há testes automatizados nem limite de uso por usuário.

Próximos passos sugeridos:

1. **Reativar com custo previsível.** Duas opções: (a) hospedar o n8n por conta própria numa VM, ou (b)
   levar o agente para dentro do FastAPI (o loop de ferramentas é pequeno: duas ferramentas e um prompt),
   eliminando o n8n. A opção (b) reduz um serviço e uma licença.
2. **Trocar ou diversificar o provedor de IA.** O modelo de chat pode ser trocado (por exemplo, por um
   modelo Claude, da Anthropic, pelo nó "Anthropic Chat Model" do n8n ou pelo SDK no backend). Os
   embeddings precisam de um provedor que ofereça essa API (a Anthropic não oferece; o Voyage AI é a
   opção recomendada por ela). Trocar de modelo de embeddings exige regerar os vetores e ajustar a
   dimensão no `schema.sql`.
3. **Base normativa ampliada:** [PLANO_BASE_NORMATIVA.md](PLANO_BASE_NORMATIVA.md).
4. **Histórico de conversas na interface.**
5. **Bateria automática de avaliação** (pergunta → artigo esperado).
