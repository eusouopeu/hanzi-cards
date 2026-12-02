// Como as análises aparecem no site: grupo, ordem e descrição para o leitor.
// Os títulos vêm do índice exportado; a descrição daqui substitui o resumo da planilha, que fala da apresentação.
import { indiceAnalises, type ItemIndice } from './analises';

export interface ItemCatalogo extends ItemIndice {
  grupo: string;
  descricao: string;
}

const GRUPOS: { nome: string; itens: [string, string][] }[] = [
  {
    nome: 'Caracteres',
    itens: [
      ['tipos-de-caracteres', '象形, 指事/会意 e 形声 em cada nível, com totais de palavras e caracteres.'],
      ['radicais-por-nivel', 'Os radicais que mais aparecem em cada nível e quanto cobrem.'],
      ['grade-fonetica', 'Matrizes de componente fonético por radical.'],
      ['colunas-radicais', 'Colunas de caracteres que compartilham o som e mudam o sentido.'],
      ['radicais-consistencia', 'Consistência do radical como pista de significado.'],
    ],
  },
  {
    nome: 'Palavras',
    itens: [
      ['silabas-e-familias', 'Quantas sílabas têm as palavras e quais caracteres formam famílias.'],
      ['conexoes', 'Os caracteres com mais conexões no vocabulário do HSK 1-6.'],
      ['afixos', 'Palavras formadas com cinco afixos produtivos.'],
    ],
  },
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
  return GRUPOS.map((g) => ({ nome: g.nome, itens: itens.filter((i) => i.grupo === g.nome) }));
}
