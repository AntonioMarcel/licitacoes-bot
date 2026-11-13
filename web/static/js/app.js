// Utilidades compartilhadas: cliente Supabase, sessão, navegação, citações e o leitor da lei.
let _sb = null;

async function getSupabase() {
  if (_sb) return _sb;
  const cfg = await fetch("/api/config").then((r) => r.json());
  _sb = window.supabase.createClient(cfg.supabaseUrl, cfg.supabaseKey);
  return _sb;
}

async function getSession() {
  const sb = await getSupabase();
  const { data } = await sb.auth.getSession();
  return data.session;
}

// Redireciona para o login se não houver sessão; volta para a página depois.
async function requireLogin() {
  const session = await getSession();
  if (!session) {
    const destino = encodeURIComponent(location.pathname + location.search);
    location.href = `/login?next=${destino}`;
    return null;
  }
  return session;
}

async function renderNav(ativo) {
  const nav = document.getElementById("nav");
  const session = await getSession();
  const link = (href, txt, id) =>
    `<a href="${href}" class="${ativo === id ? "ativo" : ""}"${ativo === id ? ' aria-current="page"' : ""}>${txt}</a>`;
  let html = link("/", "Temas", "home") + link("/modelos", "Modelos", "modelos") + link("/chat", "Assistente", "chat");
  if (session) {
    const nome = session.user.user_metadata?.nome || session.user.email;
    html += `<span class="usuario" title="${escapeHtml(nome)}">${escapeHtml(nome)}</span><button id="sair" type="button">Sair</button>`;
  } else {
    html += link("/login", "Entrar", "login") + link("/cadastro", "Criar conta", "cadastro");
  }
  nav.innerHTML = html;
  document.getElementById("sair")?.addEventListener("click", async () => {
    await (await getSupabase()).auth.signOut();
    location.href = "/";
  });
}

function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function renderMarkdown(md) {
  return DOMPurify.sanitize(marked.parse(md || ""));
}

function showMsg(el, texto, tipo) {
  el.textContent = texto;
  el.className = `aviso-form ${tipo}`;
}

// ---------------------------------------------------------------- Ícones (SVG, traço único)
const ICONES = {
  fechar: '<path d="M6 6l12 12M18 6L6 18"/>',
  seta: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  copiar: '<rect x="9" y="9" width="11" height="11"/><path d="M5 15V5a1 1 0 0 1 1-1h9"/>',
  abrir: '<path d="M6 9l6 6 6-6"/>',
  nova: '<path d="M12 5v14M5 12h14"/>',
  baixar: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
};
const icone = (nome) => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${ICONES[nome]}</svg>`;

// ---------------------------------------------------------------- Estrutura da lei
const TITULOS = [
  { n: 1, rom: "I", nome: "Disposições preliminares", ini: 1, fim: 10 },
  { n: 2, rom: "II", nome: "Das licitações", ini: 11, fim: 88 },
  { n: 3, rom: "III", nome: "Dos contratos administrativos", ini: 89, fim: 154 },
  { n: 4, rom: "IV", nome: "Das irregularidades", ini: 155, fim: 173 },
  { n: 5, rom: "V", nome: "Disposições gerais", ini: 174, fim: 194 },
];
const tituloDe = (art) => TITULOS.find((t) => art >= t.ini && art <= t.fim) || null;
const corTitulo = (t) => (t ? `var(--t${t.n})` : "var(--verm)");

// Abas de dedo, um Título por aba
function renderAbas(el, { ativos = [], href = (t) => `/#titulo-${t.n}` } = {}) {
  el.innerHTML = TITULOS.map((t) => `
    <a class="aba${ativos.includes(t.n) ? " ativa" : ""}" data-t="${t.n}" href="${href(t)}"${ativos.includes(t.n) ? ' aria-current="true"' : ""}
       aria-label="Título ${t.rom}: ${t.nome}, arts. ${t.ini} a ${t.fim}" title="Título ${t.rom} · ${t.nome} (arts. ${t.ini} a ${t.fim})">Tít. ${t.rom}</a>`).join("");
}

function faixaArtigos(nums) {
  if (!nums.length) return "";
  const min = Math.min(...nums), max = Math.max(...nums);
  return min === max ? `Art. ${min}` : `Arts. ${min}–${max}`;
}

