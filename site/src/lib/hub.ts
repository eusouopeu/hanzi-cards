// Leitura, no build, de arquivos do hub fora de site/. Nada aqui roda no navegador.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

// O build roda dentro de site/ (local e no Actions); a raiz do hub é a pasta acima.
export const RAIZ_HUB = resolve(process.cwd(), '..');

export interface Fonte {
  id: string;
  arquivo: string;
  url: string;
  descricao: string;
  licenca: string;
  sha256: string;
  baixado_em: string;
  bytes: number;
}

export function fontesBrutas(): Fonte[] {
  const caminho = resolve(RAIZ_HUB, '_dados/brutos/MANIFESTO.json');
  const manifesto = JSON.parse(readFileSync(caminho, 'utf-8')) as Record<string, Fonte>;
  return Object.values(manifesto).sort((a, b) => a.id.localeCompare(b.id));
}

const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];

/** "2026-11-30" para "30 de novembro de 2026". */
export function dataPorExtenso(iso: string): string {
  const [ano, mes, dia] = iso.split('-').map(Number);
  return `${dia === 1 ? '1º' : dia} de ${MESES[mes - 1]} de ${ano}`;
}
