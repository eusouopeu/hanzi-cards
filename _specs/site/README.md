# Site de estudos (GitHub Pages)

Site estático em `eusouopeu.github.io/hanzi-cards/` para ver as análises em gráficos, tabelas, matrizes e diagramas, praticar os baralhos no navegador e baixar cada baralho separadamente. É vitrine dos produtos do hub: não gera dado próprio, só lê o que `analises/` e `flashcards/` já produzem.

Situação (2 de dezembro de 2026): passos 1 a 5 prontos (esqueleto publicado pelo Actions; folhear e estudar os baralhos; Releases com mídia e página de downloads; páginas das nove análises). O `index.html` da raiz saiu; o roteiro da apresentação continua no mesmo endereço, copiado de `arquivo/` no build. Redesenho aplicado em 2 de dezembro de 2026 a partir do Figma (arquivo `HSK`, página `site`), descrito em "Redesenho".

## Decisões

Tomadas em 2 de dezembro de 2026:

- **Gerador:** Astro estático, com JavaScript só nas ilhas que precisam (gráficos interativos, prática). Publicação por GitHub Actions a cada push em `main` (`.github/workflows/site.yml`); o workflow roda `astro check` antes do build. Dev local: `pnpm --dir site dev` ou a configuração `site` de `.claude/launch.json`.
- **Prática:** dois modos, folhear livre (filtros por baralho, nível e etiqueta) e sessão de repetição espaçada com progresso salvo no navegador, exportável e importável em JSON.
- **Mídia e pacotes:** imagens, áudio e `.apkg` continuam fora do git. Cada leva vira um GitHub Release com os `.apkg` e um `.zip` de mídia; o workflow do site baixa o Release no build e serve a mídia junto com as páginas.

## Redesenho

As regras gerais de aparência e uso que saíram deste redesenho estão em [`../_comum/estetica.md`](../_comum/estetica.md); a lista abaixo registra o que foi implementado.

Decidido em 2 de dezembro de 2026, a partir do Figma e das correções do Pedro:

