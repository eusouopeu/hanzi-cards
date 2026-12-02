"""Três colunas de 2 componentes fonéticos × 3 radicais para o slide 2.6 (意思偏旁).

Pedido: 9 radicais diferentes no slide, em 3 colunas e 3 linhas. Cada coluna
usa os mesmos dois componentes fonéticos nas suas 3 linhas, de modo que cada
radical forma 2 caracteres (radical + fonético 1, radical + fonético 2). Os
caracteres devem ser, de preferência, do HSK 4 ou abaixo.

Entradas: Make Me a Hanzi, 通用规范汉字表 nível 1 (3.500 comuns) e listas
do HSK 2.0.
Saída: analises/planilhas/colunas_radicais.xlsx (LEIA-ME, Colunas,
Candidatas, Caracteres), com as contagens em fórmulas COUNTIFS.

Regras:
- Caractere 形声 e família do radical: as mesmas do 08_grade_fonetica.py
  (inclui os 会意兼形声 cuja dica diz "also provides the pronunciation" e a
  correção de 杨). Universo: os 3.500 caracteres comuns.
- Correção de radical (SEMANTICO_CORRIGIDO): o Make Me a Hanzi decompõe 居
  como 户 + 古, mas o radical escrito em 居 é 尸; o script usa 尸.
- Nível do caractere: nível da primeira palavra do HSK 2.0 em que aparece;
  fora do HSK = 7.
- Coluna candidata: 2 fonéticos e 3 famílias de radical em que as 6 casas
  existem. Nota da coluna = caracteres do HSK 1-4 (máx. 6); empate: menor
  soma dos níveis.
- Escolha final: 3 colunas sem radical nem fonético repetido, com a maior
  soma de caracteres do HSK 1-4; empate: menor soma dos níveis.

Uso: <python do venv> analises/scripts/10_colunas_radicais.py
"""
import importlib.util
import json
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Font, PatternFill  # noqa: E402

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("c08", AQUI / "08_grade_fonetica.py")
c08 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c08)
familia, EXIBIR = c08.familia, c08.EXIBIR

SAIDA = PLANILHAS / "colunas_radicais.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
CANDIDATAS = 400
SEMANTICO_CORRIGIDO = {"居": "尸"}


