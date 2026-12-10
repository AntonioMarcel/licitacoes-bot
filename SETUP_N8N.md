# Passo a passo: importar o workflow no n8n

Vale para o n8n Cloud (pago após o período de teste) e para o n8n self-hosted (gratuito, mas precisa de
um servidor sempre ligado com HTTPS). Comparação em
[docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md#24-orquestrador-do-agente-n8n).

## 0. De onde vem o workflow

O arquivo `n8n_workflow_licitacoes.json` é **gerado** por `scripts/gerar_workflow_n8n.py`, que contém o
prompt do agente e todos os nós. Para mudar o modelo, o prompt ou um nó, edite o script e gere de novo:

```
.venv\Scripts\python scripts\gerar_workflow_n8n.py n8n_workflow_licitacoes.json
```

Depois, reimporte o arquivo (passo 2). Se só o prompt mudou, basta colar o conteúdo de
`prompts/system_prompt_agente.md` no campo **System Message** do nó **AI Agent**. Mudanças feitas só no
editor do n8n se perdem na próxima geração; leve-as para o script.

### n8n self-hosted (opcional)

A forma mais simples é o Docker (`docker run -it --rm -p 5678:5678 -v n8n_data:/home/node/.n8n
docker.n8n.io/n8nio/n8n`, segundo a documentação oficial do n8n). Para uso contínuo:
- rode numa VM que não hiberne, com domínio e HTTPS (o backend chama o webhook pela internet);
- a URL de produção do webhook passa a ser `https://<seu-dominio>/webhook/licitacoes-chat`;
- a **Simple Memory** se perde a cada reinício; em produção, troque por uma memória em Postgres.

## 1. Credenciais (Overview > Credentials > Create credential)

| Tipo | Nome sugerido | Valores |
| --- | --- | --- |
| **Supabase API** | `Supabase licitacoes` | Host = `SUPABASE_URL`; Service Role Secret = `SUPABASE_SERVICE_ROLE_KEY` |
| **OpenAI** | `OpenAI` | API Key = `OPENAI_API_KEY` (se ainda não existir) |
| **Header Auth** | `Webhook licitacoes` | Name = `X-Api-Key`; Value = `N8N_WEBHOOK_SECRET` |

## 2. Importar
1. **Create workflow** > menu `...` (canto superior direito) > **Import from File...**
2. Selecione `n8n_workflow_licitacoes.json` na raiz do projeto.

## 3. Ligar as credenciais nos nós (os que aparecem com alerta)
- **Webhook** > Credential for Header Auth: `Webhook licitacoes`
- **OpenAI Chat Model** e **Embeddings OpenAI**: `OpenAI`
- **Buscar_Lei**, **Buscar_Artigo**, **Search_Conversation**, **Create_Conversation**, **Create_Message**: `Supabase licitacoes`

Confira em **Embeddings OpenAI** que o modelo é `text-embedding-3-small` (o mesmo usado na carga).
Se algum nó Supabase não reconhecer a tabela, reabra o campo **Table Name** e selecione da lista (`artigos`, `conversations`, `messages`).

## 4. Salvar e ativar
1. **Save**.
2. Ative o toggle **Inactive > Active** (canto superior direito).
3. Abra o nó **Webhook**, aba **Production URL**, e copie a URL
   (`https://<seu-usuario>.app.n8n.cloud/webhook/licitacoes-chat`).
4. Cole em `N8N_WEBHOOK_URL` no `.env`.

## 5. Testar
```
.venv\Scripts\python scripts\98_testar_chat.py
```
Deve imprimir 3 respostas (cumprimento, ETP e art. 75) com status 200.
No Supabase, as tabelas `conversations` e `messages` devem ganhar registros.
Em **Executions** no n8n dá para ver cada chamada às ferramentas.

## 6. Trocar o modelo de IA

- **Chat:** substitua o nó **OpenAI Chat Model** pelo de outro provedor (ex.: **Anthropic Chat Model**
  para usar Claude), ligado à saída `ai_languageModel` do AI Agent. Faça a troca em
  `scripts/gerar_workflow_n8n.py` para mantê-la versionada e teste o prompt de novo com perguntas reais.
- **Embeddings:** o nó **Embeddings OpenAI** precisa usar o **mesmo** modelo da carga. Trocar o modelo
  de embeddings exige mudar a dimensão em `schema.sql` e rodar de novo `scripts/03_gerar_embeddings.py`.

Erros comuns:
- **403 / Authorization data is wrong**: o `N8N_WEBHOOK_SECRET` do `.env` difere do valor da credencial Header Auth.
- **404 / webhook not registered**: o workflow não está ativo (a URL de produção só funciona com ele ativo).