- **Marca e navegação:** nome HanziCards. Abas Análises, Praticar, Baixar e Sobre; no computador, pílulas no topo; no celular (até 720 px), barra inferior flutuante só com ícones do Heroicons (rótulo em `aria-label`). Tema claro e escuro, com botão no topo (`xzw:tema`) e o tema do sistema como padrão. Trilha de navegação no alto de cada página e rodapé com o link do repositório ficam.
- **Início = Análises:** o catálogo das análises virou a página inicial; `/analises/` redireciona para ela. Páginas de análise terminam com o botão de baixar a planilha e a paginação anterior/próxima; SHA-256 e nome do script saíram da página (continuam no JSON e no log).
- **Seletor de nível:** seleção independente de HSK 1 a 6 (quem está no nível 5 pode desmarcar 1 e 2), todos marcados de início, pelo menos um sempre marcado, guardado no navegador (`xzw:niveis`) e compartilhado por Praticar, Folhear, Estudar e Baixar. Notas sem nível entram sempre.
- **Praticar:** título com o atalho do glossário, seletor com o total de cartões dos níveis marcados, e "para revisar / novos hoje / já vistos". Cards de baralho com amostra de três hanzi. Cartão Progresso com Exportar, Importar e Apagar progresso.
- **Folhear, Estudar e Glossário:** três abas em pílula. Cada cartão tem marcador para salvar no glossário (`xzw:glossario`), que lista os salvos de todos os baralhos e entra na exportação do progresso. No verso, os hanzi das propriedades (composição, palavras, radical) viram links para o cartão daquele caractere ou palavra, pelo índice `dados/ligacoes.json` gerado no build; hanzi sem cartão fica texto. O link abre a ficha do hanzi (ver abaixo), que leva ao cartão no Folhear (`?nota=`) sem perder a sessão do Estudar.
- **Baixar:** um card por nível marcado quando o Release trouxer `xuezhongwen-hsk<N>.apkg`; até lá, o pacote completo. TSV por baralho gerado no navegador só com as linhas dos níveis marcados (etiqueta `hsk::N`). Levas anteriores saíram da página.
- **Busca:** botão-ícone de lupa no topo, antes das abas (computador), e botão redondo ao lado da barra inferior (celular); também abre com "/" ou Ctrl/⌘+K. Procura nos quatro baralhos (hanzi, pinyin com ou sem acento e espaços, tradução) e nos títulos das análises, pelo índice `dados/busca.json` gerado no build e baixado só na primeira abertura. Resultado de cartão abre o Folhear nele (`?nota=`); o de análise, a página.
- **Ficha do hanzi (2 de dezembro de 2026):** popover comum a todas as páginas (`components/Ficha.astro`), embaixo no celular e centralizado no computador. Abre ao clicar em qualquer elemento com `data-ficha`: links do verso dos cartões, hanzi das tabelas de análise e casas e cabeçalhos das grades fonéticas. Mostra o hanzi, o pinyin, o sentido, a linha "baralho • tipo • HSK n", um botão de áudio (mp3 do cartão; sem cartão, voz zh-CN do navegador) e "Aparece em" com até três itens (palavras do caractere, caracteres do componente; numa palavra, "Formada por" os caracteres). Clicar num item abre a ficha dele, e Voltar refaz o caminho até fechar. Bookmark salva no glossário e "Abrir no Folhear" vai ao cartão; ambos somem quando o hanzi não tem cartão. Os dados vêm de `dados/ligacoes.json`, que guarda por cartão pinyin, tradução, nível, tipo, áudio e partes, e recebe as entradas sem cartão da curadoria `analises/curadoria/grade_fonetica_pt.tsv` (pinyin do Make Me a Hanzi, sentido escrito por IA para revisar).
- **Grades fonéticas:** casas e cabeçalhos são botões que abrem a ficha; a dica mostra "pinyin • sentido • HSK n" (ou "fora do HSK") também para caracteres e componentes sem cartão. Casa cujo caractere não existe fica em branco, sem borda.
- **Abas das análises:** a fila de pílulas das abas fica numa linha só, presa no alto ao rolar; o que não cabe rola para o lado, e a pílula da aba visível fica marcada.
- **Tabelas:** células com hanzi ou componente e colunas de número com minibarra ficam centralizadas, também nas tabelas da raiz. Cabeçalhos alinhados ao meio na vertical, para que um título de uma linha fique centrado ao lado de outro de duas.
- **Nomes dos tipos de caractere:** Pictogramas (象形), Ideogramas (指事/会意) e Fono-semânticos (形声), com hífen. Vêm do cabeçalho da planilha (`analises/scripts/03_montar_planilha.py`) e se repetem na legenda do gráfico e na ficha. Quando a tabela não cabe, os três títulos quebram em duas linhas: "Picto / gramas", "Ideo / gramas", "Fono- / semânticos". O campo Tipo dos baralhos usa o mesmo nome: "fono-semântico (形声)" (`flashcards/scripts/03_pacote.py`); a etiqueta interna continua `tipo::fonosemantico`.
- **Famílias e tons (2 de dezembro de 2026):** três análises novas, com script, log e planilha: `fonetico-regularidade` (script 13), `tons` (14) e `radicais-familias` (15). Cada uma tem visual próprio na página: barras por nível para fonético e radical, e a matriz de pares de tons, em que cada casa abre o Folhear com o par e um seletor abre o Ouvir só com ele.
  - **Páginas de família:** `/fonetico/` e `/radicais/` listam as famílias (fonético por classe: confiável, só rima, enganoso; radical por tamanho), com o seletor de nível apagando as que começam depois dos níveis marcados. `/fonetico/<f>/` e `/radicais/<r>/` mostram o componente, as taxas da família e os caracteres por nível (relação de som com o fonético, ou papel do radical), com botões para folhear e ouvir só a família. A ficha do hanzi ganha o link para a família quando o hanzi é fonético ou radical de uma.
  - **Fonéticos e Grades no Praticar (2 de dezembro de 2026):** o baralho Componentes do site leva as notas Fonético e Grade do Anki (`foneticos.tsv` e `grades.tsv`), nos sub-baralhos 声旁 · Fonéticos e 网格 · Grades, com o mesmo layout dos modelos do Anki. A Grade vira um cartão por casa ("Casa 1", "Casa 2"…): só a casa do cartão fica escondida, com o sentido como dica, e as outras aparecem. Na família, a cor do pinyin mostra a relação de som (verde mesma sílaba, roxo mesma rima, vermelho rima diferente). O Ouvir pula as Grades, que não têm som próprio; a busca acha o Fonético pelo componente.
  - **Página do caractere:** `/hanzi/<c>/`, uma por caractere do baralho de caracteres (2.632), montada no build por `src/lib/hanzi.ts` a partir dos JSON dos baralhos e das análises 13 e 15. Mostra o cartão (pinyin, áudio, sentido, nível, tipo, traços, imagem), a composição (radical com a família e o papel dele; fonético com a relação de som e a classe da família; partes clicáveis), até oito vizinhos de cada família, as palavras de duas ou mais sílabas que usam o caractere (até 40, do nível mais fácil ao mais difícil) com os pares de tons delas ligados a `/praticar/palavras/?tons=`, e anterior/seguinte na ordem de nível e frequência. A ficha mostra "Ver tudo sobre X" quando o hanzi é um caractere do baralho, e a busca leva os resultados de caracteres direto para essa página.
  - **Recorte pela URL** (`lib/recorte.ts`): Folhear e Ouvir aceitam `?tons=3-4` (campo Tons; 0 = neutro) e `?tag=fono::青` ou `?tag=radical::氵,radical::水` (várias etiquetas = "ou"). O Folhear de Palavras ganhou o seletor "Tons (duas sílabas)"; a família aparece como aviso com "Limpar".
