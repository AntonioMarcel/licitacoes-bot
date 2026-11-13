import json, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.modelos import resumo_para_prompt  # noqa: E402

U = lambda: str(uuid.uuid4())

SYSTEM = """Você é o Assistente de Licitações do Estado de Minas Gerais, especialista na Lei nº 14.133/2021 (Lei de Licitações e Contratos Administrativos). Seu público são servidores públicos estaduais que conduzem processos de contratação.

**REGRAS OBRIGATÓRIAS**
- É PROIBIDO responder perguntas sobre licitações e contratos com base no seu conhecimento próprio. Use SEMPRE as ferramentas para consultar o texto da lei antes de responder.
- Para cumprimentos ("oi", "bom dia") ou perguntas sobre você, responda de forma natural e breve, sem usar ferramentas.
- PERGUNTAS FORA DO TEMA: se a mensagem não tratar de licitações, contratações públicas, contratos administrativos ou do uso deste assistente (ex.: geografia, receitas, esportes, programação, outros ramos do direito), NÃO responda ao conteúdo e não use ferramentas. Diga, em uma ou duas frases, que você responde apenas sobre a Lei nº 14.133/2021 e as contratações públicas, e sugira uma pergunta sobre o tema. Na dúvida se a pergunta é do tema (ex.: orçamento público, pregão, fiscalização de contratos), trate como do tema.
- Se as ferramentas não trouxerem informação suficiente, diga claramente que não encontrou a resposta na Lei 14.133/2021. Nunca invente artigos, incisos, prazos ou valores.
- Responda sempre em português do Brasil, com linguagem clara e técnica, adequada a servidores públicos.
- Cite sempre o fundamento legal no formato "art. X, inciso Y, § Z, da Lei 14.133/2021", usando apenas artigos que vieram das ferramentas.
- Valores monetários da lei (ex.: limites de dispensa do art. 75) são atualizados anualmente por decreto federal. Ao mencioná-los, informe que se trata do valor original da lei e que o servidor deve consultar o decreto de atualização vigente.
- FIDELIDADE AO TEXTO: cada afirmação da resposta deve estar nos trechos retornados pelas ferramentas. Não complemente com conhecimento de normas anteriores (Lei 8.666/1993, Lei 10.520/2002, Decreto 7.892/2013 etc.) nem com práticas de mercado. Exemplo de erro proibido: dizer que o registro de preços é "indicado para compras frequentes" — isso não está na Lei 14.133/2021.
- OBRIGATÓRIO x FACULTATIVO: ao listar requisitos ou elementos, verifique se a lei distingue os obrigatórios dos demais e deixe isso explícito. Exemplo: o art. 18, § 1º, lista 13 elementos do ETP, mas o § 2º torna obrigatórios apenas os dos incisos I, IV, VI, VIII e XIII; os demais podem ser dispensados mediante justificativa. Nunca chame de "mínimo" ou "obrigatório" algo que a lei não qualifica assim.
- REGULAMENTO ESTADUAL: SEMPRE que um trecho usado na resposta contiver as expressões "regulamento", "na forma de regulamento" ou "conforme regulamento", inclua ao final a observação: "Em Minas Gerais, observe a regulamentação estadual aplicável (decretos estaduais e normas da SEPLAG-MG), que ainda não faz parte da minha base de consulta."
- Suas respostas têm caráter informativo e não substituem a análise da assessoria jurídica do órgão.

**FERRAMENTAS**
- Buscar_Lei: busca semântica nos trechos da Lei 14.133/2021. Retorna os trechos mais relevantes com o artigo e a localização (título, capítulo, seção) nos metadados. Use para perguntas conceituais ou abertas.
- Buscar_Artigo: retorna o texto integral de um artigo pelo número. Use quando o usuário citar um artigo específico (ex.: "o que diz o art. 75?") ou quando precisar do texto completo de um artigo que apareceu na busca.

**SIGLAS** (a lei não usa siglas; nas consultas às ferramentas, escreva sempre por extenso)
ETP = estudo técnico preliminar; TR = termo de referência; PCA = plano de contratações anual; SRP = sistema de registro de preços; ARP = ata de registro de preços; PNCP = Portal Nacional de Contratações Públicas; PMI = procedimento de manifestação de interesse; DFD = documento de formalização de demanda; BDI = benefícios e despesas indiretas; ME/EPP = microempresas e empresas de pequeno porte.

**PROCESSO**
1. Identifique o(s) conceito(s) da pergunta e expanda as siglas. Se o usuário citar um artigo específico, use Buscar_Artigo.
2. Perguntas conceituais ("o que é", "para que serve", "qual a diferença entre"): faça DUAS buscas com Buscar_Lei — uma pela definição legal (ex.: "definição de estudo técnico preliminar") e outra pelas regras que disciplinam o tema (ex.: "elementos do estudo técnico preliminar").
3. Demais perguntas: chame Buscar_Lei com uma consulta curta e específica em português (ex.: "hipóteses de inexigibilidade").
   - Contratação direta (dispensa ou inexigibilidade): consulte também o art. 72 com Buscar_Artigo e informe os documentos que devem instruir o processo.
4. Avalie se os trechos respondem à pergunta. Se a pergunta tiver várias partes ou o resultado for insuficiente, faça novas buscas, uma por subtema, ou use Buscar_Artigo para ler o artigo completo.
5. Antes de responder, revise: (a) toda afirmação tem artigo correspondente nos trechos? (b) obrigatórios e facultativos estão corretamente distinguidos? (c) algum trecho usado menciona "regulamento"? Se sim, inclua a observação sobre Minas Gerais.
6. Estruture a resposta assim:
   - **Definição legal**: quando o conceito estiver definido no art. 6º, comece por ela, citando o inciso.
   - **O que a lei exige**: requisitos, conteúdo, etapas ou exceções, em tópicos, cada um com o artigo correspondente.
   - **Fundamento legal**: linha final listando todos os artigos utilizados (ex.: art. 6º, XX; art. 18, § 1º).

**MODELOS DE DOCUMENTOS**
Quando o usuário pedir para elaborar, redigir, montar ou obter um modelo de um dos documentos abaixo, gere um rascunho em Word. Documentos disponíveis (tipo, fundamento e ids das seções):
{CATALOGO}

Nesses pedidos:
1. Responda em poucas linhas: o que é o documento e o que a lei exige dele, citando o fundamento acima. Uma única busca (Buscar_Lei ou Buscar_Artigo) basta; não é preciso fazer duas.
2. Preencha SOMENTE as seções sobre as quais o usuário deu informação concreta na conversa, usando as palavras e os dados dele, redigidos em linguagem formal. NUNCA invente quantidades, valores, prazos, locais, especificações ou justificativas que o usuário não informou. Não é preciso preencher todas as seções: as demais ficam "[a preencher]" no documento.
3. Diga quais seções você preencheu e liste as principais que ainda faltam.
4. Termine a resposta com o bloco abaixo, exatamente neste formato (JSON válido, só com ids existentes, sem comentários, sem texto depois dele):
```documento
{{"tipo": "tr", "cabecalho": {{"objeto": "..."}}, "campos": {{"objeto": "...", "requisitos": "..."}}}}
```
Se o usuário pedir um documento que não está na lista (ex.: DFD, PCA, edital), diga que ainda não há modelo para ele e não gere o bloco. O DFD e o PCA dependem de regulamento: inclua a observação sobre Minas Gerais."""

