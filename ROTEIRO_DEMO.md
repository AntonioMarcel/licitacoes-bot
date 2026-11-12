# Roteiro da apresentação (cerca de 8 a 10 minutos)

## Antes de começar (T menos 10 minutos)

- [ ] Abrir https://licitacoes-bot-q3bl.onrender.com para "acordar" o Render (o primeiro acesso leva de 30 a 60 s).
- [ ] Fazer login com a conta de demo e mandar um "Oi" no chat para aquecer o n8n.
- [ ] Clicar em **Nova conversa** para começar limpo.
- [ ] Deixar abas prontas: (1) o app, (2) o workflow no n8n, (3) o Table Editor do Supabase (`messages`).
- [ ] Zoom do navegador em 125% para o público enxergar.
- [ ] **Plano B**: prints/vídeo das respostas abaixo, caso a internet ou algum serviço falhe.

---

## 1. O problema (1 min)

> "A Lei 14.133 tem 194 artigos e mudou o jeito de contratar no setor público. O servidor que
> monta um processo precisa saber o que é um ETP, o que vai no termo de referência, quando pode
> dispensar a licitação... e hoje busca isso no PDF da lei ou pergunta para o colega."

**Proposta**: um assistente que responde **com base no texto da lei** e **sempre cita o artigo**.

## 2. Home e temas (1 min 30 s)

1. Mostrar a home: os 17 cards organizam a lei por assunto, não pela ordem dos artigos.
2. Digitar `dispensa` no filtro e clicar em **Contratação Direta**.
3. Mostrar o resumo didático (gerado por IA a partir dos artigos) e abrir o **Art. 75** no texto da lei.
4. Clicar em **Tirar dúvidas sobre este tema** para mostrar que leva ao chat com a pergunta pronta (exige login).

## 3. Cadastro e login (30 s)

- Mostrar rapidamente a tela de cadastro (nome, órgão) e entrar com a conta de demo.
- Dizer: *"Cada usuário só vê as próprias conversas; isso é garantido no banco, com Row Level Security."*

## 4. O assistente (3 min): o centro da demo

Fazer **nesta ordem**, na mesma conversa:

| # | Pergunta | O que destacar |
| --- | --- | --- |
| 1 | `O que é um ETP?` | Começa pela **definição legal (art. 6º, XX)** e separa os elementos **obrigatórios** (art. 18, § 2º) dos demais |
| 2 | `E um TR?` | **Memória**: entendeu "E um" pelo contexto; lista as alíneas a até j do art. 6º, XXIII |
| 3 | `Posso contratar sem licitação por inexigibilidade? Em que casos?` | Hipóteses do art. 74 **e** os documentos do processo (art. 72) |
| 4 | `O que é SRP e quando posso usar?` | Entende a **sigla**; aviso sobre a **regulamentação de MG** |

Se sobrar tempo, mostrar o comportamento seguro:
- `Qual o limite de dispensa para compras?`: dá o valor original (R$ 50 mil, art. 75, II), avisa que ele é
  **atualizado por decreto** e cita o § 2º (valores em dobro para consórcios e agências executivas).

> Evite perguntas fora do tema (ex.: "capital da Austrália"): hoje o agente responde de conhecimento geral.

## 5. Por dentro (2 min)

1. **n8n** (aba 2): mostrar o fluxo Webhook → AI Agent → ferramentas `Buscar_Lei` e `Buscar_Artigo`.
   Abrir uma execução em **Executions** e mostrar quais trechos a busca trouxe.
2. **Supabase** (aba 3): a tabela `messages` com a pergunta, a resposta e o tempo de geração.
3. **Uma decisão técnica para contar** (escolha uma):
   - *"Usei o HTML do Planalto, e não o PDF, para preservar a estrutura da lei."*
   - *"Recortei a lei por artigo, e não por número de caracteres. No art. 6º, cada definição virou um
     trecho, e isso levou 'o que é ETP?' de fora do top 6 para o 1º lugar."*
   - *"Testei o gpt-4.1 contra o 4.1-mini: o maior formatava melhor, mas inventou regras que
     não estão na lei. Fiquei com o mini e reforcei o prompt."*

## 6. Próximos passos (1 min)

- Incluir **decretos de MG**, normas da SEPLAG e jurisprudência do TCE-MG/TCU.
- **Gerar o termo de referência em PDF** a partir da conversa.
- Mostrar o **histórico de conversas** na interface (os dados já estão sendo gravados).

---

## Perguntas prováveis

- **"E se a lei mudar?"**: é só baixar o HTML novo e rodar os 4 scripts; em cerca de 2 minutos a base está atualizada.
- **"Ele pode errar?"**: pode, por isso cita sempre o artigo para conferência e traz o aviso de que
  não substitui a assessoria jurídica. As respostas se limitam ao que a busca trouxe da lei.
- **"Quanto custa?"**: cerca de US$ 0,005 por pergunta com o gpt-4.1-mini; Render, Supabase e n8n nos planos de entrada.
- **"Por que RAG e não colar a lei inteira no prompt?"**: a lei tem cerca de 100 mil tokens; com RAG
  a resposta sai mais barata e mais rápida, e a base escala para outras normas.
