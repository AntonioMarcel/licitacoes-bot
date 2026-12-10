# Infraestrutura, licenças e custos para colocar a ferramenta em produção

> ⚠️ **Leia antes de tentar reativar ou replicar a ferramenta.** O código deste repositório não basta
> para o assistente funcionar. Ele depende de **serviços externos com contas, chaves e, em produção,
> custos próprios**. Durante o treinamento, parte desses serviços era fornecida por licenças da
> Le Wagon. Quando elas foram desativadas (dezembro de 2026), o chat parou de responder, embora o código
> continuasse intacto.

Este documento lista cada dependência, o que acontece sem ela, as opções gratuitas e as limitações delas.
Os planos e preços dos fornecedores mudam com frequência. As informações abaixo refletem a situação de
**novembro e dezembro de 2026**; confira as páginas de preços antes de decidir.

## 1. Mapa das dependências

| # | Serviço | Usado para | Sem ele | Usado neste projeto |
| --- | --- | --- | --- | --- |
| 1 | **Banco de dados com busca vetorial** | Texto da lei, vetores do RAG, usuários, histórico | Nada funciona (nem home, nem login) | Supabase, plano free, conta própria |
| 2 | **Modelo de IA para o chat (LLM)** | Gerar as respostas | O chat não responde | OpenAI `gpt-4.1-mini`, **licença do treinamento** (desativada) |
| 3 | **Modelo de embeddings** | Vetorizar a lei (na carga) e cada pergunta (a cada consulta) | A busca semântica para; o chat não encontra os trechos | OpenAI `text-embedding-3-small`, **licença do treinamento** (desativada) |
| 4 | **Orquestrador do agente** | Rodar o fluxo do chatbot | O chat não responde | n8n Cloud, **licença do treinamento** (desativada) |
| 5 | **Hospedagem do backend (servidor ou VM)** | Servir o site e a API | O site sai do ar | Render, plano free |
| 6 | **Repositório de código** | Versionamento e deploy automático | Sem deploy automático | GitHub |

Os itens 2, 3 e 4 caíram juntos. Por isso o site abre, mas o chat não responde.

## 2. Cada dependência em detalhe

### 2.1 Banco de dados (Supabase)

- **Precisa de:** Postgres com a extensão pgvector, autenticação de usuários e regras de acesso por
  linha (RLS).
- **Opção gratuita:** o plano free do Supabase cobre bem um protótipo deste tamanho (a lei ocupa poucos
  megabytes).
- **Limitações do gratuito:** espaço e tráfego limitados; o projeto é **pausado após um período sem
  uso** e precisa ser reativado no painel; limite baixo de e-mails de autenticação por hora (por isso a
  confirmação de e-mail foi desligada na demo); sem backups automáticos com retenção longa.
- **Para produção:** plano pago (projeto sem pausa, backups, mais recursos) ou Postgres próprio com
  pgvector. Nesse caso o login precisa de outra solução, porque o Supabase Auth faz parte do pacote.

### 2.2 Modelo de IA para o chat

- **Precisa de:** uma API de modelo de linguagem com suporte a *tool calling* (o agente chama as
  ferramentas de busca).
- **Opção gratuita:** na prática, não há opção gratuita estável para produção. Alguns provedores dão
  créditos iniciais ou camadas gratuitas com limites baixos e termos que mudam. Modelos abertos rodando
  localmente (por exemplo, via Ollama) são gratuitos, mas exigem uma máquina com bastante memória ou GPU
  e costumam seguir pior regras complexas de citação.
- **Cobrança:** por token (texto de entrada e de saída). Cada pergunta consome o prompt do agente, os
  trechos da lei recuperados (até 6 por busca, às vezes duas buscas) e a resposta. Modelos menores
  (como o `gpt-4.1-mini` usado aqui, ou os modelos "Haiku" e "Sonnet" da Anthropic) custam bem menos que
  os maiores e atendem bem esse caso.
- **Cuidados:**
  - crie uma conta própria e defina **um limite de gastos mensal** no painel do provedor;
  - num site público, qualquer visitante logado consome os créditos. Adicione **rate limiting**
    (perguntas por usuário por dia) antes de divulgar;
  - a chave nunca vai para o código, o post ou o navegador. Ela fica só na credencial do n8n ou no
    servidor.