// ---------------------------------------------------------------- Citações
// Transforma "art. 74", "arts. 72 e 74" etc. em botões que abrem o texto do artigo.
const RE_CITACAO = /\b([Aa]rts?\.\s*)(\d{1,3})(º|°)?((?:\s*(?:,|e|a)\s*\d{1,3}(?:º|°)?(?![\d.]))*)/g;

function botaoCitacao(num, rotulo) {
  return `<a href="#art-${num}" class="cit" data-art="${num}" title="Abrir o texto do art. ${num}">${rotulo}</a>`;
}

function marcarCitacoes(raiz) {
  const nums = [];
  const walker = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => (n.parentElement.closest("a, button, code, pre") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
  });
  const alvos = [];
  while (walker.nextNode()) {
    RE_CITACAO.lastIndex = 0;
    if (RE_CITACAO.test(walker.currentNode.nodeValue)) alvos.push(walker.currentNode);
  }
  for (const no of alvos) {
    RE_CITACAO.lastIndex = 0;
    const html = escapeHtml(no.nodeValue).replace(RE_CITACAO, (m, pre, num, ord = "", resto = "") => {
      const valido = (n) => +n >= 1 && +n <= 194;
      if (!valido(num)) return m;
      nums.push(+num);
      let saida = botaoCitacao(num, `${pre}${num}${ord}`);
      saida += resto.replace(/\d{1,3}(?:º|°)?/g, (r) => {
        const n = parseInt(r, 10);
        if (!valido(n)) return r;
        nums.push(n);
        return botaoCitacao(n, r);
      });
      return saida;
    });
    const tmp = document.createElement("span");
    tmp.innerHTML = html;
    no.replaceWith(...tmp.childNodes);
  }
  RE_CITACAO.lastIndex = 0;
  return [...new Set(nums)];
}

// ---------------------------------------------------------------- Texto da lei
const _artigos = new Map();
function obterArtigo(num) {
  if (!_artigos.has(num)) {
    _artigos.set(num, fetch(`/api/artigos/${num}`).then((r) => {
      if (!r.ok) throw new Error("Artigo não encontrado.");
      return r.json();
    }).catch((e) => { _artigos.delete(num); throw e; }));
  }
  return _artigos.get(num);
}

function formatarLei(texto) {
  return String(texto || "").split(/\n+/).filter((l) => l.trim()).map((l) => {
    const t = l.trim();
    let cls = "";
    if (/^(§|Parágrafo único)/.test(t)) cls = "paragrafo";
    else if (/^[IVXLC]+\s*[-–]/.test(t)) cls = "inciso";
    else if (/^[a-z]\)/.test(t)) cls = "alinea";
    if (/\(VETADO\)/i.test(t)) cls += " vetado";
    return `<p class="${cls.trim()}">${escapeHtml(t)}</p>`;
  }).join("");
}

// "CAPÍTULO VIII - DA CONTRATAÇÃO DIRETA" → "Capítulo VIII · Da contratação direta"
function normalizarCaixa(trecho) {
  const [rot, ...resto] = trecho.split(" - ");
  const frase = (s) => s.toLowerCase().replace(/^./, (c) => c.toUpperCase());
  const rotulo = rot.replace(/^(\S+)/, (p) => frase(p));
  const nome = resto.join(" - ");
  if (!nome) return rotulo;
  return `${rotulo} · ${nome === nome.toUpperCase() ? frase(nome) : nome}`;
}

// Resumo do caput (primeira linha, sem o rótulo) para as notas de margem
function resumoCaput(texto) {
  const linha = String(texto || "").split("\n")[0];
  return linha.replace(/^Art\.\s*\d+[º°]?(-[A-Z])?\.?\s*/, "");
}

async function copiar(texto, botao) {
  try {
    await navigator.clipboard.writeText(texto);
    const original = botao.innerHTML;
    botao.textContent = "Copiado";
    anunciar("Copiado para a área de transferência.");
    setTimeout(() => (botao.innerHTML = original), 1600);
  } catch {
    botao.textContent = "Não foi possível copiar";
    anunciar("Não foi possível copiar.");
  }
}

// ---------------------------------------------------------------- Leitor (painel lateral)
let _leitor = null, _origem = null;

