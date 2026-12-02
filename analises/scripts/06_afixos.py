"""Conta as palavras com o sufixo 家 e os quase-prefixos 可, 反, 非 e 有, separando o uso afixal.

Entradas: listas do HSK 2.0 (níveis 1 a 6), a lista drkameleon (HSK 3.0,
níveis "new-1" a "new-7"; new-7 = bloco 7–9) e o Make Me a Hanzi.
Saída: analises/planilhas/afixos.xlsx (abas LEIA-ME, Resumo, Palavras), com o
Resumo em fórmulas COUNTIFS sobre a aba Palavras.

Regras:
- Candidata: palavra de dois ou mais caracteres que termina em 家 ou começa
  com 可, 反, 非 ou 有.
- Uso afixal (julgamento codificado nos dicionários SENTIDO_* abaixo):
  家 = "pessoa especialista/profissional" (专家, 作家, 画家, 科学家, 行家);
  可 = 可 + verbo → adjetivo "digno de / que se pode" (≈ -ável: 可爱, 可怕);
  反 = "contra, de volta, ao contrário" ligado a um verbo ou nome
  (反对, 反抗, 反馈, 反常);
  非 = "não-" diante de nome ou adjetivo (非法, 非凡, 非金属);
  有 = 有 + nome → adjetivo "dotado de" (有名, 有用, 有趣, 有效).
  Fica fora o que é palavra lexicalizada em que o caractere não funciona
  como afixo: 大家, 国家, 回家 (家 = casa/família); 可以, 可能, 可是;
  advérbios e conectivos 反而, 反倒, 反正, 反之, 反过来; 非常 ("muito"),
  非得 ("ter de"); 有 como verbo pleno ou quantificador (有的, 有些, 有时,
  有点儿, 有人, 有关, 有待, 有所) e chengyu.
- Base = a palavra sem o afixo (科学家 → 科学). Significado em inglês,
  copiado da fonte, até três acepções, sem as de sobrenome, variante gráfica
  e classificador (CL:). Base de um caractere: definição do Make Me a Hanzi
  (dicionário de caracteres, mais limpo que as listas de palavras, que
  misturam sobrenomes e outras leituras). Base de dois ou mais caracteres e
  a palavra inteira: lista HSK 2.0, depois drkameleon (qualquer nível); se
  não estiver em nenhuma, a definição de cada caractere do Make Me a Hanzi,
  unidas por " + ". A coluna "Fonte da base"
  diz de onde veio. O "Sentido / motivo" é a tradução do script.
- Palavra não classificada nos dicionários faz o script parar, para que nada
  entre sem julgamento.

Uso: <python do venv> analises/scripts/06_afixos.py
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

SAIDA = PLANILHAS / "afixos.xlsx"
FONTE = "Arial"
AZUL, ROXO = "0000FF", "7030A0"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")

# True = uso afixal; False = lexicalizada / outro sentido. Motivo curto.
SENTIDO_JIA = {
    "专家": (True, "especialista"), "作家": (True, "escritor"),
    "画家": (True, "pintor"), "科学家": (True, "cientista"),
    "行家": (True, "conhecedor, perito"),
    "大家": (False, "todos"), "国家": (False, "país"), "人家": (False, "os outros / lar"),
    "搬家": (False, "mudar de casa"), "厂家": (False, "fábrica"),
    "成家": (False, "casar"), "独家": (False, "exclusivo"),
    "管家": (False, "mordomo (casa)"), "老家": (False, "terra natal"),
    "老人家": (False, "idoso (tratamento)"), "儒家": (False, "escola confuciana"),
    "输家": (False, "perdedor (lado)"), "赢家": (False, "vencedor (lado)"),
    "回家": (False, "voltar para casa"), "全家": (False, "família toda"),
    "在家": (False, "estar em casa"),
}
SENTIDO_KE = {
    "可爱": (True, "amável"), "可怜": (True, "digno de pena"),
    "可惜": (True, "lamentável"), "可见": (True, "visível → é evidente"),
    "可靠": (True, "confiável"), "可怕": (True, "temível"),
    "可观": (True, "considerável"), "可口": (True, "saboroso"),
    "可恶": (True, "detestável"), "可笑": (True, "risível"),
    "可行": (True, "viável"), "可悲": (True, "lamentável"),
    "可耻": (True, "vergonhoso"), "可贵": (True, "precioso"),
    "可信": (True, "crível"), "可疑": (True, "suspeito"),
    "可乐": (True, "divertido / cola"), "可谓": (True, "pode-se dizer"),
    "可以": (False, "modal: poder"), "可能": (False, "talvez / possível"),
    "可是": (False, "conjunção: mas"), "可不是": (False, "expressão: pois é"),
    "可乘之机": (False, "chengyu"), "可歌可泣": (False, "chengyu"),
    "可想而知": (False, "chengyu"),
}
SENTIDO_FAN = {
    "反对": (True, "opor-se"), "反映": (True, "refletir"),
    "反应": (True, "reagir"), "反驳": (True, "refutar"),
    "反常": (True, "anormal"), "反动": (True, "reacionário"),
    "反感": (True, "aversão"), "反抗": (True, "resistir"),
    "反馈": (True, "retorno, feedback"), "反射": (True, "refletir (luz)"),
    "反思": (True, "refletir sobre"), "反问": (True, "perguntar de volta"),
    "反差": (True, "contraste"), "反弹": (True, "ricochetear"),
    "反击": (True, "contra-atacar"), "反省": (True, "autoexame"),
    "反响": (True, "repercussão"), "反面": (True, "lado oposto"),
    "反复": (False, "advérbio: repetidamente"), "反而": (False, "advérbio: ao contrário"),
    "反倒": (False, "advérbio: ao contrário"), "反正": (False, "advérbio: de qualquer jeito"),
    "反之": (False, "conectivo: inversamente"), "反过来": (False, "conectivo: inversamente"),
}
SENTIDO_FEI = {
    "非法": (True, "ilegal"), "非凡": (True, "extraordinário"),
    "非金属": (True, "não metal"),
    "非常": (False, "advérbio: muito"), "非得": (False, "modal: ter de"),
}
SENTIDO_YOU = {
    "有名": (True, "famoso"), "有趣": (True, "interessante"),
    "有利": (True, "vantajoso"), "有用": (True, "útil"),
    "有空儿": (True, "disponível"), "有意思": (True, "interessante"),
    "有效": (True, "eficaz"), "有劲儿": (True, "vigoroso"),
    "有限": (True, "limitado"), "有毒": (True, "venenoso"),
    "有害": (True, "nocivo"), "有力": (True, "vigoroso"),
    "有望": (True, "promissor"), "有幸": (True, "afortunado"),
    "有序": (True, "ordenado"), "有益": (True, "benéfico"),
    "有机": (True, "orgânico"), "有意": (True, "intencional"),
    "有的": (False, "quantificador: alguns"), "有些": (False, "quantificador: alguns"),
    "有一些": (False, "quantificador: alguns"), "有时": (False, "advérbio: às vezes"),
    "有时候": (False, "advérbio: às vezes"), "有点儿": (False, "advérbio: um pouco"),
    "有一点儿": (False, "advérbio: um pouco"), "有人": (False, "pronome: alguém"),
    "有的是": (False, "expressão: há de sobra"), "有利于": (False, "verbo: 有利 + 于"),
    "有助于": (False, "verbo: contribuir para"), "有着": (False, "verbo: ter"),
    "有关": (False, "verbo: relacionar-se"), "有没有": (False, "pergunta: tem ou não"),
    "有事": (False, "verbo: estar ocupado"), "有待": (False, "verbo: aguardar"),
    "有所": (False, "advérbio: em certa medida"), "有效期": (False, "nome: validade"),
    "有条不紊": (False, "chengyu"), "有朝一日": (False, "chengyu"),
    "有的放矢": (False, "chengyu"), "有口无心": (False, "chengyu"),
    "有两下子": (False, "expressão"), "有声有色": (False, "chengyu"),
    "有所不同": (False, "chengyu"),
}
AFIXOS = [("家", "sufixo", SENTIDO_JIA), ("可", "prefixo", SENTIDO_KE), ("反", "prefixo", SENTIDO_FAN),
          ("非", "prefixo", SENTIDO_FEI), ("有", "prefixo", SENTIDO_YOU)]


def acepcoes(lista, n=3):
    """Até n acepções, sem sobrenome, variante gráfica, classificador e remissão."""
    fora = ("surname", "variant of", "cl:", "used in", "see ", "taiwan pr.")
    boas = [x for x in lista if not x.lower().startswith(fora)]
    return "; ".join(boas[:n])


def casa(h, afixo, pos):
    return len(h) >= 2 and (h.endswith(afixo) if pos == "sufixo" else h.startswith(afixo))


def main():
    log = Log(__file__)
    ids = [f"hsk{n}" for n in range(1, 7)] + ["drkameleon", "makemeahanzi"]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    # palavra -> {"hsk2": nível ou None, "hsk3": nível ou None, "freq": posição}
    pal = {}
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            pal.setdefault(w["hanzi"], {"hsk2": None, "hsk3": None, "freq": None})
            if pal[w["hanzi"]]["hsk2"] is None:
                pal[w["hanzi"]]["hsk2"] = n
    # significados copiados das fontes
    sig_hsk2, sig_dk, sig_car = {}, {}, {}
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            sig_hsk2.setdefault(w["hanzi"], acepcoes(w["translations"]))
    for w in json.loads(brutos["drkameleon"].read_text(encoding="utf-8")):
        m = [x for f in w["forms"] for x in f.get("meanings", [])]
        if acepcoes(m):
            sig_dk.setdefault(w["simplified"], acepcoes(m))
    for lin in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        c = json.loads(lin)
        sig_car[c["character"]] = c.get("definition", "")

    def significado(t):
        if len(t) == 1 and sig_car.get(t):
            return sig_car[t], "Make Me a Hanzi"
        if t in sig_hsk2:
            return sig_hsk2[t], "HSK 2.0"
        if t in sig_dk:
            return sig_dk[t], "drkameleon"
        return " + ".join(f"{c}: {sig_car.get(c) or '?'}" for c in t), "Make Me a Hanzi (por caractere)"

    for w in json.loads(brutos["drkameleon"].read_text(encoding="utf-8")):
        novos = [int(l.split("-")[1]) for l in w["level"] if l.startswith("new-")]
        d = pal.setdefault(w["simplified"], {"hsk2": None, "hsk3": None, "freq": None})
        d["freq"] = w.get("frequency")
        if novos:
            d["hsk3"] = min(novos)

    linhas = []
    for afixo, pos, sentido in AFIXOS:
        for h, d in pal.items():
            if not casa(h, afixo, pos) or (d["hsk2"] is None and d["hsk3"] is None):
                continue
            if h not in sentido:
                sys.exit(f"ERRO: {h} ({afixo}) não está classificada em SENTIDO_*.")
            ok, motivo = sentido[h]
            base = h[:-len(afixo)] if pos == "sufixo" else h[len(afixo):]
            sb, fb = significado(base)
            linhas.append([afixo, pos, h, d["hsk2"], d["hsk3"], d["freq"], "sim" if ok else "não", motivo,
                           significado(h)[0], base, sb, fb])
    linhas.sort(key=lambda r: (r[0], r[6] != "sim", r[3] or 9, r[4] or 9, r[2]))

    wb = Workbook()
    leia = wb.active
    leia.title = "LEIA-ME"
    for t in (__doc__ or "").strip().splitlines():
        leia.append([t])
    leia.append([])
    leia.append(["Azul = copiado da fonte; roxo = derivado ou julgado pelo script (posição, base, uso afixal, sentido); preto = fórmula."])

    wp = wb.create_sheet("Palavras")
    cab = ["Afixo", "Posição", "Palavra", "Significado da palavra (fonte)", "Base (sem o afixo)",
           "Significado da base (fonte)", "Fonte da base", "Nível HSK 2.0",
           "Nível HSK 3.0 (7 = 7–9)", "Posição de frequência", "Uso afixal", "Sentido / motivo"]
    wp.append(cab)
    for c in wp[1]:
        c.font, c.fill = F_CAB, FILL_CAB
    for r in linhas:
        wp.append([r[0], r[1], r[2], r[8], r[9], r[10], r[11], r[3], r[4], r[5], r[6], r[7]])
    for row in wp.iter_rows(min_row=2):
        for i, c in enumerate(row):
            cor = ROXO if i in (1, 4, 10, 11) else AZUL
            c.font = Font(name=FONTE, size=10, color=cor)
            c.alignment = Alignment(vertical="top", wrap_text=i in (3, 5))
    wp.freeze_panes = "D2"
    wp.auto_filter.ref = f"A1:L{len(linhas) + 1}"
    for col, larg in zip("ABCDEFGHIJKL", (7, 9, 12, 40, 12, 40, 16, 9, 12, 12, 10, 26)):
        wp.column_dimensions[col].width = larg

    wr = wb.create_sheet("Resumo", 1)
    wr.append(["Afixo", "Lista", "Palavras com o caractere na posição", "Com uso afixal", "% afixal"])
    for c in wr[1]:
        c.font, c.fill = F_CAB, FILL_CAB
    n = len(linhas) + 1
    rng = lambda col: f"Palavras!${col}$2:${col}${n}"  # noqa: E731
    for afixo, _, _ in AFIXOS:
        for rotulo, col, crit in [("HSK 2.0 (1–6)", "H", "\"<>\""),
                                  ("HSK 3.0 (1–6)", "I", "\"<=6\""),
                                  ("HSK 3.0 (1–9)", "I", "\"<>\"")]:
            r = wr.max_row + 1
            base = f'{rng("A")},"{afixo}",{rng(col)},{crit}'
            wr.append([afixo, rotulo, f"=COUNTIFS({base})",
                       f'=COUNTIFS({base},{rng("K")},"sim")', f"=IFERROR(D{r}/C{r},0)"])
            wr.cell(r, 5).number_format = "0.0%"
    for col, larg in zip("ABCDE", (7, 16, 34, 16, 10)):
        wr.column_dimensions[col].width = larg

    PLANILHAS.mkdir(parents=True, exist_ok=True)
    if SAIDA.exists():
        arq = PLANILHAS / "arquivo"
        arq.mkdir(exist_ok=True)
        shutil.copy2(SAIDA, arq / f"{SAIDA.stem}_{datetime.now():%Y-%m-%d_%H%M%S}.xlsx")
    wb.save(SAIDA)
    log.saida(SAIDA)

    # resultado no log (mesma conta das fórmulas)
    log.linha("")
    log.linha("Afixo | lista | total | afixal | palavras afixais")
    for afixo, _, _ in AFIXOS:
        for rotulo, filtro in [("HSK 2.0 (1–6)", lambda r: r[3] is not None),
                               ("HSK 3.0 (1–6)", lambda r: r[4] is not None and r[4] <= 6),
                               ("HSK 3.0 (1–9)", lambda r: r[4] is not None)]:
            sel = [r for r in linhas if r[0] == afixo and filtro(r)]
            af = [r[2] for r in sel if r[6] == "sim"]
            log.linha(f"{afixo} | {rotulo} | {len(sel)} | {len(af)} | {' '.join(af)}")
    log.fechar()


if __name__ == "__main__":
    main()
