"""Quanto o componente fonético acerta o som dos caracteres do HSK 1-6.

Entradas: Make Me a Hanzi (etimologia e pinyin) e listas do HSK 2.0 (níveis 1 a 6).
Saída: analises/planilhas/fonetico_regularidade.xlsx (abas LEIA-ME, Resumo, Famílias,
Caracteres), com Resumo e Famílias em fórmulas COUNTIFS e MINIFS sobre a aba Caracteres.

Regras:
- Universo: todo caractere distinto das palavras do HSK 2.0, níveis 1 a 6. O nível do
  caractere é o da primeira palavra em que aparece.
- Fonético: o mesmo critério do 08_grade_fonetica.py. Caractere 形声 (etymology.type =
  "pictophonetic") com campo "phonetic"; 会意兼形声 quando a dica diz "X also provides the
  pronunciation" e a decomposição tem dois componentes; 杨 recebe 昜 da forma tradicional.
- Leitura: todas as leituras do Make Me a Hanzi, do caractere e do fonético. Fonético sem
  leitura na base (componente que não é caractere, como 丬) fica fora da aba Caracteres e
  o log lista quantos caracteres saem por isso. Espaços e quebras de linha em volta do
  fonético, que a base traz em alguns verbetes (瓣), são removidos.
- Som (coluna G, de 0 a 3): a melhor combinação entre as leituras do caractere e as do
  fonético. 3 = mesma sílaba e mesmo tom (青 qīng → 清 qīng); 2 = mesma sílaba, tom
  diferente (青 qīng → 请 qǐng); 1 = mesma rima, inicial diferente (工 gōng → 红 hóng);
  0 = rima diferente (者 zhě → 都 dōu). Rima e sílaba sem tom pelas funções do script 08
  (rima ignora a vogal de ligação i/u/ü: 桃 tao e 跳 tiao rimam).
- Classe da família (aba Famílias, fórmula): "Confiável" quando metade ou mais dos seus
  caracteres têm a mesma sílaba do fonético (som ≥ 2); "Só rima" quando não, mas metade
  ou mais pelo menos rimam (som ≥ 1); "Enganoso" no resto. Só entram famílias com dois
  ou mais caracteres no HSK 1-6; o Resumo conta as classes nas famílias com três ou mais.
- Ordem das famílias: mais caracteres no HSK 1-6, depois o fonético em ordem de código.
  Na lista de caracteres da família, primeiro nível, depois código.
- Limite: a base marca a etimologia, não a fonologia histórica. Um fonético pode ter dado
  o som numa pronúncia antiga e não dar mais hoje; a planilha mede o mandarim de hoje, que
  é o que importa para adivinhar a leitura de um caractere novo.

Uso: <python do venv> analises/scripts/13_fonetico_regularidade.py
"""
import importlib.util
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

spec = importlib.util.spec_from_file_location("c08", Path(__file__).resolve().parent / "08_grade_fonetica.py")
c08 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c08)

SAIDA = PLANILHAS / "fonetico_regularidade.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
PCT = "0.0%"
MIN_FAMILIA = 2
MIN_RESUMO = 3
MARCAS = {"̄": 1, "́": 2, "̌": 3, "̀": 4}


def tom(p: str) -> int:
    """Tom pelo acento do pinyin; sem acento = 0 (neutro)."""
    d = unicodedata.normalize("NFD", p)
    return next((t for m, t in MARCAS.items() if m in d), 0)


def som(leituras_c: list[str], leituras_f: list[str]) -> int:
    melhor = 0
    for a in leituras_c:
        for b in leituras_f:
            sa, sb = c08.sem_tom(a), c08.sem_tom(b)
            if sa == sb:
                melhor = max(melhor, 3 if tom(a) == tom(b) else 2)
            elif c08.rima(sa) == c08.rima(sb):
                melhor = max(melhor, 1)
    return melhor


