# Sincronização dos decks

O deck em português sempre fica sincronizado com o deck em mandarim. O deck em mandarim é a fonte: toda mudança começa nele e é repetida no deck PT na mesma rodada de trabalho.

## Onde estão

Arquivo Figma `vj0WAAbgmT6e5casgv2q32` (HSK), página `slides` (0:1).

| Deck | Nó | Uso |
|---|---|---|
| `Deck · 学中文，难不难？` | 4:7 | Fonte, o que vai para a apresentação |
| `Deck PT · Aprender chinês: difícil ou não?` | 9:181 | Espelho traduzido, para ensaio e consulta |

Cada linha dos decks é um frame horizontal com o slide (1920 × 1080) e o painel "Notas do apresentador" (640 px de largura).

## Regras

1. **Mesma ordem e mesma quantidade de linhas.** A linha *n* do deck PT corresponde à linha *n* do deck CN, inclusive rascunhos e slides ocultos.
2. **Nomes espelhados.** A linha PT se chama `PT · <nome da linha CN>`, e o slide, `<nome do slide CN> (PT)`.
3. **Mesmo layout.** O slide PT é um clone do slide CN; muda só o texto. Fotos, cores e medidas são os mesmos.
4. **O que se traduz:** títulos, badges de seção (1.1, 2.3…), rótulos de cards, legendas e notas de rodapé. Hanzi e pinyin dos exemplos continuam iguais. No deck PT, os exemplos podem ganhar o significado em português abaixo do pinyin.
5. **Notas do apresentador:** já são escritas em português no deck CN e são copiadas iguais para o PT.
6. **Conferir depois de traduzir:** o português é mais longo que o chinês; nenhum texto pode passar da borda do card ou quebrar linha fora do previsto. Encurtar a tradução, nunca o layout.

## Como sincronizar

1. Clonar a linha CN alterada para dentro de 9:181 e apagar a linha PT antiga.
2. Traduzir os textos do clone conforme a regra 4.
3. Reordenar o deck PT para seguir a ordem do CN.
4. Tirar screenshot do slide PT e conferir quebras e transbordos.

## Painéis de roteiro (desde 1º de dezembro de 2026)

Cada linha tem um terceiro painel, à direita das notas (760 px, Auto Layout, uma camada de texto `Fala n` por fala, na ordem do roteiro .docx):

| Deck | Painel | Conteúdo |
|---|---|---|
| CN (4:7) | `Roteiro · 中文` | hanzi (24 px) + pinyin (20 px, `color/text/muted`) |
| PT (9:181) | `Roteiro · PT` | só o português; é aqui que o Pedro edita |

As perguntas para a turma ficam no fim do painel da conclusão. O deck PT foi deslocado para x = 3916 e o `Arquivado` para a direita dele.

**Fluxo de edição:** o Pedro muda o texto em `Roteiro · PT`. Na rodada seguinte:

1. Ler as falas do painel PT e comparar com o português do roteiro .docx (fala a fala, pela ordem).
2. Para cada fala mudada, reescrever o hanzi e o pinyin no painel `Roteiro · 中文` da mesma linha, com vocabulário até o HSK 3 (ver `analises/scripts/12_roteiro_niveis.py`). Fala nova ou apagada no PT vira `Fala n` nova ou apagada no CN.
3. Levar hanzi, pinyin e português para o roteiro .docx (cada fala é um parágrafo de três runs separados por quebra de linha) e rodar o extrator do site `hsk4-oral`.
4. Se a fala mudou algo que o slide mostra, ajustar o slide CN e o PT.
