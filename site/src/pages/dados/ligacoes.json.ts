// Índice de ligações entre cartões, gerado no build a partir dos JSON dos baralhos.
// Chave: hanzi ou palavra. Valor: onde ele tem cartão (palavra, caractere, componente), com o que a ficha
// do hanzi mostra (pinyin, tradução, nível, tipo, áudio e partes). "x": caractere ou componente sem cartão,
// com pinyin e sentido da curadoria das grades fonéticas.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Baralho } from '../../lib/baralhos';
import { curadoriaGrades } from '../../lib/dicionario';

export type Alvo = [slug: string, nota: string, pinyin: string, traducao: string, nivel: number | null, tipo: string, som: string, partes: string];
export type Ligacoes = Record<string, { p?: Alvo; c?: Alvo; r?: Alvo; x?: [pinyin: string, pt: string] }>;

const limpar = (s = '') => s.replace(/<[^>]+>|\[sound:[^\]]+\]/g, '').replace(/\s+/g, ' ').trim();
const curta = (s = '') => { const t = limpar(s); return t.length > 60 ? `${t.slice(0, 57)}…` : t; };
const maiuscula = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const CJK = /[⺀-⿟㐀-䶿一-鿿]/u;

function tipoDe(slug: string, c: Record<string, string>): string {
  if (slug === 'componentes') return 'Componente';
  if (slug === 'caracteres') return maiuscula(limpar(c.Tipo).replace(/\s*\(.*\)$/, '').replace(/^fonossemântico/, 'fono-semântico'));
  return maiuscula(limpar(c.Classe));
}

export function GET() {
  const mapa: Ligacoes = {};
  const pasta = resolve(process.cwd(), 'public/dados/baralhos');
  const fontes: [string, 'p' | 'c' | 'r', string][] = [
    ['palavras', 'p', 'Hanzi'],
    ['caracteres', 'c', 'Hanzi'],
    ['componentes', 'r', 'Radical'],
  ];
  for (const [slug, tipo, campo] of fontes) {
    const arq = resolve(pasta, `${slug}.json`);
    if (!existsSync(arq)) continue;
    const b = JSON.parse(readFileSync(arq, 'utf-8')) as Baralho;
    for (const [id, n] of Object.entries(b.notas)) {
      const c = n.campos;
      const chave = limpar(c[campo]);
      if (!chave) continue;
      const pinyin = limpar(c.Pinyin || c.Nome);
      const som = (c.Audio ?? '').match(/\[sound:([^\]]+)\]/)?.[1] ?? '';
      // Partes do caractere: o radical e as peças da decomposição, para "Aparece em" dos componentes.
      const partes = tipo === 'c'
        ? [...new Set([...(limpar(c.Radical).charAt(0)), ...limpar(c.Decomposicao)].filter((x) => CJK.test(x)))].join('')
        : '';
      (mapa[chave] ??= {})[tipo] = [slug, id, pinyin, curta(c.Traducao), n.nivel, tipoDe(slug, c), som, partes];
    }
  }
  for (const [hz, v] of curadoriaGrades()) if (!mapa[hz]) mapa[hz] = { x: v };
  return new Response(JSON.stringify(mapa), { headers: { 'Content-Type': 'application/json' } });
}
