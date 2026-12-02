"""Grades 4 × 4: quatro componentes fonéticos que se combinam com os mesmos
quatro componentes semânticos e formam 16 caracteres diferentes.

Entradas: Make Me a Hanzi (etimologia), listas do HSK 2.0 (níveis 1 a 6) e o
nível 1 do 通用规范汉字表 (3.500 caracteres comuns).
Saída: analises/planilhas/grade_fonetica.xlsx (abas LEIA-ME, Grades, Caracteres).

Regras:
- Só entram caracteres 形声 (etymology.type = "pictophonetic") com campo
  "semantic" e "phonetic" preenchidos. O semântico é agrupado pela família do
  script 05 (氵 = 水, 扌 = 手, 亻 = 人, 忄 = 心 etc.); o fonético fica como
  está na base.
- 会意兼形声: o Make Me a Hanzi marca como "ideographic" caracteres em que um
  componente também dá o som; a dica diz "X also provides the pronunciation"
  (抱 = 扌 + 包, 披 = 扌 + 皮). Quando a decomposição tem exatamente dois
  componentes, X entra como fonético e o outro como semântico.
- Correção da base: 杨 vem sem campo "phonetic" no Make Me a Hanzi; a forma
  tradicional 楊 (木 + 昜) está completa na mesma base, então 杨 recebe 昜
  (tabela FONETICO_FALTANTE). Sem essa correção não há grade 4 × 4 só com os
  3.500 comuns.
- Universo: primeiro os 3.500 caracteres comuns, onde há nove grades 4 × 4
  (o log mostra todas e as cinco primeiras 4 × 3 e 3 × 4). Depois a busca se repete em
  todo o Make Me a Hanzi, para mostrar alternativas com caracteres raros ou
  tradicionais. Cada casa fica com o caractere mais comum (HSK antes de 3.500,
  3.500 antes do resto). Na aba Grades, as grades dos 3.500 vêm primeiro.
- Grades com lacunas: nos 3.500 comuns, quatro fonéticos × quatro semânticos
  com até duas casas sem caractere ("—"). Os semânticos vêm das 30 famílias
  com mais fonéticos. Cada caractere vale 100 se está no HSK, menos o nível
  (fora do HSK = 7); casa vazia vale −7. Ficam as grades de maior soma, sem
  repetir uma grade que divida três fonéticos e três semânticos com outra já
  listada (aba "Grades com lacunas").
- Grades 3 × 3 completas: nos 3.500 comuns, mesma busca e mesma ordem das
  grades 4 × 4; a aba "Grades 3 × 3" lista todas.
- HSK 1-4 e som: (a) grades completas só com caracteres do HSK 1-4 (não há
  3 × 3; o log lista as 3 × 2 e 2 × 3); (b) grades 3 × 3 dos 3.500 em que
  cada linha (mesmo fonético) soa parecido, ordenadas por quantos caracteres
  estão no HSK 1-4. Som de uma linha: 2 = mesma sílaba sem tom (情 晴 请 qing),
  1 = mesma rima, sem a vogal de ligação i/u/ü (桃 tao, 跳 tiao), 0 = rima
  diferente. Vale qualquer leitura do caractere no Make Me a Hanzi. Aba
  "HSK 1-4 e som": só grades com som ≥ 1 em todas as linhas.
- Busca: para cada fonético com pelo menos quatro semânticos, testa todas as
  combinações de quatro semânticos e conta quantos fonéticos cobrem as quatro.
- Ordem das grades: mais caracteres do HSK 1-6, depois mais caracteres dos
  3.500, depois menor soma de níveis (fora do HSK conta como nível 7).

Uso: <python do venv> analises/scripts/08_grade_fonetica.py
"""
import importlib.util
import json
import re
import shutil
import sys
import unicodedata
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

spec = importlib.util.spec_from_file_location("c05", Path(__file__).resolve().parent / "05_consistencia_radicais.py")
c05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c05)
familia = c05.familia

SAIDA = PLANILHAS / "grade_fonetica.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
EXIBIR = {"水": "氵", "手": "扌", "人": "亻", "心": "忄", "言": "讠", "糸": "纟", "金": "钅", "食": "饣",
          "⺼": "月", "犬": "犭", "艸": "艹", "竹": "⺮", "火": "火", "足": "⻊", "衣": "衤", "示": "礻"}
