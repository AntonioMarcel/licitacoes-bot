---
version: 1
slug: "web-chat-html"
primary_target: "web/chat.html"
related_targets: ["web/index.html","web/login.html","web/cadastro.html"]
---

# Surface brief: Assistente (chat) + home, login, cadastro

## Scope and mode
Redesign of all four pages (chat, home with themes, login, signup). Mode: Operate (chat, forms) with Read on the theme panel and article text. Chat is the lead surface; the others inherit its world.

## Audience, job, constraints
Public servants mid-process, desktop beside SEI and quick phone checks. Job: get an answer grounded in Lei 14.133/2021 and the exact article to copy. Independent project: no government insignia or portal look. User rejects: SaaS/startup look, overly austere "diário oficial" look, generic chatbot bubbles. Institutional feel is acceptable; cliché is not. Free to change layout and UI copy.

## Direction contract
THESIS: The assistant as a vade mecum that answers. Each answer is set like an annotated code page: the question as the page heading, the answer as body text, cited articles in the margin. Refuses the chat-bubble feed and the blue gov-portal card grid.
OWN-WORLD: Bible-paper white ground (#FBFBF8, never cream), ink black, one vermilion (#C8321E) printing colour for citations, running heads and the active state; warm greys for rules and marginalia. Text serif (Source Serif 4) for questions, answers and law text; condensed grotesk (Archivo Narrow), uppercase and tracked, for running heads, tabs and controls. Thumb-index tabs on the right edge, one per Título (I–V), in the vade mecum's coloured-edge tradition so the page is lively rather than austere. Hairline rules, no shadows, no rounded cards.
STORY: The servant sees the law's structure (five Títulos) at a glance, asks, and reads an answer whose every claim points to an article shown in the margin. They click a citation, read the article text, and copy the fundamento.
FIRST VIEWPORT: Chat at 1440: top bar with name and nav; a three-column page: left margin with the cited articles of the current answer (vermilion article number plus a one-line gist), the centre text block (~64ch) with the running head "Título II · Das licitações | Arts. 72–74", the question as a serif heading and the answer, and the composer as a ruled line at the bottom; right margin for notes (the MG regulation notice); thumb tabs on the far edge with the active Título filled in vermilion.
FORM: Vade Mecum, my top-ranked grounded candidate (1 of 7), chosen by the user over the assigned direction. seed:1e034d2132d2d721
SIGNATURE: Citations are live marginalia. Each art. X in an answer becomes a vermilion mark; the margin lists them; clicking one opens the article's text as an annotated page (slide-over), and the thumb tab of its Título lights up.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Unresolved
- No endpoint fetches a single article yet. Signature interaction needs GET /api/artigos/{numero}.
- Theme icons (emoji) come from the DB `icone` column. The front end stops rendering them.
