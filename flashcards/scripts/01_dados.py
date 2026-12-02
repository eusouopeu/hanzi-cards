"""Junta os dados de caracteres, palavras e radicais do HSK 2.0 1-6 para os flashcards.

Entradas (conferidas pelo SHA-256 do manifesto): listas HSK 2.0 1-6, Make Me a Hanzi
(dicionário e traços) e complete-hsk-vocabulary (classe gramatical, tradicional, HSK 3.0).

Saídas em _dados/derivados/flashcards/:
- caracteres.tsv: os 2.633 caracteres, com tipo, radical, fonético, traços e frequência.
- palavras.tsv: as 5.000 palavras, com classes, traços, frequência e caracteres.
- radicais.tsv: radicais (部首) com o número de caracteres no HSK 1-6.

Regras:
- Frequência do caractere = número de palavras do HSK 1-6 em que ele aparece. Ranking
  decrescente; empate pelo menor número de traços, depois pelo código Unicode.
- Frequência da palavra = média das frequências dos seus caracteres (soma dividida pelo
  número de caracteres). Ranking decrescente; empate pelo nível HSK e pela ordem da lista.
- Tipo: pictographic = pictograma; pictophonetic = fonossemântico; ideographic = ideograma
  composto quando a decomposição tem dois ou mais componentes conhecidos, senão simples.
- Número de componentes = folhas da decomposição IDS (componente desconhecido conta);
  caractere sem decomposição conta 1.
- Radical = campo radical (部首) do Make Me a Hanzi; fonético = componente fonético da
  etimologia, só nos fonossemânticos.
- Classe principal = primeira etiqueta da fonte, traduzida pela tabela CLASSES; as
  sobrescritas manuais ficam em flashcards/curadoria/palavras_pt.tsv.
"""
import json
from collections import defaultdict

from comum_fc import (DERIVADOS, IDC, Log, conferir_brutos, escrever_tsv, faixa_freq,
                      tom_da_silaba)

# Etiquetas ICTCLAS -> classe usada no baralho
CLASSES = {
    "n": "substantivo", "nr": "substantivo", "ns": "substantivo", "nz": "substantivo",
    "nt": "substantivo", "vn": "verbo", "v": "verbo", "vd": "verbo", "a": "adjetivo",
    "an": "adjetivo", "ad": "adjetivo", "b": "adjetivo", "z": "adjetivo", "d": "adverbio",
    "m": "numeral", "mq": "numeral", "Mg": "numeral", "q": "medida", "qt": "medida",
    "qv": "medida", "r": "pronome", "Rg": "pronome", "p": "preposicao", "c": "conjuncao",
    "cc": "conjuncao", "u": "particula", "y": "particula", "k": "particula", "h": "particula",
    "e": "interjeicao", "o": "interjeicao", "t": "tempo", "tg": "tempo", "f": "localizador",
    "s": "localizador", "l": "expressao", "i": "expressao",
}


# Erros de pinyin na lista de origem, corrigidos aqui e registrados no log.
CORRECOES_PINYIN = {"打篮球": "dǎ lán qiú"}  # a fonte traz "dá"


def folhas(ids: str) -> int:
    if not ids or ids == "？":
        return 1
    return max(1, sum(1 for c in ids if c not in IDC))


