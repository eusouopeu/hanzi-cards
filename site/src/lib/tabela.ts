// Leitura das colunas e HTML das células das tabelas de análise. Sem Node: roda no build (abas pequenas)
// e no navegador (abas grandes, buscadas em JSON), para as duas saírem iguais.
import { formatar, pct, type Celula } from './analises-formato';

export type Tipo = 'nivel' | 'bool' | 'pct' | 'num' | 'hz' | 'longo' | 'texto';

export interface Coluna {
  rotulo: string;
  tipo: Tipo;
  /** Nível: valor que quer dizer "fora do HSK" (0 ou 7) e o que o 7 quer dizer no HSK 3.0 ("7–9"). */
  fora?: number;
  sete?: string;
  /** Hanzi: em coluna de radical, o link prefere o cartão do componente. */
  radical?: boolean;
  /** Mapa de calor: escala da coluna (máximo do bloco). */
  calor?: number;
}

const CJK = '[⺀-⿟㐀-䶿一-鿿豈-﫿]';
const SO_HANZI = new RegExp(`^${CJK}+( ${CJK}+)*$`);
const vazia = (c: Celula) => c === null || c === '';

/** Rótulo sem a legenda de código, que a célula passa a mostrar sozinha ("Nível HSK (7 = fora)" → "Nível HSK"). */
const limparRotulo = (s: string) => s.replace(/\s*\((0|7) = [^)]*\)/, '').trim();

export function lerColunas(cab: Celula[], linhas: Celula[][], fmts: (string | null)[][] = [], calor: number[] = []): Coluna[] {
  return cab.map((c, j) => {
    const bruto = formatar(c);
    const col: Coluna = { rotulo: limparRotulo(bruto), tipo: 'texto' };
    const vals = linhas.map((l) => l[j]).filter((v) => !vazia(v));
    const nums = vals.filter((v): v is number => typeof v === 'number');
    const strs = vals.filter((v): v is string => typeof v === 'string');
    const tudoNum = vals.length > 0 && nums.length === vals.length;

    if (calor.includes(j) && tudoNum) {
      col.tipo = 'num';
      col.calor = Math.max(1, ...nums);
    } else if (/n[ií]vel/i.test(bruto) && tudoNum && nums.every((v) => Number.isInteger(v) && v >= 0 && v <= 7)) {
      col.tipo = 'nivel';
      if (/7 = 7/.test(bruto)) col.sete = '7–9';
      else col.fora = /0 = fora/.test(bruto) ? 0 : 7;
    } else if (vals.length && strs.length === vals.length && strs.every((v) => v === 'sim' || v === 'não')) {
      col.tipo = 'bool';
    } else if (/^(Tem |Tons válidos)/.test(bruto) && tudoNum && nums.every((v) => v === 0 || v === 1)) {
      col.tipo = 'bool';
    } else if (tudoNum && (fmts.some((f) => f?.[j]?.startsWith('pct')) || (/%/.test(bruto) && nums.every((v) => v >= 0 && v <= 1)))) {
      col.tipo = 'pct';
    } else if (tudoNum) {
      col.tipo = 'num';
    } else if (strs.length && strs.filter((v) => SO_HANZI.test(v) && v.length <= 12).length >= strs.length * 0.8) {
      col.tipo = 'hz';
      col.radical = /radical|fam[ií]lia|sem[aâ]ntico|fon[ée]tico/i.test(bruto);
    } else if (strs.length && strs.reduce((t, v) => t + v.length, 0) / strs.length > 28) {
      col.tipo = 'longo';
    }
    return col;
  });
}

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** Atributos e conteúdo de uma célula: <td{attrs}>{html}</td>. */
export function celula(c: Celula, col: Coluna, fmt?: string | null): { attrs: string; html: string } {
  const rot = ` data-rotulo="${esc(col.rotulo)}"`;
  const ord = vazia(c) ? '' : ` data-v="${esc(String(c))}"`;
  if (vazia(c)) return { attrs: `${rot} class="vazio"`, html: '<span aria-label="vazio">–</span>' };

  switch (col.tipo) {
    case 'nivel': {
      const v = c as number;
      if (col.sete && v === 7) return { attrs: `${rot}${ord} data-nivel="7"`, html: `<span class="selo nv">HSK 7–9</span>` };
      if (col.fora === v || v === 0) return { attrs: `${rot}${ord} data-nivel="0"`, html: `<span class="selo nv fora">fora</span>` };
      return { attrs: `${rot}${ord} data-nivel="${v}"`, html: `<span class="selo nv">HSK ${v}</span>` };
    }
    case 'bool': {
      const sim = c === 'sim' || c === 1;
      return { attrs: `${rot} data-v="${sim ? 1 : 0}" class="b"`, html: sim ? '<span aria-label="sim">✓</span>' : '<span aria-label="não" class="sub">–</span>' };
    }
    case 'pct': {
      const v = c as number;
      const p = Math.max(0, Math.min(1, v));
      return { attrs: `${rot}${ord} class="n barra" style="--p:${p.toFixed(4)}"`, html: esc(fmt ? formatar(v, fmt) : pct(v)) };
    }
    case 'num': {
      if (col.calor !== undefined && typeof c === 'number') {
        const x = Math.round((c / col.calor) * 100);
        const t = x > 70 ? ' data-t="alto"' : x > 50 ? ' data-t="medio"' : '';
        return { attrs: `${rot}${ord} class="n calor" style="--x:${x}%"${t}`, html: esc(formatar(c, fmt)) };
      }
      return { attrs: `${rot}${ord} class="n"`, html: esc(formatar(c, fmt)) };
    }
    case 'hz':
      return {
        attrs: `${rot}${ord} class="c"`,
        html: `<span class="hz" lang="zh-Hans"${col.radical ? ' data-pref="r"' : ''}>${esc(String(c))}</span>`,
      };
    case 'longo': {
      const s = String(c);
      return { attrs: `${rot}${ord}`, html: `<span class="longo" title="${esc(s)}">${esc(s)}</span>` };
    }
    default:
      return { attrs: `${rot}${ord}${typeof c === 'number' ? ' class="n"' : ''}`, html: esc(formatar(c, fmt)) };
  }
}

