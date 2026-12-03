# Especificações estéticas

Regras de aparência, uso e estrutura de todos os produtos do hub: site, cartões de estudo (Anki e site), infográficos e qualquer produto novo. Elas reúnem três fontes:

- o padrão dos slides da apresentação de 1º de dezembro de 2026;
- a página de apresentação do TCC (`eusouopeu.github.io/interludio`), de onde vieram só os padrões de navegação e de números em destaque;
- os pedidos e as correções do Pedro no Figma e no chat em 2 de dezembro de 2026.

Os valores de cor, tamanho, raio e espaçamento estão em [`design-tokens.md`](design-tokens.md) e não se repetem aqui. Este arquivo diz **como** usar esses valores. Mudança visual nova que contrarie uma regra daqui precisa de pedido explícito; quando o pedido chegar, esta spec é atualizada na mesma rodada.

## 1 IDENTIDADE

### 1.1 Herdada dos slides

- **Fonte única: Noto Sans SC.** Ela cobre o latim e o chinês com o mesmo desenho. Montserrat e Lato, do interludio, ficaram de fora porque não têm caracteres chineses, e a mistura quebra o ritmo do texto.
- **Títulos pesados** (Bold; Black só em capa), grandes e com as letras um pouco mais juntas (`letter-spacing: -0.02em`).
- **Paleta de roxos e cinzas.** O roxo marca o destaque e os cinzas, o apoio. Verde e vermelho só aparecem com sentido próprio, nunca como enfeite. Os usos permitidos são três:
  - o resultado dos botões de avaliação (seção 6.3);
  - a relação de som com o fonético (seção 6.4);
  - as classes "Confiável" e "Enganoso" das famílias de fonético.
- **Fundo lavanda e cartões brancos.** O fundo é `purple-50`. Os cartões são brancos, bem arredondados (16 a 28 px) e têm borda cinza fina. Eles se destacam pelo contraste com o fundo, não pela sombra. A sombra fica para os elementos que flutuam: barra inferior, botão de busca, popover.
- **O hanzi é o elemento visual.** O "bloco de hanzi" é a assinatura do hub: um quadrado branco de borda cinza, com o caractere grande e o pinyin pequeno embaixo (易/难 na capa dos slides). Ele aparece nos cards de baralho, no topo da página do caractere e nas famílias.
- **Diagrama de composição** no formato `+ parte = resultado` (老 + 鼠 = 老鼠; 氵 + 青 = 清):
  - o componente-base vai em roxo ou numa caixa de borda roxa;
  - as partes vão em cards neutros;
  - o resultado vai num card branco.
- **Imagens:** nos slides, só fotos do Wikimedia Commons ou emoji que todo mundo reconhece, sempre com crédito. Nos cartões vale [`imagens-e-licencas.md`](imagens-e-licencas.md). Palavra abstrata fica sem imagem; imagem fraca não substitui a ausência.

### 1.2 Idioma

- **Slides finais:** só mandarim. O significado vem de imagem, figura ou símbolo (ver [`../apresentacao-261201/idioma-dos-slides.md`](../apresentacao-261201/idioma-dos-slides.md)).
- **Site:** toda a interface fica só em português (menu, títulos de página e de seção, botões, trilha), com o subtítulo em cinza quando houver. O chinês fica para o conteúdo de estudo: hanzi, nomes dos sub-baralhos (部首 · Radicais), rótulos dos cartões (义 Sentido). "学中文 · 练习" e outros títulos bilíngues saíram porque o Pedro tirou o chinês do menu e dos títulos no Figma.
- **Nomes dos tipos de caractere:** Pictogramas (象形), Ideogramas (指事/会意) e Fono-semânticos (形声), com hífen. No campo dos cartões fica "fono-semântico (形声)". Numa coluna estreita, os três quebram em "Picto / gramas", "Ideo / gramas" e "Fono- / semânticos".
- **Números no padrão brasileiro:** ponto no milhar (2.632), vírgula no decimal (74,5%).

## 2 HIERARQUIA E TEXTO

- **Títulos de seção em `ink` Bold.** O cinza `muted` fica só para legendas, rótulos pequenos e texto de apoio. Título mais fraco que o corpo inverte a hierarquia, e esse foi um problema achado no Figma.
- **Pinyin em roxo** (`accent`, Bold) ao lado ou embaixo do hanzi. **O sentido fica em `ink`.** Em toda ficha, lista e cartão, a ordem é hanzi, pinyin e sentido.
- **Linha de metadados** em cinza, com os itens separados por "•" ou "·": "Caracteres • Ideograma • HSK 2"; "tāng • sopa • HSK 1".
- **Trilha** em roxo pequeno no alto de cada página ("Análises › Componentes"). A página inicial mostra só "Início".
- **Só o que serve ao estudo aparece.** Detalhes internos ficam no JSON, no log ou na spec, nunca na página:
  - SHA-256, nome de script, MANIFESTO e caminho de arquivo;
  - numeração dos scripts (01–09);
  - contagem de abas e explicações do algoritmo (FSRS);
  - passos de importação que o usuário não precisa seguir.