- **Trocar de provedor:** no n8n, troca-se o nó "OpenAI Chat Model" por outro (por exemplo, "Anthropic
  Chat Model" para usar Claude) em `scripts/gerar_workflow_n8n.py`. Vale revisar o prompt com perguntas
  reais depois da troca.

### 2.3 Modelo de embeddings

- **Precisa de:** uma API de embeddings, chamada na carga (267 trechos, uma vez) e **a cada pergunta**
  (para vetorizar a consulta).
- **Custo:** muito baixo. Embeddings custam uma fração do custo do chat; a carga inteira da lei custa
  centavos.
- **Atenção:** nem todo provedor de LLM oferece embeddings. A Anthropic (Claude), por exemplo, não
  oferece e recomenda o Voyage AI. Opções: OpenAI, Voyage AI, Google, ou modelos abertos rodando no
  próprio servidor.
- **Trocar de modelo de embeddings não é trivial:** muda a dimensão do vetor (`vector(1536)` no
  `schema.sql`), exige **regerar todos os vetores** (`scripts/03_gerar_embeddings.py`) e trocar o nó
  "Embeddings OpenAI" no n8n. O modelo da carga e o da consulta **têm de ser o mesmo**.

### 2.4 Orquestrador do agente (n8n)

- **Precisa de:** um lugar onde o workflow fique **ligado 24 horas** com uma URL HTTPS pública para o
  webhook.
- **n8n Cloud:** pago após o período de teste. É o caminho mais simples (nada para instalar), mas é uma
  assinatura mensal.
- **n8n self-hosted (gratuito):** a edição comunitária pode ser instalada de graça (Docker), sob a
  *Sustainable Use License* do n8n, que permite uso interno e não permite revender o n8n como serviço.
  **Limitações:**
  - precisa de uma **VM ou servidor sempre ligado** (os planos gratuitos que hibernam não servem,
    porque o webhook precisa responder na hora);
  - precisa de **domínio e certificado HTTPS** para o webhook;
  - atualizações, backups e segurança ficam por sua conta;
  - a "Simple Memory" fica em memória e se perde a cada reinício. Em produção, troque por uma memória
    em Postgres (o próprio Supabase serve).
- **Alternativa sem n8n:** rodar o agente dentro do backend FastAPI, com o SDK do provedor de IA. O
  fluxo deste projeto é pequeno (um prompt, duas ferramentas, gravação do histórico) e cabe em poucas
  dezenas de linhas. Elimina um serviço, uma licença e um ponto de falha. A contrapartida é perder o
  editor visual e o histórico de execuções do n8n.

### 2.5 Hospedagem do backend

- **Precisa de:** rodar um processo Python (FastAPI/uvicorn) acessível por HTTPS.
- **Render (usado aqui), plano free:**
  - hiberna após 15 minutos sem acesso, e o primeiro acesso seguinte leva de 30 a 60 segundos;
  - horas de execução mensais limitadas, sem disco persistente, recursos modestos;
  - adequado para demo e portfólio, não para uso diário por uma equipe.
- **Vercel e semelhantes (serverless):** têm plano gratuito e suportam Python, mas cada requisição tem
  **tempo máximo de execução**. O `/api/chat` espera a resposta do agente por até 120 segundos e pode ser
  cortado antes. O plano gratuito da Vercel também é restrito a uso pessoal e não comercial.
- **VM própria:** algumas nuvens oferecem VMs pequenas gratuitas ou baratas. Uma única VM pode rodar o
  backend **e** o n8n self-hosted juntos (com Docker), o que resolve dois itens de uma vez. Exige cuidar
  de atualizações, HTTPS, firewall e monitoramento.
- **Para produção:** plano pago sem hibernação (Render, Railway, Fly.io etc.) ou VM/infraestrutura do
  próprio órgão.

## 3. Cenários de montagem

| Cenário | Composição | Custo | Serve para |
| --- | --- | --- | --- |
| **A. Demo gratuita** | Supabase free + Render free + n8n self-hosted numa VM gratuita + créditos de IA pré-pagos com limite | Só o consumo de IA (baixo com modelos pequenos) | Portfólio e apresentações; aceita lentidão e pausas |
| **B. Simplificado** | Supabase free + agente dentro do FastAPI (sem n8n) + Render free + IA com limite de gastos | Só o consumo de IA | Demo com menos peças para manter |
| **C. Produção pequena** | Supabase pago + backend sem hibernação + n8n Cloud ou self-hosted em VM paga + IA com limite e rate limiting | Assinaturas mensais + consumo de IA | Uso real por uma equipe |
| **D. Institucional** | Infraestrutura do órgão (VM, Postgres com pgvector, login corporativo) + contrato com provedor de IA | Definido pelo órgão | Ferramenta oficial; exige avaliação jurídica, de segurança e de proteção de dados (LGPD) |

## 4. Checklist antes de pôr no ar

- [ ] Contas **próprias** (não de treinamento ou de terceiros) em todos os serviços, com um responsável
      pelos pagamentos.
- [ ] Limite de gastos configurado no provedor de IA.
- [ ] Rate limiting por usuário no `/api/chat`.
- [ ] Chaves só nos painéis (Render, n8n, `.env` local); `.env` nunca commitado; *secret scanning* do
      GitHub ligado.
- [ ] Confirmação de e-mail religada no Supabase Auth.
- [ ] Memória do agente persistente (Postgres) se o n8n for self-hosted.
- [ ] Backup do banco.
- [ ] Monitoramento simples (por exemplo, um verificador de uptime no `/api/config`).
- [ ] Aviso visível de que o conteúdo é informativo e não substitui a assessoria jurídica.
- [ ] Se for uso institucional: termos de uso, política de privacidade e avaliação de LGPD (o sistema
      grava nome, órgão e as perguntas de cada usuário).

## 5. Como reativar este projeto (caminho mais curto)

1. Criar uma chave de API própria num provedor de IA, com limite de gastos.
2. Escolher onde o agente roda:
   - **n8n self-hosted** numa VM (Docker), importar `n8n_workflow_licitacoes.json` e seguir o
     [SETUP_N8N.md](../SETUP_N8N.md); ou
   - **agente no FastAPI**, reescrevendo o `/api/chat` para chamar o modelo diretamente com as duas
     ferramentas (`match_documents` e consulta à tabela `artigos`).
3. Se o provedor de embeddings mudar, regerar os vetores (seção 2.3).
4. Verificar se o projeto do Supabase está ativo (reativar no painel se tiver sido pausado).
5. Atualizar `N8N_WEBHOOK_URL` e `N8N_WEBHOOK_SECRET` no Render (ou as novas variáveis, se o agente for
   para o backend).
6. Testar com `scripts/99_testar_busca.py` e `scripts/98_testar_chat.py`.