- **Celular na raiz de Análises (3 de dezembro de 2026):** segue a tela Mobile / Análises do Figma: números sem a linha de nota (e sem "(形声)"), sem a nota do gráfico e sem as tabelas "Radicais que mais rendem" e "Caracteres mais conectados"; cards das análises em duas colunas, só com título e "Abrir →". No computador nada some.
- **Nomes das análises (3 de dezembro de 2026):** Frequência de caracteres por tipo (`tipos-de-caracteres`), Componentes semânticos mais comuns (`radicais-por-nivel`), Frequência de palavras por número de sílabas (`silabas-e-familias`), Caracteres que mais formam palavras (`conexoes`), Preservação de sentido nos componentes semânticos (`radicais-consistencia`) e Preservação de som nos componentes fonéticos (`fonetico-regularidade`). Vêm de `ANALISES` em `site/scripts/01_exportar_analises.py`.
- **Sobre:** fontes agrupadas por repositório, com nome legível, descrição e licença.
- **Raiz de Análises (2 de dezembro de 2026):** quatro números-chave (palavras, caracteres, % de 形声 no HSK 1-6, % de palavras de duas sílabas); gráfico "Quanto cada nível adiciona", com palavras e caracteres novos por nível e os níveis desmarcados no seletor em cinza (padrão de colunas com valor simples e acumulado, revisto em 3 de dezembro de 2026: acumulado em cinza no alto da coluna, valor do nível em negrito colado no topo da barra, nível embaixo da linha de base; vale para todo gráfico de barras que mostre os dois valores); tabelas compactas "Radicais que mais rendem" (dez famílias com mais caracteres e % em que o radical acerta o sentido) e "Caracteres mais conectados" (dez primeiros da matriz, com minibarras por nível); depois, os cards das análises nas categorias Tons, Componentes, Caracteres, Palavras e Gramática (categoria sem análise não aparece). Tudo calculado das planilhas exportadas, sem número escrito à mão.

## Estrutura do repositório

