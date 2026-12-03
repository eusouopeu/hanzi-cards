"""Monta os CSVs (fonte da verdade) e o pacote .apkg dos níveis em comum_fc.NIVEIS.

Entradas: _dados/derivados/flashcards/{palavras,caracteres,radicais,foneticos,midia}.tsv,
flashcards/curadoria/*_pt.tsv, analises/planilhas/fonetico_regularidade.xlsx (relação de som
de cada caractere com o fonético, aba Caracteres) e analises/curadoria/grade_fonetica_pt.tsv
(sentido dos fonéticos que não têm cartão).

Saídas:
- flashcards/csv/{radicais,caracteres,palavras,gramatica,foneticos,grades}.tsv: uma linha por nota, com campos,
  sub-baralho(s) e etiquetas.
- flashcards/apkg/学中文_HSK1-6.apkg, pacote completo (nome em comum_fc.PACOTE), e
  flashcards/apkg/学中文_HSK<N>.apkg, um por nível (comum_fc.pacote_nivel), fora do git.

Regras (ver _specs/flashcards/README.md):
- Sub-baralho de radical ou de fonético só quando ele tem cinco ou mais caracteres no
  HSK 1-6; os demais vão para "其他 · Outros". Caractere sem fonético vai para
  "无声旁 · Sem fonético" no eixo do fonético.
- Caractere: uma nota, dois cartões. 义 (sentido) vai para o eixo do radical; 音 (som)
  para o eixo do fonético.
- Ordem dos cartões novos (campo due): nível por nível, para que uma leva nova não mexa
  na ordem das anteriores. Dentro do nível: radical antes do primeiro caractere que o usa;
  caracteres por número de palavras do HSK 1-6 (desc), depois traços; palavra logo
  depois que todos os seus caracteres entraram (palavra de um nível só entra no bloco
  desse nível).
- Pacote por nível: notas com a etiqueta hsk::N, mesmos GUIDs e IDs de baralho do completo,
  só a mídia citada nos campos dessas notas.
- Palavra identificada pela chave (hanzi; homógrafo leva o pinyin: "得 děi").
- Fonético e Grade: uma nota por família de fonético com três ou mais caracteres no HSK 1-6
  (análise 13). A nota Fonético entra junto com o terceiro caractere da família (mesmo due);
  a Grade leva os quatro primeiros caracteres da família na ordem de entrada (ou os três que
  houver), um cartão cloze por caractere, e entra junto com o último deles. A classe
  (confiável, só rima, enganoso) usa a mesma regra da fórmula da aba Famílias da análise 13:
  confiável se metade ou mais tem a mesma sílaba; só rima se metade ou mais ao menos rima.
"""
import html
import re

import genanki
import openpyxl

from comum_fc import (IDC, APKG, CSV, CURADORIA, DERIVADOS, MIDIA, NIVEIS, PACOTE, RAIZ, Log, pacote_nivel, escrever_tsv,
                      ler_tsv, sem_cloze)

MINIMO_SUBBARALHO = 5
RAIZ_DECK = "学中文"
D_RAD = f"{RAIZ_DECK}::1 偏旁 · Componentes::部首 · Radicais"
D_CAR_R = f"{RAIZ_DECK}::2 汉字 · Caracteres::部首 · Por radical"
D_CAR_F = f"{RAIZ_DECK}::2 汉字 · Caracteres::声旁 · Por fonético"
D_PAL = f"{RAIZ_DECK}::3 词汇 · Palavras"
D_GRAM = f"{RAIZ_DECK}::5 语法 · Gramática"
D_FON = f"{RAIZ_DECK}::1 偏旁 · Componentes::声旁 · Fonéticos"
D_GRADE = f"{RAIZ_DECK}::1 偏旁 · Componentes::网格 · Grades"
MINIMO_FAMILIA = 3   # caracteres da família para ter nota Fonético e Grade
MAX_GRADE = 4        # casas da grade (cartões cloze por nota)
RELACAO = ["rima diferente", "mesma rima", "mesma sílaba", "mesma sílaba e tom"]
CLASSES_FON = {"Confiável": ("confiavel", "metade ou mais dos caracteres têm a mesma sílaba do fonético"),
               "Só rima": ("so-rima", "a sílaba muda, mas metade ou mais rimam com o fonético"),
               "Enganoso": ("enganoso", "menos da metade rima: não conte com o som")}
