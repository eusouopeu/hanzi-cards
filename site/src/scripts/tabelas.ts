import { mostrarErro, ERRO_CONEXAO } from '../lib/estados';
// Comportamento das tabelas de análise no navegador: ordenar pelo cabeçalho, filtrar pelos níveis marcados,
// abrir o cartão no celular, ligar os hanzi aos cartões e montar as abas grandes a partir do JSON.
import { lerColunas, cabecalhoHtml, linhaHtml, colunaNivel, viraCartao, ehTotal, type Coluna } from '../lib/tabela';
import type { Celula } from '../lib/analises-formato';
import { lerNiveis, aoMudarNiveis } from '../lib/niveis';
import { carregarLigacoes, ligarHanzi } from '../lib/ligar';

const fmt = (x: number) => x.toLocaleString('pt-BR');
const celular = matchMedia('(max-width: 600px)');
const sem = (s: string) => s.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
const passaNivel = (v: unknown, s: Set<number>) => typeof v !== 'number' || v < 1 || v > 6 || s.has(v);

/** Ordem de duas células: número com número, texto com texto; vazio sempre no fim. */
function comparar(a: string | undefined, b: string | undefined, dir: number) {
  if (!a) return b ? 1 : 0;
  if (!b) return -1;
  const x = Number(a), y = Number(b);
  if (!Number.isNaN(x) && !Number.isNaN(y)) return (x - y) * dir;
  return a.localeCompare(b, 'zh-Hans-CN') * dir;
}

/** Próximo estado do cabeçalho: número começa do maior; texto, de A a Z. */
function proximaOrdem(th: HTMLElement): 'ascending' | 'descending' {
  const atual = th.getAttribute('aria-sort');
  if (atual === 'ascending') return 'descending';
  if (atual === 'descending') return 'ascending';
  return th.classList.contains('n') ? 'descending' : 'ascending';
}

function marcarOrdem(tabela: HTMLTableElement, th: HTMLElement, ordem: string) {
  tabela.querySelectorAll('th[aria-sort]').forEach((x) => x.setAttribute('aria-sort', 'none'));
  th.setAttribute('aria-sort', ordem);
}

// Abas grandes: cada uma guarda seu estado e se redesenha sozinha.
const remotas = new WeakMap<HTMLTableElement, { ordenar: (col: number, dir: number) => void; filtrar: () => void }>();

document.addEventListener('click', (e) => {
  const alvo = e.target as HTMLElement;
  const exp = alvo.closest<HTMLButtonElement>('.expandir');
  if (exp) {
    const tr = exp.closest('tr')!;
    const aberta = tr.classList.toggle('aberta');
    exp.setAttribute('aria-expanded', String(aberta));
    return;
  }
  const bt = alvo.closest<HTMLButtonElement>('.ordenar');
  if (!bt) return;
  const th = bt.closest('th')!;
  const tabela = bt.closest('table')!;
  const ordem = proximaOrdem(th);
  marcarOrdem(tabela, th, ordem);
  const col = Number(bt.dataset.col);
  const dir = ordem === 'ascending' ? 1 : -1;
  const r = remotas.get(tabela);
  if (r) return r.ordenar(col, dir);
  const tbody = tabela.tBodies[0];
  const linhas = [...tbody.rows];
  const totais = linhas.filter((l) => l.classList.contains('total'));
  const resto = linhas.filter((l) => !l.classList.contains('total'));
  resto.sort((a, b) => comparar(a.cells[col]?.dataset.v, b.cells[col]?.dataset.v, dir));
  tbody.append(...resto, ...totais);
});

/** Esconde as linhas de níveis desmarcados e atualiza a contagem da aba. Linha sem nível ou fora do HSK fica. */
function filtrarInline() {
  const s = lerNiveis();
  document.querySelectorAll<HTMLTableElement>('table[data-col-nivel]').forEach((t) => {
    const r = remotas.get(t);
    if (r) return r.filtrar();
    let vis = 0, tot = 0;
    for (const tr of t.tBodies[0].rows) {
      if (tr.classList.contains('total')) continue;
      const v = tr.dataset.nivelLinha;
      tr.hidden = !passaNivel(v === undefined ? undefined : Number(v), s);
      tot++;
      if (!tr.hidden) vis++;
    }
    const conta = t.closest('.aba')?.querySelector<HTMLElement>('[data-conta]');
    if (conta) conta.textContent = vis === tot ? `${fmt(tot)} linhas` : `${fmt(vis)} de ${fmt(tot)} linhas`;
  });
}

const POR_PAGINA = 50;
const POR_LOTE = 20;
const cache = new Map<string, Promise<{ abas: { nome: string; linhas: Celula[][]; formatos?: (string | null)[][] }[] }>>();

