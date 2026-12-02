// Formatação pt-BR das células das análises; sem Node, usada no build e no navegador.
export type Celula = string | number | boolean | null;

/** Valor de célula como texto pt-BR: milhar com ponto, decimal com vírgula; 'pct:N' e 'dec:N' vêm da planilha. */
export function formatar(v: Celula, fmt?: string | null): string {
  if (v === null || v === undefined) return '';
  if (typeof v !== 'number') return String(v);
  if (fmt) {
    const [tipo, n] = fmt.split(':');
    const casas = Number(n) || 0;
    if (tipo === 'pct') return pct(v, casas);
    return v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });
  }
  return v.toLocaleString('pt-BR', { maximumFractionDigits: Number.isInteger(v) ? 0 : 2 });
}

export const pct = (v: number, casas = 1) =>
  v.toLocaleString('pt-BR', { style: 'percent', minimumFractionDigits: casas, maximumFractionDigits: casas });

export const num = (v: number) => v.toLocaleString('pt-BR');

/** Linha que só tem texto na primeira célula: título de uma seção dentro da aba (ex.: "1 Tipos de hanzi"). */
export const ehTitulo = (l: Celula[]) =>
  typeof l[0] === 'string' && l.length > 1 && l.slice(1).every((c) => c === null || c === '') && /^\d+[a-z]?\s/.test(l[0]);

export const ehVazia = (l: Celula[]) => l.every((c) => c === null || c === '');
