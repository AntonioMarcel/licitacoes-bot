# Passo a passo: importar o workflow no n8n Cloud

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

Erros comuns:
- **403 / Authorization data is wrong**: o `N8N_WEBHOOK_SECRET` do `.env` difere do valor da credencial Header Auth.
- **404 / webhook not registered**: o workflow não está ativo (a URL de produção só funciona com ele ativo).
