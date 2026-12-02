# Site de estudos (GitHub Pages)

Site estático em `eusouopeu.github.io/estudos-china-mandarim/` para ver as análises em gráficos, tabelas, matrizes e diagramas, praticar os baralhos no navegador e baixar cada baralho separadamente. É vitrine dos produtos do hub: não gera dado próprio, só lê o que `analises/` e `flashcards/` já produzem.

Situação (2 de dezembro de 2026): passos 1 a 4 prontos (esqueleto publicado pelo Actions; folhear e estudar os baralhos; Releases com mídia e página de downloads). O `index.html` da raiz saiu; o roteiro da apresentação continua no mesmo endereço, copiado de `arquivo/` no build.

## Decisões

Tomadas em 2 de dezembro de 2026:

- **Gerador:** Astro estático, com JavaScript só nas ilhas que precisam (gráficos interativos, prática). Publicação por GitHub Actions a cada push em `main` (`.github/workflows/site.yml`); o workflow roda `astro check` antes do build. Dev local: `pnpm --dir site dev` ou a configuração `site` de `.claude/launch.json`.
- **Prática:** dois modos, folhear livre (filtros por baralho, nível e etiqueta) e sessão de repetição espaçada com progresso salvo no navegador, exportável e importável em JSON.
- **Mídia e pacotes:** imagens, áudio e `.apkg` continuam fora do git. Cada leva vira um GitHub Release com os `.apkg` e um `.zip` de mídia; o workflow do site baixa o Release no build e serve a mídia junto com as páginas.

## Estrutura do repositório

```
site/                          projeto Astro (o único lugar com Node; instalar com pnpm)
├── astro.config.mjs           base: /estudos-china-mandarim/
├── src/
│   ├── pages/
│   │   ├── index.astro                    início: o que tem, por onde começar, nível de referência
│   │   ├── analises/index.astro           catálogo das análises
│   │   ├── analises/[slug].astro          uma página por planilha
│   │   ├── praticar/index.astro           escolha de baralho e modo
│   │   ├── praticar/[baralho]/index.astro folhear
│   │   ├── praticar/[baralho]/estudar.astro sessão espaçada
│   │   ├── baixar.astro                   .apkg por baralho, CSV, mídia, créditos
│   │   └── sobre.astro                    fontes, licenças, como os dados são gerados
│   ├── components/                        Grafico, Tabela, Matriz, Diagrama, Cartao, Filtros
│   ├── lib/hub.ts                         leitura, no build, de arquivos do hub fora de site/ (MANIFESTO.json)
│   ├── lib/srs.ts                         agendador (FSRS) e persistência em localStorage
│   └── styles/tokens.css                  cores e fonte de _specs/_comum/design-tokens.md
└── public/dados/                          gerado no build, fora do git
site/scripts/
├── 01_exportar_analises.py    lê os .xlsx (valores recalculados) e grava JSON por análise
├── 02_exportar_baralhos.py    lê flashcards/csv/*.tsv e grava um JSON por baralho principal, o índice e cópias dos TSV
└── 03_baixar_release.py       lista os Releases baralhos-* e baixa o zip de mídia do mais recente para public/midia
                               (os dois rodam com pnpm dados; no Actions, com o GITHUB_TOKEN do job)
.github/workflows/site.yml     Python, baixa o Release, roda os exportadores, build Astro, deploy Pages
```

Os exportadores seguem [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md): log em `site/logs/` (versionado nas execuções locais; no Actions o log fica só na saída do job), e cada JSON leva script de origem, data e SHA-256 da planilha ou do TSV lido. Nenhum número é digitado no site.

## Análises

Uma página por planilha de `analises/planilhas/`, com a forma escolhida pelo tipo de dado (seguir a skill `dataviz`):

