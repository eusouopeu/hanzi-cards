"""Caracteres com mais conexões no HSK 2.0: em quantas palavras de cada nível cada caractere aparece, com o número de traços.

Entradas: listas do HSK 2.0 (níveis 1 até o nível máximo pedido) e o
graphics.txt do Make Me a Hanzi (traços de cada caractere).
Saída: analises/planilhas/conexoes_hsk1aN.xlsx (abas LEIA-ME, Matriz,
Ocorrencias, Tracos), com a Matriz em fórmulas COUNTIFS, INDEX/MATCH e
AVERAGEIFS sobre as outras abas.

Regras:
- Palavra: cada verbete das listas do HSK 1 a N; palavra repetida conta só
  no primeiro nível em que entra.
- Conexão: palavra de 2 ou mais caracteres que contém o caractere (o
  caractere sozinho, como verbete de 1 sílaba, não conta). Caractere repetido
  dentro da mesma palavra (妈妈) conta uma vez.
- Nível: o nível em que a palavra entra (não acumulado).
- Traços do caractere: número de traços no Make Me a Hanzi (tamanho da
  lista "strokes" do graphics.txt).
- Traços da palavra: soma dos traços de todos os caracteres da palavra,
  incluindo o próprio caractere e as repetições (妈妈 = 6 + 6).
- Média de traços das palavras: média simples dos traços das palavras em
  que o caractere aparece (as conexões contadas na linha).
- Ranking: total de conexões no HSK 1-N; empate pelo código Unicode.

Uso: <python do venv> analises/scripts/11_conexoes_hsk.py [N]   (N = 3 a 6; padrão 6)
"""
import json
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
TOP = 15


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    assert 1 <= nmax <= 6
    NIVEIS = list(range(1, nmax + 1))
    SAIDA = PLANILHAS / f"conexoes_hsk1a{nmax}.xlsx"
    faixa = f"HSK 1-{nmax}"

    log = Log(__file__)
    ids = [f"hsk{n}" for n in NIVEIS] + ["mmh_graphics"]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    nivel, ordem = {}, []
    for n in NIVEIS:
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            h = w["hanzi"]
            if h not in nivel:
                nivel[h] = n
                ordem.append(h)

    chars = {c for h in ordem for c in h}
    tracos = {}
    for linha in brutos["mmh_graphics"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        if d["character"] in chars:
            tracos[d["character"]] = len(d["strokes"])
    faltam = sorted(chars - set(tracos))
    log.linha(f"Caracteres distintos: {len(chars)} · sem traços no Make Me a Hanzi: {' '.join(faltam) or 'nenhum'}")

    def tr_palavra(h):
        return sum(tracos[c] for c in h) if all(c in tracos for c in h) else None

    ocorr = []  # (caractere, palavra, nível)
    for h in ordem:
        if len(h) < 2:
            continue
        for c in dict.fromkeys(h):
            ocorr.append((c, h, nivel[h]))
    tot = Counter(c for c, _, _ in ocorr)
    top = sorted(tot, key=lambda c: (-tot[c], c))[:TOP]
    corte = tot[top[-1]]
    empatados = sorted(c for c in tot if tot[c] == corte and c not in top)
    log.linha(f"Palavras {faixa}: {len(ordem)} · com 2+ caracteres: {len({h for _, h, _ in ocorr})}")
    log.linha(f"Corte do {TOP}º lugar: {corte} conexões · empatados que ficaram de fora: {' '.join(empatados) or 'nenhum'}")
    for c in top:
        por = [sum(1 for x, _, n in ocorr if x == c and n == k) for k in NIVEIS]
        ts = [tr_palavra(h) for x, h, _ in ocorr if x == c]
        media = sum(ts) / len(ts)
        pal = " ".join(h for x, h, _ in ocorr if x == c)
        log.linha(f"{c}: " + " ".join(f"HSK{k} {v}" for k, v in zip(NIVEIS, por)) +
                  f" · total {tot[c]} · traços {tracos[c]} · média palavras {media:.1f} · {pal}")

    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", f"Esta planilha: {faixa}.",
              "Azul: copiado da fonte. Roxo: derivado pelo script. Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/11_conexoes_hsk.py {nmax}"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    # Tracos: um caractere por linha
    wt = wb.create_sheet("Tracos")
    for j, t in enumerate(["Caractere", "Traços"], 1):
        x = wt.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    lista = sorted(tracos)
    for i, c in enumerate(lista, 2):
        wt.cell(i, 1, c).font = Font(name=FONTE, size=10, color=AZUL)
        wt.cell(i, 2, tracos[c]).font = Font(name=FONTE, size=10, color=AZUL)
    ut = len(lista) + 1
    TA, TB = f"Tracos!$A$2:$A${ut}", f"Tracos!$B$2:$B${ut}"

    # Ocorrencias: traços da palavra por fórmula (soma dos caracteres, até 4+ caracteres)
    wo = wb.create_sheet("Ocorrencias")
    for j, t in enumerate(["Caractere", "Palavra", "Nível", "Traços da palavra"], 1):
        x = wo.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    for i, (c, h, n) in enumerate(ocorr, 2):
        wo.cell(i, 1, c).font = Font(name=FONTE, size=10, color=ROXO)
        wo.cell(i, 2, h).font = Font(name=FONTE, size=10, color=AZUL)
        wo.cell(i, 3, n).font = Font(name=FONTE, size=10, color=AZUL)
        partes = [f"INDEX({TB},MATCH(MID($B{i},{k},1),{TA},0))" for k in range(1, len(h) + 1)]
        wo.cell(i, 4, "=" + "+".join(partes)).font = Font(name=FONTE, size=10)
    ult = len(ocorr) + 1
    R = lambda col: f"Ocorrencias!${col}$2:${col}${ult}"  # noqa: E731

    wm = wb.create_sheet("Matriz", 1)
    cab = (["Caractere"] + [f"HSK {k}" for k in NIVEIS] + [faixa, "Traços do caractere",
           "Média de traços das palavras"])
    for j, t in enumerate(cab, 1):
        x = wm.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", wrap_text=True)
    from openpyxl.utils import get_column_letter as L
    ct = len(NIVEIS) + 2
    for i, c in enumerate(top, 2):
        wm.cell(i, 1, c).font = Font(name=FONTE, size=10, bold=True, color=ROXO)
        for j, k in enumerate(NIVEIS, 2):
            wm.cell(i, j, f"=COUNTIFS({R('A')},$A{i},{R('C')},{k})").font = Font(name=FONTE, size=10)
        wm.cell(i, ct, f"=SUM(B{i}:{L(ct - 1)}{i})").font = Font(name=FONTE, size=10, bold=True)
        wm.cell(i, ct + 1, f"=INDEX({TB},MATCH($A{i},{TA},0))").font = Font(name=FONTE, size=10)
        m = wm.cell(i, ct + 2, f"=AVERAGEIFS({R('D')},{R('A')},$A{i})")
        m.font, m.number_format = Font(name=FONTE, size=10), "0.0"
    wm.freeze_panes = "B2"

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
