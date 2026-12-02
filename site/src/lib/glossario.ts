// Glossário: cartões que o estudante salvou com o bookmark, de todos os baralhos.
// Fica só neste navegador e entra na exportação do progresso (Praticar › Progresso).
import type { Nota } from './baralhos';

export interface ItemGlossario {
  slug: string;
  baralho: string;
  nota: string;
  hanzi: string;
  pinyin: string;
  traducao: string;
  salvo: number;
}

const CHAVE = 'xzw:glossario';
const EVENTO = 'xzw:glossario';

export function lerGlossario(): ItemGlossario[] {
  try {
    const l = JSON.parse(localStorage.getItem(CHAVE) ?? '[]');
    return Array.isArray(l) ? l.filter((x) => x && typeof x.nota === 'string' && typeof x.slug === 'string') : [];
  } catch {
    return [];
  }
}

export function salvarGlossario(l: ItemGlossario[]) {
  try { localStorage.setItem(CHAVE, JSON.stringify(l)); } catch { /* sem armazenamento */ }
  dispatchEvent(new CustomEvent(EVENTO));
}

export function noGlossario(nota: string): boolean {
  return lerGlossario().some((x) => x.nota === nota);
}

const semMarcas = (s = '') => s.replace(/\{\{c\d+::(.*?)(?:::[^}]*)?\}\}/g, '$1').replace(/<[^>]+>|\[sound:[^\]]+\]/g, '').trim();

export function itemDaNota(slug: string, baralho: string, id: string, n: Nota): ItemGlossario {
  const c = n.campos;
  return {
    slug, baralho, nota: id,
    hanzi: semMarcas(c.Hanzi || c.Radical || c.Texto),
    pinyin: semMarcas(c.Pinyin || c.Nome),
    traducao: semMarcas(c.Traducao),
    salvo: Date.now(),
  };
}

/** Liga ou desliga o cartão no glossário. Devolve se ficou salvo. */
export function alternarGlossario(item: ItemGlossario): boolean {
  const l = lerGlossario();
  const i = l.findIndex((x) => x.nota === item.nota);
  if (i >= 0) l.splice(i, 1); else l.unshift(item);
  salvarGlossario(l);
  return i < 0;
}

export function aoMudarGlossario(fn: () => void) {
  addEventListener(EVENTO, fn);
  addEventListener('storage', (e) => { if (e.key === CHAVE) fn(); });
}