FUNCOES = {  # sub-baralhos de gramática, na ordem em que o Anki os mostra (número no início)
    "basicas": "01 基本句 · Frases básicas", "perguntas": "02 疑问 · Perguntas", "negacao": "03 否定 · Negação",
    "lugar": "04 处所 · Lugar", "tempo": "05 时间 · Hora e data", "quantidade": "06 数量 · Números e quantidade",
    "aspecto": "07 时态 · Aspecto", "grau": "08 程度 · Grau", "comparacao": "09 比较 · Comparação",
    "modais": "10 能愿动词 · Verbos modais", "adverbios": "11 副词 · Advérbios", "conexao": "12 连接 · Conexão",
    "preposicoes": "13 介词 · Preposições", "pedidos": "14 祈使 · Pedidos e sugestões", "enfase": "15 强调 · Ênfase",
}
OUTROS = "其他 · Outros"
SEM_FON = "无声旁 · Sem fonético"
CLASSES = {
    "substantivo": "名词 · Substantivos", "verbo": "动词 · Verbos", "adjetivo": "形容词 · Adjetivos",
    "adverbio": "副词 · Advérbios", "numeral": "数词 · Numerais", "medida": "量词 · Medidas",
    "pronome": "代词 · Pronomes", "preposicao": "介词 · Preposições", "conjuncao": "连词 · Conjunções",
    "particula": "助词 · Partículas", "interjeicao": "叹词 · Interjeições", "tempo": "时间词 · Tempo",
    "localizador": "方位词 · Localizadores", "expressao": "惯用语 · Expressões",
}
SINGULAR = {"substantivo": "substantivo", "verbo": "verbo", "adjetivo": "adjetivo", "adverbio": "advérbio",
            "numeral": "numeral", "medida": "classificador", "pronome": "pronome", "preposicao": "preposição",
            "conjuncao": "conjunção", "particula": "partícula", "interjeicao": "interjeição", "tempo": "palavra de tempo",
            "localizador": "localizador", "expressao": "expressão"}
TIPOS_PT = {"pictograma": "pictograma (象形)", "ideograma::simples": "ideograma simples (指事)",
            "ideograma::composto": "ideograma composto (会意)", "fonosemantico": "fono-semântico (形声)",
            "sem-dados": "sem dados"}

CSS = """
.card { font-family: "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", sans-serif;
  text-align: center; color: #111827; background: #FFFFFF; font-size: 20px; padding: 12px; }
.nightMode.card, .night_mode .card { color: #F3F4F6; background: #1F2937; }
.hanzi { font-size: 96px; line-height: 1.15; margin: 12px 0 4px; }
.pinyin { font-size: 30px; color: #6B7280; margin-top: 8px; }
.nightMode .pinyin { color: #D1D5DB; }
.traducao { font-size: 26px; margin: 6px 0 10px; }
.dica { display: none; margin: 6px 0 10px; }
.img img { max-width: 220px; max-height: 220px; border-radius: 20px; margin-top: 8px; }
.audio { margin: 6px 0; font-size: 18px; color: #6B7280; }
.bloco { text-align: left; max-width: 560px; margin: 14px auto 0; padding: 12px 16px;
  background: #F9FAFB; border: 2px solid #E5E7EB; border-radius: 16px; font-size: 18px; }
.nightMode .bloco { background: #111827; border-color: #374151; }
.bloco b { color: #7E22CE; }
.nightMode .bloco b { color: #D8B4FE; }
.ex-hz { font-size: 24px; }
.ex-py, .meta { color: #6B7280; font-size: 16px; }
.frase { font-size: 40px; line-height: 1.4; margin: 16px 0 6px; }
.cloze { color: #7E22CE; font-weight: bold; }
.nightMode .cloze { color: #D8B4FE; }
.frase-py { font-size: 22px; color: #6B7280; margin-top: 4px; }
.revisar { color: #9CA3AF; font-size: 13px; margin-top: 10px; }
.pergunta { color: #6B7280; font-size: 18px; }
.familia { display: flex; flex-wrap: wrap; gap: 6px 14px; justify-content: center; text-align: center; }
.familia span { white-space: nowrap; }
.familia b { font-size: 26px; font-weight: normal; color: inherit; }
.r3, .r2 { color: #7E22CE; font-weight: bold; } .r1 { color: #A855F7; } .r0 { color: #6B7280; }
.nightMode .r3, .nightMode .r2 { color: #D8B4FE; } .nightMode .r1 { color: #A855F7; } .nightMode .r0 { color: #A1A1AA; }
.grade { margin: 12px auto; border-collapse: collapse; font-size: 34px; }
.grade td { padding: 4px 8px; }
.grade .g-op { color: #9CA3AF; font-size: 24px; }
.grade .g-py { font-size: 20px; color: #6B7280; text-align: left; }

/* MODO SÓ IMAGEM: para esconder a tradução nos cartões que têm imagem de sentido,
   apague o "/*" do início e o "*/" do fim da linha abaixo. Cartão sem imagem continua
   mostrando a tradução. */
/* .traducao.tem-imagem { display: none; } .dica.tem-imagem { display: block; } */
"""

TRAD = """<div class="traducao {{#Imagem}}tem-imagem{{/Imagem}}">{{Traducao}}</div>
<div class="dica {{#Imagem}}tem-imagem{{/Imagem}}">{{hint:Traducao}}</div>"""

