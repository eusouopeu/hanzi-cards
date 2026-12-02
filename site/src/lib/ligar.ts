// Transforma os hanzi das propriedades do verso (composição, palavras, radical, exemplos de radical)
// em links para o cartão daquele caractere ou palavra. Roda no navegador, depois de montar o verso.
import type { Ligacoes } from '../pages/dados/ligacoes.json';

const BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
const CJK = /[⺀-⿟㐀-䶿一-鿿豈-﫿]+/g;
const MAX = 4;

let pedido: Promise<Ligacoes> | null = null;
export function carregarLigacoes(): Promise<Ligacoes> {
  pedido ??= fetch(`${BASE}/dados/ligacoes.json`).then((r) => (r.ok ? r.json() : {})).catch(() => ({}));
  return pedido;
}

export interface Destino { slug: string; nota: string; texto: string; pinyin: string; traducao: string; nivel: number | null }

export const hrefNota = (slug: string, nota: string) => `${BASE}/praticar/${slug}/?nota=${encodeURIComponent(nota)}`;

/** Escolhe o cartão: depois de "Radical:" vale o componente; no resto, caractere antes de palavra. */
function escolher(op: Ligacoes[string], radical: boolean, unico: boolean) {
  const ordem = radical ? [op.r, op.c, op.p] : unico ? [op.c, op.p, op.r] : [op.p, op.c, op.r];
  return ordem.find(Boolean);
}

export function ligar(raiz: HTMLElement, mapa: Ligacoes, notaAtual: string) {
  const blocos = raiz.querySelectorAll<HTMLElement>('.bloco');
  for (const bloco of blocos) {
    const walker = document.createTreeWalker(bloco, NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => (n.parentElement?.closest('a, button, .ex-hz, .ex-py, summary') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    const nos: Text[] = [];
    while (walker.nextNode()) nos.push(walker.currentNode as Text);
    for (const no of nos) {
      const texto = no.data;
      if (!CJK.test(texto)) continue;
      CJK.lastIndex = 0;
      const anterior = no.previousSibling?.textContent ?? '';
      const radical = /Radical:?\s*$/.test(anterior) || /^Radical/.test(no.parentElement?.previousSibling?.textContent ?? '');
      const frag = document.createDocumentFragment();
      let fim = 0;
      for (const m of texto.matchAll(CJK)) {
        const run = m[0];
        let i = 0;
        frag.append(texto.slice(fim, m.index));
        while (i < run.length) {
          let achou = false;
          for (let len = Math.min(MAX, run.length - i); len >= 1; len--) {
            const pedaco = run.slice(i, i + len);
            const op = mapa[pedaco];
            const alvo = op && escolher(op, radical, len === 1);
            if (alvo && alvo[1] !== notaAtual) {
              const a = document.createElement('a');
              a.className = 'lig';
              a.href = hrefNota(alvo[0], alvo[1]);
              a.textContent = pedaco;
              Object.assign(a.dataset, { slug: alvo[0], nota: alvo[1], pinyin: alvo[2], traducao: alvo[3], nivel: String(alvo[4] ?? '') });
              frag.append(a);
              i += len;
              achou = true;
              break;
            }
          }
          if (!achou) { frag.append(run[i]); i++; }
        }
        fim = m.index! + run.length;
      }
      frag.append(texto.slice(fim));
      no.replaceWith(frag);
    }
  }
}

export function destinoDoLink(a: HTMLAnchorElement): Destino {
  const d = a.dataset;
  return { slug: d.slug!, nota: d.nota!, texto: a.textContent ?? '', pinyin: d.pinyin ?? '', traducao: d.traducao ?? '', nivel: d.nivel ? Number(d.nivel) : null };
}

/**
 * Hanzi soltos das tabelas de análise (<span class="hz">): cada termo separado por espaço vira link
 * para o cartão. Termo de uma letra prefere o caractere; com data-pref="r", o componente.
 */
export function ligarHanzi(raiz: ParentNode, mapa: Ligacoes) {
  for (const el of raiz.querySelectorAll<HTMLElement>('.hz:not([data-ligado])')) {
    el.dataset.ligado = '';
    const radical = el.dataset.pref === 'r';
    const termos = (el.textContent ?? '').split(' ');
    const frag = document.createDocumentFragment();
    termos.forEach((termo, i) => {
      if (i) frag.append(' ');
      const op = mapa[termo];
      const alvo = op && escolher(op, radical, [...termo].length === 1);
      if (!alvo) { frag.append(termo); return; }
      const a = document.createElement('a');
      a.href = hrefNota(alvo[0], alvo[1]);
      a.textContent = termo;
      a.title = [alvo[2], alvo[3]].filter(Boolean).join(' · ');
      frag.append(a);
    });
    el.replaceChildren(frag);
  }
}
