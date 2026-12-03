// Índice da busca do site, gerado no build: um item por nota dos baralhos e um por análise.
// O navegador só baixa este arquivo quando a busca abre.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Baralho } from '../../lib/baralhos';
import { catalogo } from '../../lib/catalogo';

/** [slug do baralho, id da nota, hanzi, pinyin, tradução, nível] */
type ItemNota = [string, string, string, string, string, number | null];
/** [título, caminho, categoria, descrição] */
type ItemAnalise = [string, string, string, string];
export interface IndiceBusca { notas: ItemNota[]; analises: ItemAnalise[] }

const limpar = (s = '') => s.replace(/<[^>]+>|\[sound:[^\]]+\]/g, ' ').replace(/\s+/g, ' ').trim();
const semCloze = (s = '') => s.replace(/\{\{c\d+::(.*?)(?:::[^}]*)?\}\}/g, '$1');
const curta = (s: string) => (s.length > 80 ? `${s.slice(0, 77)}…` : s);

export function GET() {
  const pasta = resolve(process.cwd(), 'public/dados/baralhos');
  const notas: ItemNota[] = [];
  for (const slug of ['palavras', 'caracteres', 'componentes', 'gramatica']) {
    const arq = resolve(pasta, `${slug}.json`);
    if (!existsSync(arq)) continue;
    const b = JSON.parse(readFileSync(arq, 'utf-8')) as Baralho;
    for (const [id, n] of Object.entries(b.notas)) {
      const c = n.campos;
      const hanzi = limpar(semCloze(c.Hanzi || c.Radical || c.Fonetico || c.Texto));
      if (!hanzi) continue;
      notas.push([slug, id, hanzi, limpar(c.Pinyin || c.Nome), curta(limpar(c.Traducao)), n.nivel]);
    }
  }
  const analises: ItemAnalise[] = catalogo().map((a) => [a.titulo, `/analises/${a.slug}/`, a.grupo, a.descricao]);
  const corpo: IndiceBusca = { notas, analises };
  return new Response(JSON.stringify(corpo), { headers: { 'Content-Type': 'application/json' } });
}