M_PALAVRA = genanki.Model(
    1739200101, "学中文 Palavra",
    fields=[{"name": n} for n in ["Hanzi", "Pinyin", "Tons", "Traducao", "Imagem", "Audio", "Classe",
                                   "Exemplo", "ExemploPinyin", "ExemploTraducao", "Caracteres",
                                   "Tradicional", "Ingles", "NivelHSK3", "Frequencia", "Revisar"]],
    templates=[{
        "name": "Reconhecer",
        "qfmt": '<div class="hanzi">{{Hanzi}}</div>',
        "afmt": '{{FrontSide}}<hr id="answer"><div class="img">{{Imagem}}</div>'
                '<div class="pinyin">{{Pinyin}}</div>' + TRAD +
                '<div class="audio">{{Audio}}</div>'
                '{{#Exemplo}}<div class="bloco"><div class="ex-hz">{{Exemplo}}</div>'
                '<div class="ex-py">{{ExemploPinyin}}</div><div>{{ExemploTraducao}}</div></div>{{/Exemplo}}'
                '<div class="bloco">{{Caracteres}}'
                '<div class="meta">{{Classe}} · tons {{Tons}}{{#Tradicional}} · tradicional {{Tradicional}}{{/Tradicional}}'
                '{{#NivelHSK3}} · HSK {{NivelHSK3}}{{/NivelHSK3}} · frequência em palavras nº {{Frequencia}}</div>'
                '</div>'
                '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}',
    }], css=CSS, sort_field_index=0)

AFMT_CAR = ('{{FrontSide}}<hr id="answer"><div class="img">{{Imagem}}</div>'
            '<div class="pinyin">{{Pinyin}}</div>' + TRAD + '<div class="audio">{{Audio}}</div>')
M_CARACTERE = genanki.Model(
    1739200102, "学中文 Caractere",
    fields=[{"name": n} for n in ["Hanzi", "Pinyin", "Traducao", "Imagem", "Audio", "Tipo", "Radical",
                                   "Semantico", "Fonetico", "Decomposicao", "Tracos", "Palavras", "Pista",
                                   "Ingles", "Frequencia", "Revisar"]],
    templates=[
        {"name": "义 Sentido",
         "qfmt": '<div class="hanzi">{{Hanzi}}</div>',
         "afmt": AFMT_CAR + '<div class="bloco"><b>Radical:</b> {{Radical}}'
                 '{{#Semantico}}<br><b>Componente de sentido:</b> {{Semantico}}{{/Semantico}}<br><b>Tipo:</b> {{Tipo}}'
                 '<br><b>Composição:</b> {{Decomposicao}} · {{Tracos}} traços'
                 '</div>'
                 '<div class="bloco"><b>Palavras:</b> {{Palavras}}<div class="meta">frequência em palavras nº {{Frequencia}}</div></div>'
                 '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}'},
        {"name": "音 Som",
         "qfmt": '<div class="hanzi">{{Hanzi}}</div>',
         "afmt": AFMT_CAR + '<div class="bloco">{{#Fonetico}}<b>Componente fonético:</b> {{Fonetico}}{{/Fonetico}}'
                 '{{^Fonetico}}<b>Componente fonético:</b> nenhum ({{Tipo}}){{/Fonetico}}'
                 '<br><b>Radical:</b> {{Radical}}</div>'
                 '<div class="bloco"><b>Palavras:</b> {{Palavras}}</div>'
                 '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}'},
    ], css=CSS, sort_field_index=0)

M_RADICAL = genanki.Model(
    1739200103, "学中文 Radical",
    fields=[{"name": n} for n in ["Radical", "Nome", "Pinyin", "Traducao", "Imagem", "Audio",
                                   "Caracteres", "Exemplos", "Ingles", "Revisar"]],
    templates=[{
        "name": "Reconhecer",
        "qfmt": '<div class="hanzi">{{Radical}}</div>',
        "afmt": '{{FrontSide}}<hr id="answer"><div class="img">{{Imagem}}</div>'
                '<div class="pinyin">{{Nome}}{{#Pinyin}} · {{Pinyin}}{{/Pinyin}}</div>' + TRAD +
                '<div class="audio">{{Audio}}</div>'
                '<div class="bloco"><b>Exemplos:</b> {{Exemplos}}<div class="meta">{{Caracteres}} caracteres no HSK 1-6</div></div>'
                '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}',
    }], css=CSS, sort_field_index=0)

REVISAR = "Tradução, exemplo e imagem escritos por IA: revisar."


class NotaMultiDeck(genanki.Note):
    """Nota cujos cartões vão para baralhos diferentes (ord -> deck_id)."""

    def __init__(self, *a, decks_por_ord=None, **k):
        super().__init__(*a, **k)
        self.decks_por_ord = decks_por_ord or {}

    def write_to_db(self, cursor, timestamp, deck_id, id_gen):
        original = genanki.Card.write_to_db

        def escrever(card, cur, ts, did, note_id, idg, due=0):
            return original(card, cur, ts, self.decks_por_ord.get(card.ord, did), note_id, idg, due)

        genanki.Card.write_to_db = escrever
        try:
            super().write_to_db(cursor, timestamp, deck_id, id_gen)
        finally:
            genanki.Card.write_to_db = original