async function montarRemota(caixa: HTMLElement) {
  const url = caixa.dataset.url!;
  if (!cache.has(url)) cache.set(url, fetch(url).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); }));
  let dado;
  try { dado = await cache.get(url)!; } catch {
    cache.delete(url);
    mostrarErro(caixa, ERRO_CONEXAO, () => { caixa.innerHTML = '<p class="sub carregando">Carregando a tabela…</p>'; montarRemota(caixa); });
    return;
  }
  const aba = dado.abas.find((a) => a.nome === caixa.dataset.aba)!;
  const [cab, ...corpo] = aba.linhas;
  const fmts = (aba.formatos ?? []).slice(1);
  const cols: Coluna[] = lerColunas(cab, corpo, fmts);
  const cn = colunaNivel(cols);
  const textos = corpo.map((l) => sem(l.map((c) => (c === null ? '' : String(c))).join(' ')));

  caixa.innerHTML = `
    <div class="ferramentas"><input type="search" placeholder="Buscar na tabela" aria-label="Buscar na tabela"></div>
    <div class="rolagem"><table class="tab${viraCartao(cols) ? ' cartoes' : ''}"><thead><tr>${cabecalhoHtml(cols)}</tr></thead><tbody></tbody></table></div>
    <div class="ferramentas rodape-tab">
      <span class="sub conta" aria-live="polite"></span>
      <span class="pag"><button type="button" data-p="-1">Anterior</button><button type="button" data-p="1">Próxima</button></span>
      <button type="button" class="mais">Carregar mais</button>
    </div>`;
  const tabela = caixa.querySelector('table')!;
  if (cn >= 0) tabela.dataset.colNivel = String(cn);
  const tbody = tabela.tBodies[0];
  const conta = caixa.querySelector('.conta')!;
  const [ant, prox] = caixa.querySelectorAll<HTMLButtonElement>('.pag button');
  const mais = caixa.querySelector<HTMLButtonElement>('.mais')!;

  let busca = '';
  let ordem: number[] = corpo.map((_, i) => i);
  let filtradas = ordem;
  let pagina = 0;
  let lotes = 1;

  const desenhar = () => {
    const total = filtradas.length;
    let ini: number, fim: number;
    if (celular.matches) {
      ini = 0; fim = Math.min(total, lotes * POR_LOTE);
    } else {
      const paginas = Math.max(1, Math.ceil(total / POR_PAGINA));
      pagina = Math.min(pagina, paginas - 1);
      ini = pagina * POR_PAGINA; fim = Math.min(ini + POR_PAGINA, total);
      ant.disabled = pagina === 0;
      prox.disabled = pagina >= paginas - 1;
    }
    tbody.innerHTML = filtradas.slice(ini, fim).map((i) => linhaHtml(corpo[i], cols, fmts[i], cn)).join('');
    conta.textContent = total ? `${fmt(ini + 1)}–${fmt(fim)} de ${fmt(total)} linhas` : 'Nenhuma linha';
    mais.hidden = !celular.matches || fim >= total;
    (caixa.querySelector('.pag') as HTMLElement).hidden = celular.matches;
    carregarLigacoes().then((m) => ligarHanzi(tbody, m));
  };
  const aplicar = () => {
    const s = lerNiveis();
    filtradas = ordem.filter((i) => (!busca || textos[i].includes(busca)) && (cn < 0 || passaNivel(corpo[i][cn], s)));
    pagina = 0; lotes = 1;
    desenhar();
  };

  remotas.set(tabela, {
    ordenar: (col, dir) => {
      const v = (i: number) => { const c = corpo[i][col]; return c === null || c === '' ? undefined : String(c); };
      ordem = corpo.map((_, i) => i).filter((i) => !ehTotal(corpo[i]))
        .sort((a, b) => comparar(v(a), v(b), dir))
        .concat(corpo.map((_, i) => i).filter((i) => ehTotal(corpo[i])));
      aplicar();
    },
    filtrar: aplicar,
  });
  caixa.querySelector('input')!.addEventListener('input', (e) => { busca = sem((e.target as HTMLInputElement).value.trim()); aplicar(); });
  caixa.querySelectorAll<HTMLButtonElement>('.pag button').forEach((b) =>
    b.addEventListener('click', () => { pagina += Number(b.dataset.p); desenhar(); }));
  mais.addEventListener('click', () => { lotes++; desenhar(); });
  celular.addEventListener('change', () => { pagina = 0; lotes = 1; desenhar(); });
  aplicar();
}

// Abas grandes só carregam quando aparecem na tela (as de "Dados completos" esperam o leitor abrir).
const obs = new IntersectionObserver((ents) => {
  for (const e of ents) {
    if (!e.isIntersecting) continue;
    obs.unobserve(e.target);
    montarRemota(e.target as HTMLElement).catch(() => {
      (e.target as HTMLElement).innerHTML = '<p class="sub">Não foi possível carregar a tabela. Recarregue a página.</p>';
    });
  }
}, { rootMargin: '200px' });
document.querySelectorAll<HTMLElement>('.remota').forEach((c) => obs.observe(c));

// Link para uma aba que está dentro de "Dados completos" abre o bloco antes de rolar.
function abrirAlvo() {
  const id = decodeURIComponent(location.hash.slice(1));
  const el = id ? document.getElementById(id) : null;
  const det = el?.closest('details');
  if (el && det && !det.open) { det.open = true; el.scrollIntoView(); }
}
addEventListener('hashchange', abrirAlvo);
abrirAlvo();

aoMudarNiveis(filtrarInline);
filtrarInline();
carregarLigacoes().then((m) => ligarHanzi(document, m));