/** Linha de total: fica em negrito, no fim, e não sai na ordenação nem no filtro. */
export const ehTotal = (l: Celula[]) => typeof l[0] === 'string' && /^(Total|HSK 1[-–]6$|Palavras distintas)/.test(l[0]);

/** Quantas colunas o cartão do celular mostra antes de "mais": a chave e as três seguintes. */
export const VISIVEIS_NO_CARTAO = 4;

/** Títulos longos que quebram em duas linhas quando a tabela não cabe: "Picto / gramas", "Fono- / semânticos". */
const QUEBRAS: Record<string, string> = {
  Pictogramas: '<span class="rot">Picto<wbr>gramas</span>',
  Ideogramas: '<span class="rot">Ideo<wbr>gramas</span>',
  'Fono-semânticos': '<span class="rot">Fono-<wbr>semânticos</span>',
};

export function cabecalhoHtml(cols: Coluna[]): string {
  return cols.map((c, j) => {
    const n = c.tipo === 'pct' ? ' class="n c"' : c.tipo === 'hz' ? ' class="c"' : c.tipo === 'num' ? ' class="n"' : '';
    const q = QUEBRAS[c.rotulo];
    const cls = q ? (n ? n.replace('class="', 'class="quebra ') : ' class="quebra"') : n;
    return `<th scope="col"${cls} aria-sort="none"><button type="button" class="ordenar" data-col="${j}">${q ?? esc(c.rotulo)}<span class="seta" aria-hidden="true"></span></button></th>`;
  }).join('');
}

export function linhaHtml(l: Celula[], cols: Coluna[], fmts: (string | null)[] = [], colNivel = -1): string {
  const total = ehTotal(l);
  const extras = cols.length > VISIVEIS_NO_CARTAO;
  const nivel = colNivel >= 0 && typeof l[colNivel] === 'number' ? ` data-nivel-linha="${l[colNivel]}"` : '';
  const tds = cols.map((col, j) => {
    const { attrs, html } = celula(l[j] ?? null, col, fmts[j]);
    const extra = j >= VISIVEIS_NO_CARTAO ? ' data-extra' : '';
    const botao = j === 0 && extras && !total
      ? '<button type="button" class="expandir" aria-expanded="false" aria-label="Mostrar todas as colunas"></button>'
      : '';
    return `<td${attrs}${extra}>${html}${botao}</td>`;
  }).join('');
  return `<tr${total ? ' class="total"' : ''}${nivel}>${tds}</tr>`;
}

/** Primeira coluna de nível do HSK 2.0 (não a do 3.0), usada no filtro por nível. */
export const colunaNivel = (cols: Coluna[]) => cols.findIndex((c) => c.tipo === 'nivel' && !c.sete);

/** Tabela vira cartões no celular quando tem colunas demais para a largura e não é mapa de calor. */
export const viraCartao = (cols: Coluna[]) => cols.length >= 4 && !cols.some((c) => c.calor !== undefined);
