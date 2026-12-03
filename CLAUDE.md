# 学中文 · Estudos de China e mandarim

Hub de geração de conteúdo de estudo de mandarim e da China: flashcards, análises de dados, planilhas e infográficos. O objetivo é **estudar chinês**; os produtos não são sobre um trabalho específico.

Repositório: `github.com/eusouopeu/hanzi-cards` (público). Antes de mexer: `git pull`. Depois de cada rodada: commit e `git push`.

## Antes de qualquer pedido, ler a spec do produto

| Pedido | Ler |
|---|---|
| Qualquer coisa (regras que valem para todos) | [`_specs/_comum/`](_specs/_comum/) |
| Flashcards, baralhos Anki, CSV, apkg | [`_specs/flashcards/`](_specs/flashcards/) |
| Contagens, planilhas, gráficos, infográficos | [`_specs/analises/`](_specs/analises/) |
| Site no GitHub Pages (análises, prática e downloads) | [`_specs/site/`](_specs/site/) |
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

No início de toda sessão, antes da primeira resposta, invocar a skill `caveman` no modo **full** (`Skill caveman` com argumento `full`) e seguir as regras dela em todas as respostas do chat. Além dela, vale uma regra do modo ultra:

- **Cada fato uma vez:** sem recapitulação, sem repetir o mesmo dado em duas seções.

Fora do chat vale prosa normal: commits, specs, CLAUDE.md, memórias, READMEs e documentos. Avisos de segurança e confirmações de ação irreversível também saem em prosa normal.

## Regras do hub

- Dados rastreáveis: ver [`_specs/_comum/dados-rastreaveis.md`](_specs/_comum/dados-rastreaveis.md).
- Nível de referência do estudante: ver [`_specs/_comum/nivel-do-estudante.md`](_specs/_comum/nivel-do-estudante.md).
- Imagens só com licença livre e crédito: ver [`_specs/_comum/imagens-e-licencas.md`](_specs/_comum/imagens-e-licencas.md).
- Cores e tipografia: [`_specs/_comum/design-tokens.md`](_specs/_comum/design-tokens.md).
- Aparência, uso e estrutura: padrão único em `~/Codigos/apps/_shared/` (`design-standards.md`, `processo-de-design.md` e os de plataforma) e o perfil do hub em [`_specs/_comum/estetica.md`](_specs/_comum/estetica.md).
