"""Gera a mídia dos flashcards do HSK 1: imagens de sentido (WebP, até 400 px) e áudio TTS.

Entradas:
- _dados/derivados/flashcards/{palavras,caracteres}.tsv (01_dados.py)
- flashcards/curadoria/{palavras,caracteres,radicais}_pt.tsv (coluna imagem)
- OpenMoji (openmoji.json e PNG 618 px), baixado para flashcards/midia/_fontes/ na
  primeira execução; URL e SHA-256 no log.
- Wikimedia Commons: arquivos "commons:File:..." da curadoria, miniatura de 400 px.

Saídas:
- flashcards/midia/*.webp e *.mp3 (fora do git)
- _dados/derivados/flashcards/midia.tsv: item, campo, leitura, arquivo, rótulo
- flashcards/creditos.md: crédito e licença de cada imagem; termo do áudio

Áudio: edge-tts, vozes zh-CN-XiaoxiaoNeural e zh-CN-YunxiNeural alternadas.
- Palavra e nome do radical: o texto em chinês.
- Caractere com uma leitura: o caractere sozinho.
- Caractere com mais de uma leitura, uma faixa por leitura:
  leitura com tom: um caractere do HSK 1-6 com essa única leitura (mesmo som, sem
  ambiguidade), senão uma palavra do HSK em que o caractere tem essa leitura;
  leitura neutra: o caractere sozinho se ele for palavra do HSK com essa leitura
  (了, 的, 呢), senão uma palavra do HSK em que aparece com ela.
  O rótulo diz de onde veio o som; a lista vai para o log para revisão.
"""
import asyncio
import html
import io
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
import zipfile

import certifi
import edge_tts
from PIL import Image

from comum_fc import (CURADORIA, DERIVADOS, FC, FONTES_MIDIA, MIDIA, NIVEIS, Log, escrever_tsv,
                      ler_tsv, sem_cloze, sha256, tom_da_silaba)

VOZES = ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"]
LARGURA = 400
UA = {"User-Agent": "estudos-flashcards/1.0 (script educacional)"}
CTX = ssl.create_default_context(cafile=certifi.where())
OPENMOJI_JSON = "https://raw.githubusercontent.com/hfg-gmuend/openmoji/master/data/openmoji.json"
OPENMOJI_ZIP = "https://github.com/hfg-gmuend/openmoji/releases/latest/download/openmoji-618x618-color.zip"


def baixar(url: str) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), context=CTX, timeout=120).read()


def hexnome(texto: str) -> str:
    return "_".join(f"{ord(c):x}" for c in texto)


def webp(dados: bytes, destino):
    im = Image.open(io.BytesIO(dados)).convert("RGBA")
    if im.width > LARGURA:
        im = im.resize((LARGURA, round(im.height * LARGURA / im.width)), Image.LANCZOS)
    im.save(destino, "WEBP", quality=80)


