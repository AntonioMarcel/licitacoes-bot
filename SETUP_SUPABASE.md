# Passo a passo: criar o projeto no Supabase

## 1. Criar o projeto
1. Acesse https://supabase.com/dashboard e faça login.
2. Clique em **New project**.
3. Preencha:
   - **Organization**: a sua.
   - **Project name**: `licitacoes-bot`.
   - **Database password**: clique em **Generate a password** e guarde-a em local seguro (não vamos usá-la agora, mas é a senha do Postgres).
   - **Region**: **South America (São Paulo)**.
4. Clique em **Create new project** e aguarde 1 a 2 minutos até terminar.

## 2. Copiar as chaves para o `.env`
1. No projeto, abra **Project Settings > API Keys** (ou o botão **Connect** no topo).
2. Abra o arquivo `.env` na raiz do projeto e preencha:

| Variável | Onde encontrar |
| --- | --- |
| `SUPABASE_URL` | **Project Settings > Data API > Project URL** (`https://xxxx.supabase.co`) |
| `SUPABASE_PUBLISHABLE_KEY` | **API Keys > Publishable key** (`sb_publishable_...`). Se só houver chaves legadas, use **anon**. |
| `SUPABASE_SERVICE_ROLE_KEY` | **API Keys > Secret keys** (`sb_secret_...`, clique em revelar). Na aba legada: **service_role**. |

> A chave secreta ignora todas as regras de segurança. Fica só no `.env` e nas credenciais do n8n, nunca no front-end nem no chat.

3. Preencha também `OPENAI_API_KEY` (https://platform.openai.com/api-keys) e, em `N8N_WEBHOOK_SECRET`, uma sequência aleatória qualquer (ex.: gere em https://1password.com/password-generator ou digite 32 caracteres).

## 3. Criar as tabelas
1. No menu lateral, abra **SQL Editor** e clique em **New query**.
2. Copie todo o conteúdo de `schema.sql`, cole no editor e clique em **Run**.
3. Deve aparecer `Success. No rows returned`.
4. Em **Table Editor**, confira as tabelas: `normas`, `estrutura`, `artigos`, `temas_home`, `documents`, `profiles`, `conversations`, `messages` — todas com RLS ativo.
5. Em **Database > Functions**, confira `match_documents`.

Execute o script só uma vez: rodá-lo de novo dá erro porque as tabelas já existem.

## 4. Configurar a autenticação
1. **Authentication > Sign In / Providers > Email**: deixe **Enable Email provider** ligado.
2. Para a demo, recomendo **desligar "Confirm email"** (evita depender da caixa de e-mail e do limite de envios do Supabase). Em produção, religue.
3. **Authentication > URL Configuration**: em **Site URL** coloque `http://localhost:8000` (o FastAPI local). Quando houver URL de produção, adicione-a em **Redirect URLs**.

## 5. Credencial do Supabase no n8n
1. No n8n: **Credentials > Add credential > Supabase API**.
2. **Host**: o `SUPABASE_URL`. **Service Role Secret**: a chave secreta.
3. Salve com o nome `Supabase licitacoes`.
4. Crie também uma credencial **OpenAI** com a sua `OPENAI_API_KEY`, se ainda não tiver.

## 6. Conferência final
Antes de seguir para a carga dos dados (scripts 01 a 04, no [README](README.md#como-rodar-localmente)):
- o `schema.sql` rodou sem erro;
- o `.env` está preenchido;
- o HTML da lei está na raiz do projeto (`L14133.html`, ou ajuste `LEI_HTML_PATH`).

## Plano gratuito: o que esperar
- O projeto é **pausado depois de um período sem uso**. Se o site parar de carregar os temas ou o login,
  abra o painel do Supabase e reative o projeto.
- O envio de e-mails de autenticação tem limite baixo por hora; por isso a confirmação de e-mail foi
  desligada na demo.
- Para uso contínuo, veja [docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md).
