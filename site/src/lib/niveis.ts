// Níveis HSK escolhidos no seletor. Cada nível liga e desliga sozinho; a escolha vale para
// Praticar, Folhear, Estudar e Baixar e fica só neste navegador.
export const NIVEIS = [1, 2, 3, 4, 5, 6] as const;
const CHAVE = 'xzw:niveis';
const EVENTO = 'xzw:niveis';

export function lerNiveis(): Set<number> {
  try {
    const bruto = JSON.parse(localStorage.getItem(CHAVE) ?? 'null');
    if (Array.isArray(bruto)) {
      const s = new Set(bruto.map(Number).filter((n) => NIVEIS.includes(n as never)));
      if (s.size) return s;
    }
  } catch { /* valor corrompido: volta ao padrão */ }
  return new Set(NIVEIS);
}

export function salvarNiveis(s: Set<number>) {
  if (!s.size) return;
  try { localStorage.setItem(CHAVE, JSON.stringify([...s].sort())); } catch { /* sem armazenamento */ }
  dispatchEvent(new CustomEvent(EVENTO));
}

/** Avisa quando a escolha muda nesta aba (seletor) ou em outra aba do mesmo site. */
export function aoMudarNiveis(fn: (s: Set<number>) => void) {
  addEventListener(EVENTO, () => fn(lerNiveis()));
  addEventListener('storage', (e) => { if (e.key === CHAVE) fn(lerNiveis()); });
}

/** "HSK 1, 3 e 4" ou "HSK 1-6", para nomes de arquivo e textos. */
export function rotuloNiveis(s: Set<number>, sep = '-'): string {
  const l = [...s].sort();
  const seguidos = l.every((n, i) => i === 0 || n === l[i - 1] + 1);
  return seguidos && l.length > 1 ? `${l[0]}${sep}${l[l.length - 1]}` : l.join(sep === '-' ? '_' : ', ');
}
