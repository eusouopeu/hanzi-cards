# Análises, planilhas e infográficos

Contagens e estatísticas sobre o vocabulário, os caracteres e a língua, para estudar e para alimentar os outros produtos (os flashcards usam as planilhas como entrada).

## Estrutura

- `analises/scripts/NN_nome.py`: um script por análise, numerado na ordem de execução. Ordem, ambiente e o que cada um gera: [`analises/scripts/README.md`](../../analises/scripts/README.md).
- `analises/logs/`: um log por execução (ver [`../_comum/dados-rastreaveis.md`](../_comum/dados-rastreaveis.md)).
- `analises/planilhas/`: um .xlsx por análise; a versão anterior vai para `analises/planilhas/arquivo/`.
- `analises/infograficos/`: figuras finais (SVG e PNG) com o script que as gerou.

## Planilhas

- **Abas:** `LEIA-ME` (o que mede, script e log de origem, regras de derivação, fontes com SHA-256, como gerar de novo), `Resumo` (só fórmulas sobre as abas de dados), `Verificação` quando o número for publicado em algum lugar (publicado × calculado, OK/DIFERENTE, motivo) e as abas de dados.
- **Fórmulas vivas:** COUNTIFS, MINIFS, SUMPRODUCT, INDEX/MATCH sobre as abas de dados; nada de valor calculado colado. Recalcular no LibreOffice (`04_recalcular_e_conferir.py`) antes de entregar.
- **Cor da fonte diz a origem do dado:** azul = copiado da fonte bruta; roxo = derivado pelo script (regra no LEIA-ME); preto = fórmula; verde = fórmula que só traz valor de outra aba.
- **Formatação visual:** skill `formatacao-tabelas-xlsx` (fonte, bordas, alinhamento, formato numérico). Cabeçalho atual: Arial 10 negrito, branco sobre `#404040`.
- **Números:** decimal com vírgula e milhar com ponto quando o resultado for para texto em português.

## Infográficos

- Seguir a skill `dataviz` antes de desenhar qualquer gráfico.
- Cores e tipografia de [`../_comum/design-tokens.md`](../_comum/design-tokens.md): roxo para a série principal (`purple-700`), tons de roxo para séries secundárias, cinza `gray-400` para comparação; fonte Noto Sans SC.
- Texto do infográfico em português com o termo chinês ao lado (`形声字 fono-semânticos`), salvo pedido de versão só em chinês.
- Cada infográfico cita a fonte e a planilha de origem no rodapé.
