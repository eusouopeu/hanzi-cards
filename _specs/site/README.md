# Site de estudos (GitHub Pages)

Site estático em `eusouopeu.github.io/hanzi-cards/` para ver as análises em gráficos, tabelas, matrizes e diagramas, praticar os baralhos no navegador e baixar cada baralho separadamente. É vitrine dos produtos do hub: não gera dado próprio, só lê o que `analises/` e `flashcards/` já produzem.

Situação (2 de dezembro de 2026): passos 1 a 5 prontos (esqueleto publicado pelo Actions; folhear e estudar os baralhos; Releases com mídia e página de downloads; páginas das nove análises). O `index.html` da raiz saiu; o roteiro da apresentação continua no mesmo endereço, copiado de `arquivo/` no build. Redesenho aplicado em 2 de dezembro de 2026 a partir do Figma (arquivo `HSK`, página `site`), descrito em "Redesenho".

## Decisões

Tomadas em 2 de dezembro de 2026:

- **Gerador:** Astro estático, com JavaScript só nas ilhas que precisam (gráficos interativos, prática). Publicação por GitHub Actions a cada push em `main` (`.github/workflows/site.yml`); o workflow roda `astro check` antes do build. Dev local: `pnpm --dir site dev` ou a configuração `site` de `.claude/launch.json`.
- **Prática:** dois modos, folhear livre (filtros por baralho, nível e etiqueta) e sessão de repetição espaçada com progresso salvo no navegador, exportável e importável em JSON.
- **Mídia e pacotes:** imagens, áudio e `.apkg` continuam fora do git. Cada leva vira um GitHub Release com os `.apkg` e um `.zip` de mídia; o workflow do site baixa o Release no build e serve a mídia junto com as páginas.

## Redesenho

Decidido em 2 de dezembro de 2026, a partir do Figma e das correções do Pedro:

- **Marca e navegação:** nome HanziCards. Abas Análises, Praticar, Baixar e Sobre; no computador, pílulas no topo; no celular (até 720 px), barra inferior flutuante só com ícones do Heroicons (rótulo em `aria-label`). Tema claro e escuro, com botão no topo (`xzw:tema`) e o tema do sistema como padrão. Trilha de navegação no alto de cada página e rodapé com o link do repositório ficam.
- **Início = Análises:** o catálogo das análises virou a página inicial; `/analises/` redireciona para ela. Páginas de análise terminam com o botão de baixar a planilha e a paginação anterior/próxima; SHA-256 e nome do script saíram da página (continuam no JSON e no log).
- **Seletor de nível:** seleção independente de HSK 1 a 6 (quem está no nível 5 pode desmarcar 1 e 2), todos marcados de início, pelo menos um sempre marcado, guardado no navegador (`xzw:niveis`) e compartilhado por Praticar, Folhear, Estudar e Baixar. Notas sem nível entram sempre.
- **Praticar:** título com o atalho do glossário, seletor com o total de cartões dos níveis marcados, e "para revisar / novos hoje / já vistos". Cards de baralho com amostra de três hanzi. Cartão Progresso com Exportar, Importar e Apagar progresso.
- **Folhear, Estudar e Glossário:** três abas em pílula. Cada cartão tem marcador para salvar no glossário (`xzw:glossario`), que lista os salvos de todos os baralhos e entra na exportação do progresso. No verso, os hanzi das propriedades (composição, palavras, radical) viram links para o cartão daquele caractere ou palavra, pelo índice `dados/ligacoes.json` gerado no build; hanzi sem cartão fica texto. No Folhear o link abre o cartão (`?nota=`); no Estudar abre uma folha por cima, para não perder a sessão.
- **Baixar:** um card por nível marcado quando o Release trouxer `xuezhongwen-hsk<N>.apkg`; até lá, o pacote completo. TSV por baralho gerado no navegador só com as linhas dos níveis marcados (etiqueta `hsk::N`). Levas anteriores saíram da página.
- **Sobre:** fontes agrupadas por repositório, com nome legível, descrição e licença.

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

Uma página por planilha de `analises/planilhas/`, em `/analises/<slug>/`, na ordem: resumo (primeira linha do LEIA-ME), LEIA-ME recolhível, visual principal, cada aba em tabela e rodapé com a planilha, o SHA-256, o script exportador e o link para baixar o `.xlsx`. Abas de até 400 linhas vão inteiras no HTML, com o formato numérico da planilha; as maiores são buscadas do JSON no navegador, com busca e 50 linhas por página. Toda marca dos gráficos tem dica ao passar o ponteiro ou focar pelo teclado.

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
- **Sessão espaçada:** `ts-fsrs` (FSRS-7, retenção 0,9, passos de aprendizado 1 min e 10 min, reaprendizado 10 min, fuzz) com quatro botões (de novo, difícil, bom, fácil) e o intervalo de cada um acima dele; teclas 1 a 4, espaço mostra a resposta e marca bom.
  - Fila por baralho: aprendizado vencido primeiro, depois revisões e novos intercalados; aprendizado que vence em até 20 minutos aparece quando não há outra coisa, como no Anki. Cartão errado volta na mesma sessão se vence em menos de uma hora.
  - Novos por dia por baralho (padrão 20) e níveis marcados no seletor comum, nos ajustes da sessão, valendo para todos os baralhos. Os dois cartões do mesmo caractere (义 e 音) não entram como novos no mesmo dia.
  - Ordem dos novos = posição de entrada do TSV, a mesma do Anki.
  - Progresso em `localStorage` (`xzw:srs:v1`): estado FSRS por cartão e lista de respostas (cartão, nota, momento), guardada para estatística e otimização futura dos parâmetros. Limpar os dados do site apaga o histórico, por isso `/praticar/` tem exportar, importar (substitui, com confirmação) e apagar. O histórico do site é separado do Anki.
  - `/praticar/` mostra, por baralho, quantos cartões vencem hoje, quantos novos entram e quantos já foram vistos.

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
