---
name: Assistente de Licitações
description: Consulta à Lei nº 14.133/2021 composta como um vade mecum anotado.
colors:
  verm: "#C8321E"
  verm-escuro: "#A3260F"
  verm-claro: "#F8E4DF"
  t1: "#B8892B"
  t2: "#2F5D8A"
  t3: "#3D7A55"
  t4: "#8C3B5E"
  t5: "#6B6B66"
  papel: "#FBFBF8"
  papel-2: "#F2F1EB"
  folha-branca: "#FFFFFF"
  tinta: "#1A1A1A"
  tinta-2: "#3B3B37"
  cinza: "#66665F"
  fio: "#DDDCD4"
  fio-campo: "#8A8981"
  ok: "#2F6B45"
typography:
  display:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "40px"
    fontWeight: 600
    lineHeight: 1.12
    letterSpacing: "-0.015em"
  headline:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  title-entrada:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "19px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
    fontFeature: "lnum"
  body-lei:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.65
  nota:
    fontFamily: "Source Serif 4, Iowan Old Style, Georgia, serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Archivo Narrow, Arial Narrow, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.1em"
  label-citacao:
    fontFamily: "Archivo Narrow, Arial Narrow, sans-serif"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.06em"
    fontFeature: "tnum"
rounded:
  none: "0px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "16px"
  s4: "24px"
  s5: "32px"
  s6: "48px"
  s7: "64px"
components:
  button-primary:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.papel}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "13px 20px"
  button-primary-hover:
    backgroundColor: "{colors.verm}"
    textColor: "{colors.folha-branca}"
  button-linha:
    backgroundColor: "transparent"
    textColor: "{colors.tinta}"
    rounded: "{rounded.none}"
    padding: "13px 20px"
  button-linha-hover:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.papel}"
  button-texto:
    backgroundColor: "transparent"
    textColor: "{colors.verm}"
    typography: "{typography.label}"
    padding: "6px 0"
  button-texto-hover:
    textColor: "{colors.verm-escuro}"
  input:
    backgroundColor: "{colors.folha-branca}"
    textColor: "{colors.tinta}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: "11px 12px"
  aba:
    backgroundColor: "{colors.papel-2}"
    textColor: "{colors.tinta-2}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    height: "104px"
    width: "44px"
  aba-ativa:
    backgroundColor: "{colors.verm}"
    textColor: "{colors.folha-branca}"
  citacao:
    textColor: "{colors.verm}"
  leitor:
    backgroundColor: "{colors.folha-branca}"
    width: "600px"
    padding: "32px"
---

# Design System: Assistente de Licitações

## Overview

**Creative North Star: "O Vade Mecum que Responde"**

A interface é composta como uma página de código anotado, não como um feed de chat. A pergunta é o título da página, a resposta é o texto corrido, os artigos citados vivem na margem e as abas de dedo na borda direita dão acesso aos cinco Títulos da lei. Papel-bíblia branco, tinta preta e um único vermelhão de impressão fazem todo o trabalho; as cores dos Títulos aparecem só nas bordas das abas, como as bordas coloridas de um vade mecum impresso.

A densidade é a de um livro de consulta: coluna central de texto (até 720px, linhas de 56 a 68ch), margens laterais para notas, filetes finos em vez de caixas. O tom é institucional sem ser oficial: rigor tipográfico no lugar de brasões e selos. Nada de cantos arredondados, nada de sombras, nada de cartões.

