# Anotações no Figma: como interpretar e aplicar

O Pedro anota de forma curta ("ajeite essa tabela", "fundo branco"). A anotação aponta **um exemplo de um problema**, não o único lugar onde ele existe. O trabalho só termina quando o problema não aparece em mais nenhum slide dos dois decks.

## 1 Ler a anotação como regra, não como nó

- **"Esse", "desse tipo", "esse card"** = todos os elementos com o mesmo papel: mesmo nome-base (`Base 家`, `Base 鼠`, `Base 性`… são todos "Base"), mesma estrutura ou mesmo componente visual, em todos os slides, nos dois decks.
- **Elemento que ele editou à mão + "passe para os demais"**: o nó editado é o modelo. Copiar **todas** as propriedades dele (preenchimento, borda, raio, padding, gap, alinhamento, tamanhos, fontes, cores do texto, nome do frame), não só a que parece óbvia. Conferir por script: comparar as propriedades do modelo com as de cada equivalente e listar o que ainda difere.
- **"Ajeite", "arrume", "melhore"** sem dizer o quê: procurar tudo o que está fora do padrão do deck naquele elemento (transbordo, coluna vazia, alinhamento, cor fora dos tokens, espaço morto) e corrigir tudo; dizer no fechamento o que foi mudado.
- **Mudança feita por ele no slide** (sem anotação) é decisão: vira padrão para os elementos equivalentes e para o deck espelho.

## 2 Propagar o efeito colateral

Toda mudança de medida mexe nos vizinhos. Depois de alargar, estreitar ou transpor algo, conferir os outros elementos do mesmo slide (barras que passam a transbordar, colunas que ficam apertadas) e repetir a correção onde o mesmo layout aparece em outros slides.

## 3 Sincronizar PT a partir do CN, sempre por diff

Ao fim de cada rodada, rodar um diff estrutural CN × PT ignorando o texto (tipo do nó, preenchimento e variável, borda, raio, gap, tamanho de fonte, opacidade, visibilidade). Toda diferença que não seja de idioma é corrigida no PT copiando do CN. Se a estrutura divergir, reclonar o slide CN no PT e reaplicar só os textos em português (ver `sincronizacao-decks.md`).

## 4 Armadilhas técnicas conhecidas

- **Variável de cor**: ao usar `setBoundVariableForPaint`, gravar no paint a cor já resolvida da variável. Com a cor-base errada (branco), o Figma pode renderizar o elemento com a cor-base, e um selo roxo vira um selo branco invisível.
- **Clones carregam anotações**: ao clonar um nó anotado, a anotação vai junto. Uma anotação num nó criado pelo agente pode ser cópia; antes de apagá-la, confirmar visualmente que o pedido original foi atendido no slide de destino.
- Fontes precisam estar carregadas antes de mudar `characters`, `textAutoResize` ou cor de texto.

## 5 Conferência antes de entregar

1. Screenshot de **todos** os slides tocados direta ou indiretamente (inclusive os que só receberam a propagação), nos dois decks.
2. Procurar: elemento invisível ou sem cor, texto cortado ou quebrado fora do previsto, barra ou tabela passando da borda, espaço morto grande, diferenças entre CN e PT.
3. Diff CN × PT limpo (só diferenças de idioma).
4. Nenhum frame com `layoutMode = 'NONE'`; nenhuma anotação resolvida sobrando.
5. No fechamento: listar, por anotação, onde foi aplicada (quantos elementos, quais slides) e o que foi corrigido por iniciativa própria.
