# Flashcards (Anki)

Baralhos para **estudar chinês** (HSK 1-6), não sobre a apresentação. Usam os dados de `_dados/brutos/` e de `analises/planilhas/` para decidir conteúdo, detalhamento e ordem.

Situação: plano aprovado em estrutura; geração pendente das decisões no fim deste arquivo.

## Baralhos

```
学中文
├── 1 偏旁 · Componentes      radicais de sentido; radicais que se confundem; componentes fonéticos; grades fonético × semântico
├── 2 汉字 · Caracteres       2.633
│   ├── 部首 · Por radical         um sub-baralho por radical
│   └── 声旁 · Por fonético        um sub-baralho por componente fonético
├── 3 词汇 · Palavras         5.000, um sub-baralho por classe gramatical (numeral, pronome, medida, partícula, verbo, substantivo…)
├── 4 规律 · Padrões          famílias de palavras; afixos (性 化 主义 可 反 有 家 非); opostos; compostos transparentes (斑马, 河马…)
└── 5 语法 · Gramática        cloze, um sub-baralho por função (comparação, explicação…); nível nas etiquetas
```

O antigo baralho de tons foi retirado por decisão do estudante (2 de dezembro de 2026); a combinação de tons continua como campo da nota Palavra.

## Etiquetas

Etiquetas hierárquicas do Anki (`::`).

| Etiqueta | Exemplo | Caracteres | Palavras |
|---|---|---|---|
| Nível | `hsk::1` | sim | sim |
| Tipo etimológico | `tipo::pictograma`, `tipo::ideograma::simples`, `tipo::ideograma::composto`, `tipo::fonosemantico` | sim | não |
| Número de componentes | `componentes::2` | sim | não |
| Traços | `traco::2` | sim | sim (soma dos caracteres) |
| Frequência | `freq::1` | posição no ranking de aparições do caractere nas palavras do HSK 1-6 | posição no ranking da soma das frequências dos seus caracteres |
| Componente fonético | `fono::青` | só no sub-baralho por radical | sim, de todos os caracteres |
| Radical | `radical::氵` | só no sub-baralho por fonético | sim, de todos os caracteres |
| Caracteres | `人::口` e `口::人` (para 人口) | não | sim |

## Tipos de nota

| Nota | Campos (fonte) | Cartões |
|---|---|---|
| Palavra | hanzi, tradicional, pinyin, combinação de tons, sentido PT e EN, nível 2.0 e 3.0, frequência, classe gramatical, caracteres com link, família ou afixo, frase de exemplo (`complete_hsk_vocabulary`, `hsk20_nivel*`, `afixos.xlsx`, `silabas_e_familias.xlsx`) | Reconhecer; Ouvir; Produzir (HSK 1-4) |
| Caractere | leituras, tipo etimológico, radical de sentido + sentido PT, radical de som, disposição, decomposição, nº de componentes, traços, palavras que forma, pista etimológica (`hsk_dados_consolidados.xlsx`, `radicais_consistencia.xlsx`, `conexoes_hsk1a6.xlsx`, Make Me a Hanzi) | Reconhecer; Decompor |
| Radical | forma, nome (三点水), sentido PT, % de consistência, nº de caracteres, exemplos por nível (`radicais_consistencia.xlsx`, `radicais_por_nivel.xlsx`) | Radical → sentido; sentido → radical |
| Grade | fonético × semântico → caractere (`grade_fonetica.xlsx`, `colunas_radicais.xlsx`) | Cloze por casa |

## Ordem dos cartões novos

1. Componente antes do caractere que o contém (decomposição do Make Me a Hanzi).
2. Dentro do nível, caractere que forma mais palavras primeiro; empate pelos menos traços (`conexoes_hsk1a6.xlsx`).
3. Palavra logo depois dos seus caracteres.
4. HSK 1-3 ativos; HSK 4-6 suspensos até o estudante chegar lá (ver [`../_comum/nivel-do-estudante.md`](../_comum/nivel-do-estudante.md)).

## Mídia: todo cartão tem áudio e imagem

- **Áudio:** TTS neural zh-CN, vozes feminina e masculina alternadas. Caracteres com mais de uma leitura (发, 行, 长) recebem um áudio por leitura, gerado a partir de uma palavra que desambigua; o script lista para revisão onde o TTS diverge do pinyin.
- **Imagem, camada 1 (100% dos cartões):** caractere desenhado com os traços do Make Me a Hanzi, radical de sentido e de som em cores diferentes (tokens roxo/cinza); ordem dos traços em SVG no verso.
- **Camada 2:** foto do Wikimedia Commons para palavras concretas.
- **Camada 3:** OpenMoji para conceitos; palavra abstrata fica com o diagrama de composição.
- Créditos em `flashcards/creditos.md`; licenças em [`../_comum/imagens-e-licencas.md`](../_comum/imagens-e-licencas.md). O log mede a cobertura de cada camada.

## Formato e pipeline

- `flashcards/scripts/NN_*.py` com log em `flashcards/logs/` (regras de [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md)).
- **Fonte da verdade:** um CSV por tipo de nota em `flashcards/csv/`, com cabeçalho nativo do Anki (`#separator:Tab`, `#html:true`, `#notetype`, `#deck column`, `#tags column`); mídia como `[sound:…]` e `<img src>`, nomes de arquivo em ASCII.
- **Pacote:** `.apkg` gerado dos mesmos CSVs com `genanki`, em dois pacotes (Núcleo: componentes, HSK 1-3; e HSK 4-6). `flashcards/midia/` e `flashcards/apkg/` ficam fora do git.

## Decisões pendentes

### Estrutura (2 de dezembro de 2026)

5. Classe gramatical das palavras com mais de uma classe. Medição em `complete_hsk_vocabulary.json` (4.991 palavras do HSK 2.0 1-6, etiquetas do padrão ICTCLAS): 44% têm mais de uma etiqueta, mas a maioria é subclasse da mesma classe (`v`+`vn`, `a`+`an`, `a`+`ad`). Juntando as subclasses, 798 palavras (16%) ficam em duas ou mais classes reais; os pares mais comuns são substantivo e verbo (186), adjetivo e verbo (139), adjetivo e substantivo (51). Proposta: sub-baralho pela classe principal, todas as classes como etiqueta (`classe::verbo`), sentidos diferentes (花 flor / gastar) viram notas separadas.
6. Caracteres nos dois sub-baralhos: uma nota com dois cartões de tarefas diferentes (proposta) ou duas notas.
7. Sub-baralhos com poucos caracteres: agrupar radicais e fonéticos com menos de cinco caracteres em "outros" (proposta) ou um sub-baralho para cada.
8. Caracteres sem componente fonético (pictogramas e ideogramas) no sub-baralho por fonético: sub-baralho "sem fonético" (proposta) ou ficam só no por radical.
9. Frequência: etiqueta com a posição exata (`freq::1`) ou em faixas (`freq::0001-0100`), com a posição exata num campo ordenável.
10. Frequência da palavra: soma das frequências dos caracteres (pedido) ou a do caractere mais raro.
11. Prefixo das etiquetas de caracteres: `人::口` (pedido) ou `hanzi::人::口`.

### Conteúdo e geração

1. Sentido em português: tradução automática marcada "revisar" (proposta) ou só inglês.
2. Áudio: `edge-tts` (online, melhor) ou `say` do macOS (offline).
3. Cartões por palavra: 3 no HSK 1-4 e 2 no HSK 5-6 (proposta) ou só reconhecimento.
4. Primeira geração: tudo ou só o pacote Núcleo.
