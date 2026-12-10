# Roteiro da demo (3 minutos)

> **Desde dezembro de 2026 o chat está fora do ar** (as licenças do n8n e da OpenAI usadas no treinamento
> foram desativadas). Para repetir esta demo, reative os serviços antes:
> [docs/INFRAESTRUTURA_E_LICENCAS.md](docs/INFRAESTRUTURA_E_LICENCAS.md#5-como-reativar-este-projeto-caminho-mais-curto).

Regras da apresentação: no máximo **3 minutos**, começar pela usuária e pela dor dela, mostrar o
**caminho feliz** com começo, meio e fim, falar **em primeira pessoa**, ir direto ao login e não
terminar com "é isso aí".

Slides de apoio: https://claude.ai/artifact/5otqmBCuPcWPujCk6UeVc7 (as notas do apresentador trazem a
mesma fala deste roteiro).

## Antes de começar (10 minutos antes)

- [ ] Abrir https://licitacoes-bot-q3bl.onrender.com para "acordar" o Render (o primeiro acesso leva de 30 a 60 s).
- [ ] **Já logado** com a conta de demo, com a senha salva no navegador. Não mostrar cadastro.
- [ ] Mandar um "Oi" no chat para aquecer o n8n e depois clicar em **Nova conversa** para começar limpo.
- [ ] Deixar o **Word aberto**, para o download abrir rápido.
- [ ] Abas prontas: (1) os slides, (2) o app no chat, já na tela inicial.
- [ ] Zoom do navegador em 125% para o público enxergar.
- [ ] **Plano B**: vídeo ou prints da sequência do item 5, caso a internet ou algum serviço falhe.

---

## 1. Capa (0:00–0:10)

> "Este é o Assistente de Licitações. Ele responde dúvidas sobre a Lei 14.133 citando o artigo e já me
> devolve o documento do processo começado. Deixa eu contar por que eu precisava dele."

## 2. A usuária (0:10–0:35)

Falar como a Ana, persona ilustrativa:

> "Eu sou agente de contratação numa secretaria de Minas Gerais. Hoje eu preciso contratar a manutenção
> do ar-condicionado da sede, e o primeiro documento é o termo de referência. É aí que eu travo: abro o
> PDF da lei, procuro o artigo, confiro se não esqueci nada e ainda pergunto pro colega."

## 3. A dor (0:35–0:50)

> "A lei tem 194 artigos. Só o termo de referência tem 10 elementos obrigatórios, e o ETP tem 13. Eu não
> quero decorar isso: eu quero chegar ao artigo certo e começar o documento sem esquecer nada."

## 4. O caminho (0:50–1:00)

Só anunciar, sem explicar cada passo:

> "Então eu faço o que faria com um colega que conhece a lei: pergunto. Vou mostrar."

Trocar para a aba do app.

## 5. Ao vivo: o caminho feliz (1:00–2:30)

| # | Ação | Fala |
| --- | --- | --- |
| 1 | Na tela inicial do chat, clicar na sugestão **"Preciso de um termo de referência para manutenção preventiva de 40 aparelhos de ar-condicionado por 12 meses"** | "Eu escrevo do meu jeito, com o que eu já sei." |
| 2 | Esperar a resposta (aparece "Consultando o texto da lei") | "Ele está consultando o texto da lei, não a internet." |
| 3 | Ler o começo da resposta | "Ele me diz o que é o TR e que ele precisa dos elementos do art. 6º, XXIII." |
| 4 | Clicar em **art. 6º** no texto; o painel abre com a lei e a aba do Título acende. Fechar com Esc | "Eu confiro na fonte, sem sair da tela." |
| 5 | Descer até o cartão **Rascunho em Word** e clicar em **Baixar .docx** | "Ele já separou o que eu informei: o objeto e o prazo." |
| 6 | Abrir o Word | "O objeto e o prazo já estão na seção certa. O resto vem marcado em amarelo, com o texto da alínea, para eu completar." |

Não mostrar outras funcionalidades (página de temas, página de modelos, n8n, Supabase): elas ficam para as
perguntas, se houver tempo.

## 6. Fecho (2:30–3:00)

Voltar aos slides:

> "Comecei com uma dúvida e um processo parado. Saio com o termo de referência começado, e com o artigo de
> cada parte na mão. É isso que eu queria: parar de caçar a lei no PDF e trabalhar em cima dela."

Pausar e agradecer.

---

## Se perguntarem

- **"E se a lei mudar?"**: é só baixar o HTML novo e rodar os scripts de carga; em cerca de 2 minutos a base está atualizada.
- **"Ele pode errar?"**: pode, por isso cita sempre o artigo para conferência e traz o aviso de que não
  substitui a assessoria jurídica. As respostas se limitam ao que a busca trouxe da lei, e perguntas fora
  do tema são recusadas.
- **"O documento é inventado pela IA?"**: não. A estrutura vem do texto da lei: cada seção aponta para o
  inciso ou a alínea de onde vem. O assistente só preenche o que o servidor informou; o resto fica marcado.
- **"Quais documentos ele gera?"**: 9 modelos: ETP, termo de referência, instrução de contratação direta,
  projeto básico, anteprojeto, matriz de riscos, estimativa de preços, minuta de contrato e termo de recebimento.
- **"Os modelos são oficiais?"**: não. É um projeto independente; o rodapé lembra de observar a
  regulamentação estadual e os modelos do órgão.
- **"Quanto custa?"**: cerca de US$ 0,005 por pergunta com o gpt-4.1-mini; o rascunho do documento sai na
  mesma chamada, sem custo extra de IA. Render, Supabase e n8n nos planos de entrada.
- **"Por que RAG e não colar a lei inteira no prompt?"**: a lei tem cerca de 100 mil tokens; com RAG a
  resposta sai mais barata e mais rápida, e a base escala para outras normas.
- **"E os decretos de MG?"**: ficam para a versão 2, com envio por administradores e revisão antes de
  publicar. O plano está em `docs/PLANO_BASE_NORMATIVA.md`.

## Decisões técnicas, se pedirem detalhes

- Usei o HTML do Planalto, e não o PDF, para preservar a estrutura da lei.
- Recortei a lei por artigo, e não por número de caracteres. No art. 6º, cada definição virou um trecho, e
  isso levou "o que é ETP?" de fora do top 6 para o 1º lugar.
- Testei o gpt-4.1 contra o 4.1-mini: o maior formatava melhor, mas inventou regras que não estão na lei.
  Fiquei com o mini e reforcei o prompt.
- Os modelos de documentos são gerados a partir do texto da lei. O agente devolve só um bloco com o que o
  usuário disse, e o servidor monta o Word.
