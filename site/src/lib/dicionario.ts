// Dicionário do build: pinyin, sentido em português e nível de cada hanzi que o site mostra.
// Fontes: os JSON dos baralhos (cartões) e a curadoria das grades fonéticas (caracteres e componentes sem cartão).
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Baralho } from './baralhos';

export interface Verbete { pinyin: string; pt: string; nivel: number | null }

const limpar = (s = '') => s.replace(/<[^>]+>|\[sound:[^\]]+\]/g, ' ').replace(/\s+/g, ' ').trim();

/** Curadoria das grades (analises/curadoria/grade_fonetica_pt.tsv): hanzi → [pinyin, pt]. */
export function curadoriaGrades(): Map<string, [string, string]> {
  const arq = resolve(process.cwd(), '../analises/curadoria/grade_fonetica_pt.tsv');
  const m = new Map<string, [string, string]>();
  if (!existsSync(arq)) return m;
  const linhas = readFileSync(arq, 'utf-8').split('\n').filter((l) => l && !l.startsWith('#')).slice(1);
  for (const l of linhas) {
    const [hz, py, pt] = l.split('\t');
    if (hz) m.set(hz, [py ?? '', pt ?? '']);
  }
  return m;
}

let cache: Map<string, Verbete> | null = null;

/** Caractere ou componente → verbete. Cartão de caractere vence o de componente; a curadoria só completa o que falta. */
export function dicionario(): Map<string, Verbete> {
  if (cache) return cache;
  const m = new Map<string, Verbete>();
  const pasta = resolve(process.cwd(), 'public/dados/baralhos');
  for (const [slug, campo] of [['componentes', 'Radical'], ['palavras', 'Hanzi'], ['caracteres', 'Hanzi']] as const) {
    const arq = resolve(pasta, `${slug}.json`);
    if (!existsSync(arq)) continue;
    const b = JSON.parse(readFileSync(arq, 'utf-8')) as Baralho;
    for (const n of Object.values(b.notas)) {
      const hz = limpar(n.campos[campo]);
      if (!hz) continue;
      m.set(hz, { pinyin: limpar(n.campos.Pinyin || n.campos.Nome), pt: limpar(n.campos.Traducao), nivel: n.nivel });
    }
  }
  for (const [hz, [pinyin, pt]] of curadoriaGrades()) if (!m.has(hz)) m.set(hz, { pinyin, pt, nivel: null });
  cache = m;
  return m;
}

/** Legenda curta: "tāng • sopa • HSK 1" (ou "fora do HSK"). */
export function legenda(hz: string): string {
  const v = dicionario().get(hz);
  if (!v) return hz;
  return [v.pinyin, v.pt, v.nivel ? `HSK ${v.nivel}` : 'fora do HSK'].filter(Boolean).join(' • ');
}
