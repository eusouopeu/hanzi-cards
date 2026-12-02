"""Monta analises/planilhas/hsk_dados_consolidados.xlsx com fórmulas vivas.

Separação das camadas, marcada por cor na planilha:
- azul: dado copiado da fonte bruta (lista HSK, Make Me a Hanzi, 通用规范汉字表);
- roxo: dado derivado pelo script a partir da fonte (tom, disposição,
  nº de componentes, segmentação), com a regra descrita no LEIA-ME;
- preto: fórmula calculada pela própria planilha;
- verde: fórmula que só traz um valor de outra aba.

Todos os resumos (tipos de hanzi, sílabas, tons, disposição, famílias,
vocabulário da apresentação) são fórmulas sobre as abas de dados. A aba
Verificação compara cada resultado com o número publicado em
"Pesquisa - dados e exemplos.md".

Se a planilha já existir, a versão anterior vai para analises/planilhas/arquivo/
com data e hora no nome; nada é sobrescrito.

Uso: <python do venv> analises/scripts/03_montar_planilha.py
"""
import csv
import json
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, RAIZ, Log, conferir_brutos, ler_manifesto  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.comments import Comment  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

SAIDA = PLANILHAS / "hsk_dados_consolidados.xlsx"
VOCAB_CSV = RAIZ / "_dados" / "derivados" / "vocabulario_apresentacao.csv"

FONTE = "Arial"
AZUL, ROXO, PRETO, VERDE = "0000FF", "7030A0", "000000", "008000"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
F_TIT = Font(name=FONTE, size=12, bold=True)
PCT = "0.0%"

TIPO = {"pictographic": "象形", "ideographic": "指事/会意", "pictophonetic": "形声"}
SEG_ERR = {"说学", "词有", "心有", "词加", "头像", "越学越", "学得", "猜词"}  # julgamento manual, ver LEIA-ME
EXTRA_COMP = set("一二三四五六七八九十百之个们得每几第级种边天次")

# ---------- regras de derivação ----------
IDC = {"⿰": 2, "⿱": 2, "⿲": 3, "⿳": 3, "⿴": 2, "⿵": 2, "⿶": 2, "⿷": 2, "⿸": 2, "⿹": 2, "⿺": 2, "⿻": 2}
MARCAS = {"̄": 1, "́": 2, "̌": 3, "̀": 4}


def tom(silaba: str) -> int:
    for ch in unicodedata.normalize("NFD", silaba):
        if ch in MARCAS:
            return MARCAS[ch]
    return 0


def operandos(dec: str) -> list[str]:
    def fim(s, i):
        if i < len(s) and s[i] in IDC:
            j = i + 1
            for _ in range(IDC[s[i]]):
                j = fim(s, j)
            return j
        return i + 1
    if not dec or dec[0] not in IDC:
        return []
    ops, i = [], 1
    for _ in range(IDC[dec[0]]):
        j = fim(dec, i)
        ops.append(dec[i:j])
        i = j
    return ops


def posicao(dec: str, parte: str):
    """Posição de `parte` na divisão de primeiro nível (mesma regra da contagem de 29/11/2026)."""
    if not parte:
        return None
    ops = operandos(dec)
    if not ops:
        return None
    op = dec[0]
    for k, o in enumerate(ops):
        if parte in o:
            if op == "⿰":
                return ["esquerda", "direita"][k]
            if op == "⿲":
                return ["esquerda", "meio", "direita"][k]
            if op == "⿱":
                return ["cima", "baixo"][k]
            if op == "⿳":
                return ["cima", "meio", "baixo"][k]
            if op in "⿴⿵⿶⿷⿸⿹⿺":
                return ["fora", "dentro"][k]
            return "sobreposto"
    return None


def n_componentes(dec: str) -> int:
    """Número de peças na decomposição do Make Me a Hanzi (folhas da árvore; '？' conta como peça)."""
    if not dec or dec[0] not in IDC:
        return 1
    return sum(1 for c in dec if c not in IDC)


def compor(w: str, vocab3: set) -> bool:
    ok = [True] + [False] * len(w)
    for i in range(len(w)):
        if ok[i]:
            for j in range(i + 1, len(w) + 1):
                p = w[i:j]
                if p in vocab3 or (len(p) == 1 and p in EXTRA_COMP):
                    ok[j] = True
    return ok[-1]