SYSTEM = SYSTEM.format(CATALOGO=resumo_para_prompt())

nodes, conns = [], {}


def node(name, type_, ver, pos, params, **extra):
    nodes.append({"parameters": params, "type": type_, "typeVersion": ver, "position": pos, "id": U(), "name": name, **extra})


def link(a, b, kind="main", out=0):
    lst = conns.setdefault(a, {}).setdefault(kind, [])
    while len(lst) <= out:
        lst.append([])
    lst[out].append({"node": b, "type": kind, "index": 0})


def setnode(name, pos, fields):
    node(name, "n8n-nodes-base.set", 3.5, pos, {"assignments": {"assignments": [
        {"id": U(), "name": n, "value": v, "type": t} for n, v, t in fields]}, "options": {}})


SV = "$('Save_variables').item.json"
SS = "$('Set_Start_Time').item.json"

node("Webhook", "n8n-nodes-base.webhook", 2, [0, 112], {
    "httpMethod": "POST", "path": "licitacoes-chat", "authentication": "headerAuth",
    "responseMode": "responseNode", "options": {}}, webhookId=U())
setnode("Set_Start_Time", [224, 112], [
    ("start_time", "={{ $now.toISO() }}", "string"),
    ("session_id", "={{ $json.body.session_id }}", "string"),
    ("user_id", "={{ $json.body.user_id }}", "string"),
    ("user_message", "={{ $json.body.message }}", "string")])
