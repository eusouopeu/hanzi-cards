"""Famílias de radical no HSK 1-6: caracteres por nível, papel do radical e palavras que usam a família.

Entradas: Make Me a Hanzi (radical, etimologia, pinyin, definição) e listas do HSK 2.0 (níveis 1 a 6).
Saída: analises/planilhas/radicais_familias.xlsx (abas LEIA-ME, Resumo, Famílias, Caracteres), com
Resumo e Famílias em fórmulas COUNTIFS, MINIFS e SUM sobre a aba Caracteres.

Regras:
- Universo e nível: os do 05_consistencia_radicais.py (todo caractere distinto das palavras
  do HSK 2.0; nível da primeira palavra em que aparece).
- Família: o campo "radical" do Make Me a Hanzi com as variantes juntas pela função familia
  do script 05 (亻+人, 扌+手, 氵+水 etc.).
- Papel do radical no caractere: a função papel do script 05 ("semântico", "fonético",
  "ideográfico", "próprio radical", "só classificação"). "Dá o sentido" na aba Famílias
  soma semântico, ideográfico e próprio radical: os casos em que o radical faz parte da
  ideia do caractere, e não só do lugar dele no dicionário.
- Palavras da família (aba Caracteres, coluna Palavras): quantas palavras distintas do HSK
  1-6 têm o caractere; a aba Famílias soma essas contagens (uma palavra com dois caracteres
  da mesma família conta duas vezes).
- Ordem: famílias por número de caracteres no HSK 1-6 (desc), depois código; caracteres por
  nível, depois código. Só entram na aba Famílias as famílias com dois ou mais caracteres.
- O quanto o radical acerta o sentido, palavra por palavra da definição, está no
  radicais_consistencia.xlsx (script 05); esta planilha não repete aquela medida.

Uso: <python do venv> analises/scripts/15_radicais_familias.py
"""
import importlib.util
import json
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

spec = importlib.util.spec_from_file_location("c05", Path(__file__).resolve().parent / "05_consistencia_radicais.py")
c05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c05)

SAIDA = PLANILHAS / "radicais_familias.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
PCT = "0.0%"
MIN_FAMILIA = 2


