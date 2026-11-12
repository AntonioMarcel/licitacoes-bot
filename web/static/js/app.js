// Utilidades compartilhadas: cliente Supabase, sessão e barra de navegação.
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
  const link = (href, txt, id) => `<a href="${href}" class="${ativo === id ? "ativo" : ""}">${txt}</a>`;
  let html = link("/", "Início", "home") + link("/chat", "Assistente", "chat");
  if (session) {
    const nome = session.user.user_metadata?.nome || session.user.email;
    html += `<span class="user">${escapeHtml(nome)}</span><button id="sair">Sair</button>`;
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
  el.className = `msg ${tipo}`;
}
