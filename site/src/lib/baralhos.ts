// Tipos dos JSON gerados por scripts/02_exportar_baralhos.py e leitura do índice no build.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

export type TipoNota = 'radical' | 'caractere' | 'palavra' | 'gramatica';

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
  if (!existsSync(caminho)) return { repo: 'eusouopeu/estudos-china-mandarim', levas: [] };
  return JSON.parse(readFileSync(caminho, 'utf-8'));
}
