# Apresentação HSK-4 · 学中文，难不难？

Apresentação oral em mandarim, montada no Figma (arquivo `vj0WAAbgmT6e5casgv2q32`, página `slides`).

Antes de mexer nos slides, ler as instruções em `_docs/`:

- [`_docs/sincronizacao-decks.md`](_docs/sincronizacao-decks.md): o deck PT (9:181) sempre espelha o deck CN (4:7).
- [`_docs/idioma-dos-slides.md`](_docs/idioma-dos-slides.md): slides finais só em mandarim; significado por imagem, figura ou emoji.
- [`_docs/design-tokens.md`](_docs/design-tokens.md): variáveis de cor e tamanho da coleção `HSK tokens`.
- [`_docs/anotacoes-no-figma.md`](_docs/anotacoes-no-figma.md): **ler antes de aplicar qualquer anotação.** Anotação é um exemplo de padrão: aplicar a todos os elementos equivalentes nos dois decks, propagar efeitos colaterais, diff CN × PT e screenshot de tudo o que mudou antes de entregar.

Outros arquivos: `Pesquisa - dados e exemplos.md` (dados e fontes) e `Créditos das imagens.md` (licenças das fotos).

Dados: toda contagem nova vira script em `_scripts/` (log em `_logs/`, fontes somente leitura em `_dados/brutos/` com SHA-256, resultado em `_dados/planilhas/` com fórmulas vivas). Ver [`_scripts/README.md`](_scripts/README.md).

Site de prática das falas: `~/Codigos/web/hsk4-oral` (público, GitHub Pages https://eusouopeu.github.io/hsk4-oral/). Mudou o roteiro .docx, rodar `python3 scripts/extrair_frases.py "<roteiro>.docx"` lá e dar push.

Repositório: `github.com/eusouopeu/hsk-4` (público; página em https://eusouopeu.github.io/hsk-4/, gerada por `_scripts/gerar_pagina.py`, rodar de novo quando o roteiro mudar), para trabalhar em mais de um computador. Antes de mexer: `git pull`. Depois de cada rodada: commit e `git push`, para a versão mais nova nunca ficar presa num computador só. O Figma já vive na nuvem; o repositório guarda roteiro, dados, scripts e docs.