function leitor() {
  if (_leitor) return _leitor;
  _leitor = document.createElement("aside");
  _leitor.className = "leitor";
  _leitor.setAttribute("role", "dialog");
  _leitor.setAttribute("aria-labelledby", "leitor-rotulo");
  _leitor.innerHTML = `
    <div class="leitor-topo"><span class="rotulo" id="leitor-rotulo"></span>
      <button type="button" class="leitor-fechar" aria-label="Fechar">${icone("fechar")}</button></div>
    <div class="leitor-corpo" id="leitor-corpo"></div>`;
  document.body.appendChild(_leitor);
  _leitor.querySelector(".leitor-fechar").addEventListener("click", fecharLeitor);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && _leitor.classList.contains("aberto")) fecharLeitor(); });
  _leitor.addEventListener("click", (e) => {
    const b = e.target.closest("[data-copiar]");
    if (b) copiar(b.dataset.copiar, b);
  });
  return _leitor;
}

let _abasAntes = null;
function acenderAba(t) {
  const abas = [...document.querySelectorAll(".aba")];
  if (!abas.length) return;
  if (_abasAntes === null) _abasAntes = abas.filter((a) => a.classList.contains("ativa")).map((a) => a.dataset.t);
  abas.forEach((a) => a.classList.toggle("ativa", !!t && +a.dataset.t === t.n));
}
function restaurarAbas() {
  if (_abasAntes === null) return;
  document.querySelectorAll(".aba").forEach((a) => a.classList.toggle("ativa", _abasAntes.includes(a.dataset.t)));
  _abasAntes = null;
}

function abrirLeitor({ rotulo, cor, html, largo = false, titulo = null }) {
  const el = leitor();
  if (!el.classList.contains("aberto")) _origem = document.activeElement;
  acenderAba(titulo);
  el.classList.toggle("largo", largo);
  el.style.setProperty("--cor", cor || "var(--verm)");
  el.querySelector("#leitor-rotulo").textContent = rotulo;
  const corpo = el.querySelector("#leitor-corpo");
  corpo.innerHTML = html;
  corpo.scrollTop = 0;
  el.classList.add("aberto");
  // No celular o painel cobre a tela: vira modal e o fundo deixa de receber foco
  const modal = matchMedia("(max-width: 860px)").matches;
  el.setAttribute("aria-modal", String(modal));
  document.querySelectorAll("body > .topo, body > .folha, body > .pular").forEach((n) => (n.inert = modal));
  el.querySelector(".leitor-fechar").focus({ preventScroll: true });
  return corpo;
}

function fecharLeitor() {
  if (!_leitor) return;
  _leitor.classList.remove("aberto");
  document.querySelectorAll("body > .topo, body > .folha, body > .pular").forEach((n) => (n.inert = false));
  restaurarAbas();
  _origem?.focus?.({ preventScroll: true });
}

async function abrirArtigo(num, { perguntar = true } = {}) {
  const t = tituloDe(num);
  const rotulo = t ? `Título ${t.rom} · ${t.nome}` : "Lei nº 14.133/2021";
  const corpo = abrirLeitor({ rotulo, cor: corTitulo(t), titulo: t, html: `<p class="carregando">Abrindo o art. ${num}…</p>` });
  try {
    const a = await obterArtigo(num);
    const caminho = (a.caminho || "").split(" > ").slice(1).map(normalizarCaixa).join(" · ");
    const fundamento = `art. ${num} da Lei nº 14.133/2021`;
    corpo.innerHTML = `
      <h2>${escapeHtml(a.rotulo)}${a.vetado ? " <small>(vetado)</small>" : ""}</h2>
      ${caminho ? `<p class="caminho">${escapeHtml(caminho)}</p>` : ""}
      <div class="acoes">
        <button type="button" class="btn-texto" data-copiar="${escapeHtml(fundamento)}">${icone("copiar")}Copiar fundamento</button>
        <button type="button" class="btn-texto" data-copiar="${escapeHtml(a.texto)}">${icone("copiar")}Copiar texto</button>
        ${perguntar ? `<a class="btn-texto" href="/chat?q=${encodeURIComponent(`O que diz o art. ${num} da Lei 14.133/2021?`)}">Perguntar ao assistente${icone("seta")}</a>` : ""}
      </div>
      <div class="lei">${formatarLei(a.texto)}</div>`;
  } catch (e) {
    corpo.innerHTML = `<p class="carregando">${escapeHtml(e.message)} Tente de novo em instantes.</p>`;
  }
}

