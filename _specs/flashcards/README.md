# Flashcards (Anki)

Baralhos para **estudar chinês** (HSK 1-6), não sobre a apresentação. Usam os dados de `_dados/brutos/` e de `analises/planilhas/` para decidir conteúdo, detalhamento e ordem.

Situação: plano aprovado em estrutura; geração pendente das decisões no fim deste arquivo.

## Baralhos

```
学中文
├── 1 声调 · Tons            tons isolados; 20 pares de tons por frequência (4+4 primeiro), sandhi 3+3
├── 2 偏旁 · Componentes      radicais de sentido; radicais que se confundem; componentes fonéticos; grades fonético × semântico
├── 3 汉字 · Caracteres       2.633, um sub-baralho por nível HSK 1 a 6
├── 4 词汇 · Palavras         5.000, um sub-baralho por nível HSK 1 a 6
├── 5 规律 · Padrões          famílias de palavras; afixos (性 化 主义 可 反 有 家 非); opostos; compostos transparentes (斑马, 河马…)
└── 6 语法 · Gramática        cloze: verbos em série, 的 prenominal, outras estruturas por nível
```

Tags em todas as notas: `nivel::hsk2_N`, `nivel::hsk3_N`, `tipo::象形|会意|形声`, `radical::氵`, `disposicao::esq-dir`, `tons::4-4`, `familia::人`, `afixo::性`.

## Tipos de nota

| Nota | Campos (fonte) | Cartões |
|---|---|---|
| Palavra | hanzi, tradicional, pinyin, combinação de tons, sentido PT e EN, nível 2.0 e 3.0, frequência, classe gramatical, caracteres com link, família ou afixo, frase de exemplo (`complete_hsk_vocabulary`, `hsk20_nivel*`, `afixos.xlsx`, `silabas_e_familias.xlsx`) | Reconhecer; Ouvir; Produzir (HSK 1-4) |
| Caractere | leituras, tipo etimológico, radical de sentido + sentido PT, radical de som, disposição, decomposição, nº de componentes, traços, palavras que forma, pista etimológica (`hsk_dados_consolidados.xlsx`, `radicais_consistencia.xlsx`, `conexoes_hsk1a6.xlsx`, Make Me a Hanzi) | Reconhecer; Decompor |
| Radical | forma, nome (三点水), sentido PT, % de consistência, nº de caracteres, exemplos por nível (`radicais_consistencia.xlsx`, `radicais_por_nivel.xlsx`) | Radical → sentido; sentido → radical |
| Grade | fonético × semântico → caractere (`grade_fonetica.xlsx`, `colunas_radicais.xlsx`) | Cloze por casa |
| Par de tons | combinação, frequência, 3 a 5 exemplos (`hsk_dados_consolidados.xlsx` › Palavras › Tons) | Áudio → combinação |

## Ordem dos cartões novos

1. Componente antes do caractere que o contém (decomposição do Make Me a Hanzi).
2. Dentro do nível, caractere que forma mais palavras primeiro; empate pelos menos traços (`conexoes_hsk1a6.xlsx`).
3. Palavra logo depois dos seus caracteres.
4. Pares de tons por frequência.
5. HSK 1-3 ativos; HSK 4-6 suspensos até o estudante chegar lá (ver [`../_comum/nivel-do-estudante.md`](../_comum/nivel-do-estudante.md)).

## Mídia: todo cartão tem áudio e imagem

- **Áudio:** TTS neural zh-CN, vozes feminina e masculina alternadas. Caracteres com mais de uma leitura (发, 行, 长) recebem um áudio por leitura, gerado a partir de uma palavra que desambigua; o script lista para revisão onde o TTS diverge do pinyin.
- **Imagem, camada 1 (100% dos cartões):** caractere desenhado com os traços do Make Me a Hanzi, radical de sentido e de som em cores diferentes (tokens roxo/cinza); ordem dos traços em SVG no verso.
- **Camada 2:** foto do Wikimedia Commons para palavras concretas.
- **Camada 3:** OpenMoji para conceitos; palavra abstrata fica com o diagrama de composição.
- Créditos em `flashcards/creditos.md`; licenças em [`../_comum/imagens-e-licencas.md`](../_comum/imagens-e-licencas.md). O log mede a cobertura de cada camada.

## Formato e pipeline

- `flashcards/scripts/NN_*.py` com log em `flashcards/logs/` (regras de [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md)).
- **Fonte da verdade:** um CSV por tipo de nota em `flashcards/csv/`, com cabeçalho nativo do Anki (`#separator:Tab`, `#html:true`, `#notetype`, `#deck column`, `#tags column`); mídia como `[sound:…]` e `<img src>`, nomes de arquivo em ASCII.
- **Pacote:** `.apkg` gerado dos mesmos CSVs com `genanki`, em dois pacotes (Núcleo: tons, componentes, HSK 1-3; e HSK 4-6). `flashcards/midia/` e `flashcards/apkg/` ficam fora do git.

## Decisões pendentes

1. Sentido em português: tradução automática marcada "revisar" (proposta) ou só inglês.
2. Áudio: `edge-tts` (online, melhor) ou `say` do macOS (offline).
3. Cartões por palavra: 3 no HSK 1-4 e 2 no HSK 5-6 (proposta) ou só reconhecimento.
4. Primeira geração: tudo ou só o pacote Núcleo.
