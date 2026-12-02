# Scripts de dados da apresentação

Todo número da pesquisa (`arquivo/apresentacao-261201/Pesquisa - dados e exemplos.md`) deve poder ser refeito a partir daqui.

## Pastas

| Pasta | Conteúdo | Regra |
|---|---|---|
| `analises/scripts/` | Scripts numerados na ordem de execução | Mudou a regra de cálculo, muda o script (nunca a planilha à mão) |
| `analises/logs/` | Um log por execução: data, versão do Python, SHA-256 do script, das entradas e das saídas | Nunca apagar |
| `_dados/brutos/` | Fontes baixadas, somente leitura, com `MANIFESTO.json` (URL, data, SHA-256) | Nunca editar; os scripts param se o SHA-256 mudar |
| `_dados/derivados/` | CSVs intermediários gerados pelos scripts | Pode ser regerado |
| `analises/planilhas/` | `hsk_dados_consolidados.xlsx`, `radicais_consistencia.xlsx`, `afixos.xlsx`, `radicais_por_nivel.xlsx`, `grade_fonetica.xlsx`, `silabas_e_familias.xlsx`, `colunas_radicais.xlsx` e `conexoes_hsk1a3/4/6.xlsx`, com fórmulas vivas | Versões anteriores vão para `arquivo/` |

## Ordem

```bash
python3 -m venv ~/.venvs/hsk && ~/.venvs/hsk/bin/pip install -r analises/scripts/requirements.txt
python3 analises/scripts/01_baixar_fontes.py                 # só baixa o que falta; confere o resto
~/.venvs/hsk/bin/python analises/scripts/02_vocabulario_apresentacao.py
~/.venvs/hsk/bin/python analises/scripts/03_montar_planilha.py
~/.venvs/hsk/bin/python analises/scripts/04_recalcular_e_conferir.py   # precisa do LibreOffice
~/.venvs/hsk/bin/python analises/scripts/05_consistencia_radicais.py   # gera radicais_consistencia.xlsx
~/.venvs/hsk/bin/python analises/scripts/06_afixos.py               # gera afixos.xlsx (家, 可, 反, 非, 有)
~/.venvs/hsk/bin/python analises/scripts/07_radicais_por_nivel.py    # gera radicais_por_nivel.xlsx (slide 1.5); recalcular no LibreOffice
~/.venvs/hsk/bin/python analises/scripts/08_grade_fonetica.py         # gera grade_fonetica.xlsx (4 fonéticos × 4 semânticos); recalcular no LibreOffice
~/.venvs/hsk/bin/python analises/scripts/09_silabas_e_familias.py    # gera silabas_e_familias.xlsx (sílabas por nível, slide 1.2; famílias de 工 e 学, slides 3.1 e 3.2); recalcular no LibreOffice
~/.venvs/hsk/bin/python analises/scripts/10_colunas_radicais.py       # gera colunas_radicais.xlsx (3 colunas de 2 fonéticos × 3 radicais, slide 2.6); recalcular no LibreOffice
~/.venvs/hsk/bin/python analises/scripts/11_conexoes_hsk.py 6         # gera conexoes_hsk1a6.xlsx (15 caracteres que formam mais palavras, com traços); aceita 3 ou 4; recalcular no LibreOffice
~/.venvs/hsk/bin/python analises/scripts/12_roteiro_niveis.py           # gera roteiro_niveis.xlsx (caracteres HSK 4-6 nas falas do roteiro); recalcular no LibreOffice
~/.venvs/hsk/bin/python analises/scripts/13_fonetico_regularidade.py  # gera fonetico_regularidade.xlsx (quanto o fonético acerta o som, por família)
~/.venvs/hsk/bin/python analises/scripts/14_tons.py                    # gera tons.xlsx (pares de tons, mudanças de tom na fala, pares mínimos)
~/.venvs/hsk/bin/python analises/scripts/15_radicais_familias.py       # gera radicais_familias.xlsx (famílias de radical por nível e papel do radical)
```

## A planilha

- **Resumo**: todas as tabelas da pesquisa, em fórmulas (COUNTIFS, MINIFS, SUMPRODUCT) sobre as abas de dados.
- **Verificação**: cada número publicado na pesquisa ao lado do calculado, com OK/DIFERENTE e o motivo de cada diferença.
- **Palavras**, **Caracteres**, **Tongyong**, **Vocabulário**: dados de base. Azul = copiado da fonte; roxo = derivado pelo script (regra no LEIA-ME da planilha); preto = fórmula; verde = vínculo com outra aba.

## O que ainda não é reproduzido

- Radicais por nível da lista drkameleon, “peças novas” (§3)
  e a lista de 13 pares opostos: ainda sem script.
- Tons de Zhang e Lai (2010) e demais números de artigos são citações, não contagens; ficam só na pesquisa.
- `gerar_pagina.py`: gera o `index.html` (página do GitHub Pages) a partir do roteiro; rodar de novo quando o roteiro mudar.
