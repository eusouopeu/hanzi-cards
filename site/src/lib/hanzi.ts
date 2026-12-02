// Dados da página de cada caractere (/hanzi/<c>/), montados no build a partir dos JSON dos baralhos
// (cartão do caractere, palavras que o usam) e das análises de famílias (fonético e radical). Nada é contado
// à mão: as listas saem dos baralhos e as taxas, das planilhas.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Baralho, Nota } from './baralhos';
import { familiasFonetico, familiasRadical, type Familia } from './familias';

const limpar = (s = '') => s.replace(/<[^>]+>|\[sound:[^\]]+\]/g, ' ').replace(/\s+/g, ' ').trim();
const ler = (slug: string): Baralho | null => {
  const arq = resolve(process.cwd(), `public/dados/baralhos/${slug}.json`);
  return existsSync(arq) ? (JSON.parse(readFileSync(arq, 'utf-8')) as Baralho) : null;
};

export interface PalavraDoHanzi { hz: string; pinyin: string; tons: string; pt: string; nivel: number | null; classe: string }
export interface Vizinho { hz: string; pinyin: string; pt: string; nivel: number }
export interface PaginaHanzi {
  hz: string; nota: string; pinyin: string; pt: string; nivel: number | null; tipo: string; tracos: string;
  frequencia: string; decomposicao: string; radicalTexto: string; imagem: string; som: string;
  radical: { familia: Familia; papel: string; vizinhos: Vizinho[] } | null;
  fonetico: { familia: Familia; relacao: string; valor: number; vizinhos: Vizinho[] } | null;
  palavras: PalavraDoHanzi[];
  /** Tons das palavras de duas sílabas em que o caractere aparece: [par, quantas]. */
  tons: [string, number][];
}

const MAX_VIZINHOS = 8;

let cache: PaginaHanzi[] | null = null;
export function paginasHanzi(): PaginaHanzi[] {
  if (cache) return cache;
  const car = ler('caracteres');
  const pal = ler('palavras');
  if (!car) return (cache = []);
  const palavras: (PalavraDoHanzi & { n: Nota })[] = pal
    ? Object.values(pal.notas).map((n) => ({
        n, hz: limpar(n.campos.Hanzi), pinyin: limpar(n.campos.Pinyin), tons: limpar(n.campos.Tons),
        pt: limpar(n.campos.Traducao), nivel: n.nivel, classe: limpar(n.campos.Classe),
      }))
    : [];
  const porChar = new Map<string, PalavraDoHanzi[]>();
  for (const p of palavras) {
    if ([...p.hz].length < 2) continue;
    for (const c of new Set(p.hz)) (porChar.get(c) ?? porChar.set(c, []).get(c)!).push(p);
  }
  // Família de cada caractere, com a relação dele com o fonético ou o papel do radical.
  const fon = new Map<string, { familia: Familia; m: Familia['membros'][number] }>();
  for (const f of familiasFonetico()) for (const m of f.membros) fon.set(m.hz, { familia: f, m });
  const rad = new Map<string, { familia: Familia; m: Familia['membros'][number] }>();
  for (const f of familiasRadical()) for (const m of f.membros) rad.set(m.hz, { familia: f, m });
  const vizinhos = (f: Familia, hz: string): Vizinho[] =>
    f.membros.filter((m) => m.hz !== hz).slice(0, MAX_VIZINHOS).map((m) => ({ hz: m.hz, pinyin: m.pinyin, pt: m.pt, nivel: m.nivel }));

  const ordem = (n: Nota) => (n.nivel ?? 9) * 10000 + Number(limpar(n.campos.Frequencia) || 9999);
  cache = Object.entries(car.notas)
    .sort(([, a], [, b]) => ordem(a) - ordem(b))
    .map(([id, n]) => {
      const c = n.campos;
      const hz = limpar(c.Hanzi);
      const ps = (porChar.get(hz) ?? []).sort((a, b) => (a.nivel ?? 9) - (b.nivel ?? 9) || [...a.hz].length - [...b.hz].length);
      const tons = new Map<string, number>();
      for (const p of ps) if (/^\d-\d$/.test(p.tons)) tons.set(p.tons, (tons.get(p.tons) ?? 0) + 1);
      const f = fon.get(hz);
      const r = rad.get(hz);
      return {
        hz, nota: id, pinyin: limpar(c.Pinyin), pt: limpar(c.Traducao), nivel: n.nivel, tipo: limpar(c.Tipo),
        tracos: limpar(c.Tracos), frequencia: limpar(c.Frequencia), decomposicao: limpar(c.Decomposicao),
        radicalTexto: limpar(c.Radical), imagem: c.Imagem?.match(/src="([^"]+)"/)?.[1] ?? '',
        som: c.Audio?.match(/\[sound:([^\]]+)\]/)?.[1] ?? '',
        radical: r ? { familia: r.familia, papel: r.m.extra, vizinhos: vizinhos(r.familia, hz) } : null,
        fonetico: f ? { familia: f.familia, relacao: f.m.extra, valor: f.m.valor, vizinhos: vizinhos(f.familia, hz) } : null,
        palavras: ps.map(({ hz: h, pinyin, tons: t, pt, nivel, classe }) => ({ hz: h, pinyin, tons: t, pt, nivel, classe })),
        tons: [...tons.entries()].sort((a, b) => b[1] - a[1]),
      };
    });
  return cache;
}
