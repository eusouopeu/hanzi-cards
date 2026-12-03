# Perfil estético do hub de mandarim

Desde 3 de dezembro de 2026, os projetos do Pedro seguem um **padrão único** de aparência e uso, no repositório `apps-shared` (`~/Codigos/apps/_shared/`, em github.com/eusouopeu/apps-shared):

- `design-standards.md`: variáveis, tipografia, cor, navegação, tabelas, gráficos, estados, busca e movimento;
- `minimalismo.md`, `mobile-design.md` e `desktop-design.md`;
- `processo-de-design.md`: Figma primeiro, como ler anotações, conferência.

Este arquivo é o **perfil do hub**: acrescenta só o que é próprio do conteúdo em chinês, dos slides e dos cartões de estudo, sem repetir nem contrariar o padrão único. Os valores de cor e tamanho estão em [`design-tokens.md`](design-tokens.md). Regra nova vai para o padrão único quando vale para outros projetos; vem para cá quando é só do hub.

## 1 Exceções do hub ao padrão único

- **Fonte:** Noto Sans SC nos slides, nos cartões, nos hanzi das tabelas e nos blocos de hanzi, porque o chinês domina essas telas. Na interface do site (menus, botões, títulos, texto corrido) vale a regra geral: Montserrat, com a Noto Sans SC para o chinês.
- **Tamanhos de hanzi** acima do limite de três tamanhos por tela. Cada um é uma variável e se repete igual em todas as telas:
  - 96 px na frente do cartão;
  - 36 a 42 px em peça e bloco;
  - 24 a 26 px em listas;
  - 1,25 rem em tabela.
- **Fundo de tela `purple-50`** (lavanda dos slides), com cards brancos.

## 2 Elementos próprios do hub

- **Bloco de hanzi** (elemento-assinatura): quadrado branco, caractere grande e pinyin pequeno embaixo (易/难 na capa dos slides). Aparece:
  - nos cards de baralho, com três amostras que ocupam a largura do card e mostram o que o baralho estuda (só caracteres compostos em Caracteres; só palavras de dois caracteres em Palavras);
  - no topo da página do caractere;
  - nas famílias.
- **Diagrama de composição** `+ parte = resultado` (老 + 鼠 = 老鼠; 氵 + 青 = 清):
  - o componente-base vai em roxo ou numa caixa de borda roxa;
  - as partes vão em cards neutros;
  - o resultado vai num card branco.
- **Ordem hanzi, pinyin, sentido** em toda ficha, lista e cartão. O pinyin é o destaque roxo do item; o sentido fica em `ink`.
- **Linha de metadados** em cinza, com os itens separados por "•": "Caracteres • Ideograma • HSK 2"; "tāng • sopa • HSK 1".
- **Seletor de nível HSK** (o filtro global do hub):
  - formato: rótulo "HSK", pílulas de 1 a 6 que ligam e desligam sozinhas, e o total à direita ("3.685 no total");
  - estado inicial: todos marcados, sempre ao menos um, escolha salva no navegador;
  - onde aparece: Praticar, Folhear, Estudar, Ouvir, Baixar e índices de família;
  - não aparece em Análises, que comparam níveis acumulados ("HSK 1-3").
- **Ficha do hanzi** (o popover intermediário do hub):
  - topo: hanzi grande, pinyin, sentido em Bold, linha de metadados e botão de áudio no canto;
  - "Aparece em" com até três itens (numa palavra, "Formada por");
  - links "Família do fonético/radical X →" e "Ver tudo sobre X →";
  - ações: Voltar, bookmark e "Abrir no Folhear". Bookmark e "Abrir no Folhear" somem quando o hanzi não tem cartão.
- **Glossário:** bookmark no canto do cartão e da ficha, e uma lista compacta (hanzi, pinyin, selo do baralho, sentido).

## 3 Idioma e nomes

- **Slides finais:** só mandarim. O significado vem de imagem, figura ou símbolo ([`../apresentacao-261201/idioma-dos-slides.md`](../apresentacao-261201/idioma-dos-slides.md)). Imagem é foto do Wikimedia Commons ou emoji que todo mundo reconhece, com crédito.
- **Site:** a interface fica só em português. O chinês fica para o conteúdo de estudo: hanzi, nomes dos sub-baralhos (部首 · Radicais), rótulos dos cartões (义 Sentido).
- **Tipos de caractere:** Pictogramas (象形), Ideogramas (指事/会意) e Fono-semânticos (形声), com hífen. No campo dos cartões fica "fono-semântico (形声)". Em coluna estreita, quebram em "Picto / gramas", "Ideo / gramas" e "Fono- / semânticos".

