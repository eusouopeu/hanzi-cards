# 学中文 · Estudos de China e mandarim

Hub de geração de conteúdo de estudo de mandarim e da China: flashcards, análises de dados, planilhas e infográficos. O objetivo é **estudar chinês**; os produtos não são sobre um trabalho específico.

Repositório: `github.com/eusouopeu/estudos-china-mandarim` (público). Antes de mexer: `git pull`. Depois de cada rodada: commit e `git push`.

## Antes de qualquer pedido, ler a spec do produto

| Pedido | Ler |
|---|---|
| Qualquer coisa (regras que valem para todos) | [`_specs/_comum/`](_specs/_comum/) |
| Flashcards, baralhos Anki, CSV, apkg | [`_specs/flashcards/`](_specs/flashcards/) |
| Contagens, planilhas, gráficos, infográficos | [`_specs/analises/`](_specs/analises/) |
| Apresentação de 1º de dezembro de 2026 (encerrada) | [`_specs/apresentacao-261201/`](_specs/apresentacao-261201/) |

Pedido de um tipo novo de produto: criar `_specs/<produto>/README.md` e uma linha nesta tabela antes de gerar.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `_specs/` | Só instruções de como gerar cada produto. Nunca saídas. |
| `_dados/brutos/` | Fontes baixadas, somente leitura, com `MANIFESTO.json` (URL, data, SHA-256). Compartilhadas por todos os produtos. |
| `_dados/derivados/` | Intermediários regeráveis. |
| `analises/` | `scripts/` (numerados, com `comum.py`), `logs/`, `planilhas/` (xlsx com fórmulas vivas), `infograficos/`. |
| `flashcards/` | `scripts/`, `logs/`, `csv/` (fonte da verdade dos baralhos); `midia/` e `apkg/` ficam fora do git. |
| `arquivo/` | Projetos encerrados, guardados como estavam. Não recebem mudança sem pedido. |

## Estilo das respostas no chat

Caveman intermediário (entre o full e o ultra da skill `caveman`), só nas respostas do chat:

- **Base full:** sem artigos, frases em fragmento, palavras curtas, sem enrolação nem narração de ferramenta.
- **Do ultra, só "cada fato uma vez":** sem recapitulação, sem repetir o mesmo dado em duas seções.
- **Conjunções ficam** (porque, mas, senão, então): o porquê de cada decisão e de cada ressalva aparece explícito.
- **Listas e tabelas** só quando têm estrutura real.
- Sem abreviação inventada e sem setas (→).

Fora do chat vale prosa normal: commits, specs, CLAUDE.md, memórias, READMEs e documentos. Avisos de segurança e confirmações de ação irreversível também saem em prosa normal.

## Regras do hub

- Dados rastreáveis: ver [`_specs/_comum/dados-rastreaveis.md`](_specs/_comum/dados-rastreaveis.md).
- Nível de referência do estudante: ver [`_specs/_comum/nivel-do-estudante.md`](_specs/_comum/nivel-do-estudante.md).
- Imagens só com licença livre e crédito: ver [`_specs/_comum/imagens-e-licencas.md`](_specs/_comum/imagens-e-licencas.md).
- Cores e tipografia: [`_specs/_comum/design-tokens.md`](_specs/_comum/design-tokens.md).
