"""Palavras do roteiro que usam caracteres de nível HSK 4, 5 ou 6 (ou fora do HSK).

Pergunta: dá para simplificar as falas do roteiro? Interessam só as palavras
com algum caractere novo nos níveis 4 a 6. Palavra de nível 4 a 6 feita só de
caracteres dos níveis 1 a 3 (ex.: 发现, HSK 3, ou 声音, que já se lê com 声 e
音) fica de fora, porque os caracteres já são conhecidos.

Entradas: o roteiro .docx (linha em hanzi de cada fala) e as listas do HSK 2.0.
Saída: analises/planilhas/roteiro_niveis.xlsx (LEIA-ME, Resumo, Ocorrencias,
Caracteres), com o Resumo em COUNTIFS e o nível do caractere por INDEX/MATCH.

Regras:
- Fala: parágrafo do roteiro com hanzi na primeira linha (as outras duas são
  pinyin e português). O slide é o do último título "2.N SLIDE M"; as
  perguntas finais ficam como "Perguntas".
- Nível do caractere: nível da primeira palavra do HSK 2.0 em que aparece
  (mesma regra dos scripts 07 e 10); fora do HSK = 7.
- Palavra: segmentação gulosa pela palavra mais longa das listas HSK 1-6
  (até 6 caracteres); trecho sem palavra HSK vira caractere isolado. Nomes e
  palavras fora do HSK (乐高, 拉丁语) aparecem caractere a caractere.
- Ocorrência: cada caractere de nível 4 ou mais dentro de cada palavra de
  cada fala. A mesma palavra em duas falas conta duas vezes.

Uso: <python do venv> analises/scripts/12_roteiro_niveis.py
"""
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, RAIZ, Log, conferir_brutos  # noqa: E402

import docx  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Font, PatternFill  # noqa: E402

ROTEIRO = RAIZ / "arquivo" / "apresentacao-261201" / "Roteiro da apresentação - 学中文，难不难.docx"
SAIDA = PLANILHAS / "roteiro_niveis.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
HAN = re.compile(r"[一-鿿]")


def main():
    log = Log(__file__)
    ids = [f"hsk{n}" for n in range(1, 7)]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])
    log.entrada(ROTEIRO)

    nivel_c, nivel_p = {}, {}
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            nivel_p.setdefault(w["hanzi"], n)
            for c in w["hanzi"]:
                nivel_c.setdefault(c, n)
    niv = lambda c: nivel_c.get(c, 7)  # noqa: E731

    def segmentar(s):
        i, out = 0, []
        while i < len(s):
            for k in range(min(6, len(s) - i), 0, -1):
                if k == 1 or s[i:i + k] in nivel_p:
                    out.append(s[i:i + k])
                    i += k
                    break
        return out

    falas, slide = [], "?"
    for p in docx.Document(ROTEIRO).paragraphs:
        t = p.text.strip()
        m = re.match(r"^2\.\d+ SLIDE (\d+)", t)
        if m:
            slide = int(m.group(1))
            continue
        if t.startswith("3 PERGUNTAS"):
            slide = "Perguntas"
            continue
        linhas = t.split("\n")
        if len(linhas) >= 2 and HAN.search(linhas[0]):
            falas.append((slide, linhas[0].strip()))
    log.linha(f"Falas lidas: {len(falas)}")

    oc = []
    for k, (sl, f) in enumerate(falas, 1):
        for blocos in re.findall(r"[一-鿿]+", f):
            for w in segmentar(blocos):
                for c in w:
                    if niv(c) >= 4:
                        oc.append((sl, k, f, w, nivel_p.get(w, "fora"), c))
    log.linha(f"Ocorrências de caractere nível 4+: {len(oc)}")
    vistos = {}
    for sl, k, f, w, nw, c in oc:
        vistos.setdefault(w, (sl, nw, [x for x in w if niv(x) >= 4]))
    log.linha(f"Palavras distintas: {len(vistos)}")
    for w, (sl, nw, cs) in vistos.items():
        log.linha(f"  slide {sl}: {w} (palavra HSK {nw}) · " + " ".join(f"{c}={niv(c)}" for c in cs))

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script. Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/12_roteiro_niveis.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    chars = sorted({c for *_, c in oc}, key=lambda c: (niv(c), c))
    wc = wb.create_sheet("Caracteres")
    for j, t in enumerate(["Caractere", "Nível HSK (7 = fora)"], 1):
        x = wc.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    for i, c in enumerate(chars, 2):
        wc.cell(i, 1, c).font = Font(name=FONTE, size=10, color=AZUL)
        wc.cell(i, 2, niv(c)).font = Font(name=FONTE, size=10, color=ROXO)
    uc = len(chars) + 1

    wo = wb.create_sheet("Ocorrencias")
    cab = ["Slide", "Fala nº", "Fala", "Palavra", "Nível da palavra", "Caractere", "Nível do caractere"]
    for j, t in enumerate(cab, 1):
        x = wo.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    for i, (sl, k, f, w, nw, c) in enumerate(oc, 2):
        for j, v in enumerate([str(sl), k, f, w, nw, c], 1):
            wo.cell(i, j, v).font = Font(name=FONTE, size=10, color=AZUL if j <= 3 else ROXO)
        wo.cell(i, 7, f"=INDEX(Caracteres!$B$2:$B${uc},MATCH(F{i},Caracteres!$A$2:$A${uc},0))").font = \
            Font(name=FONTE, size=10)
    uo = len(oc) + 1
    wo.column_dimensions["C"].width = 60
    wo.freeze_panes = "A2"

    wr = wb.create_sheet("Resumo", 1)
    cab = ["Slide", "Ocorrências", "Nível 4", "Nível 5", "Nível 6", "Fora do HSK"]
    for j, t in enumerate(cab, 1):
        x = wr.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    R = lambda col: f"Ocorrencias!${col}$2:${col}${uo}"  # noqa: E731
    slides = list(dict.fromkeys(str(s) for s, *_ in oc))
    for i, s in enumerate(slides + ["Total"], 2):
        wr.cell(i, 1, s).font = Font(name=FONTE, size=10, bold=True)
        filtro = f'{R("A")},"{s}",' if s != "Total" else ""
        wr.cell(i, 2, f'=COUNTIFS({filtro}{R("G")},">=4")').font = Font(name=FONTE, size=10)
        for j, n in enumerate([4, 5, 6, 7], 3):
            wr.cell(i, j, f'=COUNTIFS({filtro}{R("G")},{n})').font = Font(name=FONTE, size=10)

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
