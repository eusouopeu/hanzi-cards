# Dados rastreáveis

Vale para todo produto do hub (análises, flashcards, infográficos). Todo número, lista ou campo derivado precisa poder ser refeito a partir das fontes.

1. **Fonte bruta** em `_dados/brutos/`, baixada por `analises/scripts/01_baixar_fontes.py` e registrada no `MANIFESTO.json` (URL, data, SHA-256). Nunca editar; os scripts param se o SHA-256 mudar. Fonte nova entra pelo `01_baixar_fontes.py`.
2. **Script numerado** na pasta `scripts/` do produto, usando `analises/scripts/comum.py` (caminhos, `conferir_brutos`, `Log`). Mudou a regra, muda o script, nunca a saída à mão. Nada de código avulso no scratchpad: o scratchpad já foi apagado uma vez e levou os dados junto.
3. **Log por execução** na pasta `logs/` do produto: data, versões, SHA-256 do script, de cada entrada e de cada saída. Log nunca é apagado.
4. **Saída** com a regra de cálculo explicada (aba LEIA-ME na planilha, cabeçalho no CSV ou README na pasta). Versão anterior vai para `arquivo/` dentro da pasta de saída.

Os logs anteriores à reorganização de 2 de dezembro de 2026 citam os caminhos antigos (`_scripts/`, `_logs/`, `_dados/planilhas/`); eles são registro histórico e não são corrigidos.