## 4 Cartões de estudo (Anki e site)

O site reproduz o layout dos modelos do Anki (`flashcards/scripts/03_pacote.py`); mudança num lado vale para o outro.

### 4.1 Frente e verso

- **Frente:** só o hanzi, sem áudio e sem português. Três tipos de nota fogem dessa regra:
  - **Gramática:** a frase em cloze com a tradução logo abaixo.
  - **Fonético:** o componente e a pergunta "Que som este componente sugere?".
  - **Grade:** "semântico + fonético = ?" com a pergunta "Que caractere fecha a casa?".
- **Verso**, nesta ordem: imagem de sentido, pinyin, tradução, áudio (toca ao virar) e os blocos de apoio. Cada bloco é um card claro com o rótulo em Bold ("Radical:", "Palavras:").
- **Formato do radical:** "扌 → 手 (shǒu)"; quando o radical é o próprio caractere, "口 (kǒu)".
- **Palavra de um caractere:** o bloco de caracteres mostra só o pinyin e a tradução.
- **Linha de metadados da palavra:** "classe · tons 3-4 · HSK 3 · frequência em palavras nº 120". Ela não leva "3.0" nem "nível".
- **O que não entra:** inglês (fica guardado na nota) e símbolos decorativos.
- **Modo só imagem:** esconde a tradução nos cartões com imagem e mostra "Tradução" para tocar e revelar.
- **Links:** os hanzi das propriedades abrem a ficha; hanzi sem cartão fica texto.

### 4.2 Botões de avaliação

Quatro botões (Errei, Difícil, Bom, Fácil), com o intervalo pequeno em cima. Ficam neutros até o toque e então ganham as cores do Anki (a exceção registrada em `minimalismo.md`). Os atalhos de 1 a 4 mostram a cor por um instante. Os botões ficam sempre acima da barra inferior.

### 4.3 Famílias de fonético

- **Relação de som** em degraus de roxo, mais escuro quanto mais parecido: mesma sílaba em `purple-700`, mesma rima em `purple-500`, rima diferente em cinza.
- **Classe da família** em selo com ícone: Confiável, Só rima, Enganoso.

## 5 Modo Ouvir

- **Uso:** shadowing no carro. A ordem de cada cartão é a tradução em português pela voz do navegador, depois três repetições do áudio em mandarim, cada uma com uma pausa para repetir.
- **Controles:** grandes (anterior, tocar/pausar, próximo). Funcionam também pelo volante, pelo fone e pela tela de bloqueio. A tela fica acesa enquanto toca, e cada baralho lembra onde parou.
- **Ícone:** o carro, desenhado no traço do Heroicons.

## 6 Adequações pendentes ao padrão único

O site e os cartões ainda não seguem estas regras do padrão único. Entram quando a tela for tocada, ou numa rodada própria se o Pedro pedir.

- **Interface do site em Montserrat**, mantendo a Noto Sans SC no chinês (seção 1).
- **Cards sem borda** sobre o fundo lavanda (`minimalismo.md`, "Bordas e elevação").
- **Menos roxo cheio** (regra 60-30-10): trilha, links de apoio e selos de lista passam para neutro ou degrau claro; o 700 fica no pinyin, na ação principal e no estado ativo.
- **Relação de som e classe das famílias em degraus de roxo** (seção 4.3). Hoje estão em verde, roxo e vermelho, no site e nas notas Fonético e Grade do Anki.
- **Aba ativa da barra inferior com ícone `24/solid`**. Hoje é outline de traço mais grosso.
- **Algarismos tabulares** nas colunas e contadores.
- **Estados de carregando e de erro** nas páginas que buscam JSON (Praticar, Folhear, Estudar, Ouvir, Glossário, busca) e estado vazio com ação nas listas filtradas.
- **Busca com buscas recentes antes de digitar, termo destacado e sugestão em "sem resultados".**
- **Dica ao passar o mouse e ao manter pressionado** nos botões-ícone.
- **Ficha do hanzi fechando ao arrastar para baixo** no celular.
- **ⓘ em popover** no lugar dos textos fixos de explicação (card Progresso, legenda de cores no cartão Fonético, abertura das páginas).
- **Movimento** com as curvas e durações do padrão e respeito a `prefers-reduced-motion`.
- **Cabeçalho de tabela tingido**, coluna principal em Bold e fonte dos dados em cinza nas tabelas que ainda não têm.