def cabecalho(ws, linha, nomes):
    for j, t in enumerate(nomes, 1):
        x = ws.cell(linha, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def main():
    log = Log(__file__)
    ids = ["makemeahanzi"] + [f"hsk{n}" for n in range(1, 7)]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    nivel, n_palavras, distintas = {}, Counter(), set()
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            for c in w["hanzi"]:
                nivel.setdefault(c, n)
            distintas.add(w["hanzi"])
    for h in distintas:
        for c in set(h):
            n_palavras[c] += 1
    mm = {}
    for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        mm[d["character"]] = d

    linhas = []
    for c in sorted(nivel, key=lambda x: (nivel[x], ord(x))):
        d = mm.get(c)
        if not d:
            continue
        fam = c05.familia(d["radical"])
        linhas.append({"c": c, "n": nivel[c], "py": ", ".join(d.get("pinyin") or []), "rad": d["radical"], "fam": fam,
                       "papel": c05.papel(d, fam), "pal": n_palavras[c]})
    log.linha(f"Caracteres do HSK 1-6: {len(nivel)} · com verbete: {len(linhas)}")
    por_fam = defaultdict(list)
    for l in linhas:
        por_fam[l["fam"]].append(l)
    familias = sorted((f for f, v in por_fam.items() if len(v) >= MIN_FAMILIA), key=lambda f: (-len(por_fam[f]), ord(f[0])))
    log.linha(f"Famílias: {len(por_fam)} · com {MIN_FAMILIA}+ caracteres: {len(familias)}")
    for p, k in Counter(l["papel"] for l in linhas).most_common():
        log.linha(f"Papel {p}: {k}")

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script (regras acima). Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/15_radicais_familias.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    wc = wb.create_sheet("Caracteres")
    cabecalho(wc, 1, ["Caractere", "Nível", "Pinyin", "Radical", "Família", "Papel do radical", "Palavras"])
    for i, l in enumerate(linhas, 2):
        for j, (v, cor) in enumerate([(l["c"], AZUL), (l["n"], AZUL), (l["py"], AZUL), (l["rad"], AZUL), (l["fam"], ROXO),
                                       (l["papel"], ROXO), (l["pal"], ROXO)], 1):
            wc.cell(i, j, v).font = Font(name=FONTE, size=10, color=cor)
    ult = len(linhas) + 1
    C = lambda col: f"Caracteres!${col}$2:${col}${ult}"  # noqa: E731
    wc.freeze_panes = "A2"

    wf = wb.create_sheet("Famílias", 1)
    cab = ["Família", "Pinyin", "Caracteres"] + [f"HSK {n}" for n in range(1, 7)] + \
          ["Primeiro nível", "Dá o sentido", "Só classificação", "Palavras", "Caracteres da família"]
    cabecalho(wf, 1, cab)
    for i, f in enumerate(familias, 2):
        wf.cell(i, 1, f).font = Font(name=FONTE, size=10, color=ROXO)
        wf.cell(i, 2, ", ".join((mm.get(f) or {}).get("pinyin") or [])).font = Font(name=FONTE, size=10, color=AZUL)
        wf.cell(i, 3, f"=COUNTIF({C('E')},A{i})").font = Font(name=FONTE, size=10)
        for n in range(1, 7):
            wf.cell(i, 3 + n, f"=COUNTIFS({C('E')},A{i},{C('B')},{n})").font = Font(name=FONTE, size=10)
        wf.cell(i, 10, f"=_xlfn.MINIFS({C('B')},{C('E')},A{i})").font = Font(name=FONTE, size=10)
        x = wf.cell(i, 11, f'=(COUNTIFS({C("E")},A{i},{C("F")},"semântico")+COUNTIFS({C("E")},A{i},{C("F")},"ideográfico")'
                           f'+COUNTIFS({C("E")},A{i},{C("F")},"próprio radical"))/C{i}')
        x.font, x.number_format = Font(name=FONTE, size=10), PCT
        x = wf.cell(i, 12, f'=COUNTIFS({C("E")},A{i},{C("F")},"só classificação")/C{i}')
        x.font, x.number_format = Font(name=FONTE, size=10), PCT
        wf.cell(i, 13, f"=SUMIF({C('E')},A{i},{C('G')})").font = Font(name=FONTE, size=10)
        wf.cell(i, 14, " ".join(l["c"] for l in por_fam[f])).font = Font(name=FONTE, size=10, color=ROXO)
    ultf = len(familias) + 1
    Fm = lambda col: f"Famílias!${col}$2:${col}${ultf}"  # noqa: E731
    wf.freeze_panes = "B2"
    wf.column_dimensions["N"].width = 50

    wr = wb.create_sheet("Resumo", 1)
    cabecalho(wr, 1, ["Nível", "Caracteres", "Famílias (2+) que aparecem", "Famílias (2+) novas", "Radical dá o sentido",
                      "Só classificação"])
    for r, n in enumerate(range(1, 7), 2):
        wr.cell(r, 1, f"HSK {n}").font = Font(name=FONTE, size=10, bold=True)
        wr.cell(r, 2, f"=COUNTIF({C('B')},{n})").font = Font(name=FONTE, size=10)
        col = "DEFGHI"[n - 1]
        wr.cell(r, 3, f'=COUNTIF({Fm(col)},">0")').font = Font(name=FONTE, size=10)
        wr.cell(r, 4, f"=COUNTIF({Fm('J')},{n})").font = Font(name=FONTE, size=10)
        x = wr.cell(r, 5, f'=(COUNTIFS({C("B")},{n},{C("F")},"semântico")+COUNTIFS({C("B")},{n},{C("F")},"ideográfico")'
                          f'+COUNTIFS({C("B")},{n},{C("F")},"próprio radical"))/B{r}')
        x.font, x.number_format = Font(name=FONTE, size=10), PCT
        x = wr.cell(r, 6, f'=COUNTIFS({C("B")},{n},{C("F")},"só classificação")/B{r}')
        x.font, x.number_format = Font(name=FONTE, size=10), PCT
    r = 8
    wr.cell(r, 1, "HSK 1-6").font = Font(name=FONTE, size=10, bold=True)
    wr.cell(r, 2, f"=COUNTA({C('A')})").font = Font(name=FONTE, size=10)
    wr.cell(r, 3, f"=COUNTA({Fm('A')})").font = Font(name=FONTE, size=10)
    wr.cell(r, 4, "=SUM(D2:D7)").font = Font(name=FONTE, size=10)
    x = wr.cell(r, 5, f'=(COUNTIF({C("F")},"semântico")+COUNTIF({C("F")},"ideográfico")+COUNTIF({C("F")},"próprio radical"))/B{r}')
    x.font, x.number_format = Font(name=FONTE, size=10), PCT
    x = wr.cell(r, 6, f'=COUNTIF({C("F")},"só classificação")/B{r}')
    x.font, x.number_format = Font(name=FONTE, size=10), PCT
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