// ---------------------------------------------------------------- Modelos de documentos
let _catalogo = null;
function obterCatalogo() {
  if (!_catalogo) _catalogo = fetch("/api/modelos").then((r) => r.json()).catch((e) => { _catalogo = null; throw e; });
  return _catalogo;
}

// Separa o bloco ```documento {json}``` que o agente anexa ao fim da resposta.
function extrairDocumento(texto) {
  const m = String(texto || "").match(/```documento\s*([\s\S]*?)```/);
  if (!m) return { texto, doc: null, invalido: false };
  const limpo = texto.replace(m[0], "").trim();
  try {
    const doc = JSON.parse(m[1]);
    if (!doc || typeof doc.tipo !== "string") throw new Error();
    return { texto: limpo, doc, invalido: false };
  } catch {
    return { texto: limpo, doc: null, invalido: true };
  }
}

async function baixarDocx(slug, corpo, botao) {
  const original = botao.innerHTML;
  botao.disabled = true;
  botao.textContent = "Gerando…";
  anunciar("Gerando o documento.");
  try {
    const r = corpo
      ? await fetch(`/api/modelos/${slug}/docx`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo) })
      : await fetch(`/api/modelos/${slug}/docx`);
    if (!r.ok) throw new Error();
    const nome = (r.headers.get("Content-Disposition") || "").match(/filename="([^"]+)"/)?.[1] || `${slug}.docx`;
    const url = URL.createObjectURL(await r.blob());
    const a = Object.assign(document.createElement("a"), { href: url, download: nome });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    botao.innerHTML = original;
    anunciar(`Documento ${nome} baixado.`);
  } catch {
    botao.textContent = "Falhou. Tente de novo";
    anunciar("Não foi possível gerar o documento. Tente de novo.");
  } finally {
    botao.disabled = false;
  }
}

async function cartaoDocumento(doc, invalido) {
  const div = document.createElement("div");
  div.className = "documento";
  let cat = [];
  try { cat = await obterCatalogo(); } catch { /* segue com o aviso abaixo */ }
  const modelo = doc && cat.find((m) => m.slug === doc.tipo);
  if (!modelo) {
    div.innerHTML = `<p class="rotulo">Rascunho em Word</p>
      <p>Não consegui montar o rascunho a partir desta conversa. Os modelos em branco estão na página <a href="/modelos">Modelos</a>.</p>`;
    return invalido || doc ? div : null;
  }
  const campos = Object.fromEntries(Object.entries(doc.campos || {}).filter(([k, v]) => typeof v === "string" && v.trim()));
  const preenchidas = modelo.lista.filter((s) => campos[s.id]);
  const pendentes = modelo.lista.length - preenchidas.length;
  div.innerHTML = `
    <p class="rotulo">Rascunho em Word</p>
    <h3>${escapeHtml(modelo.nome)}</h3>
    <p class="documento-fund">${escapeHtml(modelo.fundamento)}</p>
    ${preenchidas.length ? `<p><strong>Preenchido com o que você informou:</strong> ${preenchidas.map((s) => escapeHtml(s.titulo)).join("; ")}.</p>` : ""}
    <p class="documento-pend">${pendentes} ${pendentes === 1 ? "seção fica marcada" : "seções ficam marcadas"} como [a preencher], com o texto da lei correspondente.</p>
    <button type="button" class="btn">${icone("baixar")}Baixar .docx</button>`;
  div.querySelector("button").addEventListener("click", (e) =>
    baixarDocx(modelo.slug, { campos, cabecalho: doc.cabecalho || {} }, e.currentTarget));
  return div;
}

// ---------------------------------------------------------------- Acessibilidade
// Região única para anúncios curtos a leitores de tela (cópia, download, estado da resposta)
let _anuncio = null;
function anunciar(texto) {
  if (!_anuncio) {
    _anuncio = Object.assign(document.createElement("div"), { className: "so-leitor" });
    _anuncio.setAttribute("role", "status");
    document.body.appendChild(_anuncio);
  }
  _anuncio.textContent = "";
  setTimeout(() => (_anuncio.textContent = texto), 60);
}

// O topo pode crescer (letra ampliada, quebra de linha no celular): mede a altura real
document.addEventListener("DOMContentLoaded", () => {
  const topo = document.querySelector(".topo");
  if (!topo || !window.ResizeObserver) return;
  new ResizeObserver(() => document.documentElement.style.setProperty("--topo", `${topo.offsetHeight}px`)).observe(topo);
});
