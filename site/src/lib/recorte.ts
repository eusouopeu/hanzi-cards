// Recorte do baralho pela URL, comum a Folhear e Ouvir: ?tons=3-4 (par de tons das palavras) e
// ?tag=fono::工 ou ?tag=radical::氵 (família do fonético ou do radical, pelas etiquetas das notas).
import type { Nota } from './baralhos';

export interface Recorte { tons: string; tag: string }

export function lerRecorte(): Recorte {
  const u = new URLSearchParams(location.search);
  return { tons: u.get('tons') ?? '', tag: u.get('tag') ?? '' };
}

/** Tons da nota no formato do campo ("3-4"; 0 = neutro). */
export const tonsDaNota = (n: Nota) => (n.campos.Tons ?? '').replace(/<[^>]+>/g, '').trim();

export function passa(n: Nota, r: Recorte): boolean {
  if (r.tons && tonsDaNota(n) !== r.tons) return false;
  // Várias etiquetas separadas por vírgula valem como "ou" (família 忄 = radical::忄 ou radical::心).
  if (r.tag && !r.tag.split(',').some((t) => (n.tags ?? []).includes(t))) return false;
  return true;
}

const NOME_TOM = (t: string) => (t === '0' ? 'neutro' : t);

/** Texto do recorte para mostrar na página ("tons 3-4", "família do fonético 工"). */
export function rotuloRecorte(r0: Recorte): string {
  const r = { ...r0, tag: r0.tag.split(',')[0] };
  const partes: string[] = [];
  if (r.tons) partes.push(`tons ${r.tons.split('-').map(NOME_TOM).join('-')}`);
  if (r.tag.startsWith('fono::')) partes.push(`família do fonético ${r.tag.slice(6)}`);
  else if (r.tag.startsWith('radical::')) partes.push(`família do radical ${r.tag.slice(9)}`);
  else if (r.tag) partes.push(`etiqueta ${r.tag}`);
  return partes.join(' · ');
}

/** URL atual sem o recorte, para o botão "Limpar". */
export function semRecorte(): string {
  const u = new URL(location.href);
  u.searchParams.delete('tons');
  u.searchParams.delete('tag');
  return u.pathname + u.search;
}