TOP = 15
# caractere simplificado sem fonético na base -> fonético da forma tradicional na mesma base
FONETICO_FALTANTE = {"杨": "昜"}
VAZIA = "—"
FAMILIAS_LACUNA = 30
TOP_3X3 = None  # None = todas
TOP_SOM = 50
DICA_SOM = re.compile(r"(\S)\s*also provides the pronunciation")
IDS = set("⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻？")


INICIAIS = ("zh", "ch", "sh", "b", "p", "m", "f", "d", "t", "n", "l", "g", "k", "h", "j", "q", "x", "r",
            "z", "c", "s", "y", "w")


def sem_tom(p):
    return unicodedata.normalize("NFD", p).encode("ascii", "ignore").decode().lower()


def rima(sil):
    ini = next((i for i in INICIAIS if sil.startswith(i)), "")
    fin = sil[len(ini):]
    if ini == "y" and not fin.startswith("i"):
        fin = "i" + fin
    if ini == "w" and not fin.startswith("u"):
        fin = "u" + fin
    if ini in ("j", "q", "x", "y") and fin.startswith("u"):
        return "v" + fin[1:]
    return re.sub(r"^[iuv](?=[aeo])", "", fin)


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

    def peso(c):
        return (nivel.get(c, 7), 0 if c in comuns else 1)

    def montar(universo):
        casa = {}  # (fonético, família semântica) -> caractere
        for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
            d = json.loads(linha)
            c, et = d["character"], dict(d.get("etymology") or {})
            if et.get("type") == "ideographic":
                m = DICA_SOM.search(et.get("hint") or "")
                partes = [x for x in (d.get("decomposition") or "") if x not in IDS]
                if m and len(partes) == 2 and m.group(1) in partes:
                    et = {"type": "pictophonetic", "phonetic": m.group(1),
                          "semantic": partes[1 - partes.index(m.group(1))]}
            if c in FONETICO_FALTANTE and not et.get("phonetic"):
                et["phonetic"] = FONETICO_FALTANTE[c]
            if (universo is not None and c not in universo) or et.get("type") != "pictophonetic" \
                    or not et.get("semantic") or not et.get("phonetic"):
                continue
            chave = (et["phonetic"], familia(et["semantic"]))
            if chave not in casa or peso(c) < peso(casa[chave]):
                casa[chave] = c
        return casa

    def bicliques(casa, nf, ns):
        sem_de, fon_de = defaultdict(set), defaultdict(set)
        for f, s in casa:
            sem_de[f].add(s)
            fon_de[s].add(f)
        achadas = set()
        for f, sems in sem_de.items():
            if len(sems) < ns:
                continue
            for q in combinations(sorted(sems), ns):
                fons = set.intersection(*(fon_de[s] for s in q))
                if len(fons) >= nf:
                    for qf in combinations(sorted(fons), nf):
                        achadas.add((qf, q))
        return achadas

    def nota(casa, g):
        chars = [casa[(f, s)] for f in g[0] for s in g[1]]
        return (-sum(c in nivel for c in chars), -sum(c in comuns for c in chars), sum(nivel.get(c, 7) for c in chars))

    def mostrar(casa, g):
        return ("fonéticos " + " ".join(g[0]) + " · semânticos " + " ".join(EXIBIR.get(s, s) for s in g[1]) +
                f" · {-nota(casa, g)[0]} no HSK, {-nota(casa, g)[1]} nos 3.500 · " +
                " | ".join("".join(casa[(f, s)] for s in g[1]) for f in g[0]))

    casa = montar(comuns)
    casa_comuns = casa
    ordem_comuns = sorted(bicliques(casa, 4, 4), key=lambda g: (nota(casa, g), g))
    log.linha(f"3.500 comuns: {len(casa)} casas fonético × semântico")
    for nf, ns in [(4, 4), (4, 3), (3, 4)]:
        gs = sorted(bicliques(casa, nf, ns), key=lambda g: (nota(casa, g), g))
        log.linha(f"  grades {nf} × {ns}: {len(gs)}")
        for g in (gs if (nf, ns) == (4, 4) else gs[:5]):
            log.linha("    " + mostrar(casa, g))

    # ---------- grades com até duas casas vazias (só os 3.500 comuns) ----------
    sem_de = defaultdict(set)
    fon_de = defaultdict(set)
    for f, s in casa:
        sem_de[f].add(s)
        fon_de[s].add(f)
    familias = sorted(fon_de, key=lambda s: (-len(fon_de[s]), s))[:FAMILIAS_LACUNA]

    def valor(c):
        return (100 if c in nivel else 0) - nivel.get(c, 7)

    lacunas = []
    for q in combinations(sorted(familias), 4):
        linhas_q = {0: [], 1: [], 2: []}
        for f in set().union(*(fon_de[s] for s in q)):
            cob = [s for s in q if (f, s) in casa]
            if len(cob) >= 2:
                linhas_q[4 - len(cob)].append((sum(valor(casa[(f, s)]) for s in cob) - 7 * (4 - len(cob)), f))
        for k in linhas_q:
            linhas_q[k].sort(reverse=True)
        cheias, uma, duas = linhas_q[0], linhas_q[1], linhas_q[2]
        opcoes = []
        if len(cheias) >= 4:
            opcoes.append(cheias[:4])
        if len(cheias) >= 3:
            for extra in (uma[:1], duas[:1]):
                if extra:
                    opcoes.append(cheias[:3] + extra)
        if len(cheias) >= 2 and len(uma) >= 2:
            opcoes.append(cheias[:2] + uma[:2])
        for op in opcoes:
            lacunas.append((sum(v for v, _ in op), tuple(f for _, f in op), q))
    lacunas.sort(key=lambda x: (-x[0], x[1], x[2]))
    escolhidas = []
    for _, fs, q in lacunas:
        if any(len(set(fs) & set(f2)) >= 3 and len(set(q) & set(q2)) >= 3 for f2, q2 in escolhidas):
            continue
        escolhidas.append((fs, q))
        if len(escolhidas) == TOP:
            break
    log.linha(f"Grades 4 × 4 com até 2 casas vazias (3.500 comuns, {FAMILIAS_LACUNA} famílias semânticas "
              f"mais produtivas; sem repetir 3 fonéticos e 3 semânticos de uma grade já listada):")

    def cel(f, s):
        return casa.get((f, s), VAZIA)

    for fs, q in escolhidas:
        chars = [cel(f, s) for f in fs for s in q]
        log.linha("  fonéticos " + " ".join(fs) + " · semânticos " + " ".join(EXIBIR.get(s, s) for s in q) +
                  f" · {sum(c in nivel for c in chars)} no HSK, {chars.count(VAZIA)} vazias · " +
                  " | ".join("".join(cel(f, s) for s in q) for f in fs))
    lacunas_casa = {(f, s): cel(f, s) for fs, q in escolhidas for f in fs for s in q}

    # ---------- grades 3 × 3 completas (só os 3.500 comuns) ----------
    tres = sorted(bicliques(casa, 3, 3), key=lambda g: (nota(casa, g), g))[:TOP_3X3]
    log.linha(f"Grades 3 × 3 completas (3.500 comuns): {len(tres)}")
    for g in tres:
        log.linha("  " + mostrar(casa, g))
    tres_casa = {(f, s): casa[(f, s)] for g in tres for f in g[0] for s in g[1]}

    # ---------- HSK 1-4 e som ----------
    leituras = {}
    for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        leituras[d["character"]] = {sem_tom(x) for x in d.get("pinyin") or []}

    def som(cs):
        if set.intersection(*(leituras.get(c, set()) for c in cs)):
            return 2
        return 1 if set.intersection(*({rima(x) for x in leituras.get(c, set())} for c in cs)) else 0

    def ate4(c):
        return nivel.get(c, 9) <= 4

    casa4 = montar({c for c in nivel if nivel[c] <= 4})
    log.linha("Grades completas só com caracteres do HSK 1-4:")
    for nf, ns in [(3, 3), (3, 2), (2, 3)]:
        gs = sorted(bicliques(casa4, nf, ns))
        log.linha(f"  {nf} × {ns}: {len(gs)}")
        for g in gs:
            linhas_g = ["".join(casa4[(f, s)] for s in g[1]) for f in g[0]]
            log.linha("    " + " ".join(g[0]) + " × " + " ".join(EXIBIR.get(s, s) for s in g[1]) + " · som " +
                      str([som(l) for l in linhas_g]) + " · " + " | ".join(linhas_g))
    som33 = []
    for g in bicliques(casa_comuns, 3, 3):
        linhas_g = [[casa_comuns[(f, s)] for s in g[1]] for f in g[0]]
        notas = [som(l) for l in linhas_g]
        if min(notas) >= 1:
            som33.append((sum(ate4(c) for l in linhas_g for c in l), sum(notas), g, notas))
    som33.sort(key=lambda x: (-x[0], -x[1], x[2]))
    log.linha(f"Grades 3 × 3 dos 3.500 com som parecido em todas as linhas: {len(som33)}; primeiras:")
    for h, t, g, notas in som33[:25]:
        log.linha(f"  {h}/9 no HSK 1-4 · som {notas} · " + " ".join(g[0]) + " × " +
                  " ".join(EXIBIR.get(s, s) for s in g[1]) + " · " +
                  " | ".join("".join(casa_comuns[(f, s)] for s in g[1]) for f in g[0]))
    som_casa = {(f, s): casa_comuns[(f, s)] for _, _, g, _ in som33[:TOP_SOM] for f in g[0] for s in g[1]}

    casa = montar(None)
    ordem = sorted(bicliques(casa, 4, 4), key=lambda g: (nota(casa, g), g))
    log.linha(f"Make Me a Hanzi inteiro: {len(casa)} casas · grades 4 × 4: {len(ordem)}")
    for g in ordem[:TOP]:
        log.linha("  " + mostrar(casa, g))
    casa = {**casa, **casa_comuns}
    ordem = ordem_comuns + [g for g in ordem if g not in ordem_comuns]

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script. Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/08_grade_fonetica.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    wc = wb.create_sheet("Caracteres")
    cab = ["Caractere", "Fonético", "Semântico (família)", "Nível HSK (0 = fora)", "Nos 3.500 comuns"]
    for j, t in enumerate(cab, 1):
        x = wc.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    usados = sorted({casa[(f, s)] for g in ordem[:TOP] for f in g[0] for s in g[1]} |
                    {c for c in lacunas_casa.values() if c != VAZIA} | set(tres_casa.values()) |
                    set(som_casa.values()))
    inv = {c: k for k, c in casa.items()}
    inv.update({c: k for k, c in lacunas_casa.items() if c != VAZIA})
    inv.update({c: k for k, c in tres_casa.items()})
    inv.update({c: k for k, c in som_casa.items()})
    for i, c in enumerate(usados, 2):
        f, s = inv[c]
        for j, (v, cor) in enumerate([(c, AZUL), (f, AZUL), (EXIBIR.get(s, s), ROXO), (nivel.get(c, 0), ROXO), ("sim" if c in comuns else "não", ROXO)], 1):
            wc.cell(i, j, v).font = Font(name=FONTE, size=10, color=cor)
    ult = len(usados) + 1

    wg = wb.create_sheet("Grades", 1)
    cab = ["Nº", "Fonéticos", "Semânticos"] + [f"Casa {k}" for k in range(1, 17)] + ["No HSK 1-6 (de 16)", "Nos 3.500 (de 16)"]
    for j, t in enumerate(cab, 1):
        x = wg.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, g in enumerate(ordem[:TOP], 2):
        wg.cell(i, 1, i - 1).font = Font(name=FONTE, size=10)
        wg.cell(i, 2, " ".join(g[0])).font = Font(name=FONTE, size=10, color=ROXO)
        wg.cell(i, 3, " ".join(EXIBIR.get(s, s) for s in g[1])).font = Font(name=FONTE, size=10, color=ROXO)
        k = 4
        for f in g[0]:
            for s in g[1]:
                x = wg.cell(i, k, casa[(f, s)])
                x.font, x.alignment = Font(name=FONTE, size=10, color=ROXO), Alignment(horizontal="center")
                k += 1
        a, b = wg.cell(i, 4).coordinate, wg.cell(i, 19).coordinate
        wg.cell(i, 20, f'=SUMPRODUCT(COUNTIFS(Caracteres!$A$2:$A${ult},{a}:{b},Caracteres!$D$2:$D${ult},">0"))'
                ).font = Font(name=FONTE, size=10)
        wg.cell(i, 21, f'=SUMPRODUCT(COUNTIFS(Caracteres!$A$2:$A${ult},{a}:{b},Caracteres!$E$2:$E${ult},"sim"))'
                ).font = Font(name=FONTE, size=10)
    wl = wb.create_sheet("Grades com lacunas", 2)
    cab = ["Nº", "Fonéticos", "Semânticos"] + [f"Casa {k}" for k in range(1, 17)] + ["No HSK 1-6 (de 16)", "Casas vazias"]
    for j, t in enumerate(cab, 1):
        x = wl.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, (fs, q) in enumerate(escolhidas, 2):
        wl.cell(i, 1, i - 1).font = Font(name=FONTE, size=10)
        wl.cell(i, 2, " ".join(fs)).font = Font(name=FONTE, size=10, color=ROXO)
        wl.cell(i, 3, " ".join(EXIBIR.get(s, s) for s in q)).font = Font(name=FONTE, size=10, color=ROXO)
        k = 4
        for f in fs:
            for s in q:
                x = wl.cell(i, k, lacunas_casa[(f, s)])
                x.font, x.alignment = Font(name=FONTE, size=10, color=ROXO), Alignment(horizontal="center")
                k += 1
        a, b = wl.cell(i, 4).coordinate, wl.cell(i, 19).coordinate
        wl.cell(i, 20, f'=SUMPRODUCT(COUNTIFS(Caracteres!$A$2:$A${ult},{a}:{b},Caracteres!$D$2:$D${ult},">0"))'
                ).font = Font(name=FONTE, size=10)
        wl.cell(i, 21, f'=COUNTIF({a}:{b},"{VAZIA}")').font = Font(name=FONTE, size=10)
    wl.column_dimensions["B"].width = 14
    wl.column_dimensions["C"].width = 14
    wl.freeze_panes = "D2"

    w3 = wb.create_sheet("Grades 3 × 3", 3)
    cab = ["Nº", "Fonéticos", "Semânticos"] + [f"Casa {k}" for k in range(1, 10)] + ["No HSK 1-6 (de 9)", "Soma dos níveis"]
    for j, t in enumerate(cab, 1):
        x = w3.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, g in enumerate(tres, 2):
        w3.cell(i, 1, i - 1).font = Font(name=FONTE, size=10)
        w3.cell(i, 2, " ".join(g[0])).font = Font(name=FONTE, size=10, color=ROXO)
        w3.cell(i, 3, " ".join(EXIBIR.get(s, s) for s in g[1])).font = Font(name=FONTE, size=10, color=ROXO)
        k = 4
        for f in g[0]:
            for s in g[1]:
                x = w3.cell(i, k, tres_casa[(f, s)])
                x.font, x.alignment = Font(name=FONTE, size=10, color=ROXO), Alignment(horizontal="center")
                k += 1
        a, b = w3.cell(i, 4).coordinate, w3.cell(i, 12).coordinate
        w3.cell(i, 13, f'=SUMPRODUCT(COUNTIFS(Caracteres!$A$2:$A${ult},{a}:{b},Caracteres!$D$2:$D${ult},">0"))'
                ).font = Font(name=FONTE, size=10)
        w3.cell(i, 14, f'=SUMPRODUCT(SUMIFS(Caracteres!$D$2:$D${ult},Caracteres!$A$2:$A${ult},{a}:{b}))'
                ).font = Font(name=FONTE, size=10)
    w3.column_dimensions["B"].width = 12
    w3.column_dimensions["C"].width = 12
    w3.freeze_panes = "D2"

    w4 = wb.create_sheet("HSK 1-4 e som", 4)
    cab = (["Nº", "Fonéticos", "Semânticos"] + [f"Casa {k}" for k in range(1, 10)] +
           ["Som linha 1", "Som linha 2", "Som linha 3", "No HSK 1-4 (de 9)"])
    for j, t in enumerate(cab, 1):
        x = w4.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, (_, _, g, notas) in enumerate(som33[:TOP_SOM], 2):
        w4.cell(i, 1, i - 1).font = Font(name=FONTE, size=10)
        w4.cell(i, 2, " ".join(g[0])).font = Font(name=FONTE, size=10, color=ROXO)
        w4.cell(i, 3, " ".join(EXIBIR.get(s, s) for s in g[1])).font = Font(name=FONTE, size=10, color=ROXO)
        k = 4
        for f in g[0]:
            for s in g[1]:
                x = w4.cell(i, k, som_casa[(f, s)])
                x.font, x.alignment = Font(name=FONTE, size=10, color=ROXO), Alignment(horizontal="center")
                k += 1
        for j, n in enumerate(notas):
            w4.cell(i, 13 + j, n).font = Font(name=FONTE, size=10, color=ROXO)
        a, b = w4.cell(i, 4).coordinate, w4.cell(i, 12).coordinate
        w4.cell(i, 16, f'=SUMPRODUCT(COUNTIFS(Caracteres!$A$2:$A${ult},{a}:{b},Caracteres!$D$2:$D${ult},">0",'
                       f'Caracteres!$D$2:$D${ult},"<=4"))').font = Font(name=FONTE, size=10)
    w4.column_dimensions["B"].width = 12
    w4.column_dimensions["C"].width = 12
    w4.freeze_panes = "D2"
    wg.column_dimensions["B"].width = 14
    wg.column_dimensions["C"].width = 14
    wg.freeze_panes = "D2"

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