def main():
    log = Log(__file__)
    MIDIA.mkdir(parents=True, exist_ok=True)
    FONTES_MIDIA.mkdir(parents=True, exist_ok=True)

    palavras = [p for p in ler_tsv(DERIVADOS / "palavras.tsv") if p["nivel"] in NIVEIS]
    todos_car = ler_tsv(DERIVADOS / "caracteres.tsv")
    caracteres = [c for c in todos_car if c["nivel"] in NIVEIS]
    cur_p = {r["hanzi"]: r for r in ler_tsv(CURADORIA / "palavras_pt.tsv")}
    cur_c = {r["hanzi"]: r for r in ler_tsv(CURADORIA / "caracteres_pt.tsv")}
    cur_r = {r["radical"]: r for r in ler_tsv(CURADORIA / "radicais_pt.tsv")}
    for a in [DERIVADOS / "palavras.tsv", DERIVADOS / "caracteres.tsv", CURADORIA / "palavras_pt.tsv",
              CURADORIA / "caracteres_pt.tsv", CURADORIA / "radicais_pt.tsv"]:
        log.entrada(a)
    radicais = sorted({c["radical"] for c in caracteres})
    faltam = [p["chave"] for p in palavras if p["chave"] not in cur_p] + \
             [c["hanzi"] for c in caracteres if c["hanzi"] not in cur_c] + [r for r in radicais if r not in cur_r]
    if faltam:
        sys.exit(f"ERRO: itens sem curadoria: {faltam}")

    linhas = []
    creditos_om, creditos_cm = set(), []

    # ---------- Imagens ----------
    om_json = FONTES_MIDIA / "openmoji.json"
    om_zip = FONTES_MIDIA / "openmoji-618x618-color.zip"
    for url, arq in [(OPENMOJI_JSON, om_json), (OPENMOJI_ZIP, om_zip)]:
        if not arq.exists():
            arq.write_bytes(baixar(url))
        log.linha(f"FONTE    {url}  ->  {arq.relative_to(FC.parent)}  sha256={sha256(arq)}")
    om = {}
    for e in json.loads(om_json.read_text(encoding="utf-8")):
        om[e["emoji"]] = e["hexcode"]
        om.setdefault(e["emoji"].replace("️", ""), e["hexcode"])
    zf = zipfile.ZipFile(om_zip)
    pngs = {n.rsplit("/", 1)[-1]: n for n in zf.namelist() if n.endswith(".png")}

    def imagem(valor: str) -> str:
        if not valor:
            return ""
        if valor.startswith("commons:"):
            titulo = valor.split(":", 1)[1]
            destino = MIDIA / f"commons_{hexnome(titulo)[:60]}.webp"
            q = urllib.parse.urlencode({"action": "query", "titles": titulo, "prop": "imageinfo",
                                        "iiprop": "url|extmetadata", "iiurlwidth": LARGURA, "format": "json"})
            pg = next(iter(json.loads(baixar("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"].values()))
            ii = pg["imageinfo"][0]
            m = ii["extmetadata"]
            if not destino.exists():
                webp(baixar(ii["thumburl"]), destino)
            autor = re.sub("<[^>]+>", "", html.unescape(m.get("Artist", {}).get("value", "desconhecido"))).strip()
            lic = m.get("LicenseShortName", {}).get("value", "?")
            creditos_cm.append((titulo, ii["descriptionurl"], autor, lic, destino.name))
            log.linha(f"COMMONS  {titulo}  {lic}  {autor}")
            return destino.name
        hexc = om.get(valor) or om.get(valor.replace("️", ""))
        if not hexc or f"{hexc}.png" not in pngs:
            sys.exit(f"ERRO: emoji {valor!r} não está no OpenMoji")
        destino = MIDIA / f"om_{hexc}.webp"
        if not destino.exists():
            webp(zf.read(pngs[f"{hexc}.png"]), destino)
        creditos_om.add((valor, hexc))
        return destino.name

    for p in palavras:
        linhas.append({"tipo": "palavra", "item": p["chave"], "campo": "imagem", "arquivo": imagem(cur_p[p["chave"]]["imagem"])})
    for c in caracteres:
        linhas.append({"tipo": "caractere", "item": c["hanzi"], "campo": "imagem", "arquivo": imagem(cur_c[c["hanzi"]]["imagem"])})
    for r in radicais:
        linhas.append({"tipo": "radical", "item": r, "campo": "imagem", "arquivo": imagem(cur_r[r]["imagem"])})

    # ---------- Áudio ----------
    leit_de = {c["hanzi"]: c["pinyin"].split(", ") for c in todos_car}
    rank = {c["hanzi"]: int(c["freq"]) for c in todos_car}
    monofonicos = {}
    for c, ls in leit_de.items():
        if len(ls) == 1 and tom_da_silaba(ls[0]):
            monofonicos.setdefault(ls[0], []).append(c)
    todas_palavras = ler_tsv(DERIVADOS / "palavras.tsv")

    def palavra_com(c, leitura):
        for p in sorted(todas_palavras, key=lambda p: (int(p["nivel"]), len(p["hanzi"]))):
            sil = p["pinyin"].lower().split()
            if len(p["hanzi"]) > 1 and len(sil) == len(p["hanzi"]) and any(
                    h == c and s == leitura for h, s in zip(p["hanzi"], sil)):
                return p["hanzi"]
        return None

    tarefas = []  # (texto, arquivo)
    revisar = []
    for p in palavras:
        # Homógrafo lido errado pela síntese: a curadoria dá outro texto com o mesmo som (还 huán -> 环).
        texto = cur_p[p["chave"]]["audio"] or p["hanzi"]
        arq = f"w_{hexnome(p['chave'])}.mp3"
        tarefas.append((texto, arq))
        linhas.append({"tipo": "palavra", "item": p["chave"], "campo": "audio", "leitura": p["pinyin"], "arquivo": arq,
                       "rotulo": "" if texto == p["hanzi"] else (f"som de {texto}" if len(texto) == 1 else f"em {texto}")})
    gramatica = [g for g in ler_tsv(CURADORIA / "gramatica_pt.tsv") if g["nivel"] in NIVEIS]
    for g in gramatica:  # gramática: a frase inteira, sem a lacuna
        arq = f"g_{g['id']}.mp3"
        tarefas.append((sem_cloze(g["texto"]), arq))
        linhas.append({"tipo": "gramatica", "item": g["id"], "campo": "audio", "leitura": g["pinyin"], "arquivo": arq})
    for r in radicais:
        arq = f"r_{hexnome(r)}.mp3"
        tarefas.append((cur_r[r]["nome"], arq))
        linhas.append({"tipo": "radical", "item": r, "campo": "audio", "leitura": cur_r[r]["nome"], "arquivo": arq, "rotulo": cur_r[r]["nome"]})
    palavras_sozinhas = {p["hanzi"]: p["pinyin"].lower() for p in todas_palavras if len(p["hanzi"]) == 1}
    for c in caracteres:
        ls = c["pinyin"].split(", ")
        for i, l in enumerate(ls):
            texto, rotulo = c["hanzi"], ""
            if len(ls) > 1:
                if tom_da_silaba(l):
                    subs = sorted((x for x in monofonicos.get(l, []) if x != c["hanzi"]), key=lambda x: rank[x])
                    if subs:
                        texto, rotulo = subs[0], f"som de {subs[0]}"
                    else:  # sem caractere de mesmo som: palavra com a leitura, ou o áudio da palavra homógrafa (得 děi)
                        texto = palavra_com(c["hanzi"], l) or cur_p.get(f"{c['hanzi']} {l}", {}).get("audio") or c["hanzi"]
                        rotulo = f"em {texto}" if texto != c["hanzi"] else ""
                elif palavras_sozinhas.get(c["hanzi"]) != l:
                    texto = palavra_com(c["hanzi"], l) or c["hanzi"]
                    rotulo = f"em {texto}" if texto != c["hanzi"] else ""
                revisar.append(f"{c['hanzi']} {l}: {rotulo or 'caractere sozinho'}")
            arq = f"c_{hexnome(c['hanzi'])}_{i}.mp3"
            tarefas.append((texto, arq))
            linhas.append({"tipo": "caractere", "item": c["hanzi"], "campo": "audio", "leitura": l, "arquivo": arq, "rotulo": rotulo})

    async def gerar():
        sem = asyncio.Semaphore(6)

        async def um(i, texto, arq):
            destino = MIDIA / arq
            if destino.exists() and destino.stat().st_size > 0:
                return
            async with sem:
                for tentativa in range(4):
                    try:
                        await edge_tts.Communicate(texto, VOZES[i % 2]).save(str(destino))
                        return
                    except Exception as e:  # rede instável: tenta de novo
                        if tentativa == 3:
                            raise RuntimeError(f"TTS falhou para {texto}: {e}")
                        await asyncio.sleep(2)

        await asyncio.gather(*(um(i, t, a) for i, (t, a) in enumerate(tarefas)))

    asyncio.run(gerar())
    log.linha(f"Áudios: {len(tarefas)} (edge-tts {edge_tts.__version__ if hasattr(edge_tts, '__version__') else ''}; vozes {VOZES})")
    log.linha("Leituras múltiplas, para revisão:")
    for r in revisar:
        log.linha(f"  {r}")

    # ---------- Cobertura ----------
    for tipo in ["palavra", "caractere", "radical"]:
        im = [l for l in linhas if l["tipo"] == tipo and l["campo"] == "imagem"]
        com = sum(1 for l in im if l["arquivo"])
        log.linha(f"Imagem de sentido, {tipo}: {com} de {len(im)} ({com / len(im):.0%})")
    cls = {}
    for p in palavras:
        c = cur_p[p["chave"]]["classe"]
        tem = bool(cur_p[p["chave"]]["imagem"])
        a, b = cls.get(c, (0, 0))
        cls[c] = (a + tem, b + 1)
    for c, (a, b) in sorted(cls.items(), key=lambda x: -x[1][1]):
        log.linha(f"  {c}: {a} de {b}")

    saida = DERIVADOS / "midia.tsv"
    escrever_tsv(saida, ["tipo", "item", "campo", "leitura", "arquivo", "rotulo"], linhas,
                 "Gerado por flashcards/scripts/02_midia.py. Não editar à mão.")
    log.saida(saida)

    cred = FC / "creditos.md"
    with open(cred, "w", encoding="utf-8") as f:
        f.write("# Créditos da mídia dos flashcards\n\nGerado por `flashcards/scripts/02_midia.py`.\n\n")
        f.write("## Fotos (Wikimedia Commons)\n\n| Arquivo no baralho | Original | Autor | Licença |\n|---|---|---|---|\n")
        for t, url, autor, lic, nome in sorted(set(creditos_cm)):
            f.write(f"| `{nome}` | [{t}]({url}) | {autor} | {lic} |\n")
        f.write("\n## Ícones (OpenMoji)\n\nTodos os ícones são do [OpenMoji](https://openmoji.org/), projeto de emoji de código aberto, "
                "licença [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Convertidos para WebP de 400 px.\n\n")
        f.write(" ".join(f"{e} `{h}`" for e, h in sorted(creditos_om, key=lambda x: x[1])) + "\n")
        f.write("\n## Áudio\n\nSíntese de voz neural da Microsoft (Edge Read Aloud), gerada com o pacote "
                "[edge-tts](https://github.com/rany2/edge-tts); vozes " + ", ".join(VOZES) + ".\n")
    log.saida(cred)
    log.fechar()


if __name__ == "__main__":
    main()
