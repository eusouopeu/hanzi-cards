# Flashcards (Anki)

Baralhos para **estudar chinês** (HSK 1-6), não sobre a apresentação. Usam os dados de `_dados/brutos/` e de `analises/planilhas/` para decidir conteúdo, detalhamento e ordem.

Situação (2 de dezembro de 2026): levas HSK 1 a HSK 6 geradas (radicais, caracteres, palavras e gramática), num pacote completo e num pacote por nível. Notas Fonético e Grade (famílias de fonético com três ou mais caracteres) entram na mesma leva. Padrões ficam para as próximas.

## Baralhos

```
学中文
├── 1 偏旁 · Componentes      部首 · Radicais; 声旁 · Fonéticos (241); 网格 · Grades (241, cloze por casa)
├── 2 汉字 · Caracteres       2.632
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
| Componente fonético | `fono::青` | sim (os dois cartões, porque etiqueta é da nota) | sim, de todos os caracteres |
| Radical | `radical::氵` | sim | sim, de todos os caracteres |
| Caracteres | `hanzi::人::口` e `hanzi::口::人` (para 人口) | não | sim |
| Classe gramatical | `classe::verbo`, `classe::substantivo` (todas as classes da palavra) | não | sim |

## Tipos de nota

Toda frente é só hanzi, sem áudio e sem português, exceto na gramática: lá a tradução da frase fica na frente, abaixo da lacuna, porque sem ela várias estruturas cabem na mesma lacuna (未免 e 难免, 以便 e 免得, 宁可 e 宁愿). Cartões de ouvir (frente em áudio) e de produzir (frente em português) ficam para outro baralho, no futuro.

| Nota | Campos (fonte) | Cartões |
|---|---|---|
| Palavra | hanzi, pinyin, tons, tradução PT, imagem, áudio, classe, exemplo (hanzi, pinyin, PT), caracteres, tradicional, nível HSK 3.0, frequência; inglês guardado na nota, sem aparecer no cartão (`hsk20_nivel*`, `complete_hsk_vocabulary`, curadoria) | Reconhecer |
| Caractere | hanzi, leituras, tradução PT, imagem, áudio por leitura, tipo, radical (部首), componente semântico, fonético, decomposição, traços, palavras, frequência (pista etimológica e inglês ficam guardados na nota, sem aparecer no cartão) (Make Me a Hanzi, listas HSK, curadoria) | 义 Sentido (eixo do radical); 音 Som (eixo do fonético) |
| Radical | forma, nome (三点水), pinyin, tradução PT, imagem, áudio do nome, nº de caracteres no HSK 1-6, exemplos (Make Me a Hanzi, curadoria) | Reconhecer |
| Gramática | frase com lacuna (cloze), pinyin, tradução PT, áudio da frase inteira, estrutura, explicação PT, função, segundo exemplo sem áudio (curadoria `gramatica_pt.tsv`, com seleção e nível pelos pontos do programa oficial do HSK 2.0, de 2015) | Lacuna (um cartão por nota; estruturas em par, como 因为…所以…, escondem as duas partes juntas) |
| Fonético | componente, pinyin, sentido PT, áudio (quando é caractere do HSK), classe (confiável, só rima, enganoso) com a explicação, taxas de mesma sílaba e de rima, família colorida pela relação de som (verde mesma sílaba, roxo mesma rima, vermelho rima diferente) (`fonetico_regularidade.xlsx`, aba Caracteres; sentido do fonético sem cartão em `analises/curadoria/grade_fonetica_pt.tsv`) | Som: frente com o componente e "Que som este componente sugere?" |
| Grade | até quatro linhas "semântico + fonético = caractere" da mesma família, com o pinyin de cada caractere; a casa escondida mostra o sentido PT como dica; no verso, a família inteira (mesma fonte da nota Fonético) | Casa: um cartão cloze por caractere |

## Ordem dos cartões novos

1. Componente antes do caractere que o contém (decomposição do Make Me a Hanzi).
2. Dentro do nível, caractere que forma mais palavras primeiro; empate pelos menos traços (`conexoes_hsk1a6.xlsx`).
3. Palavra logo depois dos seus caracteres.
4. HSK 1-3 ativos; HSK 4-6 suspensos até o estudante chegar lá (ver [`../_comum/nivel-do-estudante.md`](../_comum/nivel-do-estudante.md)).

## Layout do cartão e mídia

**Frente:** hanzi (na gramática, a frase em cloze com a tradução PT logo abaixo).

**Verso:** imagem de sentido, pinyin, tradução, áudio do item (toca ao virar) e exemplos em hanzi, pinyin e tradução, sem áudio.

**Modo "só imagem":** a tradução fica num bloco com a classe `traducao`, marcado `tem-imagem` quando o campo `Imagem` está preenchido. O Styling do tipo de nota traz uma regra comentada; descomentá-la esconde a tradução em todos os cartões que têm imagem de sentido e mostra no lugar um `{{hint:Traducao}}` (toque para revelar). Cartões sem imagem de sentido continuam com a tradução visível. Funciona igual no Anki para computador, AnkiMobile e AnkiDroid, porque depende só de CSS.

**Imagem de sentido** (campo `Imagem`): foto do Wikimedia Commons quando o OpenMoji não tem ícone bom para a coisa concreta; OpenMoji para objetos, ações e conceitos representáveis; vazio para palavras abstratas (因为, 已经), em vez de imagem fraca. Gramática não tem imagem. O diagrama de composição e as formas antigas dos radicais ficaram fora por decisão do estudante (2 de dezembro de 2026).

**Áudio:** TTS neural zh-CN, vozes feminina e masculina alternadas, só do item. Motor: `edge-tts` (zh-CN-XiaoxiaoNeural e zh-CN-YunxiNeural). Caracteres com mais de uma leitura (觉 jué/jiào) recebem um áudio por leitura: para leitura com tom, o som de outro caractere do HSK com essa única leitura (觉 jiào soa como 较); sem ele, uma palavra que desambigua (好 hǎo em 好吃). O log lista cada caso para revisão.

**Arquivos:** imagens em WebP com no máximo 400 px de largura, para manter o pacote leve na sincronização. Créditos em `flashcards/creditos.md`; licenças em [`../_comum/imagens-e-licencas.md`](../_comum/imagens-e-licencas.md). O log mede a cobertura de `imagem_sentido` por baralho e por classe gramatical.

## Formato e pipeline

- `flashcards/scripts/NN_*.py` com log em `flashcards/logs/` (regras de [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md)), rodados com o Python de `~/.venvs/hsk` (`genanki`, `edge-tts`, `pillow`):
  1. `01_dados.py`: caracteres, palavras, radicais e fonéticos do HSK 1-6 em `_dados/derivados/flashcards/`.
  2. `02_midia.py`: imagens WebP e áudio em `flashcards/midia/`, `flashcards/creditos.md`.
  3. `03_pacote.py`: CSVs em `flashcards/csv/` e os pacotes em `flashcards/apkg/` (o completo e um por nível).
  4. `04_release.py`: publica a leva como GitHub Release (`baralhos-<leva>`) com o .apkg completo, os .apkg por nível (`xuezhongwen-hsk<N>.apkg`), o zip de mídia e os créditos; o site baixa dele a mídia e os links de download (ver [`../site/README.md`](../site/README.md)).
- **Curadoria** (escrita à mão ou por IA, marcada para revisão): `flashcards/curadoria/{palavras,caracteres,radicais}_pt.tsv`, com tradução, classe principal e classes, exemplo e imagem. Mudança de conteúdo entra aqui, nunca no CSV.
- **Fonte da verdade do baralho:** um TSV por tipo de nota em `flashcards/csv/`, uma linha por nota, com campos, sub-baralho, etiquetas e posição de entrada. O caractere tem duas colunas de sub-baralho (`deck` para o cartão 义, `deck_fonetico` para o 音), o que a importação de CSV do Anki não aceita; por isso a importação é sempre pelo `.apkg`.
- **Pacotes:** `.apkg` gerados com `genanki`: um completo, com todos os níveis já gerados (`学中文_HSK1-6.apkg`), e um por nível (`学中文_HSK<N>.apkg`), para o estudante que não quer os níveis que já domina; níveis e nomes em `comum_fc.py`. O pacote de um nível leva as notas com a etiqueta `hsk::N` (o radical entra no nível em que aparece pela primeira vez) e só a mídia citada nos campos dessas notas. Todos usam os mesmos GUIDs de nota, IDs de baralho e posições de entrada: importar o completo depois de um parcial atualiza as notas em vez de duplicá-las. Com um nível só, não há pacote por nível. Cada leva nova entra depois das anteriores na ordem dos cartões novos, sem mudar a posição delas. IDs de nota e de baralho são estáveis: reimportar uma leva atualiza as notas sem perder o histórico de revisão. `flashcards/midia/` e `flashcards/apkg/` ficam fora do git.
- **Ordem no Anki:** a posição de entrada segue a seção "Ordem dos cartões novos"; para valer entre sub-baralhos, a predefinição do baralho deve usar "Ordem de coleta: posição crescente".

## Decisões

Tomadas em 2 de dezembro de 2026: classe principal com todas as classes em etiqueta; "outros" para radicais e fonéticos com menos de cinco caracteres; sub-baralho "sem fonético"; faixas de frequência de 10 em 10; frequência da palavra pela média dos caracteres; prefixo `hanzi::`; caractere com uma nota e dois cartões (义 e 音); tradução PT escrita por IA e marcada para revisão; áudio com `edge-tts`; só cartão de reconhecimento; primeira leva só HSK 1. Na leva de gramática: 15 sub-baralhos por função, numerados para ficar na ordem de estudo; etiquetas `hsk::N`, `funcao::X` e `hanzi::` dos caracteres escondidos; cada frase e cada exemplo usam só caracteres do nível da estrutura ou abaixo (o script para se não); o cartão entra junto com o último caractere da frase, com o mesmo `due`, sem mudar a posição dos outros cartões; 过 (experiência) fica para a leva HSK 3, porque o caractere é do nível 3 na lista HSK 2.0. Na leva HSK 2: homógrafos (得 de / děi, 还 hái / huán, 长 cháng / zhǎng) viram notas separadas, com chave "hanzi pinyin" a partir da segunda ocorrência; quando a síntese lê o hanzi sozinho com a leitura errada, a curadoria dá outro texto com o mesmo som (还 huán → 环) e o cartão mostra o rótulo; erros de pinyin da lista de origem são corrigidos em `01_dados.py` e registrados no log (打篮球 vinha como "dá"). Na leva HSK 3: 只 vira duas notas (zhī classificador, zhǐ advérbio, com áudio por 纸); entram 43 estruturas gramaticais, entre elas 过, 把, 被, os complementos de resultado, direção e possibilidade e as comparações com 更, 跟…一样 e 没有…那么; os exemplos de palavra evitam caracteres acima do nível quando há alternativa natural (ficou 刮风, porque 风 é do HSK 4 nessa lista). Na leva HSK 4: 601 palavras, 453 caracteres, 39 radicais e 37 estruturas (conectivos 不但…而且, 即使…也, 无论…都, 只要…就, 只有…才, ênfase com 连…都 e pronome interrogativo + 都, perguntas retóricas com 难道, complementos 起来, 下去, 出来, entre outras). Na leva HSK 5: 1.300 palavras, 639 caracteres, 26 radicais e 35 estruturas (除非, 何况, 反而, 不如 e 与其…不如, 宁可…也不, 凡是…都, 毕竟, 难怪, 以免, 万一, 哪怕…也, 非…不可, 何必, 简直, 居然, 趁, 对于, 至于, 从而, 此外, entre outras); exemplos com caracteres acima do nível foram reescritos. Na leva HSK 6: 2.500 palavras, 922 caracteres, 13 radicais e 29 estruturas (以致 e 以至, 鉴于, 倘若, 况且, 固然…但是, 未免, 宁愿…也不, 不惜, 不料, 势必, 务必, 进而, 反之, 无非, 偏偏, 明明, 索性, 难免, 何尝, 与其说…不如说, 即便…也, 连同, 本着, 截至, 迄今为止, 而已, 大不了, 以便, 免得); 19 exemplos de palavra com caracteres acima do nível foram reescritos. A lista traz 等, 对 e 过 duas vezes no nível 4, com a mesma leitura: viram notas separadas por sentido (等 esperar / etc.; 对 certo / para com; 过 passar / partícula), sem áudio alternativo. Ficaram exemplos com 弹钢琴, porque 钢 está acima do nível.

Em 2 de dezembro de 2026, notas Fonético e Grade: uma nota de cada por família de fonético com três ou mais caracteres no HSK 1-6 (241 famílias, da análise 13, e não das grades 4 × 4 e 3 × 3 de `grade_fonetica.xlsx`, que misturam caracteres fora do HSK e repetem os mesmos caracteres em muitas grades). A classe segue a regra da aba Famílias da análise 13. O Fonético entra junto com o terceiro caractere da família; a Grade leva os quatro primeiros caracteres da família na ordem de entrada e entra junto com o último deles, então nenhuma casa pede caractere que ainda não apareceu. Os dois ficam no nível desse caractere (etiqueta `hsk::N`), com as etiquetas `fono::X` e `fonetico::confiavel|so-rima|enganoso`; a Grade leva também `hanzi::` de cada casa. O sentido de 34 fonéticos sem cartão foi escrito por IA e está marcado para revisão.

Em 2 de dezembro de 2026, depois do redesenho do site: um `.apkg` por nível "por enquanto", além do completo, filtrado pela etiqueta `hsk::N`.

Nenhuma decisão pendente.
