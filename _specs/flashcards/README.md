# Flashcards (Anki)

Baralhos para **estudar chinês** (HSK 1-6), não sobre a apresentação. Usam os dados de `_dados/brutos/` e de `analises/planilhas/` para decidir conteúdo, detalhamento e ordem.

Situação: plano aprovado em estrutura; geração pendente das decisões no fim deste arquivo.

## Baralhos

```
学中文
├── 1 偏旁 · Componentes      radicais de sentido; radicais que se confundem; componentes fonéticos; grades fonético × semântico
├── 2 汉字 · Caracteres       2.633
│   ├── 部首 · Por radical         um sub-baralho por radical com cinco ou mais caracteres; os demais em "outros"
│   └── 声旁 · Por fonético        um sub-baralho por fonético com cinco ou mais caracteres; os demais em "outros"; pictogramas e ideogramas em "sem fonético"
├── 3 词汇 · Palavras         5.000, um sub-baralho por classe gramatical (numeral, pronome, medida, partícula, verbo, substantivo…)
│                             classe principal = primeira etiqueta da fonte; sobrescritas manuais numa lista revisável;
│                             sentidos diferentes (花 flor / gastar) viram notas separadas; mesmo sentido em classes
│                             diferentes (工作) fica numa nota com um exemplo de cada uso
├── 4 规律 · Padrões          famílias de palavras; afixos (性 化 主义 可 反 有 家 非); opostos; compostos transparentes (斑马, 河马…)
└── 5 语法 · Gramática        cloze, um sub-baralho por função (comparação, explicação…); nível nas etiquetas
```

O antigo baralho de tons foi retirado por decisão do estudante (2 de dezembro de 2026); a combinação de tons continua como campo da nota Palavra.

## Etiquetas

Etiquetas hierárquicas do Anki (`::`). As faixas de frequência levam zeros à esquerda (quatro dígitos) porque o Anki ordena etiquetas em ordem alfabética: sem eles, `freq::101-110` apareceria antes de `freq::11-20`. A posição exata fica no campo `frequencia`, ordenável no navegador do Anki.

| Etiqueta | Exemplo | Caracteres | Palavras |
|---|---|---|---|
| Nível | `hsk::1` | sim | sim |
| Tipo etimológico | `tipo::pictograma`, `tipo::ideograma::simples`, `tipo::ideograma::composto`, `tipo::fonosemantico` | sim | não |
| Número de componentes | `componentes::2` | sim | não |
| Traços | `traco::2` | sim | sim (soma dos caracteres) |
| Frequência | `freq::0001-0010` (faixas de 10 posições) | ranking de aparições do caractere nas palavras do HSK 1-6 | ranking da média das frequências dos seus caracteres (soma dividida pelo número de caracteres) |
| Componente fonético | `fono::青` | só no sub-baralho por radical | sim, de todos os caracteres |
| Radical | `radical::氵` | só no sub-baralho por fonético | sim, de todos os caracteres |
| Caracteres | `hanzi::人::口` e `hanzi::口::人` (para 人口) | não | sim |
| Classe gramatical | `classe::verbo`, `classe::substantivo` (todas as classes da palavra) | não | sim |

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

## Layout do cartão e mídia

**Frente:** hanzi (na gramática, a frase em cloze).

**Verso:** imagem de sentido, pinyin, tradução, áudio do item (toca ao virar) e exemplos em hanzi, pinyin e tradução, sem áudio. O diagrama de composição fica abaixo, separado da imagem de sentido.

**Modo "só imagem":** a tradução fica num bloco com a classe `traducao`, marcado `tem-imagem` quando o campo `imagem_sentido` está preenchido. O Styling do tipo de nota traz uma regra comentada; descomentá-la esconde a tradução em todos os cartões que têm imagem de sentido e mostra no lugar um `{{hint:traducao}}` (toque para revelar). Cartões sem imagem de sentido continuam com a tradução visível. Funciona igual no Anki para computador, AnkiMobile e AnkiDroid, porque depende só de CSS.

Campos de imagem separados, porque cumprem papéis diferentes:

- **`imagem_sentido`:** foto do Wikimedia Commons para palavras concretas; OpenMoji para ações e conceitos representáveis; vazio para palavras abstratas (因为, 已经), em vez de imagem fraca. Radicais e pictogramas usam a forma antiga (osso oracular, bronze, selo) do Wikimedia Commons, conferindo a licença de cada arquivo.
- **`composicao`:** caractere desenhado com os traços do Make Me a Hanzi, radical de sentido e componente fonético em cores diferentes (tokens roxo/cinza); ordem dos traços em SVG. Presente em todo cartão de caractere e palavra.

**Áudio:** TTS neural zh-CN, vozes feminina e masculina alternadas, só do item. Caracteres com mais de uma leitura (发, 行, 长) recebem um áudio por leitura, gerado a partir de uma palavra que desambigua; o script lista para revisão onde o TTS diverge do pinyin.

**Arquivos:** imagens em WebP com no máximo 400 px de largura, para manter o pacote leve na sincronização. Créditos em `flashcards/creditos.md`; licenças em [`../_comum/imagens-e-licencas.md`](../_comum/imagens-e-licencas.md). O log mede a cobertura de `imagem_sentido` por baralho e por classe gramatical.

## Formato e pipeline

- `flashcards/scripts/NN_*.py` com log em `flashcards/logs/` (regras de [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md)).
- **Fonte da verdade:** um CSV por tipo de nota em `flashcards/csv/`, com cabeçalho nativo do Anki (`#separator:Tab`, `#html:true`, `#notetype`, `#deck column`, `#tags column`); mídia como `[sound:…]` e `<img src>`, nomes de arquivo em ASCII.
- **Pacote:** `.apkg` gerado dos mesmos CSVs com `genanki`, em dois pacotes (Núcleo: componentes, HSK 1-3; e HSK 4-6). `flashcards/midia/` e `flashcards/apkg/` ficam fora do git.

## Decisões pendentes

### Estrutura

6. Caracteres nos dois sub-baralhos: uma nota com dois cartões de tarefas diferentes (proposta: no eixo do radical a tarefa é o sentido; no do fonético, a pronúncia) ou duas notas.

Decididas em 2 de dezembro de 2026: classe principal com todas as classes em etiqueta (antiga 5); "outros" para radicais e fonéticos com menos de cinco caracteres (7); sub-baralho "sem fonético" (8); faixas de frequência de 10 em 10 (9); frequência da palavra pela média dos caracteres (10); prefixo `hanzi::` (11).

### Conteúdo e geração

1. Sentido em português: tradução automática marcada "revisar" (proposta) ou só inglês.
2. Áudio: `edge-tts` (online, melhor) ou `say` do macOS (offline).
3. Cartões por palavra: o estudante definiu frente em hanzi para todos os cartões, o que deixa só o Reconhecer. Falta decidir se Ouvir (frente em áudio) e Produzir (frente em português) continuam como cartões extras.
4. Primeira geração: tudo ou só o pacote Núcleo.