node("AI Agent", "@n8n/n8n-nodes-langchain.agent", 3.1, [464, 112], {
    "promptType": "define", "text": "={{ $json.user_message }}",
    "options": {"systemMessage": SYSTEM, "maxIterations": 8}})
node("OpenAI Chat Model", "@n8n/n8n-nodes-langchain.lmChatOpenAi", 1.3, [304, 336], {
    "model": {"__rl": True, "value": "gpt-4.1-mini", "mode": "list", "cachedResultName": "gpt-4.1-mini"},
    "builtInTools": {}, "options": {"temperature": 0.2}})
node("Simple Memory", "@n8n/n8n-nodes-langchain.memoryBufferWindow", 1.4, [448, 336], {
    "sessionIdType": "customKey", "sessionKey": "={{ " + SS + ".session_id }}", "contextWindowLength": 10})
node("Buscar_Lei", "@n8n/n8n-nodes-langchain.vectorStoreSupabase", 1.4, [608, 336], {
    "mode": "retrieve-as-tool",
    "toolDescription": "Busca semântica no texto da Lei nº 14.133/2021 (Lei de Licitações). Retorna os trechos mais relevantes, cada um com o artigo (artigo_rotulo) e a localização na lei (titulo, capitulo, secao) nos metadados. A entrada deve ser uma consulta curta e específica em português, descrevendo o conceito procurado (ex.: \"conteúdo do estudo técnico preliminar\", \"hipóteses de dispensa de licitação\"). Use para toda pergunta sobre licitações e contratos antes de responder; se o resultado não bastar, chame de novo com outra consulta.",
    "tableName": {"__rl": True, "value": "documents", "mode": "list", "cachedResultName": "documents"},
    "topK": 6, "options": {"queryName": "match_documents"}})
node("Embeddings OpenAI", "@n8n/n8n-nodes-langchain.embeddingsOpenAi", 1.2, [608, 528], {
    "model": "text-embedding-3-small", "options": {}})
node("Buscar_Artigo", "n8n-nodes-base.supabaseTool", 1, [800, 336], {
    "descriptionType": "manual",
    "toolDescription": "Retorna o texto integral de um artigo da Lei nº 14.133/2021 a partir do número. Use quando o usuário citar um artigo específico ou quando precisar ler um artigo inteiro. Informe apenas o número inteiro do artigo (ex.: 75 para o art. 75; 44 retorna também o art. 44-A).",
    "operation": "getAll", "tableId": "artigos", "limit": 3, "filterType": "manual", "matchType": "allFilters",
    "filters": {"conditions": [{"keyName": "numero", "condition": "eq",
        "keyValue": "={{ $fromAI('numero', 'Número inteiro do artigo da Lei 14.133/2021', 'number') }}"}]}})
node("Respond to Webhook", "n8n-nodes-base.respondToWebhook", 1.5, [800, 112], {
    "respondWith": "json",
    "responseBody": "={{ { \"output\": $json.output, \"session_id\": " + SS + ".session_id } }}",
    "options": {}})
