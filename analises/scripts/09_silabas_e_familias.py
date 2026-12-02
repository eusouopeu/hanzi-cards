"""Sílabas por palavra em cada nível do HSK 2.0 e famílias de palavras de 工 e 学 (slides 1.2 e 3.1).

Entradas: listas do HSK 2.0 (níveis 1 a 6).
Saída: analises/planilhas/silabas_e_familias.xlsx (abas LEIA-ME, Resumo,
Palavras), com o Resumo em fórmulas COUNTIFS sobre a aba Palavras.

Regras:
- Palavra: cada verbete das listas do HSK 2.0. Palavra repetida em dois
  níveis conta só no primeiro (o log lista as repetidas).
- Nível: o nível em que a palavra entra (não acumulado). A linha "HSK 1-6"
  soma os seis níveis.
- Sílabas: número de caracteres da palavra (=LEN), a mesma regra do
  03_montar_planilha.py; cada caractere é uma sílaba.
- Família de 工 / 学: palavras que têm o caractere em qualquer posição.
  "Começa" e "termina" separam 工X (工人) de X工 (手工).
- Palavras dos slides: cada palavra que aparece nos slides 3.1 recebe o
  nível do HSK em que entra, ou "fora do HSK".

Uso: <python do venv> analises/scripts/09_silabas_e_familias.py
"""
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

SAIDA = PLANILHAS / "silabas_e_familias.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
PCT = "0.0%"
FAMILIAS = ["工", "学"]
SLIDES = {
    "工": ["手工", "电工", "木工", "工人", "工厂", "工具", "工资", "工会", "工地"],
    "学": ["自学", "科学", "文学", "化学", "哲学", "数学", "学科", "学期", "学费"],
}


def main():
    log = Log(__file__)
    ids = [f"hsk{n}" for n in range(1, 7)]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    nivel, ordem, repetidas = {}, [], []
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            h = w["hanzi"]
            if h in nivel:
                repetidas.append(f"{h} ({nivel[h]} e {n})")
                continue
            nivel[h] = n
            ordem.append(h)
    log.linha(f"Palavras distintas: {len(ordem)} · repetidas ignoradas: {', '.join(repetidas) or 'nenhuma'}")

    def faixa(k):
        return "4+" if k >= 4 else str(k)

    for n in list(range(1, 7)) + [None]:
        sel = [h for h in ordem if n is None or nivel[h] == n]
        cont = {f: sum(1 for h in sel if faixa(len(h)) == f) for f in ["1", "2", "3", "4+"]}
        nome = f"HSK {n}" if n else "HSK 1-6"
        log.linha(f"{nome}: {len(sel)} palavras · " +
                  " · ".join(f"{f} sílaba(s) {k} ({k / len(sel):.1%})" for f, k in cont.items()))

    for f in FAMILIAS:
        fam = [h for h in ordem if f in h]
        log.linha(f"Família {f}: {len(fam)} palavras no HSK 1-6 · {' '.join(fam)}")
        for p in SLIDES[f]:
            log.linha(f"  slide {p}: {'HSK ' + str(nivel[p]) if p in nivel else 'fora do HSK'}")

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/09_silabas_e_familias.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    wp = wb.create_sheet("Palavras")
    cab = ["Palavra", "Nível", "Sílabas", "Faixa"] + [f"Tem {f}" for f in FAMILIAS]
    for j, t in enumerate(cab, 1):
        x = wp.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    for i, h in enumerate(ordem, 2):
        wp.cell(i, 1, h).font = Font(name=FONTE, size=10, color=AZUL)
        wp.cell(i, 2, nivel[h]).font = Font(name=FONTE, size=10, color=AZUL)
        wp.cell(i, 3, f"=LEN(A{i})").font = Font(name=FONTE, size=10)
        wp.cell(i, 4, f'=IF(C{i}>=4,"4+",TEXT(C{i},"0"))').font = Font(name=FONTE, size=10)
        for k, f in enumerate(FAMILIAS):
            wp.cell(i, 5 + k, f'=IF(ISNUMBER(FIND("{f}",A{i})),1,0)').font = Font(name=FONTE, size=10)
    ult = len(ordem) + 1
    R = lambda col: f"Palavras!${col}$2:${col}${ult}"  # noqa: E731
    wp.freeze_panes = "A2"

    wr = wb.create_sheet("Resumo", 1)
    cab = ["Nível", "1 sílaba", "2 sílabas", "3 sílabas", "4+ sílabas", "Palavras"]
    for j, t in enumerate(cab, 1):
        x = wr.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center")
    r = 2
    for n in list(range(1, 7)) + [None]:
        wr.cell(r, 1, f"HSK {n}" if n else "HSK 1-6").font = Font(name=FONTE, size=10, bold=True)
        filtro = f"{R('B')},{n}," if n else ""
        tot = f"=COUNTIFS({R('B')},{n})" if n else f"=COUNTA({R('A')})"
        wr.cell(r, 6, tot).font = Font(name=FONTE, size=10)
        for j, fx in enumerate(["1", "2", "3", "4+"]):
            c = wr.cell(r, 2 + j, f'=COUNTIFS({filtro}{R("D")},"{fx}")/F{r}')
            c.font, c.number_format = Font(name=FONTE, size=10), PCT
        r += 1
    r += 1
    for j, t in enumerate(["Família", "Palavras HSK 1-6", "Começa com", "Termina com"], 1):
        x = wr.cell(r, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    r += 1
    for k, f in enumerate(FAMILIAS):
        col = "EF"[k]
        wr.cell(r, 1, f).font = Font(name=FONTE, size=10, bold=True)
        wr.cell(r, 2, f"=SUM({R(col)})").font = Font(name=FONTE, size=10)
        wr.cell(r, 3, f'=COUNTIF({R("A")},"{f}*")').font = Font(name=FONTE, size=10)
        wr.cell(r, 4, f'=COUNTIF({R("A")},"*{f}")').font = Font(name=FONTE, size=10)
        r += 1
    wr.column_dimensions["A"].width = 12

    PLANILHAS.mkdir(parents=True, exist_ok=True)
    if SAIDA.exists():
        arq = PLANILHAS / "arquivo"
        arq.mkdir(exist_ok=True)
        shutil.copy2(SAIDA, arq / f"{SAIDA.stem}_{datetime.now():%Y%m%d_%H%M%S}.xlsx")
    wb.save(SAIDA)
    log.saida(SAIDA)
    log.fechar()


if __name__ == "__main__":
    main()