- **Texto curto.** O parágrafo de abertura tem uma ou duas frases. Uma página não explica a si mesma ("cada página mostra o gráfico…").

## 3 NAVEGAÇÃO E ESTRUTURA DO SITE

- **Quatro abas:** Análises, Praticar, Baixar e Sobre. Análises é a página inicial, porque "Início" não dizia o que a página mostra.
- **Computador:** marca "HanziCards" à esquerda e, à direita, nesta ordem:
  - a lupa redonda;
  - as abas em pílula, com a ativa em `purple-100`;
  - o botão de tema.
- **Celular (até 720 px):**
  - **Topo:** só o logo e o botão de tema.
  - **Navegação:** barra inferior flutuante em pílula, a 16 px da borda, com quatro ícones Heroicons sem texto. O nome de cada aba fica no `aria-label`.
  - **Aba ativa:** ícone outline de traço mais grosso, em roxo, sobre um círculo `purple-100`.
  - **Busca:** botão redondo separado, à direita da barra, com o mesmo fundo e a mesma sombra.
- **Conteúdo nunca fica embaixo da barra flutuante.** Botões de avaliação, última linha de tabela e paginação ganham respiro no fim da página, e as âncoras ganham `scroll-margin-top`.
- **Abas internas** (Folhear, Estudar, Ouvir, Glossário; abas de cada análise) ficam numa fila de pílulas numa linha só. Nas análises, a fila fica presa no alto ao rolar e rola para o lado quando não cabe, com a aba visível marcada.
- **Paginação** "← anterior" e "seguinte →" no fim das páginas em série: análises, famílias e caracteres.
- **Busca** abre também com "/" e com Ctrl/⌘+K. Cada resultado mostra o hanzi, o pinyin, o selo do baralho, o selo do nível e a tradução.
- **Tema claro e escuro** com botão no topo; sem escolha, vale o tema do sistema. O escuro tem paleta própria (fundo `#14111A`, destaque `purple-400`) e mantém o roxo como destaque.

## 4 COMPONENTES

### 4.1 Base

- **Card:** branco, raio de 16 px (24 px ou mais em blocos grandes), borda de 1 px `border`. No hover, a borda fica roxa.
- **Botões:** altura mínima de 44 px e raio de 12 px.
  - Primário: roxo cheio, texto branco.
  - Secundário: branco com borda cinza.
  - De texto: só roxo, sublinhado no hover.
  - Ação destrutiva ("Apagar progresso"): de texto, nunca primário.
- **Botão-ícone:** redondo, 40 px, borda cinza, ícone de 20 px.
- **Ícones:** Heroicons outline. Ícone que a biblioteca não tem, como o carro do Ouvir, é desenhado no mesmo traço.
- **Selo** (pílula): fundo `purple-100`, texto roxo, 12 px. Serve para nível, baralho e classe.

### 4.2 Seletor de nível

- **Formato:** rótulo "HSK", seis pílulas de 1 a 6 e, à direita, o total ("3.685 no total").
- **Estados:** marcada em roxo cheio; desmarcada em branco com contorno roxo.
- **Seleção independente.** Quem está no nível 5 pode desmarcar o 1 e o 2. Na primeira visita, todos os níveis vêm marcados, pelo menos um fica sempre marcado, e a escolha fica salva no navegador.
- **Onde aparece:** em Praticar, Folhear, Estudar, Ouvir, Baixar e nos índices de família. **Não aparece em Análises**, porque as análises comparam níveis acumulados ("HSK 1-3"), e a seleção independente quebraria essa leitura.

### 4.3 Números em destaque

- **Linha compacta**, não uma fileira de cards grandes: rótulo cinza pequeno em cima e número Bold embaixo ("para revisar 0 · novos hoje 80 · já vistos 80").
- **Números-chave das análises:** número grande, rótulo curto e, quando ajuda, uma barra fina na base do card mostrando a proporção.

### 4.4 Card de baralho (Praticar)

- **Amostra:** três blocos de hanzi que ocupam a largura do card e mostram o que o baralho estuda. No baralho de caracteres, só caracteres compostos; no de palavras, só palavras de dois caracteres.
- **Texto:** nome do baralho grande em `ink`, contagem de cartões em cinza e a linha "Hoje" em roxo, com "0 revisão • 20 novos" à direita.
- **Botões:** Estudar (primário), Folhear (secundário) e Ouvir (botão-ícone com o carro).

### 4.5 Ficha do hanzi (popover)