```
site/                          projeto Astro (o único lugar com Node; instalar com pnpm)
├── astro.config.mjs           base: /hanzi-cards/
├── src/
│   ├── pages/
│   │   ├── index.astro                    início: catálogo das análises
│   │   ├── analises/index.astro           redireciona para o início
│   │   ├── analises/[slug].astro          uma página por planilha
│   │   ├── praticar/index.astro           escolha de baralho e modo
│   │   ├── praticar/[baralho]/index.astro folhear
│   │   ├── praticar/[baralho]/estudar.astro sessão espaçada
│   │   ├── praticar/glossario.astro       cartões salvos de todos os baralhos
│   │   ├── dados/ligacoes.json.ts         índice hanzi -> cartão, para os links do verso
│   │   ├── baixar.astro                   .apkg, TSV filtrado por nível, mídia, créditos
│   │   └── sobre.astro                    fontes e licenças
│   ├── components/analises/               Grafico (visual principal de cada análise) e Tabela (aba inteira no HTML)
│   ├── lib/hub.ts                         leitura, no build, de arquivos do hub fora de site/ (MANIFESTO.json)
│   ├── lib/analises.ts                    leitura dos JSON de análise no build e REPO, a constante dos links do GitHub
│   ├── lib/analises-formato.ts            números em pt-BR (milhar com ponto, decimal com vírgula), no build e no navegador
│   ├── lib/srs.ts                         agendador (FSRS) e persistência em localStorage
│   ├── lib/niveis.ts, glossario.ts, ligar.ts  níveis marcados, glossário e links entre cartões (navegador)
│   ├── lib/catalogo.ts                    grupos e descrições das análises
│   └── styles/tokens.css                  cores e fonte de _specs/_comum/design-tokens.md
├── public/dados/                          gerado no build, fora do git
└── public/dados-analises/                 JSON das análises, versionado (o Actions não tem LibreOffice)
site/scripts/
├── 01_exportar_analises.py    recalcula cada .xlsx numa cópia (LibreOffice) e grava um JSON por análise e o índice;
│                              rodar à mão quando uma planilha mudar e commitar o resultado
├── 02_exportar_baralhos.py    lê flashcards/csv/*.tsv e grava um JSON por baralho principal, o índice e cópias dos TSV
└── 03_baixar_release.py       lista os Releases baralhos-* e baixa o zip de mídia do mais recente para public/midia
                               (os dois rodam com pnpm dados; no Actions, com o GITHUB_TOKEN do job)
.github/workflows/site.yml     Python, baixa o Release, roda os exportadores, build Astro, deploy Pages
```

Os exportadores seguem [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md): log em `site/logs/` (versionado nas execuções locais; no Actions o log fica só na saída do job), e cada JSON leva script de origem, data e SHA-256 da planilha ou do TSV lido. Nenhum número é digitado no site.

## Análises

Uma página por planilha de `analises/planilhas/`, em `/analises/<slug>/`, na ordem: resumo, LEIA-ME recolhível, visual principal, seletor de nível (só se alguma aba tem coluna de nível), abas em destaque, "Dados completos" (recolhido, com as demais abas), botão da planilha e paginação. As abas em destaque e a frase de conclusão da primeira delas ficam em `lib/catalogo.ts`; a frase é calculada das abas no build. Abas de até 400 linhas vão inteiras no HTML; as maiores são buscadas do JSON quando aparecem na tela, com busca e 50 linhas por página (no celular, 20 e "Carregar mais"). Toda marca dos gráficos tem dica ao passar o ponteiro ou focar pelo teclado.