def main():
    log = Log(__file__)
    arq = conferir_brutos(["hsk1", "hsk2", "hsk3", "hsk4", "hsk5", "hsk6", "makemeahanzi",
                           "mmh_graphics", "drkameleon"])
    for a in arq.values():
        log.entrada(a)

    mmh = {}
    for l in arq["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(l)
        mmh[d["character"]] = d
    tracos = {}
    for l in arq["mmh_graphics"].read_text(encoding="utf-8").splitlines():
        d = json.loads(l)
        tracos[d["character"]] = len(d["strokes"])

    completo = defaultdict(list)
    for w in json.loads(arq["drkameleon"].read_text(encoding="utf-8")):
        completo[w["simplified"]].append(w)

    palavras = []
    for n in range(1, 7):
        for i, w in enumerate(json.loads(arq[f"hsk{n}"].read_text(encoding="utf-8"))):
            palavras.append({"hanzi": w["hanzi"], "nivel": n, "ordem": len(palavras),
                             "pinyin": w["pinyin"], "ingles": "; ".join(w["translations"])})
    log.linha(f"Palavras HSK 1-6: {len(palavras)}")
    for p in palavras:
        if p["hanzi"] in CORRECOES_PINYIN and p["pinyin"] != CORRECOES_PINYIN[p["hanzi"]]:
            log.linha(f"  pinyin corrigido: {p['hanzi']} {p['pinyin']} -> {CORRECOES_PINYIN[p['hanzi']]}")
            p["pinyin"] = CORRECOES_PINYIN[p["hanzi"]]
    # Chave da palavra: o hanzi; homógrafo (得 de / 得 děi) leva o pinyin a partir da segunda ocorrência.
    vistos = set()
    for p in palavras:
        p["chave"] = p["hanzi"] if p["hanzi"] not in vistos else f"{p['hanzi']} {p['pinyin']}"
        vistos.add(p["hanzi"])
    log.linha(f"Homógrafos: {[p['chave'] for p in palavras if p['chave'] != p['hanzi']]}")

    # Caracteres e frequência
    ocorr = defaultdict(set)
    nivel_car = {}
    for p in palavras:
        for c in p["hanzi"]:
            if "一" <= c <= "鿿":
                ocorr[c].add(p["hanzi"])
                nivel_car[c] = min(nivel_car.get(c, 9), p["nivel"])
    sem_tracos = [c for c in ocorr if c not in tracos]
    log.linha(f"Caracteres HSK 1-6: {len(ocorr)}; sem traços no Make Me a Hanzi: {sem_tracos}")
    ordem = sorted(ocorr, key=lambda c: (-len(ocorr[c]), tracos.get(c, 99), ord(c)))
    rank_car = {c: i + 1 for i, c in enumerate(ordem)}

    # Leituras: as do Make Me a Hanzi mais as que aparecem nas palavras do HSK 1-6
    # (pinyin da palavra alinhado sílaba a sílaba). Leitura neutra só entra se aparecer
    # em mais palavras que a leitura com tom mais comum (的 de; não 爸 ba). Se o caractere
    # é palavra sozinho no HSK (了 le), a leitura dessa palavra entra sempre e vem primeiro.
    # Ordem: mais palavras primeiro.
    vistas = defaultdict(lambda: defaultdict(int))
    for p in palavras:
        sil = p["pinyin"].lower().replace("'", " ").split()
        if len(sil) == len(p["hanzi"]):
            for i, (c, s) in enumerate(zip(p["hanzi"], sil)):
                if s == "r" or (i and p["hanzi"][i - 1] == c and not tom_da_silaba(s)):
                    continue  # erhua (哪儿) e repetição neutra (姐姐) não são leituras do caractere
                vistas[c][s] += 1
    leituras = {}
    for c in ocorr:
        cont = dict(vistas[c])
        for r in mmh.get(c, {}).get("pinyin", []):
            cont.setdefault(r.lower(), 0)
        com_tom = [r for r in cont if tom_da_silaba(r)]
        topo = max((cont[r] for r in com_tom), default=-1)
        lista = [r for r in cont if tom_da_silaba(r) or cont[r] > topo]
        propria = [p["pinyin"].lower() for p in palavras if p["hanzi"] == c]
        for i, r in enumerate(propria):  # caractere que é palavra sozinho: a leitura da palavra vem primeiro
            if r not in lista:          # (homógrafo: na ordem da lista HSK, 还 hái antes de huán)
                lista.append(r)
            cont[r] = cont.get(r, 0) + 10_000 * (len(propria) - i)
        leituras[c] = sorted(lista, key=lambda r: -cont[r])

    caracteres = []
    tipos = defaultdict(int)
    por_radical = defaultdict(int)
    por_fonetico = defaultdict(int)
    for c in ordem:
        d = mmh.get(c, {})
        et = d.get("etymology", {})
        dec = d.get("decomposition", "？")
        t = et.get("type")
        if t == "pictographic":
            tipo = "pictograma"
        elif t == "pictophonetic":
            tipo = "fonosemantico"
        elif t == "ideographic":
            conhecidos = [x for x in dec if x not in IDC and x != "？"]
            tipo = "ideograma::composto" if len(conhecidos) >= 2 else "ideograma::simples"
        else:
            tipo = "sem-dados"
        tipos[tipo] += 1
        fon = et.get("phonetic", "") if t == "pictophonetic" else ""
        rad = d.get("radical", "")
        por_radical[rad] += 1
        if fon:
            por_fonetico[fon] += 1
        palavras_c = sorted(ocorr[c], key=lambda h: next(p["ordem"] for p in palavras if p["hanzi"] == h))
        caracteres.append({
            "hanzi": c, "nivel": nivel_car[c], "pinyin": ", ".join(leituras[c]),
            "definicao": d.get("definition", ""), "tipo": tipo, "radical": rad,
            "semantico": et.get("semantic", ""), "fonetico": fon, "decomposicao": dec,
            "componentes": folhas(dec), "tracos": tracos.get(c, ""),
            "palavras_n": len(ocorr[c]), "freq": rank_car[c], "faixa": faixa_freq(rank_car[c]),
            "pista": et.get("hint", ""), "palavras": "、".join(palavras_c[:8]),
        })
    for k, v in sorted(tipos.items()):
        log.linha(f"  tipo {k}: {v}")

    # Palavras: classes, traços, frequência
    sem_classe = 0
    for p in palavras:
        cs = [c for c in p["hanzi"] if c in rank_car]
        p["tracos"] = sum(tracos.get(c, 0) for c in cs)
        p["freq_media"] = round(sum(len(ocorr[c]) for c in cs) / len(cs), 4) if cs else 0
        cand = completo.get(p["hanzi"], [])
        cand.sort(key=lambda w: 0 if f"old-{p['nivel']}" in w["level"] else 1)
        w = cand[0] if cand else {}
        classes = []
        for e in w.get("pos", []):
            k = CLASSES.get(e)
            if k and k not in classes:
                classes.append(k)
        if not classes:
            sem_classe += 1
        p["classe_auto"] = classes[0] if classes else ""
        p["classes"] = ",".join(classes)
        p["tradicional"] = w.get("forms", [{}])[0].get("traditional", "") if w else ""
        novos = [l for l in w.get("level", []) if l.startswith("new-")]
        p["hsk3"] = novos[0].split("-")[1] if novos else ""
        p["tons"] = "-".join(str(tom_da_silaba(s)) for s in p["pinyin"].split())
    log.linha(f"Palavras sem classe na fonte: {sem_classe}")
    ordem_p = sorted(palavras, key=lambda p: (-p["freq_media"], p["nivel"], p["ordem"]))
    for i, p in enumerate(ordem_p):
        p["freq"] = i + 1
        p["faixa"] = faixa_freq(i + 1)

    radicais = [{"radical": r, "caracteres_hsk": n,
                 "definicao": mmh.get(r, {}).get("definition", ""),
                 "pinyin": ", ".join(mmh.get(r, {}).get("pinyin", [])),
                 "tracos": tracos.get(r, "")}
                for r, n in sorted(por_radical.items(), key=lambda x: -x[1])]
    fonet = [{"fonetico": f, "caracteres_hsk": n} for f, n in sorted(por_fonetico.items(), key=lambda x: -x[1])]
    log.linha(f"Radicais: {len(radicais)} ({sum(1 for r in radicais if r['caracteres_hsk'] >= 5)} com 5 ou mais caracteres)")
    log.linha(f"Fonéticos: {len(fonet)} ({sum(1 for f in fonet if f['caracteres_hsk'] >= 5)} com 5 ou mais caracteres)")

    saidas = [
        (DERIVADOS / "caracteres.tsv", list(caracteres[0].keys()), caracteres),
        (DERIVADOS / "palavras.tsv", ["chave", "hanzi", "nivel", "ordem", "pinyin", "tons", "tradicional", "hsk3",
                                      "classe_auto", "classes", "tracos", "freq_media", "freq", "faixa", "ingles"], palavras),
        (DERIVADOS / "radicais.tsv", list(radicais[0].keys()), radicais),
        (DERIVADOS / "foneticos.tsv", list(fonet[0].keys()), fonet),
    ]
    for cam, cab, linhas in saidas:
        escrever_tsv(cam, cab, linhas, f"Gerado por flashcards/scripts/01_dados.py. Não editar à mão.")
        log.saida(cam)
    log.fechar()


if __name__ == "__main__":
    main()
