-- =============================================================================
-- Licitações Bot (Lei 14.133/2021 - MG): schema inicial
-- Execute UMA vez no Supabase: SQL Editor > New query > colar > Run.
-- =============================================================================

create extension if not exists vector with schema extensions;

-- -----------------------------------------------------------------------------
-- 1. Base normativa (leitura pública, escrita só via service_role)
-- -----------------------------------------------------------------------------

create table public.normas (
  id          smallserial primary key,
  sigla       text not null unique,            -- ex.: 'L14133'
  nome        text not null,                   -- ex.: 'Lei nº 14.133/2021'
  ementa      text,
  url_fonte   text,
  created_at  timestamptz not null default now()
);

-- Hierarquia: Título > Capítulo > Seção > Subseção
create table public.estrutura (
  id          serial primary key,
  norma_id    smallint not null references public.normas (id) on delete cascade,
  parent_id   int references public.estrutura (id) on delete cascade,
  tipo        text not null check (tipo in ('titulo', 'capitulo', 'secao', 'subsecao')),
  rotulo      text not null,                   -- ex.: 'CAPÍTULO II'
  nome        text,                            -- ex.: 'DA FASE PREPARATÓRIA'
  ordem       int not null
);

-- Texto canônico de cada artigo (usado na home e na busca exata por número)
create table public.artigos (
  id            serial primary key,
  norma_id      smallint not null references public.normas (id) on delete cascade,
  estrutura_id  int references public.estrutura (id) on delete set null,
  numero        int not null,                  -- 75
  sufixo        text not null default '',      -- '-A' para artigos incluídos
  rotulo        text not null,                 -- 'Art. 75'
  texto         text not null,
  caminho       text,                          -- 'Título II > Capítulo VIII > ...'
  vetado        boolean not null default false,
  ordem         int not null,
  unique (norma_id, numero, sufixo)
);
create index artigos_norma_numero_idx on public.artigos (norma_id, numero);

-- Cards temáticos da home
create table public.temas_home (
  id              serial primary key,
  norma_id        smallint not null references public.normas (id) on delete cascade,
  slug            text not null unique,
  titulo          text not null,
  descricao_curta text not null,
  resumo          text,                        -- gerado por script (markdown)
  icone           text,
  artigo_inicio   int not null,
  artigo_fim      int not null,
  ordem           int not null
);

-- -----------------------------------------------------------------------------
-- 2. RAG: formato esperado pelo nó Supabase Vector Store do n8n
-- -----------------------------------------------------------------------------

create table public.documents (
  id         bigserial primary key,
  content    text not null,
  metadata   jsonb not null default '{}'::jsonb,
  embedding  extensions.vector(1536)          -- text-embedding-3-small
);
create index documents_embedding_idx on public.documents
  using hnsw (embedding extensions.vector_cosine_ops);
create index documents_metadata_idx on public.documents using gin (metadata);

create or replace function public.match_documents (
  query_embedding extensions.vector(1536),
  match_count int default null,
  filter jsonb default '{}'
) returns table (id bigint, content text, metadata jsonb, similarity float)
language plpgsql
set search_path = public, extensions
as $$
begin
  return query
  select d.id, d.content, d.metadata,
         1 - (d.embedding <=> query_embedding) as similarity
  from public.documents d
  where d.metadata @> filter
  order by d.embedding <=> query_embedding
  limit match_count;
end;
$$;

-- -----------------------------------------------------------------------------
-- 3. Usuários, conversas e mensagens (fora do golden path, já preparado)
-- -----------------------------------------------------------------------------

create table public.profiles (
  id          uuid primary key references auth.users (id) on delete cascade,
  nome        text,
  orgao       text,
  created_at  timestamptz not null default now()
);

create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = public
as $$
begin
  insert into public.profiles (id, nome, orgao)
  values (new.id, new.raw_user_meta_data ->> 'nome', new.raw_user_meta_data ->> 'orgao');
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

create table public.conversations (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null default auth.uid() references auth.users (id) on delete cascade,
  n8n_session_id  text not null unique,
  titulo          text,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);
create index conversations_user_id_idx on public.conversations (user_id);

create table public.messages (
  id                   uuid primary key default gen_random_uuid(),
  conversation_id      uuid not null references public.conversations (id) on delete cascade,
  user_id              uuid not null default auth.uid() references auth.users (id) on delete cascade,
  user_message         text not null,
  ai_answer            text,
  time_to_generate_ms  int,
  created_at           timestamptz not null default now()
);
create index messages_conversation_id_idx on public.messages (conversation_id);
create index messages_user_id_idx on public.messages (user_id);

-- -----------------------------------------------------------------------------
-- 4. Row Level Security
-- service_role (scripts, backend, n8n) ignora RLS.
-- -----------------------------------------------------------------------------

alter table public.normas        enable row level security;
alter table public.estrutura     enable row level security;
alter table public.artigos       enable row level security;
alter table public.temas_home    enable row level security;
alter table public.documents     enable row level security;
alter table public.profiles      enable row level security;
alter table public.conversations enable row level security;
alter table public.messages      enable row level security;

-- Base normativa: leitura pública (home funciona sem login)
create policy "Leitura pública de normas"     on public.normas     for select to anon, authenticated using (true);
create policy "Leitura pública de estrutura"  on public.estrutura  for select to anon, authenticated using (true);
create policy "Leitura pública de artigos"    on public.artigos    for select to anon, authenticated using (true);
create policy "Leitura pública de temas"      on public.temas_home for select to anon, authenticated using (true);
-- documents: sem política = só service_role acessa

-- profiles
create policy "Usuário vê o próprio perfil" on public.profiles for select
  to authenticated using ((select auth.uid()) = id);
create policy "Usuário edita o próprio perfil" on public.profiles for update
  to authenticated using ((select auth.uid()) = id) with check ((select auth.uid()) = id);

-- conversations
create policy "Usuário vê as próprias conversas" on public.conversations for select
  to authenticated using ((select auth.uid()) = user_id);
create policy "Usuário cria as próprias conversas" on public.conversations for insert
  to authenticated with check ((select auth.uid()) = user_id);
create policy "Usuário edita as próprias conversas" on public.conversations for update
  to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "Usuário apaga as próprias conversas" on public.conversations for delete
  to authenticated using ((select auth.uid()) = user_id);

-- messages (inserção feita pelo backend/n8n com service_role)
create policy "Usuário vê as próprias mensagens" on public.messages for select
  to authenticated using ((select auth.uid()) = user_id);