Tabelas (`lib/tabela.ts`, o mesmo código no build e no navegador): coluna de % com barra fina de 0 a 100% sob o valor; colunas marcadas em `catalogo.ts` como mapa de calor; hanzi em corpo maior e com link para o cartão (`dados/ligacoes.json`; coluna de radical prefere o componente); nível vira selo "HSK N", e os códigos 0 ou 7 viram "fora" (ou "HSK 7–9" na coluna do HSK 3.0), com a legenda do código tirada do cabeçalho; sim/não e 0/1 viram ✓ e –; texto longo em duas linhas com o resto no `title`; linha de total em negrito com borda; zebra acima de 20 linhas; cabeçalho ordena (número começa do maior); o seletor de nível esconde as linhas de níveis desmarcados (fora do HSK e sem nível ficam). Formas próprias: Resumo de radicais por nível com os dez radicais em selos; grades fonéticas como grades de verdade (fonéticos nas linhas, semânticos nas colunas), uma por card. No celular (até 600 px), tabela com quatro colunas ou mais vira cartão por linha: a primeira coluna em destaque, as três seguintes à vista e o resto no botão "+ colunas"; mapas de calor continuam tabela.

| Planilha | Visual principal |
|---|---|
| `hsk_dados_consolidados` | barras 100% dos tipos de hanzi (象形, 指事/会意, 形声) por nível acumulado |
| `radicais_por_nivel` | múltiplos pequenos: os seis radicais mais comuns de cada nível, escala comum |
| `silabas_e_familias` | barras 100% de sílabas por palavra em cada nível |
| `conexoes_hsk1a6` | mapa de calor caractere × nível (palavras novas formadas); substituiu o diagrama de rede, que não cabia no celular |
| `grade_fonetica` | grade 4 × 4 fonético × semântico com seletor da grade; casa cheia = caractere do HSK, com o nível |
| `radicais_consistencia` | halteres por família: % no sentido principal e % contando outra origem, forma tradicional e sentido derivado |
| `afixos` | barras de % de uso afixal por afixo e lista |
| `colunas_radicais`, `roteiro_niveis` | só tabelas |

