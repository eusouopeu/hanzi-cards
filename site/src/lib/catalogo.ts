// Como as análises aparecem no site: categoria, ordem, descrição, abas em destaque e a frase de conclusão.
// Os títulos vêm do índice exportado; a descrição daqui substitui o resumo da planilha, que fala da apresentação.
// As conclusões são calculadas das abas no build, para acompanhar a planilha quando ela for regerada.
import { aba, indiceAnalises, num, pct, type Analise, type ItemIndice } from './analises';

export interface ItemCatalogo extends ItemIndice {
  grupo: string;
  descricao: string;
}

/** Categorias do site, na ordem de leitura. Categoria sem análise ainda não aparece. */
const GRUPOS: { nome: string; itens: [string, string][] }[] = [
  {
    nome: 'Tons',
    itens: [['tons', 'Pares de tons das palavras de duas sílabas, mudanças de tom na fala e pares mínimos.']],
  },
  {
    nome: 'Componentes',
    itens: [
      ['radicais-por-nivel', 'Os radicais que mais aparecem em cada nível e quanto cobrem.'],
      ['radicais-consistencia', 'Consistência do radical como pista de significado.'],
      ['grade-fonetica', 'Matrizes de componente fonético por radical.'],
      ['colunas-radicais', 'Colunas de caracteres que compartilham o som e mudam o sentido.'],
      ['fonetico-regularidade', 'Quanto o componente fonético acerta o som, família por família.'],
      ['radicais-familias', 'Cada família de radical: caracteres por nível, papel do radical e palavras.'],
    ],
  },
  {
    nome: 'Caracteres',
    itens: [
      ['tipos-de-caracteres', 'Pictogramas, ideogramas e fono-semânticos em cada nível, com totais de palavras e caracteres.'],
      ['conexoes', 'Os caracteres com mais conexões no vocabulário do HSK 1-6.'],
    ],
  },
  {
    nome: 'Palavras',
    itens: [
      ['silabas-e-familias', 'Quantas sílabas têm as palavras e quais caracteres formam famílias.'],
      ['afixos', 'Palavras formadas com cinco afixos produtivos.'],
    ],
  },
  { nome: 'Gramática', itens: [] },
];

/** Análises listadas no site, na ordem de leitura. As que não estão em GRUPOS ficam fora do catálogo. */
export function catalogo(): ItemCatalogo[] {
  const indice = new Map(indiceAnalises().map((a) => [a.slug, a]));
  return GRUPOS.flatMap((g) => g.itens.flatMap(([slug, descricao]) => {
    const a = indice.get(slug);
    return a ? [{ ...a, grupo: g.nome, descricao }] : [];
  }));
}

export function gruposDoCatalogo(): { nome: string; itens: ItemCatalogo[] }[] {
  const itens = catalogo();
  return GRUPOS.map((g) => ({ nome: g.nome, itens: itens.filter((i) => i.grupo === g.nome) })).filter((g) => g.itens.length);
}

/**
 * Abas em destaque em cada análise; as outras vão para "Dados completos", fechado.
 * Sem entrada, só a primeira aba fica em destaque.
 */
const PRINCIPAIS: Record<string, string[]> = {
  afixos: ['Resumo', 'Palavras'],
  'fonetico-regularidade': ['Resumo', 'Famílias'],
  'radicais-familias': ['Resumo', 'Famílias'],
  tons: ['Resumo', 'Pares mínimos'],
  'colunas-radicais': ['Colunas'],
  conexoes: ['Matriz'],
  'grade-fonetica': ['Grades', 'Grades com lacunas', 'HSK 1-4 e som'],
  'radicais-consistencia': ['Resumo'],
  'radicais-por-nivel': ['Resumo'],
  'silabas-e-familias': ['Resumo'],
  'tipos-de-caracteres': ['Resumo'],
};
export const abasPrincipais = (a: Analise) => PRINCIPAIS[a.slug] ?? [a.abas[0]?.nome];

/** Colunas pintadas como mapa de calor, por aba (índices de coluna). */
const CALOR: Record<string, Record<string, number[]>> = {
  conexoes: { Matriz: [1, 2, 3, 4, 5, 6] },
};
export const colunasCalor = (slug: string, nome: string) => CALOR[slug]?.[nome] ?? [];

const n = (c: unknown) => (typeof c === 'number' ? c : 0);
const t = (c: unknown) => (c === null || c === undefined ? '' : String(c));