def fonetico_de(d: dict) -> tuple[str | None, str | None]:
    """(fonético, semântico) pelo critério do script 08; (None, None) se não for 形声."""
    c, et = d["character"], dict(d.get("etymology") or {})
    if et.get("type") == "ideographic":
        m = c08.DICA_SOM.search(et.get("hint") or "")
        partes = [x for x in (d.get("decomposition") or "") if x not in c08.IDS]
        if m and len(partes) == 2 and m.group(1) in partes:
            et = {"type": "pictophonetic", "phonetic": m.group(1), "semantic": partes[1 - partes.index(m.group(1))]}
    if c in c08.FONETICO_FALTANTE and not et.get("phonetic"):
        et["phonetic"] = c08.FONETICO_FALTANTE[c]
    if et.get("type") != "pictophonetic" or not et.get("phonetic"):
        return None, None
    # A base traz quebras de linha antes do fonético em alguns verbetes (瓣: "\n…\n辡").
    return et["phonetic"].strip(), (et.get("semantic") or "").strip()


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

    nivel = {}
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            for c in w["hanzi"]:
                nivel.setdefault(c, n)
    mmah = {}
    for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        mmah[d["character"]] = d
    log.linha(f"Caracteres do HSK 1-6: {len(nivel)}")

    linhas, sem_leitura, sem_base = [], defaultdict(list), []
    for c in sorted(nivel, key=lambda x: (nivel[x], ord(x))):
        d = mmah.get(c)
        if not d:
            sem_base.append(c)
            continue
        f, s = fonetico_de(d)
        if not f:
            continue
        lf = (mmah.get(f) or {}).get("pinyin") or []
        if not lf:
            sem_leitura[f].append(c)
            continue
        lc = d.get("pinyin") or []
        linhas.append({"c": c, "nivel": nivel[c], "pinyin": ", ".join(lc), "f": f, "pf": ", ".join(lf),
                       "s": s or "", "som": som(lc, lf)})
    log.linha(f"Caracteres sem verbete no Make Me a Hanzi: {len(sem_base)} ({''.join(sem_base)})")
    log.linha(f"Caracteres com fonético e leitura dos dois: {len(linhas)}")
    log.linha(f"Fora por fonético sem leitura: {sum(len(v) for v in sem_leitura.values())} caracteres, "
              f"{len(sem_leitura)} fonéticos ({' '.join(f'{f}:{len(v)}' for f, v in sorted(sem_leitura.items(), key=lambda x: -len(x[1])))})")
    for k in (3, 2, 1, 0):
        log.linha(f"Som {k}: {sum(1 for l in linhas if l['som'] == k)}")

    fam = defaultdict(list)
    for l in linhas:
        fam[l["f"]].append(l)
    familias = sorted((f for f, v in fam.items() if len(v) >= MIN_FAMILIA), key=lambda f: (-len(fam[f]), ord(f[0])))
    log.linha(f"Famílias com {MIN_FAMILIA}+ caracteres: {len(familias)}; com {MIN_RESUMO}+: "
              f"{sum(1 for f in familias if len(fam[f]) >= MIN_RESUMO)}")

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script (regras acima). Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/13_fonetico_regularidade.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    wc = wb.create_sheet("Caracteres")
    cabecalho(wc, 1, ["Caractere", "Nível", "Pinyin", "Fonético", "Pinyin do fonético", "Semântico", "Som", "Relação"])
    for i, l in enumerate(linhas, 2):
        for j, (v, cor) in enumerate([(l["c"], AZUL), (l["nivel"], AZUL), (l["pinyin"], AZUL), (l["f"], ROXO),
                                       (l["pf"], AZUL), (l["s"], ROXO), (l["som"], ROXO)], 1):
            wc.cell(i, j, v).font = Font(name=FONTE, size=10, color=cor)
        wc.cell(i, 8, f'=CHOOSE(G{i}+1,"rima diferente","mesma rima","mesma sílaba","mesma sílaba e tom")').font = \
            Font(name=FONTE, size=10)
    ult = len(linhas) + 1
    C = lambda col: f"Caracteres!${col}$2:${col}${ult}"  # noqa: E731
    wc.freeze_panes = "A2"
    for col, w in zip("ABCDEFGH", [10, 8, 14, 10, 16, 10, 8, 20]):
        wc.column_dimensions[col].width = w

    wf = wb.create_sheet("Famílias", 1)
    cabecalho(wf, 1, ["Fonético", "Pinyin", "Caracteres", "Primeiro nível", "Mesma sílaba e tom", "Mesma sílaba",
                      "Pelo menos rima", "Classe", "Caracteres da família"])
    for i, f in enumerate(familias, 2):
        membros = sorted(fam[f], key=lambda l: (l["nivel"], ord(l["c"])))
        wf.cell(i, 1, f).font = Font(name=FONTE, size=10, color=ROXO)
        wf.cell(i, 2, ", ".join(mmah[f]["pinyin"])).font = Font(name=FONTE, size=10, color=AZUL)
        wf.cell(i, 3, f"=COUNTIF({C('D')},A{i})").font = Font(name=FONTE, size=10)
        wf.cell(i, 4, f"=_xlfn.MINIFS({C('B')},{C('D')},A{i})").font = Font(name=FONTE, size=10)
        for j, crit in enumerate(["3", ">=2", ">=1"]):
            x = wf.cell(i, 5 + j, f'=COUNTIFS({C("D")},A{i},{C("G")},"{crit}")/C{i}')
            x.font, x.number_format = Font(name=FONTE, size=10), PCT
        wf.cell(i, 8, f'=IF(F{i}>=0.5,"Confiável",IF(G{i}>=0.5,"Só rima","Enganoso"))').font = Font(name=FONTE, size=10)
        wf.cell(i, 9, " ".join(l["c"] for l in membros)).font = Font(name=FONTE, size=10, color=ROXO)
    ultf = len(familias) + 1
    Fm = lambda col: f"Famílias!${col}$2:${col}${ultf}"  # noqa: E731
    wf.freeze_panes = "A2"
    for col, w in zip("ABCDEFGHI", [10, 14, 11, 10, 12, 12, 12, 12, 40]):
        wf.column_dimensions[col].width = w

    wr = wb.create_sheet("Resumo", 1)
    cabecalho(wr, 1, ["Nível", "Caracteres com fonético", "Mesma sílaba e tom", "Mesma sílaba", "Pelo menos rima",
                      "Rima diferente"])
    r = 2
    for n in list(range(1, 7)) + [None]:
        wr.cell(r, 1, f"HSK {n}" if n else "HSK 1-6").font = Font(name=FONTE, size=10, bold=True)
        filtro = f"{C('B')},{n}," if n else ""
        wr.cell(r, 2, f"=COUNTIFS({C('B')},{n})" if n else f"=COUNTA({C('A')})").font = Font(name=FONTE, size=10)
        for j, crit in enumerate(["3", ">=2", ">=1", "0"]):
            x = wr.cell(r, 3 + j, f'=COUNTIFS({filtro}{C("G")},"{crit}")/B{r}')
            x.font, x.number_format = Font(name=FONTE, size=10), PCT
        r += 1
    r += 1
    cabecalho(wr, r, ["Classe", f"Famílias com {MIN_RESUMO}+ caracteres", "Parte das famílias"])
    r += 1
    inicio = r
    for classe in ["Confiável", "Só rima", "Enganoso"]:
        wr.cell(r, 1, classe).font = Font(name=FONTE, size=10, bold=True)
        wr.cell(r, 2, f'=COUNTIFS({Fm("H")},A{r},{Fm("C")},">={MIN_RESUMO}")').font = Font(name=FONTE, size=10)
        x = wr.cell(r, 3, f"=B{r}/SUM($B${inicio}:$B${inicio + 2})")
        x.font, x.number_format = Font(name=FONTE, size=10), PCT
        r += 1
    wr.column_dimensions["A"].width = 14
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