| Planilha | Forma principal |
|---|---|
| `hsk_dados_consolidados` | tabela pesquisável e ordenável |
| `radicais_por_nivel`, `roteiro_niveis` | barras empilhadas por nível HSK |
| `conexoes_hsk1a6` | diagrama de rede caractere × palavra, com filtro de nível |
| `grade_fonetica`, `colunas_radicais` | matriz fonético × semântico, casa clicável mostrando o caractere |
| `silabas_e_familias`, `afixos` | árvore de famílias de palavras |
| `radicais_consistencia` | tabela com destaque dos radicais que se confundem |

Cada página mostra no rodapé a fonte, a planilha e o log de origem, e um botão para baixar o `.xlsx`. Texto em português com o termo chinês ao lado, como nos infográficos.

## Prática

- **Dados:** os mesmos TSV de `flashcards/csv/`, já com sub-baralho, etiquetas e posição de entrada; o site respeita a ordem dos cartões novos da spec de flashcards.
- **Cartão:** mesmo layout do Anki (frente só hanzi; verso com imagem, pinyin, tradução, áudio e exemplos), inclusive o modo "só imagem".
- **Folhear:** sem agendamento; filtros por sub-baralho (ou grupo inteiro, como todo o eixo 声旁), nível (HSK 1-3 marcados de início) e busca em hanzi, pinyin sem acento, tradução e etiquetas; opções de embaralhar, só imagem e som ao virar, guardadas no navegador. No celular os filtros começam recolhidos. Na máquina local, `public/midia` é um atalho para `flashcards/midia`; no site publicado a mídia chega com o Release (passo 3), e até lá imagem e áudio somem sem quebrar o cartão.
- **Sessão espaçada:** `ts-fsrs` (FSRS-7, retenção 0,9, passos de aprendizado 1 min e 10 min, reaprendizado 10 min, fuzz) com quatro botões (de novo, difícil, bom, fácil) e o intervalo de cada um acima dele; teclas 1 a 4, espaço mostra a resposta e marca bom.
  - Fila por baralho: aprendizado vencido primeiro, depois revisões e novos intercalados; aprendizado que vence em até 20 minutos aparece quando não há outra coisa, como no Anki. Cartão errado volta na mesma sessão se vence em menos de uma hora.
  - Novos por dia por baralho (padrão 20) e nível máximo (padrão HSK 3, conforme [`../_comum/nivel-do-estudante.md`](../_comum/nivel-do-estudante.md)) nos ajustes da sessão, valendo para todos os baralhos. Os dois cartões do mesmo caractere (义 e 音) não entram como novos no mesmo dia.
  - Ordem dos novos = posição de entrada do TSV, a mesma do Anki.
  - Progresso em `localStorage` (`xzw:srs:v1`): estado FSRS por cartão e lista de respostas (cartão, nota, momento), guardada para estatística e otimização futura dos parâmetros. Limpar os dados do site apaga o histórico, por isso `/praticar/` tem exportar, importar (substitui, com confirmação) e apagar. O histórico do site é separado do Anki.
  - `/praticar/` mostra, por baralho, quantos cartões vencem hoje, quantos novos entram e quantos já foram vistos.

## Downloads

- Um `.apkg` por baralho principal (Componentes, Caracteres, Palavras, Padrões, Gramática) além do pacote completo da leva. Exige que `03_pacote.py` passe a gerar um pacote por baralho; os IDs estáveis garantem que importar o completo depois de um parcial não duplica notas.
- CSV de cada tipo de nota, `.zip` de mídia e `flashcards/creditos.md`.
- Os links apontam para os arquivos do Release mais recente; a página lista também as levas anteriores.
- **Publicar uma leva:** depois de `03_pacote.py`, rodar `flashcards/scripts/04_release.py`. Ele cria o Release `baralhos-<leva>` (ou substitui os arquivos, se a leva já existe) com o .apkg, o zip de mídia e o `creditos.md`. Os anexos têm nome ASCII (`xuezhongwen-hsk1-2.apkg`) porque o GitHub apaga caracteres chineses do nome. O site só mostra mídia e pacote novos depois do Release e de um novo build (push ou execução manual do workflow).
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
6. `.apkg` por baralho em `03_pacote.py`.
