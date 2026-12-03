// Tipos dos JSON gerados por scripts/02_exportar_baralhos.py e leitura do índice no build.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

export type TipoNota = 'radical' | 'caractere' | 'palavra' | 'gramatica' | 'fonetico' | 'grade';

export interface Nota {
  tipo: TipoNota;
  campos: Record<string, string>;
  tags: string[];
  nivel: number | null;
}

export interface Cartao {
  id: string;
  nota: string;
  cartao: string;
  ord: number;
  sub: string;
  due: number;
}

export interface Baralho {
  nome: string;
  slug: string;
  notas: Record<string, Nota>;
  cartoes: Cartao[];
  fontes: { arquivo: string; sha256: string }[];
  origem: { script: string; script_sha256: string; gerado_em: string };
}

export interface ResumoBaralho {
  nome: string;
  slug: string;
  notas: number;
  cartoes: number;
  subbaralhos: { nome: string; cartoes: number }[];
  niveis: Record<string, number>;
}

/** Índice dos baralhos, lido no build. Sem o exportador rodado, o build para com aviso. */
export function indiceBaralhos(): ResumoBaralho[] {
  const caminho = resolve(process.cwd(), 'public/dados/baralhos/index.json');
  if (!existsSync(caminho)) {
    throw new Error('Falta public/dados/baralhos/index.json: rode "pnpm dados" antes do build.');
  }
  return (JSON.parse(readFileSync(caminho, 'utf-8')) as { baralhos: ResumoBaralho[] }).baralhos;
}

function lerBaralho(slug: string): Baralho {
  return JSON.parse(readFileSync(resolve(process.cwd(), `public/dados/baralhos/${slug}.json`), 'utf-8'));
}

const limpar = (s = '') => s.replace(/<[^>]+>|\[sound:[^\]]+\]/g, '').trim();

/**
 * O que a amostra do card em Praticar mostra de cada baralho: em Caracteres, só caracteres compostos
 * (decomposição em partes conhecidas, sem pictograma nem ideograma simples); em Palavras, só palavras de
 * dois caracteres; nos outros, qualquer nota de até dois caracteres.
 */
function serveDeAmostra(slug: string, hanzi: string, k: Record<string, string>): boolean {
  const n = [...hanzi].length;
  if (slug === 'caracteres') return n === 1 && /\+/.test(k.Decomposicao ?? '') && !/？/.test(k.Decomposicao ?? '') && !/pictograma|simples/.test(k.Tipo ?? '');
  if (slug === 'palavras') return n === 2;
  return n >= 1 && n <= 2;
}

/** Os primeiros cartões do baralho, na ordem planejada, para a amostra do card em Praticar. */
export function amostra(slug: string, quantos = 3): { hanzi: string; pinyin: string }[] {
  const b = lerBaralho(slug);
  const vistas = new Set<string>();
  const out: { hanzi: string; pinyin: string }[] = [];
  for (const c of [...b.cartoes].sort((x, y) => x.due - y.due)) {
    if (vistas.has(c.nota)) continue;
    vistas.add(c.nota);
    const k = b.notas[c.nota].campos;
    const hanzi = limpar(k.Hanzi || k.Radical || k.Chave || '');
    if (!hanzi || !serveDeAmostra(slug, hanzi, k)) continue;
    out.push({ hanzi, pinyin: limpar(k.Pinyin || k.Nome).split(/[,，]/)[0] });
    if (out.length === quantos) break;
  }
  return out;
}

/** Notas por nível HSK, para as contagens da página Baixar. */
export function notasPorNivel(slug: string): Record<string, number> {
  const out: Record<string, number> = {};
  for (const n of Object.values(lerBaralho(slug).notas)) {
    const k = String(n.nivel ?? 0);
    out[k] = (out[k] ?? 0) + 1;
  }
  return out;
}

/** "2 汉字 · Caracteres" -> { zh: "汉字", pt: "Caracteres" } */
export function partesNome(nome: string): { zh: string; pt: string } {
  const [, resto] = nome.split(/^\d+ /);
  const [zh, pt] = (resto ?? nome).split(' · ');
  return { zh, pt: pt ?? '' };
}

export interface Leva {
  tag: string;
  nome: string;
  publicado_em: string;
  url: string;
  arquivos: { nome: string; bytes: number; url: string }[];
}

/** Levas publicadas como Release (scripts/03_baixar_release.py). Sem o arquivo, lista vazia. */
export function levasPublicadas(): { repo: string; levas: Leva[] } {
  const caminho = resolve(process.cwd(), 'public/dados/releases.json');
  if (!existsSync(caminho)) return { repo: 'eusouopeu/hanzi-cards', levas: [] };
  return JSON.parse(readFileSync(caminho, 'utf-8'));
}
