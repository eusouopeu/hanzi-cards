// Famílias de fonético e de radical para as páginas /fonetico/ e /radicais/, lidas no build das análises
// fonetico-regularidade (script 13) e radicais-familias (script 15). O sentido de cada hanzi vem do dicionário
// do site (baralhos e curadoria das grades); nenhum número é calculado aqui além de contagens e ordem.
import { aba, lerAnalise } from './analises';
import { dicionario } from './dicionario';

const t = (c: unknown) => (c === null || c === undefined ? '' : String(c));
const n = (c: unknown) => (typeof c === 'number' ? c : 0);

export interface Membro { hz: string; nivel: number; pinyin: string; pt: string; extra: string; valor: number }
export interface Familia {
  chave: string; pinyin: string; pt: string; total: number; primeiro: number; membros: Membro[];
  /** Fonético: mesma sílaba e tom, mesma sílaba, pelo menos rima. Radical: dá o sentido, só classificação. */
  taxas: number[];
  classe: string;
  porNivel: number[];
  palavras: number;
  /** Etiquetas dos baralhos que cobrem a família (radical::忄,radical::心). */
  tag: string;
}

const sentido = (hz: string) => dicionario().get(hz)?.pt ?? '';
const RELACAO = ['rima diferente', 'mesma rima', 'mesma sílaba', 'mesma sílaba e tom'];

let fon: Familia[] | null = null;
export function familiasFonetico(): Familia[] {
  if (fon) return fon;
  const a = lerAnalise('fonetico-regularidade');
  const membros = new Map<string, Membro[]>();
  for (const l of aba(a, 'Caracteres').linhas.slice(1)) {
    const f = t(l[3]);
    if (!membros.has(f)) membros.set(f, []);
    membros.get(f)!.push({ hz: t(l[0]), nivel: n(l[1]), pinyin: t(l[2]), pt: sentido(t(l[0])), extra: RELACAO[n(l[6])], valor: n(l[6]) });
  }
  fon = aba(a, 'Famílias').linhas.slice(1).filter((l) => t(l[0])).map((l) => {
    const ms = membros.get(t(l[0])) ?? [];
    return {
      chave: t(l[0]), pinyin: t(l[1]), pt: sentido(t(l[0])), total: n(l[2]), primeiro: n(l[3]), membros: ms,
      taxas: [n(l[4]), n(l[5]), n(l[6])], classe: t(l[7]),
      porNivel: [1, 2, 3, 4, 5, 6].map((k) => ms.filter((m) => m.nivel === k).length), palavras: 0,
      tag: `fono::${t(l[0])}`,
    };
  });
  return fon;
}

let rad: Familia[] | null = null;
export function familiasRadical(): Familia[] {
  if (rad) return rad;
  const a = lerAnalise('radicais-familias');
  const membros = new Map<string, Membro[]>();
  const formas = new Map<string, Set<string>>();
  for (const l of aba(a, 'Caracteres').linhas.slice(1)) {
    const f = t(l[4]);
    if (!membros.has(f)) { membros.set(f, []); formas.set(f, new Set()); }
    membros.get(f)!.push({ hz: t(l[0]), nivel: n(l[1]), pinyin: t(l[2]), pt: sentido(t(l[0])), extra: t(l[5]), valor: n(l[6]) });
    formas.get(f)!.add(t(l[3]));
  }
  rad = aba(a, 'Famílias').linhas.slice(1).filter((l) => t(l[0])).map((l) => ({
    chave: t(l[0]), pinyin: t(l[1]), pt: sentido(t(l[0])), total: n(l[2]), primeiro: n(l[9]), membros: membros.get(t(l[0])) ?? [],
    taxas: [n(l[10]), n(l[11])], classe: '',
    porNivel: [3, 4, 5, 6, 7, 8].map((k) => n(l[k])), palavras: n(l[12]),
    tag: [...(formas.get(t(l[0])) ?? [t(l[0])])].map((x) => `radical::${x}`).join(','),
  }));
  return rad;
}

/** Classes do fonético na ordem de leitura, com a explicação curta. */
export const CLASSES_FONETICO: [string, string][] = [
  ['Confiável', 'Metade ou mais dos caracteres têm a mesma sílaba do fonético.'],
  ['Só rima', 'A sílaba muda, mas metade ou mais rimam com o fonético.'],
  ['Enganoso', 'Menos da metade rima: não conte com o som.'],
];