/** Uma frase com a resposta da aba principal, calculada dos dados. */
export function conclusao(a: Analise): string | null {
  try {
    switch (a.slug) {
      case 'tipos-de-caracteres': {
        const l = aba(a, 'Resumo').linhas;
        // Só os caracteres novos de cada nível (seção 1b); no HSK 1, novo e acumulado coincidem.
        const novos = l.filter((x) => /^HSK \d$/.test(t(x[0])));
        const h1 = novos[0];
        const h6 = novos[novos.length - 1];
        return `Entre os caracteres novos, os fono-semânticos passam de ${pct(n(h1[6]))} no HSK 1 para ${pct(n(h6[6]))} no HSK 6.`;
      }
      case 'radicais-por-nivel': {
        const l = aba(a, 'Resumo').linhas.find((x) => /^HSK 1[-–]6$/.test(t(x[0])));
        if (!l) return null;
        return `${t(l[2])} é o radical mais comum do HSK 1-6: ${pct(n(l[3]))} dos ${num(n(l[1]))} caracteres. Os dez primeiros cobrem ${pct(n(l[22]))}.`;
      }
      case 'silabas-e-familias': {
        const l = aba(a, 'Resumo').linhas;
        const h1 = l.find((x) => x[0] === 'HSK 1');
        const h6 = l.find((x) => x[0] === 'HSK 6');
        if (!h1 || !h6) return null;
        return `No HSK 1, ${pct(n(h1[1]))} das palavras têm uma sílaba; no HSK 6, ${pct(n(h6[2]))} têm duas.`;
      }
      case 'radicais-consistencia': {
        const f = aba(a, 'Resumo').linhas.slice(1).filter((x) => typeof x[2] === 'number');
        const metade = f.filter((x) => n(x[9]) > 0.5).length;
        return `Em ${num(metade)} das ${num(f.length)} famílias, o radical aponta o sentido de mais da metade dos caracteres, contando outras origens e sentidos derivados.`;
      }
      case 'conexoes': {
        const l = aba(a, 'Matriz').linhas.slice(1).sort((x, y) => n(y[7]) - n(x[7]))[0];
        return `${t(l[0])} é o caractere que mais forma palavras: ${num(n(l[7]))} no HSK 1-6, ${num(n(l[6]))} delas no HSK 6.`;
      }
      case 'afixos': {
        const l = aba(a, 'Resumo').linhas.slice(1).filter((x) => /2\.0/.test(t(x[1]))).sort((x, y) => n(y[4]) - n(x[4]))[0];
        if (!l) return null;
        return `No HSK 2.0, ${t(l[0])} é o que mais funciona como afixo: ${num(n(l[3]))} de ${num(n(l[2]))} palavras (${pct(n(l[4]))}).`;
      }
      case 'grade-fonetica': {
        const g = aba(a, 'Grades').linhas.slice(1);
        const melhor = g.reduce((m, x) => (n(x[19]) > n(m[19]) ? x : m), g[0]);
        return `Na grade mais completa (${t(melhor[1])}), ${num(n(melhor[19]))} das 16 casas são caracteres do HSK 1-6.`;
      }
      case 'fonetico-regularidade': {
        const l = aba(a, 'Resumo').linhas.find((x) => x[0] === 'HSK 1-6');
        if (!l) return null;
        return `O fonético dá a sílaba exata em ${pct(n(l[3]))} dos ${num(n(l[1]))} caracteres com fonético; pelo menos a rima, em ${pct(n(l[4]))}.`;
      }
      case 'tons': {
        const m = aba(a, 'Matriz').linhas.slice(2, 6);
        const cols = ['1', '2', '3', '4', 'neutro'];
        let melhor = ['', 0] as [string, number];
        for (const x of m) x.slice(1).forEach((v, j) => { if (n(v) > melhor[1]) melhor = [`${t(x[0])}-${cols[j]}`, n(v)]; });
        const l = aba(a, 'Resumo').linhas.find((x) => x[0] === 'HSK 1-6');
        return `${melhor[0]} é o par de tons mais comum: ${num(melhor[1])} das ${num(n(l?.[2]))} palavras de duas sílabas do HSK 1-6.`;
      }
      case 'radicais-familias': {
        const l = aba(a, 'Resumo').linhas.find((x) => x[0] === 'HSK 1-6');
        if (!l) return null;
        return `O radical faz parte da ideia em ${pct(n(l[4]))} dos caracteres; em ${pct(n(l[5]))}, só serve para achar o caractere no dicionário.`;
      }
      default:
        return null;
    }
  } catch {
    return null;
  }
}
