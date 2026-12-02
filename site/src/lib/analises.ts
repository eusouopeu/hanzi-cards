// Tipos dos JSON gerados por scripts/01_exportar_analises.py, leitura no build e formatação pt-BR.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

/** Repositório do hub: único lugar de onde as páginas de análise montam links do GitHub. */
export const REPO = 'eusouopeu/hanzi-cards';
export const urlGithub = (caminho: string) => `https://github.com/${REPO}/blob/main/${caminho}`;
export const urlDownload = (caminho: string) => `https://github.com/${REPO}/raw/main/${caminho}`;

import type { Celula } from './analises-formato';
export type { Celula } from './analises-formato';

export interface Aba {
  nome: string;
  linhas: Celula[][];
  formatos?: (string | null)[][];
}

export interface Analise {
  slug: string;
  titulo: string;
  resumo: string;
  leia_me: string[];
  abas: Aba[];
  origem: { planilha: string; planilha_sha256: string; script: string; script_sha256: string; gerado_em: string };
}

export interface ItemIndice {
  slug: string;
  titulo: string;
  resumo: string;
  planilha: string;
  abas: { nome: string; linhas: number }[];
}

/** Abas com mais linhas que isto não vão inteiras no HTML: a página busca o JSON e pagina. */
export const LIMITE_INLINE = 400;

const pasta = () => resolve(process.cwd(), 'public/dados-analises');

export function indiceAnalises(): ItemIndice[] {
  return JSON.parse(readFileSync(resolve(pasta(), 'index.json'), 'utf-8')).analises;
}

export function lerAnalise(slug: string): Analise {
  return JSON.parse(readFileSync(resolve(pasta(), `${slug}.json`), 'utf-8'));
}

export function aba(a: Analise, nome: string): Aba {
  const x = a.abas.find((b) => b.nome === nome);
  if (!x) throw new Error(`Aba "${nome}" ausente em ${a.slug}`);
  return x;
}

export { formatar, pct, num, ehTitulo, ehVazia } from './analises-formato';