- **Posição:** abre embaixo no celular, com alça de arrastar, e centralizada no computador.
- **Topo:**
  - hanzi grande à esquerda;
  - pinyin em roxo, sentido em `ink` Bold e a linha de metadados;
  - botão de áudio no canto direito.
- **"Aparece em":** até três itens com o hanzi sublinhado em roxo e o sentido ao lado. Numa palavra, o rótulo vira "Formada por".
- **Links de família:** "Família do fonético X →", "Família do radical X →" e "Ver tudo sobre X →".
- **Ações:** Voltar (ou Fechar), bookmark e "Abrir no Folhear" (primário). O bookmark e "Abrir no Folhear" somem quando o hanzi não tem cartão.
- **Por que existe:** clicar num hanzi abre a ficha, nunca pula direto para outra página. Assim o estudo não se perde, e Voltar refaz o caminho.

### 4.6 Glossário

- **Salvar:** ícone de bookmark no canto do cartão e da ficha. Ele fica cheio quando o cartão está salvo.
- **Lista:** compacta, com hanzi, pinyin em roxo, selo do baralho e sentido.

## 5 TABELAS E GRÁFICOS

### 5.1 Tabelas

- **Do estilo dos slides:**
  - cabeçalho lavanda;
  - coluna principal em roxo e Bold;
  - linha de total em Bold com borda superior;
  - barras na escala de roxos dentro da própria célula.
- **Conclusão e fonte:** a conclusão vem numa frase, na legenda ou embaixo ("No HSK 6, 74,5% dos caracteres novos são 形声"). A fonte dos dados vem em cinza pequeno.
- **Hierarquia:** a tabela-resumo que responde à pergunta vem primeiro e em destaque. As listas brutas ficam num `<details>` "Dados completos", fechado por padrão.
- **Valores codificados viram marcas visuais:**
  - o nível vira o selo "HSK 3";
  - 0 ou 7 ("fora do HSK") viram o selo "fora";
  - sim/não e 0/1 viram ✓ e –.
- **Hanzi nas tabelas:** corpo de 1,25 rem, clicável (abre a ficha) e com o pinyin no `title`.
- **Alinhamento:**
  - células com hanzi ou componente ficam centralizadas;
  - colunas de número com minibarra ficam centralizadas, incluindo o número;
  - números sem barra ficam à direita, com o cabeçalho também à direita;
  - todos os cabeçalhos ficam alinhados ao meio na vertical, para que um título de uma linha fique centrado ao lado de outro de duas.
- **Interação:** clicar no cabeçalho ordena a coluna (`aria-sort`). Tabela com mais de 20 linhas ganha zebra leve.
- **Matrizes** (nível × valor) viram mapa de calor na rampa de roxos, com contraste garantido no texto.
- **Formato:** tabela larga demais (21 a 23 colunas) muda de formato, em vez de pedir rolagem:
  - radicais por nível viram uma linha por nível, com selos "口 6,7%";
  - grades fonéticas viram mini-grades visuais.
- **Grades fonético × semântico:** casas e cabeçalhos clicáveis. A dica mostra "pinyin • sentido • HSK n" ou "fora do HSK", e a casa de um caractere que não existe fica em branco, sem borda.

### 5.2 Tabelas no celular

- **Linhas viram cartões** abaixo de 600 px nas tabelas com coluna-chave: hanzi grande à esquerda e pares rótulo/valor ao lado.
- **Prioridade de colunas:** o celular mostra três colunas, e tocar na linha abre as demais.
- **Texto longo** quebra em até duas linhas (`line-clamp: 2`), sem `nowrap`.
- **Tabelas grandes:** busca na largura toda, 20 linhas e "Carregar mais" no lugar de Anterior/Próxima.
- **Rolagem lateral** é o último recurso. Antes, tentar um mapa de calor compacto (cabeçalhos só com o número do nível e casas de cerca de 34 px) ou uma linha por item com minibarras.

### 5.3 Gráficos

- **Cores:** escala de roxos para séries ordenadas (`purple-300`, `500` e `700`, como 象形 / 指事·会意 / 形声 nos slides). Os níveis desmarcados no seletor ficam em cinza, sem sumir.
- **Barras empilhadas de 100%** para composição por nível. Barras com a linha acumulada embaixo para "quanto cada nível adiciona".
- **Elementos clicáveis:** cada casa ou barra que representa um recorte de estudo leva a ele. Na matriz de tons, por exemplo, a casa abre o Folhear com aquele par.
- **Método:** seguir a skill `dataviz` (um eixo só, rótulo em texto e não na cor da série, legenda a partir de duas séries).

## 6 CARTÕES DE ESTUDO (ANKI E SITE)

O site reproduz o layout dos modelos do Anki (`flashcards/scripts/03_pacote.py`). Mudança num lado vale para o outro.

### 6.1 Frente e verso