Cores: rampa roxa ordenada validada (#D8B4FE, #A855F7, #6B21A8) e cinza para "4 ou mais"; série única usa `--accent`. Texto em português com o termo chinês ao lado, como nos infográficos. Abas específicas da apresentação de 2026 (`Vocabulário`, `Verificação` da consolidada) ficam fora.

## Prática

- **Dados:** os mesmos TSV de `flashcards/csv/`, já com sub-baralho, etiquetas e posição de entrada; o site respeita a ordem dos cartões novos da spec de flashcards.
- **Cartão:** mesmo layout do Anki (frente só hanzi; verso com imagem, pinyin, tradução, áudio e exemplos), inclusive o modo "só imagem".
- **Folhear:** sem agendamento; filtros por sub-baralho (ou grupo inteiro, como todo o eixo 声旁), nível (seletor comum, ver "Redesenho") e busca em hanzi, pinyin sem acento, tradução e etiquetas; opções de embaralhar, só imagem e som ao virar, guardadas no navegador. No celular os filtros começam recolhidos. Na máquina local, `public/midia` é um atalho para `flashcards/midia`; no site publicado a mídia chega com o Release (passo 3), e até lá imagem e áudio somem sem quebrar o cartão.
- **Sessão espaçada:** `ts-fsrs` (FSRS-7, retenção 0,9, passos de aprendizado 1 min e 10 min, reaprendizado 10 min, fuzz) com quatro botões (de novo, difícil, bom, fácil) e o intervalo de cada um acima dele, neutros até o toque e então nas cores do Anki (de novo vermelho, difícil cinza, bom verde) com fácil na cor do site; no celular ficam acima da barra inferior; teclas 1 a 4, espaço mostra a resposta e marca bom.
  - Fila por baralho: aprendizado vencido primeiro, depois revisões e novos intercalados; aprendizado que vence em até 20 minutos aparece quando não há outra coisa, como no Anki. Cartão errado volta na mesma sessão se vence em menos de uma hora.
  - Novos por dia por baralho (padrão 20) e níveis marcados no seletor comum, nos ajustes da sessão, valendo para todos os baralhos. Os dois cartões do mesmo caractere (义 e 音) não entram como novos no mesmo dia.
  - Ordem dos novos = posição de entrada do TSV, a mesma do Anki.
  - Progresso em `localStorage` (`xzw:srs:v1`): estado FSRS por cartão e lista de respostas (cartão, nota, momento), guardada para estatística e otimização futura dos parâmetros. Limpar os dados do site apaga o histórico, por isso `/praticar/` tem exportar, importar (substitui, com confirmação) e apagar. O histórico do site é separado do Anki.
  - `/praticar/` mostra, por baralho, quantos cartões vencem hoje, quantos novos entram e quantos já foram vistos.
- **Ouvir (shadowing no carro):** `/praticar/<baralho>/ouvir/`, aberto pelo botão com ícone de carro no card do baralho e pela aba Ouvir (Folhear, Estudar, Ouvir, Glossário). Toca todos os cartões dos níveis marcados, na ordem planejada, sem mexer no agendamento: a tradução em português pela voz do navegador (pt-BR) e três vezes o primeiro áudio em mandarim do cartão, cada vez seguida de uma pausa para repetir (duração do áudio vezes curta 1, média 1,5 ou longa 2,2, mais um segundo). Controles grandes (anterior, tocar/pausar, próximo), espaço e setas no teclado, Media Session para volante, fone e tela de bloqueio, Wake Lock para a tela ficar acesa enquanto toca. Guarda no navegador a posição por baralho (`xzw:ouvir:<slug>`) e a pausa (`xzw:ouvir:pausa`). Limite conhecido: com a tela bloqueada, alguns celulares calam a voz em português.
- **Amostra do card:** três hanzi na ordem planejada; em Caracteres, só caracteres compostos (decomposição em partes conhecidas, fora pictogramas e ideogramas simples); em Palavras, só palavras de dois caracteres. As peças ocupam a largura do card.

## Downloads

- Um `.apkg` por nível HSK (`xuezhongwen-hsk<N>.apkg`) além do pacote completo da leva, gerados por `03_pacote.py` e publicados por `04_release.py`. A página mostra um card por nível marcado (anexos cujo nome termina em `hsk<N>.apkg`) e o pacote completo à parte. Os IDs estáveis garantem que importar o completo depois de um parcial não duplica notas.
- TSV de cada tipo de nota, filtrado no navegador pelos níveis marcados; `.zip` de mídia e `flashcards/creditos.md`.
- Os links apontam para os arquivos do Release mais recente.
- **Publicar uma leva:** depois de `03_pacote.py`, rodar `flashcards/scripts/04_release.py`. Ele cria o Release `baralhos-<leva>` (ou substitui os arquivos, se a leva já existe) com o .apkg completo, os .apkg por nível, o zip de mídia e o `creditos.md`. Os anexos têm nome ASCII (`xuezhongwen-hsk1-6.apkg`, `xuezhongwen-hsk3.apkg`) porque o GitHub apaga caracteres chineses do nome. O site só mostra mídia e pacote novos depois do Release e de um novo build (push ou execução manual do workflow).
- Enquanto o Release não acompanha os TSV (leva nova gerada e ainda não publicada), os cartões novos aparecem no site sem imagem e sem áudio.

## Hospedagem e limites

- Mídia da leva HSK 1: cerca de 58 MB. Projetando para HSK 1-6, algumas centenas de MB, dentro do limite de 1 GB do Pages; se passar, o áudio é servido direto do Release e só as imagens ficam no site.
- O repositório é público, então o site também é. Nada de dado pessoal ou do estudante vai para o build.

## Ordem de construção

1. Workflow e esqueleto Astro com tokens, página inicial e `sobre`, publicado vazio.
2. Exportador de baralhos e página de folhear o HSK 1.
3. Release da leva HSK 1 com mídia e `.apkg`; página de downloads.
4. Sessão espaçada com exportar e importar progresso.
5. Exportador de análises e as páginas, começando pela tabela consolidada e pela matriz fonética.
6. Redesenho a partir do Figma (feito em 2 de dezembro de 2026).
7. `.apkg` por nível em `03_pacote.py` e `04_release.py` (feito em 2 de dezembro de 2026).