M_GRAMATICA = genanki.Model(
    1739200104, "学中文 Gramática",
    fields=[{"name": n} for n in ["Texto", "Pinyin", "Traducao", "Audio", "Estrutura", "Explicacao", "Funcao",
                                   "Exemplo", "ExemploPinyin", "ExemploTraducao", "Id", "Revisar"]],
    templates=[{
        "name": "Lacuna",
        "qfmt": '<div class="frase">{{cloze:Texto}}</div><div class="traducao">{{Traducao}}</div>',
        "afmt": '<div class="frase">{{cloze:Texto}}</div><div class="traducao">{{Traducao}}</div><hr id="answer">'
                '<div class="frase-py">{{Pinyin}}</div>'
                '<div class="audio">{{Audio}}</div>'
                '<div class="bloco"><b>Estrutura:</b> {{Estrutura}}<br>{{Explicacao}}</div>'
                '{{#Exemplo}}<div class="bloco"><div class="ex-hz">{{Exemplo}}</div>'
                '<div class="ex-py">{{ExemploPinyin}}</div><div>{{ExemploTraducao}}</div></div>{{/Exemplo}}'
                '<div class="meta">{{Funcao}}</div>'
                '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}',
    }], css=CSS, model_type=genanki.Model.CLOZE)


M_FONETICO = genanki.Model(
    1739200105, "学中文 Fonético",
    fields=[{"name": n} for n in ["Fonetico", "Pinyin", "Traducao", "Audio", "Classe", "Explicacao", "Taxas",
                                   "Familia", "Caracteres", "Revisar"]],
    templates=[{
        "name": "Som",
        "qfmt": '<div class="hanzi">{{Fonetico}}</div><div class="pergunta">Que som este componente sugere?</div>',
        "afmt": '<div class="hanzi">{{Fonetico}}</div><hr id="answer">'
                '<div class="pinyin">{{Pinyin}}</div><div class="traducao">{{Traducao}}</div>'
                '<div class="audio">{{Audio}}</div>'
                '<div class="bloco"><b>{{Classe}}:</b> {{Explicacao}}<div class="meta">{{Taxas}}</div></div>'
                '<div class="bloco"><div class="familia">{{Familia}}</div>'
                '<div class="meta">{{Caracteres}} caracteres no HSK 1-6 · roxo forte: mesma sílaba; roxo claro: mesma rima; cinza: rima diferente</div></div>'
                '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}',
    }], css=CSS, sort_field_index=0)

M_GRADE = genanki.Model(
    1739200106, "学中文 Grade",
    fields=[{"name": n} for n in ["Texto", "Fonetico", "Pinyin", "Classe", "Familia", "Id", "Revisar"]],
    templates=[{
        "name": "Casa",
        "qfmt": '<table class="grade">{{cloze:Texto}}</table><div class="pergunta">Que caractere fecha a casa?</div>',
        "afmt": '<table class="grade">{{cloze:Texto}}</table><hr id="answer">'
                '<div class="bloco"><b>Fonético {{Fonetico}}</b> {{Pinyin}} · {{Classe}}'
                '<div class="familia">{{Familia}}</div></div>'
                '{{#Revisar}}<div class="revisar">{{Revisar}}</div>{{/Revisar}}',
    }], css=CSS, model_type=genanki.Model.CLOZE)


def img(arq):
    return f'<img src="{arq}">' if arq else ""