**Key Characteristics:**
- Página em três colunas (margem · texto · notas) mais a coluna de abas, que colapsa para uma coluna com abas horizontais no celular.
- Serifa (Source Serif 4) para tudo que se lê; grotesca condensada (Archivo Narrow), em caixa-alta espaçada, para tudo que orienta ou se aciona.
- Um só vermelhão (#C8321E, ver frontmatter `verm`) para citações, cabeços corridos, rubricas de notas e estado ativo.
- Filetes de 1px em cinza quente para separar; filete de 2px em tinta para abrir uma lista ou o compositor.
- Ângulos retos em todos os elementos; profundidade só pelo painel do leitor, marcado por um filete de tinta.

## Colors

Papel quase branco, tinta quase preta e um vermelhão de impressão; cinco tons de borda identificam os Títulos da lei.

### Primary
- **Vermelhão de Impressão** (`verm`): citações no texto (sublinhado a 35% de opacidade, pleno no hover), cabeço corrido, rubricas das notas de margem, números de artigos na margem, contagens, marcadores de lista, foco (`outline` de 2px) e cursor de digitação. Fundo da aba ativa e do botão primário no hover.
- **Vermelhão Escuro** (`verm-escuro`): hover de links e botões de texto; texto de mensagens de erro.
- **Vermelhão Lavado** (`verm-claro`): fundo de seleção de texto e de avisos de erro em formulários.

### Secondary
- **Bordas dos Títulos** (`t1` ocre, `t2` azul-ardósia, `t3` verde-oliva, `t4` vinho, `t5` cinza-pedra): uma por Título (I a V). Aparecem apenas como a borda de 4px (desktop, à esquerda da aba vertical) ou 3px (celular, no topo da aba horizontal) das abas de dedo.

### Neutral
- **Papel-Bíblia** (`papel`): fundo de todas as páginas, do topo e do compositor. Branco frio, nunca creme.
- **Papel Tonal** (`papel-2`): fundo das abas em repouso e hover das entradas do índice.
- **Folha Branca** (`folha-branca`): fundo do painel leitor e dos campos de formulário; texto sobre vermelhão.
- **Tinta** (`tinta`): texto principal, botão primário, filete do topo, filete de 2px que abre listas e o compositor, borda esquerda do leitor.
- **Tinta Secundária** (`tinta-2`): textos de abertura (lede), itens de navegação em repouso, citação em bloco.
- **Cinza de Margem** (`cinza`): notas, descrições de entradas, resumos dos artigos citados, rótulos neutros, dicas.
- **Fio** (`fio`): filetes de 1px entre trocas, entradas, linhas de tabela e colunas da folha.
- **Fio de Campo** (`fio-campo`): borda de 1px dos campos de texto em repouso. Mantém 3,4:1 sobre o papel e o branco (WCAG 1.4.11).
- **Verde de Confirmação** (`ok`): somente para mensagens de sucesso em formulários.

### Named Rules
**The One Ink Rule.** O vermelhão é a única cor de impressão no corpo da página. Ele marca o que remete à lei (citações, cabeços, artigos) e o estado ativo; nunca é usado como fundo de área ou decoração.

**The Edge-Only Rule.** As cores dos Títulos vivem só na borda das abas de dedo. Elas não tingem texto, fundos, botões ou ícones.

## Typography

**Display Font:** Source Serif 4 (com Iowan Old Style, Georgia, serif), eixo óptico automático
**Body Font:** Source Serif 4
**Label/Mono Font:** Archivo Narrow (com Arial Narrow, sans-serif), pesos 500 e 600

**Character:** A serifa carrega a voz da lei e do assistente: perguntas, respostas, texto dos artigos. A condensada em caixa-alta funciona como os cabeços e índices de um código impresso: orienta, rotula e aciona, sem competir com o texto.

### Hierarchy
- **Display** (600, 40px, 1.12; 30px no celular): título de abertura da home, até 18ch.
- **Headline** (600, 34px, 1.15; 28px no celular): título das telas de acesso, do início do chat e do artigo no leitor.
- **Title** (600, 28px, 1.25; 23px no celular): a pergunta do usuário, posta como título da página, até 32ch.
- **Title de entrada** (600, 19px, 1.3): nome de cada tema no índice da home; também a marca no topo.
- **Body** (400, 17px, 1.6, algarismos alinhados): respostas e textos corridos, até 64ch. O compositor e as sugestões usam 18px.
- **Body da lei** (400, 16px, 1.65): texto dos artigos no leitor; incisos recuados 24px, alíneas 48px.
- **Nota** (400, 14px, 1.5): notas de margem e resumos de artigos citados, em cinza.
- **Label** (600, 13px, 0.1em, caixa-alta): navegação, rótulos de campo, cabeço corrido (0.12em), abas (12px, 0.12em), títulos de grupo, intertítulos do Markdown das respostas, botões (14px).
- **Label de citação** (600, 14 a 15px, 0.06em, caixa-alta, algarismos tabulares): números de artigos na margem, no fundamento e nos sumários do leitor.

### Named Rules
**The Two Voices Rule.** O que se lê é serifado; o que orienta ou se aciona é condensado em caixa-alta. Um intertítulo dentro de uma resposta vira rótulo condensado, nunca um título serifado maior.

**The Tabular Citation Rule.** Números de artigos e faixas ("Arts. 72–74") usam algarismos tabulares e não quebram linha.

## Layout

A página é uma **folha** em grade: margem esquerda (mín. 200px, flexível) · coluna de texto (até 720px, filetes de 1px `fio` dos dois lados) · margem direita de notas (mín. 200px) · coluna de abas (44px). O topo é fixo, com 56px de altura e filete de tinta na base. As margens usam conteúdo fixo (`sticky`) a 48px abaixo do topo.

Ritmo de espaçamento em base 8 com meio passo: 4, 8, 16, 24, 32, 48, 64px (`s1` a `s7`). A coluna de texto tem 32px no topo e 48px nas laterais; as margens têm 48px.

Responsivo:
- **até 1180px:** some a margem direita; a margem esquerda fica entre 180 e 220px.
- **até 860px:** uma coluna. O topo passa a 92px com a marca em uma linha e a navegação em outra; a margem esquerda some; as abas viram uma faixa horizontal fixa sob o topo (30px de altura, borda de cor no topo); o leitor ocupa a tela inteira; as notas essenciais (aviso jurídico) reaparecem dentro do texto.
- **até 520px:** "Minas Gerais" encurta para "MG" na marca.

O compositor do chat fica preso à base da coluna, aberto por um filete de 2px em tinta, com um degradê de 32px do papel para dissolver o texto que rola por baixo.

## Elevation & Depth

O sistema é plano. Não há `box-shadow` em nenhum lugar. A estrutura vem de filetes (1px `fio` para separar, 1px ou 2px `tinta` para abrir e delimitar) e de troca tonal (`papel` → `papel-2` → `folha-branca`). O único elemento sobreposto, o painel leitor, se distingue por fundo branco puro e filete de tinta na borda esquerda, deslizando da direita em 320ms com `cubic-bezier(.16, 1, .3, 1)`.

### Named Rules
**The Rule-Not-Shadow Rule.** Profundidade se marca com filete e tom de papel, nunca com sombra. Se algo precisa se destacar, ganha um filete de tinta.

## Shapes

Todos os cantos são retos (0px): botões, campos, abas, leitor, avisos. A geometria é a de uma página impressa: retângulos definidos por filetes horizontais, colunas definidas por filetes verticais. As abas de dedo são o único recorte expressivo: retângulos verticais de 104 × 44px colados à borda direita, com texto em `writing-mode: vertical-rl` e uma borda grossa de cor.

Ícones são desenhos de traço único em SVG (24px de caixa, exibidos a 18px, traço 1.6, pontas arredondadas, sem preenchimento), herdando a cor do texto: seta, fechar, copiar, abrir (chevron), mais.

## Components

### Buttons
Diretos e tipográficos, como o rótulo de uma ficha.
- **Shape:** cantos retos (0px), borda de 1px.
- **Primary:** fundo tinta, texto papel, rótulo condensado 14px caixa-alta 0.1em, 13px × 20px, ícone de seta à direita com 10px de espaço.
- **Hover / Focus:** o fundo e a borda passam a vermelhão em 150ms; foco com `outline` de 2px vermelhão afastado 2px. Desabilitado: opacidade .55, sem troca de cor.
- **Linha (secundário):** fundo transparente, borda e texto em tinta; no hover se enche de tinta.
- **Texto (terciário):** sem caixa, rótulo condensado 13px em vermelhão, ícone à esquerda; no hover escurece e ganha sublinhado afastado 4px. Usado para "Copiar fundamento", "Nova conversa", "Perguntar ao assistente" no leitor.

### Cards / Containers
Não há cartões. Listas são abertas por um filete de 2px em tinta e separadas por filetes de 1px `fio`.
- **Entrada do índice (home):** grade de duas colunas, título serifado 19px à esquerda e faixa de artigos em rótulo de citação vermelhão à direita; descrição em cinza abaixo (até 62ch). Hover: fundo `papel-2` e título em vermelhão.
- **Troca (chat):** pergunta como título, resposta em corpo, separada da próxima por filete `fio` e 32px.
- **Aviso de formulário:** borda de 1px e fundo lavado (`verm-claro` para erro, verde claro para sucesso), cantos retos.

### Inputs / Fields
- **Style:** fundo branco, borda 1px `fio-campo`, cantos retos, texto serifado 17px, 11px × 12px. Rótulo em condensado caixa-alta acima, a 6px.
- **Hover:** borda passa a `tinta-2`.
- **Focus:** `outline` de 2px vermelhão sobreposto à borda (`offset` -1px), borda em vermelhão.
- **Compositor do chat:** sem caixa; um `textarea` transparente serifado 18px sobre um filete de 2px em tinta, botão primário à direita, dica em condensado 13px abaixo.

### Navigation
Itens em rótulo condensado 13px caixa-alta 0.1em, `tinta-2` em repouso, vermelhão no hover. O item ativo fica em tinta com sublinhado de 2px vermelhão. O nome do usuário aparece em serifa 15px cinza e some no celular. A marca: "Assistente de Licitações" em serifa 600 19px seguida do complemento "Lei nº 14.133/2021 · Minas Gerais" em rótulo condensado vermelhão.

### Abas de dedo (signature)
Uma aba por Título (Tít. I a V), coluna de 44px na borda direita, centrada verticalmente com 4px entre abas. Repouso: fundo `papel-2`, texto `tinta-2`, borda esquerda de 4px na cor do Título. Hover: fundo um tom mais escuro e texto em tinta. Ativa (o Título dos artigos citados ou do tema aberto): fundo vermelhão, texto branco. No celular, faixa horizontal fixa com borda de cor no topo.

### Citações vivas (signature)
Cada "art. X" de uma resposta vira um link vermelhão 600 com sublinhado a 35% de opacidade. A margem esquerda lista os artigos citados (número em rótulo de citação vermelhão + início do texto da lei em nota cinza, três linhas). O bloco **Fundamento** fecha cada resposta: filete de tinta, rótulo, a lista de artigos em rótulo de citação e "Copiar" à direita. Clicar em qualquer citação abre o leitor e acende a aba do Título.

### Leitor
Painel que desliza da direita (600px; 720px para temas), fundo branco, filete de tinta à esquerda, encostado à coluna de abas no desktop e em tela cheia no celular. Topo com o caminho do Título em rótulo e botão fechar; corpo com o número do artigo em headline, o caminho estrutural em cinza 14px, botões de texto para copiar e o texto da lei em corpo de lei com recuos por nível. Nos temas, os artigos são sumários recolhíveis em rótulo de citação com chevron que gira 180°.

### Cabeço corrido
Linha no topo da coluna de texto: Título e nome à esquerda, faixa de artigos à direita, rótulo condensado vermelhão 0.12em, filete `fio` abaixo. É o cabeço de página de um código impresso, e aparece quando a resposta cita artigos.

## Do's and Don'ts

### Do:
- **Do** compor cada tela sobre a folha de três colunas (margem · texto · notas) com as abas de dedo na borda, e colapsar para uma coluna com abas horizontais abaixo de 860px.
- **Do** usar o vermelhão (`verm`) só para o que remete à lei e para o estado ativo: citações, cabeços, números de artigos, rubricas de notas, aba ativa, foco.
- **Do** separar com filetes: 1px `fio` entre itens, 2px `tinta` para abrir uma lista ou o compositor.
- **Do** manter a pergunta e os títulos em Source Serif 4 600 e todos os rótulos, abas, botões e navegação em Archivo Narrow 600 caixa-alta espaçada (0.06 a 0.12em).
- **Do** limitar o texto corrido a 64ch (68ch no leitor) e manter o corpo em 17px/1.6.
- **Do** transformar toda referência a artigo em citação clicável que abre o leitor.
- **Do** desenhar ícones como SVG de traço único 1.6 em 18px, na cor do texto.

### Don't:
- **Don't** arredondar cantos; tudo é 0px.
- **Don't** usar `box-shadow`; profundidade é filete e tom de papel.
- **Don't** agrupar conteúdo em cartões com caixa e fundo; use filetes e listas abertas.
- **Don't** usar balões de chat; pergunta é título, resposta é texto corrido.
- **Don't** usar fundo creme ou amarelado; o papel é `papel`, branco frio.
- **Don't** aplicar as cores dos Títulos fora da borda das abas.
- **Don't** usar brasão, selo ou qualquer identidade visual de governo (o projeto é independente e sem vínculo oficial).
- **Don't** usar emoji ou ícones de glifo; os ícones de tema vindos do banco não são renderizados.
