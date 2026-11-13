# Plano para a versão 2: base normativa ampliada

**Status:** planejado, fora do escopo da POC atual.

## Objetivo

Permitir que novas normas (decretos estaduais de MG, normas da SEPLAG-MG, instruções normativas etc.)
entrem na base consultada pelo assistente, com o processamento (recorte e embeddings) feito
automaticamente após o envio.

Isso resolve a principal limitação da versão atual: hoje a base contém só a Lei nº 14.133/2021, e o
assistente apenas avisa que a regulamentação estadual não está na base.

## Princípio que orienta o plano

A base é compartilhada: o que entra nela fundamenta as respostas de todos os usuários. Uma norma
revogada, uma minuta ou um texto adulterado passaria a ser citado como fonte. Isso contraria o princípio
central do produto (PRODUCT.md): **a lei é a fonte, e a citação é a prova.** Por isso, o envio é
curado, e não aberto.

## Decisões

### Quem pode enviar

- **Só administradores enviam normas.** Será um papel novo em `profiles`, protegido por RLS.
- Cada envio exige os **metadados**: tipo e número da norma, data, órgão emissor e URL da fonte oficial.
- **Fluxo de status:** `pendente` → `publicado` (ou `rejeitado`). A norma só entra nas buscas depois
  de revisada.
- Opcional: usuários comuns **sugerem** normas, e um administrador aprova.

### Formato e processamento

- **Preferir HTML de fontes oficiais** (Planalto, ALMG). PDF perde a estrutura e piora o recorte.
- **Parser genérico** que identifique artigos, incisos, alíneas e parágrafos em qualquer norma, a partir
  da lógica de `scripts/01_parse_lei.py`, que hoje é específica do HTML do Planalto e da Lei 14.133.
- **Recorte jurídico** igual ao atual: um trecho por artigo, com o caminho hierárquico, sem separar um
  inciso das suas alíneas.
- **Onde rodar:** o plano gratuito do Render hiberna e tem pouca memória, então o processamento não deve
  rodar dentro de uma requisição. Há duas opções:
  1. **Workflow no n8n** acionado pelo upload: recebe o arquivo, recorta, gera embeddings e grava no
     Supabase. Não pesa no Render e reaproveita os nós de embeddings que já existem. **(preferida)**
  2. Tarefa em segundo plano no FastAPI, com status de progresso exibido na tela.
- **Atualização e revogação:** uma norma alterada ou revogada deve ter os trechos substituídos ou
  desativados, não apenas somados. A tabela `normas` ganha os campos `vigente` e `substituida_por`.

### Impacto no assistente e na interface

- **Citações com a norma:** hoje "art. 74" sempre significa a Lei 14.133. Com várias normas, a citação
  passa a ser "art. 5º do Decreto nº X". Isso afeta:
  - o prompt do agente (`scripts/gerar_workflow_n8n.py`);
  - a leitura das citações em `web/static/js/app.js` (`marcarCitacoes`);
  - o painel do artigo e a rota `/api/artigos/{numero}`, que passa a receber a norma.
- **Ferramentas do agente:**
  - `Buscar_Artigo` deve filtrar por norma, não só pelo número.
  - `Buscar_Lei` deve devolver a norma de cada trecho nos metadados.
- **Hierarquia normativa:** o prompt deve deixar claro que decreto regulamenta lei. Em caso de conflito,
  prevalece a lei, e a resposta cita os dois.
- **Avisos:** a observação "a regulamentação de MG ainda não faz parte da base" passa a depender do que
  foi efetivamente carregado.
- **Modelos de documentos:** DFD e PCA podem entrar no catálogo (`app/modelos.py`) quando a
  regulamentação estadual que define o conteúdo deles estiver na base.

## Fases

1. **Carga manual de 2 ou 3 decretos estaduais** com os scripts adaptados, sem upload. Valida o recorte,
   a busca e as citações com várias normas, que é a parte mais difícil.
2. **Assistente e interface citando a norma** (prompt, ferramentas, `app.js`, painel e rota de artigos).
3. **Área de administração:** upload, fila de revisão (`pendente` → `publicado`) e processamento
   automático no n8n.
4. **Opcional:** sugestão de normas pelos usuários, com aprovação.

## Riscos e pontos em aberto

- Escolher quais normas estaduais carregar primeiro.
- Qualidade do recorte de PDFs, se não houver HTML disponível.
- Custo de embeddings: baixo (`text-embedding-3-small`), mas é preciso evitar reprocessar normas sem
  alteração.
- Busca: com mais normas, o top 6 de `match_documents` pode precisar de filtro por norma ou de mais
  resultados.
