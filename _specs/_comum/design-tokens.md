# Variáveis de cor e tamanho

Como usar estes valores: padrão único em `~/Codigos/_shared/design-standards.md` e perfil do hub em [`estetica.md`](estetica.md).

Paleta do hub. Nasceu na apresentação de dezembro de 2026 e vale também para infográficos e flashcards (só as cores e a fonte; tamanhos e estrutura de frame são do Figma). A regra "só fotos, nunca emoji" abaixo é dos slides; nos flashcards vale [`imagens-e-licencas.md`](imagens-e-licencas.md).

As variáveis estão no Figma, na coleção **`HSK tokens`** (modo `Padrão`), e já estão vinculadas aos elementos dos dois decks e dos componentes. Elemento novo usa só valores desta lista, vinculados à variável; valor fora da lista precisa de motivo.

Fonte dos slides e dos cartões: **Noto Sans SC** (Regular, Medium, Bold; Black só na capa). No site, a interface usa Noto Sans e o chinês Noto Sans SC (`--font` e `--font-zh` em `site/src/styles/tokens.css`), com altura de linha de 120% em todo texto (só hanzi grande em destaque usa menos).

## Cores

A apresentação não separa mais "fácil" e "difícil": tudo é roxo ou cinza. Verde, vermelho, dourado e azul não entram mais.

| Variável | Hex | Uso |
|---|---|---|
| `color/accent/purple-50` | `#FAF5FF` | Fundo de todos os slides; card da base (ex.: 鼠) |
| `color/accent/purple-100` | `#F3E8FF` | Trilha de barra, linha destacada de tabela, etiqueta clara |
| `color/accent/purple-300` | `#D8B4FE` | Série de dados mais fraca (ex.: 象形字) |
| `color/accent/purple-400` | `#C084FC` | Borda do card da base; barras secundárias |
| `color/accent/purple-500` | `#A855F7` | Série de dados intermediária (ex.: 指事字 · 会意字) |
| `color/accent/purple-700` | `#7E22CE` | Destaque principal: badge, barra principal, hanzi da base, borda da foto do resultado |
| `color/accent/purple-800` | `#6B21A8` | Destaque escuro (antigo vermelho) |
| `color/surface/card` | `#FFFFFF` | Cards e card do resultado |
| `color/surface/tile` | `#F3F4F6` | Peças, placeholders de imagem |
| `color/surface/warm` e `soft` | `#F9FAFB` | Linhas zebradas, blocos de apoio |
| `color/border/default` | `#E5E7EB` | Borda de card, de peça e da foto das partes |
| `color/text/ink` · `ink-strong` | `#111827` · `#1F2937` | Texto principal, hanzi |
| `color/text/muted` · `muted-2` | `#6B7280` · `#4B5563` | Pinyin, legenda, nota de rodapé |
| `color/neutral/gray-400` | `#9CA3AF` | Barras neutras de comparação |

As variáveis antigas `color/bg/*`, `color/brand/*` e `color/accent/{red,gold,blue}*` ficaram com valores roxos só por segurança; não devem ser usadas em elemento novo.

### Padrão das famílias de palavras (slides 2.1 a 2.3)

- **Base** (ex.: 鼠): card `purple-50` com borda `purple-400`, foto com borda `purple-700`, hanzi em `purple-700`.
- **Ramo**: `+ parte = resultado`. A parte é foto com borda cinza e rótulo (hanzi + pinyin), sem card. O resultado é card branco com borda cinza e foto com borda `purple-700`; o caractere da base aparece em `purple-700` dentro da palavra.
- **Só fotos, nunca emoji.** Fotos quadradas do Wikimedia Commons, com crédito em `arquivo/apresentacao-261201/Créditos das imagens.md`.

## Tamanhos

| Grupo | Variáveis | Uso típico |
|---|---|---|
| `font/size/*` | 16, 18, 20, 22, 24, 26, 28, 30, 32, 36, 40, 42, 44, 52, 54, 56, 64, 72, 88, 96 | 72 título do slide; 36–42 título de card e hanzi de peça; 28–30 pinyin; 22–24 legenda; 16–18 nota de rodapé; 88–96 hanzi em destaque |
| `radius/*` | 6, 8, 14, 16, 20, 24, 28, `pill` (999) | 28 card; 20 foto e peça; 14–16 etiqueta; `pill` badge |
| `space/*` | 4, 6, 8, 10, 12, 16, 20, 24, 28, 40, 48, 96, 120 | 40 padding de card; 48 gap entre cards; 96/120 margem do slide (vertical/horizontal) |
| `stroke/*` | 2, 4 | 2 borda de card e peça; 4 destaque |
| `layout/*` | `slide-width` 1920, `slide-height` 1080, `notes-width` 640 | Medidas da linha de slide |

## Estrutura

Todo frame usa Auto Layout (regra global): posição por padding, gap e alinhamento; sobreposição com `layoutPositioning = 'ABSOLUTE'` dentro de pai com Auto Layout.