# ---------- formatação ----------
def cabecalho(ws, linha, titulos, larguras=None):
    for c, t in enumerate(titulos, 1):
        cel = ws.cell(linha, c, t)
        cel.font, cel.fill = F_CAB, FILL_CAB
        cel.alignment = Alignment(wrap_text=True, vertical="center")
    if larguras:
        for c, w in enumerate(larguras, 1):
            ws.column_dimensions[get_column_letter(c)].width = w


def escrever(ws, linha, col, valor, cor=PRETO, fmt=None, negrito=False):
    cel = ws.cell(linha, col, valor)
    cel.font = Font(name=FONTE, size=10, color=cor, bold=negrito)
    if fmt:
        cel.number_format = fmt
    return cel


def main():
    log = Log(__file__)
    ids = ["makemeahanzi", "tygf1"] + [f"hsk{n}" for n in range(1, 7)]
    br = conferir_brutos(ids)
    for a in br.values():
        log.entrada(a)
    log.entrada(VOCAB_CSV)
    man = ler_manifesto()

    dic = {}
    for linha in open(br["makemeahanzi"], encoding="utf-8"):
        e = json.loads(linha)
        dic[e["character"]] = e
    palavras = []
    for n in range(1, 7):
        for w in json.load(open(br[f"hsk{n}"], encoding="utf-8")):
            palavras.append((w["hanzi"], n, w["pinyin"]))
    tygf = [l.strip() for l in open(br["tygf1"], encoding="utf-8") if l.strip()]
    vocab = list(csv.DictReader(open(VOCAB_CSV, encoding="utf-8")))

    # caracteres na ordem em que aparecem pela primeira vez
    chars, visto = [], set()
    for h, n, _ in palavras:
        for ch in h:
            if ch not in visto:
                visto.add(ch)
                chars.append(ch)

    def info(ch):
        e = dic.get(ch) or {}
        et = e.get("etymology") or {}
        tipo = TIPO.get(et.get("type"))
        sem, fon = et.get("semantic"), et.get("phonetic")
        disp = None
        if tipo == "形声":
            disp = f"significado {posicao(e.get('decomposition', ''), sem)} / som {posicao(e.get('decomposition', ''), fon)}"
        py = (e.get("pinyin") or [None])[0]
        return dict(tipo=tipo, sem=sem, fon=fon, disp=disp, bushou=e.get("radical"), pinyin=py,
                    tom=tom(py) if py else None, dec=e.get("decomposition"),
                    ncomp=n_componentes(e.get("decomposition", "")) if e else None, existe=bool(e))

    wb = Workbook()
    wb.calculation.fullCalcOnLoad = True

    # ---------- LEIA-ME ----------
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    textos = [
        ("Dados consolidados da apresentação HSK · 学中文，难不难？", F_TIT),
        (f"Gerado por analises/scripts/03_montar_planilha.py em {datetime.now():%d/%m/%Y %H:%M}. Log: analises/logs/{log.caminho.name}", None),
        ("Não edite esta planilha à mão para mudar dados: corrija a fonte ou o script e gere de novo. "
         "A versão anterior é guardada em analises/planilhas/arquivo/ a cada nova geração.", None),
        ("", None),
        ("Cores", F_TIT),
        ("Azul: dado copiado da fonte bruta, sem alteração.", Font(name=FONTE, size=10, color=AZUL)),
        ("Roxo: dado derivado pelo script a partir da fonte, pelas regras abaixo.", Font(name=FONTE, size=10, color=ROXO)),
        ("Preto: fórmula da planilha.", Font(name=FONTE, size=10, color=PRETO)),
        ("Verde: fórmula que só traz o valor de outra aba.", Font(name=FONTE, size=10, color=VERDE)),
        ("", None),
        ("Regras de derivação (roxo)", F_TIT),
        ("Tipo do caractere: campo etymology.type do Make Me a Hanzi (pictographic = 象形, ideographic = 指事/会意, "
         "pictophonetic = 形声). A base não separa 指事 de 会意. Vazio = sem etimologia na base; fica fora das porcentagens.", None),
        ("Disposição: posição do radical de significado e do de som na primeira divisão da decomposição (⿰ esquerda/direita, "
         "⿱ cima/baixo, ⿴…⿺ fora/dentro). 'None' = a parte não aparece na primeira divisão.", None),
        ("Tom do caractere: primeira leitura do Make Me a Hanzi (acento do pinyin; sem acento = 0, tom neutro).", None),
        ("Tons da palavra: pinyin da lista HSK separado por espaço ou apóstrofo; só é preenchido quando o número de sílabas "
         "bate com o número de caracteres.", None),
        ("Nº de componentes: peças na decomposição do Make Me a Hanzi (folhas da árvore; caractere sem decomposição = 1).", None),
        ("Vocabulário: falas em hanzi das notas do .pptx, segmentadas com jieba 0.42.1 (ver analises/scripts/02_vocabulario_apresentacao.py). "
         "'Composição ≤3' = palavra fora da lista que se escreve só com palavras HSK ≤3 e números/classificadores. "
         "'Só caracteres ≤3' = todos os caracteres aparecem em palavras HSK ≤3. "
         "'Erro de segmentação' é julgamento manual (8 tokens que juntam duas palavras, como 说学).", None),
        ("", None),
        ("Fontes (conferidas por SHA-256 em _dados/brutos/MANIFESTO.json)", F_TIT),
    ]
    for i in ids:
        m = man[i]
        textos.append((f"{m['arquivo']} · {m['url']} · baixado em {m['baixado_em']} · sha256 {m['sha256']}", None))
    textos.append(("", None))
    textos.append(("Como gerar de novo: ver analises/scripts/README.md.", None))
    for r, (t, f) in enumerate(textos, 1):
        c = ws.cell(r, 1, t)
        c.font = f or Font(name=FONTE, size=10)
        c.alignment = Alignment(wrap_text=True)

    # ---------- Palavras ----------
    wp = wb.create_sheet("Palavras")
    cabecalho(wp, 1, ["Palavra", "Nível HSK", "Pinyin", "Sílabas", "Tons", "Tons válidos"], [12, 10, 22, 9, 10, 11])
    np_ = len(palavras)
    for r, (h, n, py) in enumerate(palavras, 2):
        sil = py.replace("'", " ").replace("’", " ").split()
        tons = "+".join(str(tom(s)) for s in sil) if len(sil) == len(h) else None
        escrever(wp, r, 1, h, AZUL)
        escrever(wp, r, 2, n, AZUL)
        escrever(wp, r, 3, py, AZUL)
        escrever(wp, r, 4, f"=LEN(A{r})")
        escrever(wp, r, 5, tons, ROXO)
        escrever(wp, r, 6, f'=IF(E{r}="",0,1)')
    wp.freeze_panes = "A2"
    UP = np_ + 1
    P = lambda c: f"Palavras!${c}$2:${c}${UP}"  # noqa: E731

    # ---------- Caracteres ----------
    wc = wb.create_sheet("Caracteres")
    cabecalho(wc, 1, ["Caractere", "Primeiro nível", "Tipo", "Radical de significado", "Radical de som", "Disposição",
                      "部首", "Pinyin", "Tom", "Decomposição", "Nº de componentes", "No 通用规范 nível 1"],
              [10, 9, 10, 10, 10, 30, 7, 9, 6, 16, 11, 12])
    wc["B1"].comment = Comment("Fórmula: menor nível entre as palavras da aba Palavras que contêm o caractere.", "script")
    for r, ch in enumerate(chars, 2):
        d = info(ch)
        escrever(wc, r, 1, ch, AZUL)
        escrever(wc, r, 2, f'=_xlfn.MINIFS({P("B")},{P("A")},"*"&A{r}&"*")')
        escrever(wc, r, 3, d["tipo"], AZUL)
        escrever(wc, r, 4, d["sem"], AZUL)
        escrever(wc, r, 5, d["fon"], AZUL)
        escrever(wc, r, 6, d["disp"], ROXO)
        escrever(wc, r, 7, d["bushou"], AZUL)
        escrever(wc, r, 8, d["pinyin"], AZUL)
        escrever(wc, r, 9, d["tom"], ROXO)
        escrever(wc, r, 10, d["dec"], AZUL)
        escrever(wc, r, 11, d["ncomp"], ROXO)
        escrever(wc, r, 12, f'=IF(COUNTIF(Tongyong!$A$2:$A${len(tygf) + 1},A{r})>0,"sim","não")')
    wc.freeze_panes = "B2"
    UC = len(chars) + 1
    C = lambda c: f"Caracteres!${c}$2:${c}${UC}"  # noqa: E731

    # ---------- Tongyong ----------
    wt = wb.create_sheet("Tongyong")
    cabecalho(wt, 1, ["Caractere", "Tipo", "Disposição", "Está no HSK 1-6"], [10, 10, 30, 12])
    for r, ch in enumerate(tygf, 2):
        d = info(ch)
        escrever(wt, r, 1, ch, AZUL)
        escrever(wt, r, 2, d["tipo"], AZUL)
        escrever(wt, r, 3, d["disp"], ROXO)
        escrever(wt, r, 4, f'=IF(COUNTIF({C("A")},A{r})>0,"sim","não")')
    wt.freeze_panes = "A2"
    UT = len(tygf) + 1
    T = lambda c: f"Tongyong!${c}$2:${c}${UT}"  # noqa: E731

    # ---------- Vocabulário ----------
    vocab3 = {h for h, n, _ in palavras if n <= 3}
    c3 = {ch for w in vocab3 for ch in w}
    wv = wb.create_sheet("Vocabulário")
    cabecalho(wv, 1, ["Slide", "Palavra", "Nível HSK", "Composição ≤3", "Só caracteres ≤3", "Erro de segmentação",
                      "Categoria", "Fala"], [7, 12, 10, 13, 13, 13, 26, 70])
    for r, v in enumerate(vocab, 2):
        w = v["palavra"]
        escrever(wv, r, 1, int(v["slide"]), ROXO)
        escrever(wv, r, 2, w, ROXO)
        escrever(wv, r, 3, f'=IFERROR(INDEX({P("B")},MATCH(B{r},{P("A")},0)),"")')
        escrever(wv, r, 4, "sim" if compor(w, vocab3) else "não", ROXO)
        escrever(wv, r, 5, "sim" if all(ch in c3 for ch in w) else "não", ROXO)
        escrever(wv, r, 6, "sim" if w in SEG_ERR else "não", AZUL)
        escrever(wv, r, 7, f'=IF(C{r}<>"",IF(C{r}<=3,"1 HSK ≤3","4 HSK 4-6"),IF(D{r}="sim","2 composição ≤3",'
                           f'IF(F{r}="sim","3a erro de segmentação",IF(E{r}="sim","3b só caracteres ≤3","5 nova"))))')
        escrever(wv, r, 8, v["fala"], ROXO)
    wv.freeze_panes = "C2"
    UV = len(vocab) + 1
    Vr = lambda c: f"Vocabulário!${c}$2:${c}${UV}"  # noqa: E731

    # ---------- Resumo ----------
    wr = wb.create_sheet("Resumo", 1)
    wr.column_dimensions["A"].width = 34
    for col in "BCDEFGH":
        wr.column_dimensions[col].width = 14
    ref = {}  # nome -> célula, para a aba Verificação
    r = 1

    def titulo(t):
        nonlocal r
        escrever(wr, r, 1, t, negrito=True).font = F_TIT
        r += 1

    # 1. tipos de hanzi, acumulado
    titulo("1 Tipos de hanzi (acumulado até o nível)")
    cabecalho(wr, r, ["Nível", "Caracteres", "Sem etimologia", "Classificados", "Pictogramas", "Ideogramas", "Fono-semânticos"])
    r += 1
    for n in list(range(1, 7)) + ["3500"]:
        if n == "3500":
            escrever(wr, r, 1, "通用规范 nível 1 (3.500)")
            escrever(wr, r, 2, f"=COUNTA({T('A')})")
            escrever(wr, r, 4, f'=COUNTIF({T("B")},"<>")')
            escrever(wr, r, 3, f"=B{r}-D{r}")
            for k, t in zip("EFG", ["象形", "指事/会意", "形声"]):
                escrever(wr, r, " EFG".index(k) + 4, f'=COUNTIF({T("B")},"{t}")/$D{r}', fmt=PCT)
            ref["acum_3500_n"] = f"B{r}"
        else:
            escrever(wr, r, 1, f"HSK 1-{n}" if n > 1 else "HSK 1")
            escrever(wr, r, 2, f'=COUNTIF({C("B")},"<={n}")')
            escrever(wr, r, 4, f'=COUNTIFS({C("B")},"<={n}",{C("C")},"<>")')
            escrever(wr, r, 3, f"=B{r}-D{r}")
            for i, t in enumerate(["象形", "指事/会意", "形声"]):
                escrever(wr, r, 5 + i, f'=COUNTIFS({C("B")},"<={n}",{C("C")},"{t}")/$D{r}', fmt=PCT)
            ref[f"acum_{n}_n"] = f"B{r}"
        for i, t in enumerate(["pic", "ideo", "fono"]):
            ref[f"acum_{n}_{t}"] = f"{'EFG'[i]}{r}"
        r += 1
    r += 1
    titulo("1b Tipos de hanzi (só os caracteres novos de cada nível)")
    cabecalho(wr, r, ["Nível", "Caracteres novos", "Sem etimologia", "Classificados", "Pictogramas", "Ideogramas", "Fono-semânticos"])
    r += 1
    for n in range(1, 7):
        escrever(wr, r, 1, f"HSK {n}")
        escrever(wr, r, 2, f"=COUNTIF({C('B')},{n})")
        escrever(wr, r, 4, f'=COUNTIFS({C("B")},{n},{C("C")},"<>")')
        escrever(wr, r, 3, f"=B{r}-D{r}")
        for i, t in enumerate(["象形", "指事/会意", "形声"]):
            escrever(wr, r, 5 + i, f'=COUNTIFS({C("B")},{n},{C("C")},"{t}")/$D{r}', fmt=PCT)
        ref[f"novo_{n}_n"], ref[f"novo_{n}_sem"] = f"B{r}", f"C{r}"
        for i, t in enumerate(["pic", "ideo", "fono"]):
            ref[f"novo_{n}_{t}"] = f"{'EFG'[i]}{r}"
        r += 1
    escrever(wr, r, 1, "3.500 sem etimologia")
    escrever(wr, r, 3, f"=C{r - 7 - 2}")  # placeholder corrigido abaixo
    sem3500_row = r
    r += 2

    # 2. sílabas por palavra
    titulo("2 Sílabas por palavra")
    cabecalho(wr, r, ["Sílabas", "HSK 1-3", "HSK 1-6"])
    r += 1
    for s, crit in [(1, "1"), (2, "2"), (3, "3"), ("4 ou mais", ">=4")]:
        escrever(wr, r, 1, str(s))
        for i, lv in enumerate([3, 6]):
            escrever(wr, r, 2 + i, f'=COUNTIFS({P("B")},"<={lv}",{P("D")},"{crit}")/COUNTIF({P("B")},"<={lv}")', fmt=PCT)
            ref[f"sil_{s}_{lv}"] = f"{'BC'[i]}{r}"
        r += 1
    escrever(wr, r, 1, "Total de palavras")
    escrever(wr, r, 2, f'=COUNTIF({P("B")},"<=3")')
    escrever(wr, r, 3, f"=COUNTA({P('A')})")
    ref["pal_3"], ref["pal_6"] = f"B{r}", f"C{r}"
    r += 2

    # 3. disposição dos 形声
    titulo("3 Disposição das partes nos 形声字 (% dos 形声)")
    cabecalho(wr, r, ["Disposição", "HSK 1-3", "3.500 comuns"])
    r += 1
    for nome, rot in [("Significado à esquerda, som à direita", "significado esquerda / som direita"),
                      ("Significado em cima, som embaixo", "significado cima / som baixo"),
                      ("Significado embaixo, som em cima", "significado baixo / som cima"),
                      ("Significado por fora, som por dentro", "significado fora / som dentro"),
                      ("Significado à direita, som à esquerda", "significado direita / som esquerda")]:
        escrever(wr, r, 1, nome)
        escrever(wr, r, 2, f'=COUNTIFS({C("B")},"<=3",{C("F")},"{rot}")/COUNTIFS({C("B")},"<=3",{C("C")},"形声")', fmt=PCT)
        escrever(wr, r, 3, f'=COUNTIF({T("C")},"{rot}")/COUNTIF({T("B")},"形声")', fmt=PCT)
        ref[f"disp_{rot}_3"], ref[f"disp_{rot}_3500"] = f"B{r}", f"C{r}"
        r += 1
    r += 1

    # 4. tons
    titulo("4 Tons")
    cabecalho(wr, r, ["Tom", "% dos caracteres HSK 1-6", "Pares nas palavras de 2 sílabas", "% dos pares"])
    r += 1
    den_par = f'COUNTIFS({P("D")},2,{P("F")},1)'
    for t in [1, 2, 3, 4, 0]:
        escrever(wr, r, 1, "neutro" if t == 0 else f"{t}º")
        escrever(wr, r, 2, f"=COUNTIF({C('I')},{t})/COUNT({C('I')})", fmt=PCT)
        ref[f"tom_{t}"] = f"B{r}"
        r += 1
    r0 = r - 5
    for i, par in enumerate(["4+4", "1+4", "2+4", "3+4", "3+3"]):
        escrever(wr, r0 + i, 3, par)
        escrever(wr, r0 + i, 4, f'=COUNTIFS({P("D")},2,{P("E")},"{par}")/{den_par}', fmt=PCT)
        ref[f"par_{par}"] = f"D{r0 + i}"
    escrever(wr, r, 3, "Palavras de 2 sílabas com tons")
    escrever(wr, r, 4, f"={den_par}")
    ref["par_n"] = f"D{r}"
    r += 2

    # 5. componentes
    titulo("5 Componentes por caractere (HSK 1-6)")
    cabecalho(wr, r, ["Componentes", "% dos caracteres"])
    r += 1
    for k, crit in [("1", "1"), ("2", "2"), ("3", "3"), ("4 ou mais", ">=4")]:
        escrever(wr, r, 1, k)
        escrever(wr, r, 2, f'=COUNTIF({C("K")},"{crit}")/COUNT({C("K")})', fmt=PCT)
        ref[f"comp_{k}"] = f"B{r}"
        r += 1
    r += 1

    # 6. famílias
    titulo("6 Famílias de palavras e sufixos (palavras do HSK 1-6)")
    cabecalho(wr, r, ["Grupo", "Critério", "Excluída", "Palavras"])
    wr.cell(r, 3).comment = Comment("Palavra descontada da contagem. 'com X' desconta o próprio caractere quando ele "
                                    "é palavra da lista; 或者 é conjunção, não usa 者 como sufixo.", "script")
    r += 1
    for nome, crit, excl in [("com 电", "*电*", "电"), ("com 手", "*手*", "手"), ("com 人", "*人*", "人"),
                             ("com 期", "*期*", "期"), ("sufixo 化", "?*化", ""), ("sufixo 性", "?*性", ""),
                             ("sufixo 员", "?*员", ""), ("sufixo 家", "?*家", ""), ("sufixo 者", "?*者", "或者")]:
        escrever(wr, r, 1, nome)
        escrever(wr, r, 2, crit, ROXO)
        escrever(wr, r, 3, excl, ROXO)
        escrever(wr, r, 4, f'=COUNTIF({P("A")},B{r})-IF(C{r}="",0,COUNTIF({P("A")},C{r}))')
        ref[f"fam_{nome}"] = f"D{r}"
        r += 1
    r += 1

    # 7. vocabulário da apresentação
    titulo("7 Vocabulário da apresentação (falas em hanzi)")
    cabecalho(wr, r, ["Categoria", "Ocorrências", "% das ocorrências", "% acumulada"])
    r += 1
    cats = ["1 HSK ≤3", "2 composição ≤3", "3a erro de segmentação", "3b só caracteres ≤3", "4 HSK 4-6", "5 nova"]
    r_ini = r
    for i, cat in enumerate(cats):
        escrever(wr, r, 1, cat)
        escrever(wr, r, 2, f'=COUNTIF({Vr("G")},"{cat}")')
        escrever(wr, r, 3, f"=B{r}/$B${r_ini + len(cats)}", fmt=PCT)
        escrever(wr, r, 4, f"=SUM($B${r_ini}:B{r})/$B${r_ini + len(cats)}", fmt=PCT)
        r += 1
    escrever(wr, r, 1, "Total")
    escrever(wr, r, 2, f"=SUM(B{r_ini}:B{r - 1})")
    ref["voc_n"] = f"B{r}"
    ref["voc_le3"], ref["voc_comp"], ref["voc_larga"] = f"D{r_ini}", f"D{r_ini + 1}", f"D{r_ini + 3}"
    r += 1
    escrever(wr, r, 1, "Palavras distintas")
    escrever(wr, r, 2, f"=SUMPRODUCT(1/COUNTIF({Vr('B')},{Vr('B')}))", fmt="0")
    ref["voc_tipos"] = f"B{r}"
    r += 1

    # corrige a linha "3.500 sem etimologia"
    wr.cell(sem3500_row, 3).value = f"=Resumo!{ref['acum_3500_n'].replace('B', 'C')}"
    wr.cell(sem3500_row, 3).font = Font(name=FONTE, size=10, color=PRETO)
    ref["sem_3500"] = f"C{sem3500_row}"

    # ---------- Verificação ----------
    wx = wb.create_sheet("Verificação", 2)
    cabecalho(wx, 1, ["Indicador", "Onde está na pesquisa", "Valor publicado", "Valor da planilha", "Diferença", "Situação", "Observação"],
              [44, 34, 14, 14, 12, 12, 90])
    pct = lambda v: v / 100  # noqa: E731
    esperado = []
    A = "§1 tabela acumulada"
    for n, (nn, p, i_, f_) in zip([1, 2, 3, 4, 5, 6], [(178, 17.6, 42.1, 40.3), (346, 13.0, 42.5, 44.5), (618, 11.5, 37.7, 50.8),
                                                    (1071, 8.0, 35.4, 56.6), (1710, 6.5, 33.1, 60.4), (2632, 4.9, 29.6, 65.5)]):
        esperado += [(f"Caracteres acumulados HSK 1-{n}", A, nn, f"acum_{n}_n", "n"),
                     (f"象形 acumulado HSK 1-{n}", A, pct(p), f"acum_{n}_pic", "p"),
                     (f"指事/会意 acumulado HSK 1-{n}", A, pct(i_), f"acum_{n}_ideo", "p"),
                     (f"形声 acumulado HSK 1-{n}", A, pct(f_), f"acum_{n}_fono", "p")]
    esperado += [("Caracteres 通用规范 nível 1", A, 3500, "acum_3500_n", "n"),
                 ("象形 nos 3.500", A, pct(4.4), "acum_3500_pic", "p"),
                 ("指事/会意 nos 3.500", A, pct(26.9), "acum_3500_ideo", "p"),
                 ("形声 nos 3.500", A, pct(68.7), "acum_3500_fono", "p")]
    B = "§1 só caracteres novos"
    for n, (p, i_, f_, sem) in zip(range(1, 7), [(17.6, 42.1, 40.3, 19), (8.1, 43.0, 49.0, 19), (9.6, 31.4, 59.0, 33),
                                                (3.4, 32.4, 64.2, 40), (4.1, 29.4, 66.4, 34), (2.0, 23.5, 74.5, 31)]):
        esperado += [(f"象形 novos HSK {n}", B, pct(p), f"novo_{n}_pic", "p"),
                     (f"指事/会意 novos HSK {n}", B, pct(i_), f"novo_{n}_ideo", "p"),
                     (f"形声 novos HSK {n}", B, pct(f_), f"novo_{n}_fono", "p"),
                     (f"Sem etimologia, novos HSK {n}", "§1 ressalvas", sem, f"novo_{n}_sem", "n")]
    esperado.append(("Sem etimologia nos 3.500", "§1 ressalvas", 230, "sem_3500", "n"))
    S = "§1 sílabas por palavra"
    for s, a, b in [(1, 41.7, 14.1), (2, 55.1, 80.7), (3, 3.0, 2.9), ("4 ou mais", 0.2, 2.4)]:
        esperado += [(f"Palavras de {s} sílaba(s), HSK 1-3", S, pct(a), f"sil_{s}_3", "p"),
                     (f"Palavras de {s} sílaba(s), HSK 1-6", S, pct(b), f"sil_{s}_6", "p")]
    esperado += [("Palavras HSK 1-3", S, 600, "pal_3", "n"), ("Palavras HSK 1-6", S, 5000, "pal_6", "n")]
    D = "§2 disposição"
    for rot, a, b in [("significado esquerda / som direita", 56, 63), ("significado cima / som baixo", 9, 9),
                      ("significado baixo / som cima", 5, 8), ("significado fora / som dentro", 9, 7),
                      ("significado direita / som esquerda", 7, 7)]:
        esperado += [(f"{rot}, HSK 1-3", D, pct(a), f"disp_{rot}_3", "p0"),
                     (f"{rot}, 3.500", D, pct(b), f"disp_{rot}_3500", "p0")]
    for t, v in [(1, 24.4), (2, 22.6), (3, 17.4), (4, 34.9), (0, 0.7)]:
        esperado.append((f"Tom {t if t else 'neutro'} por caractere", "§11 tons por caractere", pct(v), f"tom_{t}", "p"))
    for par, v in [("4+4", 14.1), ("1+4", 10.9), ("2+4", 10.4), ("3+4", 8.4), ("3+3", 2.9)]:
        esperado.append((f"Par de tons {par}", "§6 pares de tons", pct(v), f"par_{par}", "p"))
    esperado.append(("Palavras de 2 sílabas com tons", "§6 pares de tons", 4033, "par_n", "n"))
    for k, v in [("1", 0.9), ("2", 90.6), ("3", 7.5), ("4 ou mais", 0.9)]:
        esperado.append((f"Caracteres com {k} componente(s)", "§11 componentes", pct(v), f"comp_{k}", "p"))
    for nome, v in [("com 电", 11), ("com 手", 25), ("com 人", 34), ("com 期", 14), ("sufixo 化", 9), ("sufixo 性", 7),
                    ("sufixo 员", 10), ("sufixo 家", 4), ("sufixo 者", 4)]:
        esperado.append((f"Palavras {nome}", "§11 famílias", v, f"fam_{nome}", "n"))
    V = "Resposta no chat, 30/11/2026"
    esperado += [("Vocabulário: ocorrências", V, 458, "voc_n", "n"), ("Vocabulário: palavras distintas", V, 195, "voc_tipos", "n"),
                 ("Vocabulário: HSK ≤3 (estrito)", V, pct(58.1), "voc_le3", "p"),
                 ("Vocabulário: + composições", V, pct(72.9), "voc_comp", "p"),
                 ("Vocabulário: faixa larga", V, pct(85.2), "voc_larga", "p")]
    obs = {
        "pal_3": "A lista da fonte (clem109) tem 299 palavras no HSK 3 e 601 no HSK 4; a pesquisa citou o total oficial "
                 "(600). As porcentagens de sílabas, calculadas sobre 599, batem.",
        "disp_significado baixo / som cima_3": "Diferença menor que 1 ponto, dentro do arredondamento para inteiro da "
                                               "pesquisa somado a pequenas variações de contagem; não muda a leitura.",
        "disp_significado fora / som dentro_3500": "Idem: 6,5% contra 7% publicado; não muda a leitura.",
    }
    for r, (nome, onde, val, chave, tipo) in enumerate(esperado, 2):
        escrever(wx, r, 1, nome)
        escrever(wx, r, 2, onde)
        fmt = {"n": "#,##0", "p": PCT, "p0": "0%"}[tipo]
        escrever(wx, r, 3, val, AZUL, fmt)
        escrever(wx, r, 4, f"=Resumo!{ref[chave]}", VERDE, fmt)
        escrever(wx, r, 5, f"=D{r}-C{r}", fmt=fmt if tipo == "n" else "+0.0%;-0.0%;0.0%")
        tol = {"n": 0, "p": 0.0005, "p0": 0.005}[tipo]
        escrever(wx, r, 6, f'=IF(ABS(E{r})<={tol},"OK","DIFERENTE")')
        if chave in obs:
            escrever(wx, r, 7, obs[chave]).alignment = Alignment(wrap_text=True)
    rf = len(esperado) + 3
    escrever(wx, rf, 1, "Indicadores OK", negrito=True)
    escrever(wx, rf, 4, f'=COUNTIF(F2:F{rf - 2},"OK")')
    escrever(wx, rf + 1, 1, "Indicadores diferentes", negrito=True)
    escrever(wx, rf + 1, 4, f'=COUNTIF(F2:F{rf - 2},"DIFERENTE")')
    escrever(wx, rf + 3, 1, "Tolerância: arredondamento da pesquisa (0,05 ponto para 0,1%; 0,5 ponto para %; zero para contagens).")
    wx.freeze_panes = "A2"

    # ---------- grava sem sobrescrever ----------
    PLANILHAS.mkdir(parents=True, exist_ok=True)
    if SAIDA.exists():
        arq = PLANILHAS / "arquivo"
        arq.mkdir(exist_ok=True)
        destino = arq / f"{SAIDA.stem}_{datetime.fromtimestamp(SAIDA.stat().st_mtime):%Y-%m-%d_%H%M%S}.xlsx"
        shutil.move(SAIDA, destino)
        log.linha(f"Versão anterior guardada em {destino.relative_to(RAIZ)}")
    wb.save(SAIDA)
    log.linha(f"Palavras: {np_} · caracteres: {len(chars)} · 通用规范: {len(tygf)} · tokens do vocabulário: {len(vocab)}")
    log.linha(f"Indicadores na aba Verificação: {len(esperado)}")
    log.saida(SAIDA)
    log.fechar()


if __name__ == "__main__":
    main()
