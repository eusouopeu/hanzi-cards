"""Dez radicais de significado mais comuns entre os caracteres NOVOS de cada nível do HSK 2.0 (slide 1.5).

Entradas: listas do HSK 2.0 (níveis 1 a 6) e o dicionário Make Me a Hanzi.
Saída: analises/planilhas/radicais_por_nivel.xlsx (abas LEIA-ME, Resumo,
Caracteres), com o Resumo em fórmulas COUNTIFS sobre a aba Caracteres.

Regras:
- Caractere novo do nível: o caractere entra no nível da primeira palavra do
  HSK 2.0 em que aparece (mesma regra do 05_consistencia_radicais.py). Cada
  linha do Resumo conta só os caracteres novos daquele nível; a linha
  "HSK 1–6" conta todos os caracteres distintos dos seis níveis.
- Radical: o campo "radical" do Make Me a Hanzi, com as formas variantes
  unidas numa família (亻+人, 扌+手, 氵+水, 忄+心, ⺼+月 etc., a mesma tabela
  VARIANTES do script 05). A família aparece no slide pela forma mais comum
  como componente (氵, 扌, 亻, 忄, 讠, 纟, 钅, 饣, ⺼ → 月).
- Radical de significado (意思偏旁): o radical só conta quando dá sentido ao
  caractere: caractere 形声 com o radical no componente semântico, ou 会意
  com o radical na decomposição (campo "etymology"). Fica fora o caractere
  que é o próprio radical (口, 人), o radical que é só fonético e o que só
  serve para achar o caractere no dicionário. Também ficam fora os radicais
  que são só traço (一 丨 丿 丶 乙 亅), que não têm sentido próprio.
- Porcentagem = caracteres novos do nível com aquele radical de significado
  ÷ todos os caracteres novos do nível. "Total" = soma das dez porcentagens.
- Empate na contagem: ordem pelo código Unicode da família, para a tabela
  sair igual a cada execução.

Uso: <python do venv> analises/scripts/07_radicais_por_nivel.py
"""
import importlib.util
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

spec = importlib.util.spec_from_file_location("c05", Path(__file__).resolve().parent / "05_consistencia_radicais.py")
c05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c05)
familia, papel = c05.familia, c05.papel

SAIDA = PLANILHAS / "radicais_por_nivel.xlsx"
FONTE = "Arial"
AZUL, ROXO, PRETO = "0000FF", "7030A0", "000000"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
PCT = "0.0%"
TOP = 10
# forma exibida no slide para cada família
EXIBIR = {"⺼": "月", "王": "王", "足": "⻊"}
CONTA = {"semântico", "ideográfico"}
TRACOS = set("一丨丿丶乙亅")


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
    mm = {}
    for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        mm[d["character"]] = d

    linhas = []
    for c in sorted(nivel, key=lambda x: (nivel[x], x)):
        info = mm.get(c)
        if not info:
            linhas.append(dict(c=c, n=nivel[c], rad="", fam="", papel="sem verbete", conta="não"))
            continue
        f = familia(info["radical"])
        p = papel(info, f)
        linhas.append(dict(c=c, n=nivel[c], rad=info["radical"], fam=f, papel=p,
                           conta="sim" if p in CONTA and f not in TRACOS else "não"))

    grupos = [(f"HSK {n}", n) for n in range(1, 7)] + [("HSK 1–6", None)]
    tops = {}
    for nome, n in grupos:
        sel = [l for l in linhas if n is None or l["n"] == n]
        cont = Counter(l["fam"] for l in sel if l["conta"] == "sim")
        ordem = sorted(cont.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP]
        tops[nome] = (len(sel), ordem)
        soma = sum(k for _, k in ordem)
        log.linha(f"{nome}: {len(sel)} caracteres novos · " +
                  " ".join(f"{EXIBIR.get(f, f)} {k} ({k / len(sel):.1%})" for f, k in ordem) +
                  f" · total {soma / len(sel):.1%}")

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script pelas regras acima. Preto: fórmula.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/07_radicais_por_nivel.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    wc = wb.create_sheet("Caracteres")
    cab = ["Caractere", "Nível (1ª palavra)", "Radical (Make Me a Hanzi)", "Família", "Papel do radical",
           "Conta como radical de significado"]
    for j, t in enumerate(cab, 1):
        x = wc.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
    for i, l in enumerate(linhas, 2):
        for j, (v, cor) in enumerate([(l["c"], AZUL), (l["n"], ROXO), (l["rad"], AZUL), (l["fam"], ROXO),
                                      (l["papel"], ROXO), (l["conta"], ROXO)], 1):
            wc.cell(i, j, v).font = Font(name=FONTE, size=10, color=cor)
    for col, w in zip("ABCDEF", [10, 16, 22, 10, 18, 28]):
        wc.column_dimensions[col].width = w
    ult = len(linhas) + 1
    R = lambda col: f"Caracteres!${col}$2:${col}${ult}"  # noqa: E731

    wr = wb.create_sheet("Resumo", 1)
    cab = ["Nível", "Caracteres novos"]
    for k in range(1, TOP + 1):
        cab += [f"{k}º radical", f"{k}º %"]
    cab += ["Total (soma dos dez)"]
    for j, t in enumerate(cab, 1):
        x = wr.cell(1, j, t)
        x.font, x.fill = F_CAB, FILL_CAB
        x.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, (nome, n) in enumerate(grupos, 2):
        wr.cell(i, 1, nome).font = Font(name=FONTE, size=10, bold=True)
        filtro_n = f"{R('B')},{n}," if n is not None else ""
        tot = wr.cell(i, 2, f"=COUNTIFS({R('B')},{n})" if n is not None else f"=COUNTA({R('A')})")
        tot.font = Font(name=FONTE, size=10)
        _, ordem = tops[nome]
        pcts = []
        for k, (f, _) in enumerate(ordem):
            cr = wr.cell(i, 3 + 2 * k, f)
            cr.font = Font(name=FONTE, size=10, color=ROXO)
            cr.alignment = Alignment(horizontal="center")
            cp = wr.cell(i, 4 + 2 * k,
                         f'=COUNTIFS({filtro_n}{R("D")},{cr.coordinate},{R("F")},"sim")/{tot.coordinate}')
            cp.font, cp.number_format = Font(name=FONTE, size=10), PCT
            pcts.append(cp.coordinate)
        ct = wr.cell(i, 3 + 2 * TOP, "=" + "+".join(pcts))
        ct.font, ct.number_format = Font(name=FONTE, size=10, bold=True), PCT
    wr.column_dimensions["A"].width = 10
    wr.column_dimensions["B"].width = 12
    wr.freeze_panes = "B2"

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
