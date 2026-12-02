"""Pares de tons das palavras do HSK 1-6, mudanças de tom (3-3, 不, 一) e pares mínimos de tom.

Entradas: listas do HSK 2.0 (níveis 1 a 6).
Saída: analises/planilhas/tons.xlsx (abas LEIA-ME, Resumo, Matriz, Pares mínimos, Palavras),
com Resumo e Matriz em fórmulas COUNTIFS sobre a aba Palavras.

Regras:
- Palavra: cada verbete das listas do HSK 2.0. Palavra repetida em dois níveis conta só no
  primeiro, como no 09_silabas_e_familias.py.
- Tons: o pinyin da lista vem separado por sílaba ("bàn gōng shì"); cada sílaba tem o tom do
  acento, e sílaba sem acento é tom neutro (0). É o tom de dicionário: a lista não escreve as
  mudanças de tom da fala.
- Par de tons: só palavras de duas sílabas, no formato "1º-2º" (3-4 = terceiro e quarto tom).
  A Matriz cruza o 1º tom (1 a 4) com o 2º (1 a 4 e neutro); a única palavra que começa com
  tom neutro fica fora da Matriz e aparece no log.
- Mudança de tom (coluna roxa "Muda na fala"): "3-3" quando duas sílabas seguidas têm o
  terceiro tom (a primeira vira segundo: 你好 ní hǎo); "不" quando 不 vem antes de quarto tom
  (vira bú: 不是 bú shì); "一" quando 一 vem antes de outra sílaba (yí antes de quarto tom,
  yì antes dos outros: 一样 yí yàng, 一起 yì qǐ). Palavra com mais de uma mudança lista
  todas, separadas por vírgula.
- Pares mínimos: palavras de duas ou mais sílabas com as mesmas sílabas sem tom e tons
  diferentes (练习 liàn xí × 联系 lián xì). Uma linha por grupo de sílabas, com as
  palavras na ordem de nível.

Uso: <python do venv> analises/scripts/14_tons.py
"""
import json
import shutil
import sys
import unicodedata
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

SAIDA = PLANILHAS / "tons.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
PCT = "0.0%"
MARCAS = {"̄": 1, "́": 2, "̌": 3, "̀": 4}


def tom(s: str) -> int:
    d = unicodedata.normalize("NFD", s)
    return next((t for m, t in MARCAS.items() if m in d), 0)


def sem_tom(s: str) -> str:
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()


def mudancas(hanzi: str, tons: list[int]) -> list[str]:
    out = []
    for i in range(len(tons) - 1):
        if tons[i] == 3 and tons[i + 1] == 3 and "3-3" not in out:
            out.append("3-3")
        if i < len(hanzi) - 1 and hanzi[i] == "不" and tons[i + 1] == 4 and "不" not in out:
            out.append("不")
        if i < len(hanzi) - 1 and hanzi[i] == "一" and tons[i + 1] and "一" not in out:
            out.append("一")
    return out