def main():
    log = Log(__file__)
    ids = ["makemeahanzi", "tygf1"] + [f"hsk{n}" for n in range(1, 7)]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    comuns = set(brutos["tygf1"].read_text(encoding="utf-8").split())
    nivel = {}
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            for c in w["hanzi"]:
                nivel.setdefault(c, n)
    niv = lambda c: nivel.get(c, 7)  # noqa: E731

    casa = {}
    for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        c, et = d["character"], dict(d.get("etymology") or {})
        if et.get("type") == "ideographic":
            m = c08.DICA_SOM.search(et.get("hint") or "")
            partes = [x for x in (d.get("decomposition") or "") if x not in c08.IDS]
            if m and len(partes) == 2 and m.group(1) in partes:
                et = {"type": "pictophonetic", "phonetic": m.group(1),
                      "semantic": partes[1 - partes.index(m.group(1))]}
        if c in c08.FONETICO_FALTANTE and not et.get("phonetic"):
            et["phonetic"] = c08.FONETICO_FALTANTE[c]
        if c in SEMANTICO_CORRIGIDO:
            et["semantic"] = SEMANTICO_CORRIGIDO[c]
        if c not in comuns or et.get("type") != "pictophonetic" or not et.get("semantic") or not et.get("phonetic"):
            continue
        k = (et["phonetic"], familia(et["semantic"]))
        if k not in casa or (niv(c), c) < (niv(casa[k]), casa[k]):
            casa[k] = c

    por_fon = defaultdict(dict)
    for (f, s), c in casa.items():
        por_fon[f][s] = c

    def nota(cs):
        return (sum(niv(c) <= 4 for c in cs), -sum(niv(c) for c in cs))

    colunas = []
    fons = [f for f in por_fon if len(por_fon[f]) >= 3]
    for f1, f2 in combinations(sorted(fons), 2):
        comum = sorted(set(por_fon[f1]) & set(por_fon[f2]))
        if len(comum) < 3:
            continue
        for ss in combinations(comum, 3):
            cs = [por_fon[f][s] for s in ss for f in (f1, f2)]
            colunas.append((nota(cs), (f1, f2), ss, cs))
    colunas.sort(key=lambda x: (x[0][0], x[0][1]), reverse=True)
    log.linha(f"Colunas completas (2 fonéticos × 3 radicais): {len(colunas)}")
    top = colunas[:CANDIDATAS]

    melhor = None
    for i, a in enumerate(top):
        for j in range(i + 1, len(top)):
            b = top[j]
            if set(a[1]) & set(b[1]) or set(a[2]) & set(b[2]):
                continue
            for k in range(j + 1, len(top)):
                c = top[k]
                if set(c[1]) & (set(a[1]) | set(b[1])) or set(c[2]) & (set(a[2]) | set(b[2])):
                    continue
                n = (a[0][0] + b[0][0] + c[0][0], a[0][1] + b[0][1] + c[0][1])
                if melhor is None or n > melhor[0]:
                    melhor = (n, [a, b, c])
    assert melhor, "nenhum trio de colunas sem repetição"
    log.linha(f"Escolha: {melhor[0][0]} de 18 caracteres no HSK 1-4")
    for (_, fs, ss, cs) in melhor[1]:
        log.linha(f"  fonéticos {' '.join(fs)} × radicais {' '.join(EXIBIR.get(s, s) for s in ss)}: " +
                  " · ".join(f"{cs[2 * i]}{cs[2 * i + 1]}" for i in range(3)) +
                  "  (níveis " + " ".join(str(niv(x)) for x in cs) + ")")
    log.linha("")
    log.linha("Melhores colunas candidatas:")
    for (nt, fs, ss, cs) in colunas[:40]:
        log.linha(f"  {nt[0]}/6 · {' '.join(fs)} × {' '.join(EXIBIR.get(s, s) for s in ss)}: " +
                  " · ".join(f"{cs[2 * i]}{cs[2 * i + 1]}" for i in range(3)))

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script. Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/10_colunas_radicais.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    usados = sorted({c for col in colunas[:CANDIDATAS] for c in col[3]} | {c for col in melhor[1] for c in col[3]})
    wc = wb.create_sheet("Caracteres")
    for j, t in enumerate(["Caractere", "Nível HSK (7 = fora)"], 1):
        x = wc.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    for i, c in enumerate(usados, 2):
        wc.cell(i, 1, c).font = Font(name=FONTE, size=10, color=AZUL)
        wc.cell(i, 2, niv(c)).font = Font(name=FONTE, size=10, color=ROXO)
    ult = len(usados) + 1
    NV = f"Caracteres!$A$2:$A${ult},"

    def folha(nome, lista):
        w = wb.create_sheet(nome)
        cab = ["Fonético 1", "Fonético 2", "Radical", "Caractere 1", "Caractere 2", "No HSK 1-4 (linha)"]
        for j, t in enumerate(cab, 1):
            x = w.cell(1, j, t)
            x.font, x.fill = F_CAB, FILL_CAB
        r = 2
        for (_, fs, ss, cs) in lista:
            r0 = r
            for i, s in enumerate(ss):
                vals = [fs[0], fs[1], EXIBIR.get(s, s), cs[2 * i], cs[2 * i + 1]]
                for j, v in enumerate(vals, 1):
                    w.cell(r, j, v).font = Font(name=FONTE, size=10, color=ROXO)
                w.cell(r, 6, f'=COUNTIFS({NV}D{r},Caracteres!$B$2:$B${ult},"<=4")'
                             f'+COUNTIFS({NV}E{r},Caracteres!$B$2:$B${ult},"<=4")').font = Font(name=FONTE, size=10)
                r += 1
            w.cell(r, 5, "Coluna").font = Font(name=FONTE, size=10, bold=True)
            w.cell(r, 6, f"=SUM(F{r0}:F{r - 1})").font = Font(name=FONTE, size=10, bold=True)
            r += 2
        return w

    folha("Colunas", melhor[1])
    folha("Candidatas", colunas[:100])
    wb.move_sheet("Colunas", offset=-2)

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
