// Índice de ligações entre cartões, gerado no build a partir dos JSON dos baralhos.
// Chave: hanzi ou palavra. Valor: onde ele tem cartão (palavra, caractere, componente), com pinyin,
// tradução curta e nível, para a folha que abre no Estudar sem sair da sessão.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Baralho } from '../../lib/baralhos';

type Alvo = [slug: string, nota: string, pinyin: string, traducao: string, nivel: number | null];
export type Ligacoes = Record<string, { p?: Alvo; c?: Alvo; r?: Alvo }>;

const limpar = (s = '') => s.replace(/<[^>]+>|\[sound:[^\]]+\]/g, '').replace(/\s+/g, ' ').trim();
const curta = (s = '') => { const t = limpar(s); return t.length > 60 ? `${t.slice(0, 57)}…` : t; };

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
      const chave = limpar(n.campos[campo]);
      if (!chave) continue;
      const pinyin = limpar(n.campos.Pinyin || n.campos.Nome);
      (mapa[chave] ??= {})[tipo] = [slug, id, pinyin, curta(n.campos.Traducao), n.nivel];
    }
  }
  return new Response(JSON.stringify(mapa), { headers: { 'Content-Type': 'application/json' } });
}