def cabecalho(ws, linha, nomes, col=1):
    for j, t in enumerate(nomes, col):
        x = ws.cell(linha, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def main():
    log = Log(__file__)
    ids = [f"hsk{n}" for n in range(1, 7)]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    palavras, vistos = [], set()
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            h = w["hanzi"]
            if h in vistos:
                continue
            vistos.add(h)
            sil = w["pinyin"].split()
            if len(sil) != len(h):
                log.linha(f"AVISO: {h} tem {len(h)} caracteres e {len(sil)} sílabas no pinyin ({w['pinyin']})")
            tons = [tom(s) for s in sil]
            palavras.append({"h": h, "n": n, "py": w["pinyin"], "tons": "-".join(map(str, tons)),
                             "muda": ", ".join(mudancas(h, tons)), "chave": " ".join(sem_tom(s) for s in sil)})
    log.linha(f"Palavras distintas: {len(palavras)}")
    neutro_inicio = [p["h"] for p in palavras if p["tons"].startswith("0-") and p["tons"].count("-") == 1]
    log.linha(f"Duas sílabas começando com tom neutro (fora da Matriz): {' '.join(neutro_inicio) or 'nenhuma'}")
    for m in ["3-3", "不", "一"]:
        log.linha(f"Muda na fala ({m}): {sum(1 for p in palavras if m in p['muda'].split(', '))}")

    grupos = defaultdict(list)
    for p in palavras:
        if p["chave"].count(" ") >= 1:
            grupos[p["chave"]].append(p)
    minimos = sorted((g for g in grupos.values() if len({p["tons"] for p in g}) > 1),
                     key=lambda g: (min(p["n"] for p in g), g[0]["chave"]))
    log.linha(f"Grupos de pares mínimos (2+ sílabas): {len(minimos)}")

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script (regras acima). Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/14_tons.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    wp = wb.create_sheet("Palavras")
    cabecalho(wp, 1, ["Palavra", "Nível", "Pinyin", "Sílabas", "Tons", "Par de tons", "Muda na fala"])
    for i, p in enumerate(palavras, 2):
        wp.cell(i, 1, p["h"]).font = Font(name=FONTE, size=10, color=AZUL)
        wp.cell(i, 2, p["n"]).font = Font(name=FONTE, size=10, color=AZUL)
        wp.cell(i, 3, p["py"]).font = Font(name=FONTE, size=10, color=AZUL)
        wp.cell(i, 4, f"=LEN(A{i})").font = Font(name=FONTE, size=10)
        wp.cell(i, 5, p["tons"]).font = Font(name=FONTE, size=10, color=ROXO)
        wp.cell(i, 6, f'=IF(D{i}=2,E{i},"")').font = Font(name=FONTE, size=10)
        wp.cell(i, 7, p["muda"]).font = Font(name=FONTE, size=10, color=ROXO)
    ult = len(palavras) + 1
    P = lambda col: f"Palavras!${col}$2:${col}${ult}"  # noqa: E731
    wp.freeze_panes = "A2"
    for col, w in zip("ABCDEFG", [12, 8, 18, 8, 10, 10, 14]):
        wp.column_dimensions[col].width = w

    wm = wb.create_sheet("Matriz", 1)
    r = 1
    for titulo, filtro in [("HSK 1-6", ""), ("HSK 1-3", f'{P("B")},"<=3",')]:
        wm.cell(r, 1, f"{titulo}: palavras de duas sílabas por par de tons (linha = 1º tom, coluna = 2º tom)").font = \
            Font(name=FONTE, size=11, bold=True)
        r += 1
        cabecalho(wm, r, ["1º tom", "1", "2", "3", "4", "Neutro"])
        r += 1
        for t1 in range(1, 5):
            wm.cell(r, 1, t1).font = Font(name=FONTE, size=10, bold=True)
            for j, t2 in enumerate([1, 2, 3, 4, 0]):
                wm.cell(r, 2 + j, f'=COUNTIFS({filtro}{P("F")},"{t1}-{t2}")').font = Font(name=FONTE, size=10)
            r += 1
        r += 1

    wn = wb.create_sheet("Pares mínimos")
    cabecalho(wn, 1, ["Sílabas", "Primeiro nível", "Palavras", "Quantas"])
    for i, g in enumerate(minimos, 2):
        g = sorted(g, key=lambda p: (p["n"], p["tons"]))
        wn.cell(i, 1, g[0]["chave"]).font = Font(name=FONTE, size=10, color=ROXO)
        wn.cell(i, 2, min(p["n"] for p in g)).font = Font(name=FONTE, size=10, color=ROXO)
        wn.cell(i, 3, " · ".join(f"{p['h']} {p['py']}" for p in g)).font = Font(name=FONTE, size=10, color=ROXO)
        wn.cell(i, 4, len(g)).font = Font(name=FONTE, size=10, color=ROXO)
    wn.column_dimensions["A"].width = 14
    wn.column_dimensions["C"].width = 60

    wr = wb.create_sheet("Resumo", 1)
    cabecalho(wr, 1, ["Nível", "Palavras", "Duas sílabas", "3-3 (vira 2-3)", "不 antes de 4º tom", "一 muda de tom"])
    r = 2
    for n in list(range(1, 7)) + [None]:
        wr.cell(r, 1, f"HSK {n}" if n else "HSK 1-6").font = Font(name=FONTE, size=10, bold=True)
        filtro = f"{P('B')},{n}," if n else ""
        wr.cell(r, 2, f"=COUNTIFS({P('B')},{n})" if n else f"=COUNTA({P('A')})").font = Font(name=FONTE, size=10)
        wr.cell(r, 3, f"=COUNTIFS({filtro}{P('D')},2)").font = Font(name=FONTE, size=10)
        for j, m in enumerate(["3-3", "不", "一"]):
            wr.cell(r, 4 + j, f'=COUNTIFS({filtro}{P("G")},"*{m}*")').font = Font(name=FONTE, size=10)
        r += 1
    wr.column_dimensions["A"].width = 12
    for col in "BCDEF":
        wr.column_dimensions[col].width = 14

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