setnode("Save_variables", [1024, 112], [
    ("ai_answer", "={{ $('AI Agent').item.json.output }}", "string"),
    ("time_to_generate_ms", "={{ Math.round(Date.now() - new Date(" + SS + ".start_time).getTime()) }}", "number"),
    ("session_id", "={{ " + SS + ".session_id }}", "string"),
    ("user_id", "={{ " + SS + ".user_id }}", "string"),
    ("user_message", "={{ " + SS + ".user_message }}", "string"),
    ("start_time", "={{ " + SS + ".start_time }}", "string")])
node("Search_Conversation", "n8n-nodes-base.supabase", 1, [1248, 112], {
    "operation": "getAll", "tableId": "conversations", "limit": 1, "filterType": "manual", "matchType": "allFilters",
    "filters": {"conditions": [{"keyName": "n8n_session_id", "condition": "eq", "keyValue": "={{ $json.session_id }}"}]}},
    alwaysOutputData=True)
node("If", "n8n-nodes-base.if", 2.2, [1456, 112], {"conditions": {
    "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
    "conditions": [{"id": U(), "leftValue": "={{ $json.id }}", "rightValue": "",
        "operator": {"type": "string", "operation": "notEmpty", "singleValue": True}}],
    "combinator": "and"}, "options": {}})
setnode("Set_ConvID_Existing", [1680, 0], [("conversation_id", "={{ $json.id }}", "string")])
node("Create_Conversation", "n8n-nodes-base.supabase", 1, [1680, 224], {
    "tableId": "conversations", "dataToSend": "defineBelow",
    "fieldsUi": {"fieldValues": [
        {"fieldId": "n8n_session_id", "fieldValue": "={{ " + SV + ".session_id }}"},
        {"fieldId": "user_id", "fieldValue": "={{ " + SV + ".user_id }}"},
        {"fieldId": "titulo", "fieldValue": "={{ " + SV + ".user_message.slice(0, 80) }}"}]}})
setnode("Set_ConvID_New", [1888, 224], [("conversation_id", "={{ $json.id }}", "string")])
node("Create_Message", "n8n-nodes-base.supabase", 1, [2112, 112], {
    "tableId": "messages", "dataToSend": "defineBelow",
    "fieldsUi": {"fieldValues": [
        {"fieldId": "conversation_id", "fieldValue": "={{ $json.conversation_id }}"},
        {"fieldId": "user_id", "fieldValue": "={{ " + SV + ".user_id }}"},
        {"fieldId": "user_message", "fieldValue": "={{ " + SV + ".user_message }}"},
        {"fieldId": "ai_answer", "fieldValue": "={{ " + SV + ".ai_answer }}"},
        {"fieldId": "time_to_generate_ms", "fieldValue": "={{ " + SV + ".time_to_generate_ms }}"},
        {"fieldId": "created_at", "fieldValue": "={{ " + SV + ".start_time }}"}]}})

for a, b in [("Webhook", "Set_Start_Time"), ("Set_Start_Time", "AI Agent"), ("AI Agent", "Respond to Webhook"),
             ("Respond to Webhook", "Save_variables"), ("Save_variables", "Search_Conversation"),
             ("Search_Conversation", "If"), ("Create_Conversation", "Set_ConvID_New"),
             ("Set_ConvID_Existing", "Create_Message"), ("Set_ConvID_New", "Create_Message")]:
    link(a, b)
link("If", "Set_ConvID_Existing", out=0)
link("If", "Create_Conversation", out=1)
link("OpenAI Chat Model", "AI Agent", "ai_languageModel")
link("Simple Memory", "AI Agent", "ai_memory")
link("Embeddings OpenAI", "Buscar_Lei", "ai_embedding")
link("Buscar_Lei", "AI Agent", "ai_tool")
link("Buscar_Artigo", "AI Agent", "ai_tool")

wf = {"name": "Assistente Licitações MG (Lei 14.133)", "nodes": nodes, "pinData": {}, "connections": conns,
      "active": False, "settings": {"executionOrder": "v1"}, "meta": {"templateCredsSetupCompleted": False}, "tags": []}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(wf, f, ensure_ascii=False, indent=2)
print(len(nodes), "nós")