def main():
    log = Log(__file__)
    ent = {n: DERIVADOS / f"{n}.tsv" for n in ["palavras", "caracteres", "radicais", "foneticos", "midia"]}
    cur = {n: CURADORIA / f"{n}_pt.tsv" for n in ["palavras", "caracteres", "radicais"]}
    for a in list(ent.values()) + list(cur.values()):
        log.entrada(a)
    todas_p = ler_tsv(ent["palavras"])
    todos_c = ler_tsv(ent["caracteres"])
    car_de = {c["hanzi"]: c for c in todos_c}
    n_rad = {r["radical"]: int(r["caracteres_hsk"]) for r in ler_tsv(ent["radicais"])}
    r_info = {r["radical"]: r for r in ler_tsv(ent["radicais"])}
    n_fon = {f["fonetico"]: int(f["caracteres_hsk"]) for f in ler_tsv(ent["foneticos"])}
    cp = {r["hanzi"]: r for r in ler_tsv(cur["palavras"])}
    cc = {r["hanzi"]: r for r in ler_tsv(cur["caracteres"])}
    cr = {r["radical"]: r for r in ler_tsv(cur["radicais"])}
    cur_g = CURADORIA / "gramatica_pt.tsv"
    log.entrada(cur_g)
    gramatica = [g for g in ler_tsv(cur_g) if g["nivel"] in NIVEIS]
    midia = {}
    for m in ler_tsv(ent["midia"]):
        midia.setdefault((m["tipo"], m["item"], m["campo"]), []).append(m)

    palavras = [p for p in todas_p if p["nivel"] in NIVEIS]
    caracteres = sorted([c for c in todos_c if c["nivel"] in NIVEIS],
                        key=lambda c: (int(c["nivel"]), -int(c["palavras_n"]), int(c["tracos"]), int(c["freq"])))
    radicais = sorted({c["radical"] for c in caracteres})

    def audio(tipo, item):
        partes = []
        ms = midia.get((tipo, item, "audio"), [])
        for m in ms:
            rot = f' <small>({m["rotulo"]})</small>' if m["rotulo"] and tipo != "radical" else ""
            pre = f'{m["leitura"]} ' if tipo == "caractere" and len(ms) > 1 else ""
            partes.append(f'{pre}[sound:{m["arquivo"]}]{rot}')
        return " · ".join(partes)

    def imagem(tipo, item):
        ms = midia.get((tipo, item, "imagem"), [])
        return img(ms[0]["arquivo"]) if ms else ""

    def fon_txt(f):
        if not f:
            return ""
        py = car_de.get(f, {}).get("pinyin", "")
        return f"{f} {py}".strip()

    def rad_txt(r, dec=""):
        """Radical e caractere de origem: "扌 → 手 (shǒu)"; radical que é o próprio caractere: "口 (kǒu)".
        阝 à esquerda vem de 阜, à direita de 邑."""
        origens = cr.get(r, {}).get("origem", "").split("|")
        if not origens[0]:
            return r
        o = origens[1] if len(origens) > 1 and not dec.startswith(f"⿰{r}") else origens[0]
        car, py = o.split(" ", 1)
        return f"{r} ({py})" if car == r else f"{r} → {car} ({py})"

    def deck_rad(r):
        return f"{D_CAR_R}::{r} {cr[r]['nome']}" if n_rad.get(r, 0) >= MINIMO_SUBBARALHO else f"{D_CAR_R}::{OUTROS}"

    def deck_fon(f):
        if not f:
            return f"{D_CAR_F}::{SEM_FON}"
        if n_fon.get(f, 0) >= MINIMO_SUBBARALHO:
            return f"{D_CAR_F}::{fon_txt(f)}"
        return f"{D_CAR_F}::{OUTROS}"

    # ---------- Ordem ----------
    ordem = []  # (tipo, chave)
    vistos_r, vistos_c, vistas_p = set(), set(), set()
    for c in caracteres:
        if c["radical"] not in vistos_r:
            vistos_r.add(c["radical"])
            ordem.append(("radical", c["radical"]))
        vistos_c.add(c["hanzi"])
        ordem.append(("caractere", c["hanzi"]))
        for p in palavras:
            if p["chave"] not in vistas_p and int(p["nivel"]) <= int(c["nivel"]) and all(
                    x in vistos_c for x in p["hanzi"] if x in car_de):
                vistas_p.add(p["chave"])
                ordem.append(("palavra", p["chave"]))
    due = {k: i + 1 for i, k in enumerate(ordem)}

    # ---------- Notas ----------
    linhas_r, linhas_c, linhas_p = [], [], []
    for r in radicais:
        ex = [c["hanzi"] for c in caracteres if c["radical"] == r][:8]
        nivel_min = min(int(c["nivel"]) for c in caracteres if c["radical"] == r)
        tags = [f"hsk::{nivel_min}"] + ([f"traco::{r_info[r]['tracos']}"] if r_info[r]["tracos"] else [])
        linhas_r.append({"Radical": r, "Nome": cr[r]["nome"], "Pinyin": r_info[r]["pinyin"],
                         "Traducao": cr[r]["pt"], "Imagem": imagem("radical", r), "Audio": audio("radical", r),
                         "Caracteres": n_rad.get(r, 0), "Exemplos": "、".join(ex),
                         "Ingles": html.escape(r_info[r]["definicao"]), "Revisar": REVISAR,
                         "deck": D_RAD, "tags": " ".join(tags), "due": due[("radical", r)]})

    for c in caracteres:
        h = c["hanzi"]
        tags = [f"hsk::{c['nivel']}", f"tipo::{c['tipo']}", f"componentes::{c['componentes']}",
                f"traco::{c['tracos']}", f"freq::{c['faixa']}", f"radical::{c['radical']}"]
        if c["fonetico"]:
            tags.append(f"fono::{c['fonetico']}")
        palavras_c = "、".join(c["palavras"].split("、")[:6])
        linhas_c.append({"Hanzi": h, "Pinyin": c["pinyin"], "Traducao": cc[h]["pt"], "Imagem": imagem("caractere", h),
                         "Audio": audio("caractere", h), "Tipo": TIPOS_PT[c["tipo"]], "Radical": rad_txt(c["radical"], c["decomposicao"]),
                         "Semantico": c["semantico"] if c["semantico"] and c["semantico"] != c["radical"] else "",
                         "Fonetico": fon_txt(c["fonetico"]), "Decomposicao": " + ".join(x for x in c["decomposicao"] if x not in IDC) if c["decomposicao"] != "？" else h, "Tracos": c["tracos"],
                         "Palavras": palavras_c, "Pista": html.escape(c["pista"]), "Ingles": html.escape(c["definicao"]),
                         "Frequencia": c["freq"], "Revisar": REVISAR,
                         "deck": deck_rad(c["radical"]), "deck_fonetico": deck_fon(c["fonetico"]),
                         "tags": " ".join(tags), "due": due[("caractere", h)]})

    for p in palavras:
        h, ch = p["hanzi"], p["chave"]
        k = cp[ch]
        cs = [x for x in h if x in car_de]
        tags = [f"hsk::{p['nivel']}", f"traco::{p['tracos']}", f"freq::{p['faixa']}"]
        tags += [f"classe::{x}" for x in k["classes"].split(",") if x]
        if len(set(cs)) == 1:
            tags.append(f"hanzi::{cs[0]}")
        else:
            tags += [f"hanzi::{a}::{b}" for a in dict.fromkeys(cs) for b in dict.fromkeys(cs) if a != b]
        tags += [f"radical::{car_de[x]['radical']}" for x in dict.fromkeys(cs)]
        tags += [f"fono::{car_de[x]['fonetico']}" for x in dict.fromkeys(cs) if car_de[x]["fonetico"]]
        tags = list(dict.fromkeys(tags))
        # Palavra de um caractere: o hanzi já está na frente, então só pinyin e tradução,
        # com o pinyin da própria palavra (homógrafo como 只 zhǐ não pega a leitura principal).
        if len(h) == 1:
            detalhe = f"{p['pinyin']} · {cc.get(h, {}).get('pt', '')}"
        else:
            detalhe = "<br>".join(f"<b>{x}</b> {car_de[x]['pinyin'].split(', ')[0]} · {cc.get(x, {}).get('pt', '')}"
                                  for x in dict.fromkeys(cs))
        linhas_p.append({"Hanzi": h, "Pinyin": p["pinyin"], "Tons": p["tons"], "Traducao": k["pt"],
                         "Imagem": imagem("palavra", ch), "Audio": audio("palavra", ch),
                         "Classe": SINGULAR[k["classe"]],
                         "Exemplo": k["exemplo"], "ExemploPinyin": k["exemplo_pinyin"], "ExemploTraducao": k["exemplo_pt"],
                         "Caracteres": detalhe, "Tradicional": p["tradicional"] if p["tradicional"] != h else "",
                         "Ingles": html.escape(p["ingles"]), "NivelHSK3": p["hsk3"], "Frequencia": p["freq"],
                         "Revisar": REVISAR, "deck": f"{D_PAL}::{CLASSES[k['classe']]}", "tags": " ".join(tags),
                         "Chave": ch, "due": due[("palavra", ch)]})

    # Gramática: entra junto com o último caractere da frase (due igual ao dele), sem empurrar
    # a posição dos demais cartões. Frase com caractere acima do nível da estrutura para o script.
    linhas_g = []
    nivel_car = {c["hanzi"]: int(c["nivel"]) for c in todos_c}
    for g in gramatica:
        frase = sem_cloze(g["texto"])
        acima = [x for x in sem_cloze(g["texto"]) + g["exemplo"] if x in car_de and nivel_car[x] > int(g["nivel"])]
        if acima:
            raise SystemExit(f"ERRO: gramática {g['id']} usa caractere acima do nível {g['nivel']}: {acima}")
        respostas = "".join(m for m in re.findall(r"\{\{c\d+::(.*?)(?:::[^}]*)?\}\}", g["texto"]))
        tags = [f"hsk::{g['nivel']}", f"funcao::{g['funcao']}"] + [f"hanzi::{x}" for x in dict.fromkeys(respostas) if x in car_de]
        linhas_g.append({"Texto": g["texto"], "Pinyin": g["pinyin"], "Traducao": g["pt"],
                         "Audio": audio("gramatica", g["id"]), "Estrutura": g["estrutura"],
                         "Explicacao": g["explicacao"], "Funcao": FUNCOES[g["funcao"]].split(" · ", 1)[1].lower(),
                         "Exemplo": g["exemplo"], "ExemploPinyin": g["exemplo_pinyin"], "ExemploTraducao": g["exemplo_pt"],
                         "Id": g["id"], "Revisar": "Frase, explicação e exemplo escritos por IA: revisar.", "deck": f"{D_GRAM}::{FUNCOES[g['funcao']]}",
                         "tags": " ".join(tags), "due": max(due[("caractere", x)] for x in frase if x in car_de)})

    # Fonético e Grade: famílias da análise 13 (aba Caracteres: caractere, nível, pinyin,
    # fonético, pinyin do fonético, semântico, som 0-3).
    an13 = RAIZ / "analises" / "planilhas" / "fonetico_regularidade.xlsx"
    cur_gf = RAIZ / "analises" / "curadoria" / "grade_fonetica_pt.tsv"
    log.entrada(an13)
    log.entrada(cur_gf)
    pt_extra = {r["hanzi"]: r for r in ler_tsv(cur_gf)}
    familias, py_fon = {}, {}
    for l in openpyxl.load_workbook(an13, read_only=True)["Caracteres"].iter_rows(min_row=2, values_only=True):
        if not l[0] or l[0] not in car_de or str(l[1]) not in NIVEIS:
            continue
        familias.setdefault(l[3], []).append({"hz": l[0], "py": l[2], "sem": l[5] or "", "som": int(l[6])})
        py_fon[l[3]] = l[4]
    linhas_f, linhas_x, sem_pt = [], [], []
    for f, ms in familias.items():
        if len(ms) < MINIMO_FAMILIA:
            continue
        ms.sort(key=lambda m: due[("caractere", m["hz"])])
        n = len(ms)
        silaba = sum(m["som"] >= 2 for m in ms) / n
        rima = sum(m["som"] >= 1 for m in ms) / n
        classe = "Confiável" if silaba >= 0.5 else "Só rima" if rima >= 0.5 else "Enganoso"
        slug, explica = CLASSES_FON[classe]
        pt = cc.get(f, {}).get("pt") or pt_extra.get(f, {}).get("pt", "")
        if not pt:
            sem_pt.append(f)
        familia = "".join(f'<span class="r{m["som"]}"><b>{m["hz"]}</b> {m["py"]}</span>' for m in ms)
        terceiro = ms[MINIMO_FAMILIA - 1]["hz"]
        nivel_f = car_de[terceiro]["nivel"]
        linhas_f.append({"Fonetico": f, "Pinyin": py_fon[f], "Traducao": pt,
                         "Audio": audio("caractere", f) if f in car_de else "", "Classe": classe,
                         "Explicacao": explica,
                         "Taxas": f"mesma sílaba {silaba:.0%} · pelo menos rima {rima:.0%}".replace(".", ","),
                         "Familia": familia, "Caracteres": n,
                         "Revisar": "" if f in cc else "Sentido do fonético escrito por IA: revisar.",
                         "deck": D_FON, "tags": f"hsk::{nivel_f} fono::{f} fonetico::{slug}",
                         "due": due[("caractere", terceiro)]})
        casas = ms[:MAX_GRADE]
        ultimo = casas[-1]["hz"]
        linhas_tab = []
        for i, m in enumerate(casas, 1):
            partes = [x for x in car_de[m["hz"]]["decomposicao"] if x not in IDC and x != f]
            sem = m["sem"] or (partes[0] if len(partes) == 1 else car_de[m["hz"]]["radical"])
            dica = html.escape(cc.get(m["hz"], {}).get("pt", "").split(";")[0].replace(":", " "))
            linhas_tab.append(f'<tr><td>{sem}</td><td class="g-op">+</td><td>{f}</td><td class="g-op">=</td>'
                              f'<td>{{{{c{i}::{m["hz"]}::{dica}}}}}</td><td class="g-py">{m["py"]}</td></tr>')
        linhas_x.append({"Texto": "".join(linhas_tab), "Fonetico": f, "Pinyin": py_fon[f], "Classe": classe.lower(),
                         "Familia": familia, "Id": f"grade:{f}", "Revisar": "",
                         "deck": D_GRADE,
                         "tags": " ".join([f"hsk::{car_de[ultimo]['nivel']}", f"fono::{f}", f"fonetico::{slug}"]
                                          + [f"hanzi::{m['hz']}" for m in casas]),
                         "due": due[("caractere", ultimo)]})
    log.linha(f"Famílias de fonético com {MINIMO_FAMILIA}+ caracteres: {len(linhas_f)} notas Fonético e "
              f"{len(linhas_x)} notas Grade ({sum(len(re.findall(r'{{c', l['Texto'])) for l in linhas_x)} cartões cloze)")
    if sem_pt:
        raise SystemExit(f"ERRO: fonético sem sentido em português (curadoria): {''.join(sem_pt)}")

    # ---------- CSVs ----------
    for nome, modelo, linhas, extra in [("radicais", M_RADICAL, linhas_r, []),
                                         ("caracteres", M_CARACTERE, linhas_c, ["deck_fonetico"]),
                                         ("palavras", M_PALAVRA, linhas_p, ["Chave"]),
                                         ("gramatica", M_GRAMATICA, linhas_g, []),
                                         ("foneticos", M_FONETICO, linhas_f, []),
                                         ("grades", M_GRADE, linhas_x, [])]:
        campos = [f["name"] for f in modelo.fields]
        cab = campos + ["deck"] + extra + ["tags", "due"]
        cam = CSV / f"{nome}.tsv"
        escrever_tsv(cam, cab, linhas,
                     f"Gerado por flashcards/scripts/03_pacote.py. Não editar à mão: mudar a curadoria ou o script.\n"
                     f"Uma linha por nota do tipo '{modelo.name}'. Campos do Anki, sub-baralho, etiquetas e posição de entrada (due).\n"
                     + ("Caracteres: cartão 义 vai para 'deck', cartão 音 para 'deck_fonetico'.\n" if extra == ["deck_fonetico"] else ""))
        log.saida(cam)

    # ---------- Pacotes ----------
    # Um pacote completo (PACOTE) e um por nível (pacote_nivel), todos com os mesmos GUIDs de
    # nota e IDs de baralho: importar o completo depois de um parcial atualiza as notas em vez
    # de duplicá-las. Cada pacote leva só a mídia citada pelos campos das suas notas.
    tipos = [("radical", M_RADICAL, linhas_r, "Radical"), ("caractere", M_CARACTERE, linhas_c, "Hanzi"),
             ("palavra", M_PALAVRA, linhas_p, "Chave"), ("gramatica", M_GRAMATICA, linhas_g, "Id"),
             ("fonetico", M_FONETICO, linhas_f, "Fonetico"), ("grade", M_GRADE, linhas_x, "Id")]
    re_midia = re.compile(r'\[sound:([^\]]+)\]|<img src="([^"]+)"')

    def nivel_da_linha(l):
        return next(t.split("::")[1] for t in l["tags"].split() if t.startswith("hsk::"))

    def montar(saida, nivel=None):
        """Escreve um .apkg com as notas do nível (etiqueta hsk::N) ou de todos (nivel=None)."""
        decks = {}

        def deck_estavel(nome):  # id estável entre execuções e entre pacotes, derivado do nome
            if nome not in decks:
                g = genanki.guid_for("deck", nome)
                decks[nome] = genanki.Deck(int.from_bytes(g.encode()[:6], "big") % (1 << 40) + 1_000_000_000, nome)
            return decks[nome]

        arquivos, cont, cartoes = set(), {}, 0
        for tipo, modelo, linhas, chave in tipos:
            for l in linhas:
                if nivel and nivel_da_linha(l) != nivel:
                    continue
                campos = [str(l[f["name"]]) for f in modelo.fields]
                k = dict(tags=l["tags"].split(), guid=genanki.guid_for(tipo, l[chave]), due=l["due"])
                if tipo == "caractere":
                    dr, df = deck_estavel(l["deck"]), deck_estavel(l["deck_fonetico"])
                    n = NotaMultiDeck(modelo, campos, decks_por_ord={0: dr.deck_id, 1: df.deck_id}, **k)
                else:
                    dr = deck_estavel(l["deck"])
                    n = genanki.Note(modelo, campos, **k)
                dr.add_note(n)
                cont[tipo] = cont.get(tipo, 0) + 1
                cartoes += (2 if tipo == "caractere" else
                            len(set(re.findall(r"\{\{c(\d+)::", l["Texto"]))) if tipo in ("gramatica", "grade") else 1)
                for c in campos:
                    arquivos.update(a or b for a, b in re_midia.findall(c))
        faltando = sorted(a for a in arquivos if not (MIDIA / a).exists())
        if faltando:
            raise SystemExit(f"ERRO: mídia faltando em {saida.name}: {faltando[:5]}")
        genanki.Package(list(decks.values()), media_files=sorted(str(MIDIA / a) for a in arquivos)).write_to_file(saida)
        log.linha(f"{saida.name}: {cont.get('radical', 0)} radicais, {cont.get('caractere', 0)} caracteres, "
                  f"{cont.get('palavra', 0)} palavras, {cont.get('gramatica', 0)} estruturas, "
                  f"{cont.get('fonetico', 0)} fonéticos, {cont.get('grade', 0)} grades; {cartoes} cartões; "
                  f"{len(decks)} sub-baralhos; {len(arquivos)} arquivos de mídia")
        log.saida(saida)
        return decks

    APKG.mkdir(parents=True, exist_ok=True)
    for velho in APKG.glob("*.apkg"):  # só os pacotes da leva atual
        velho.unlink()
    decks = montar(APKG / PACOTE)
    for nome in sorted(decks):
        log.linha(f"  {nome}: {len(decks[nome].notes)} notas")
    if len(NIVEIS) > 1:
        for nv in sorted(NIVEIS, key=int):
            montar(APKG / pacote_nivel(nv), nv)
    log.fechar()


if __name__ == "__main__":
    main()