- **Frente:** só o hanzi, sem áudio e sem português. Três tipos de nota fogem dessa regra:
  - **Gramática:** a frase em cloze com a tradução logo abaixo, porque sem ela várias estruturas cabem na mesma lacuna.
  - **Fonético:** o componente e a pergunta "Que som este componente sugere?".
  - **Grade:** a tabela "semântico + fonético = ?" com a pergunta "Que caractere fecha a casa?".
- **Verso**, nesta ordem: imagem de sentido, pinyin, tradução, áudio (toca ao virar) e os blocos de apoio. Cada bloco é um card cinza-claro com o rótulo em roxo Bold ("Radical:", "Palavras:").
- **Formato do radical:** só o radical e o caractere que o originou, com o pinyin: "扌 → 手 (shǒu)". Quando o radical é o próprio caractere: "口 (kǒu)".
- **Palavra de um caractere:** o bloco de caracteres mostra só o pinyin e a tradução. O hanzi já está na frente.
- **Linha de metadados da palavra:** "classe · tons 3-4 · HSK 3 · frequência em palavras nº 120". Ela não leva "3.0", "nível" nem "frequência" sozinha.
- **O que não entra:** inglês (fica guardado na nota, sem aparecer) e símbolos decorativos antes das palavras.
- **Modo só imagem:** esconde a tradução nos cartões que têm imagem e mostra "Tradução" para tocar e revelar.

### 6.2 Cartão com links

- **Hanzi clicáveis:** no verso, os hanzi das propriedades (composição, palavras, radical) viram links que abrem a ficha. Hanzi sem cartão continua texto comum.
- **Bookmark:** fica no canto superior direito do cartão.

### 6.3 Botões de avaliação

- **Formato:** quatro botões lado a lado, com o intervalo pequeno em cima e o nome embaixo (Errei, Difícil, Bom, Fácil).
- **Cores:** neutros até serem tocados. Ao tocar, ganham as cores do Anki: Errei vermelho, Difícil cinza, Bom verde, Fácil roxo. Os atalhos de 1 a 4 mostram a cor por um instante.
- **Posição:** os botões ficam sempre acima da barra inferior do celular.

### 6.4 Famílias de fonético

- **Cor da relação de som:** verde para mesma sílaba, roxo para mesma rima, vermelho para rima diferente. A legenda fica no próprio bloco.
- **Classe da família:**
  - Confiável: selo verde;
  - Só rima: selo roxo;
  - Enganoso: selo vermelho.

## 7 MODO OUVIR

- **Uso:** shadowing no carro. A ordem de cada cartão é a tradução em português pela voz do navegador, depois três repetições do áudio em mandarim, cada uma com uma pausa para repetir.
- **Controles:** grandes (anterior, tocar/pausar, próximo). Funcionam também pelo volante, pelo fone e pela tela de bloqueio. A tela fica acesa enquanto toca, e cada baralho lembra onde parou.
- **Ícone:** o carro, não o rádio.

## 8 PROCESSO

- **Figma antes do código** em mudança visual grande. Toda tela no Figma usa Auto Layout (regra global).
- **Mudança feita pelo Pedro no Figma é decisão:** vira padrão para todos os elementos equivalentes, inclusive na outra versão (desktop ou mobile).
- **Anotação curta é um exemplo de padrão,** não um ponto único (ver [`../apresentacao-261201/anotacoes-no-figma.md`](../apresentacao-261201/anotacoes-no-figma.md)). Um pedido como "centralize os hanzi da tabela" vale para todas as tabelas, inclusive as da página inicial.
- **Refinar, não redesenhar.** A identidade (roxo, Noto Sans SC, cards arredondados, bloco de hanzi) é compartilhada com os slides e os cartões. Correções mexem em hierarquia, espaçamento e consistência.
- **Conferir antes de entregar:** no navegador, no computador e no celular (375 px), nos temas claro e escuro. O teste procura estouro de largura, texto cortado, conteúdo coberto pela barra inferior e erro no console.

## 9 O QUE NÃO FAZER

- **Do interludio:** as fontes Montserrat e Lato, e o fundo cinza (o lavanda dos slides combina mais).
- **Cards gigantes e iguais** numerados 01/02/03 com título roxo enorme. O roxo grande fica para um destaque por página.
- **Hierarquia invertida:** títulos de seção em cinza.
- **Menu bilíngue** e títulos de interface em chinês.
- **Estatísticas grandes repetidas** em vários cards quando uma linha compacta resolve.
- **Seletor de nível** em Análises.
- **Clique que tira o usuário do estudo:** pular direto para outro cartão em vez de abrir a ficha.
- **Rolagem lateral** quando existe formato que cabe na tela.
- **Valores fora dos tokens** sem motivo, e cores verde, vermelho, dourado ou azul como decoração.
