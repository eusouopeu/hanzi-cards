"""Separa em palavras as falas em hanzi da apresentação e grava a lista em CSV.

Entrada: as notas do apresentador do .pptx da apresentação (em cada fala, a
primeira linha é o hanzi). Saída: _dados/derivados/vocabulario_apresentacao.csv,
uma linha por ocorrência de palavra, com o slide de origem.

Regras (as mesmas da análise de 30 de novembro de 2026):
- Segmentação com jieba, com as palavras do HSK 2.0 e alguns termos do tema
  somados ao dicionário, para que a segmentação prefira palavras da lista.
- Palavras entre aspas (“妈”, “熊猫”…) são exemplos sobre a língua, não
  vocabulário usado para falar: ficam de fora e vão para outro CSV.
- Só entram tokens formados por hanzi (nomes como Pedro e HSK ficam de fora).

Uso: <python do venv> analises/scripts/02_vocabulario_apresentacao.py
"""
import csv
import json
import logging
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ, Log, conferir_brutos  # noqa: E402

import jieba  # noqa: E402

PPTX = RAIZ / "arquivo" / "apresentacao-261201" / "Apresentação HSK - 学中文，难不难.pptx"
DERIVADOS = RAIZ / "_dados" / "derivados"
TERMOS_DO_TEMA = ["形声字", "象形字", "指事字", "会意字", "简化字", "长颈鹿", "猫头鹰", "乐高", "粤语",
                  "普通话", "声调", "音节", "偏旁", "线索", "规律", "旋律", "空格", "语序", "动词"]


def notas_por_slide(pptx: Path) -> list[tuple[int, str]]:
    """Devolve (nº do slide, texto das notas) lendo o XML do .pptx."""
    z = zipfile.ZipFile(pptx)
    res = []
    slides = sorted((n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
                    key=lambda n: int(re.search(r"(\d+)", n.rsplit("/", 1)[1]).group(1)))
    for s in slides:
        num = int(re.search(r"slide(\d+)\.xml", s).group(1))
        rels = z.read(s.replace("slides/", "slides/_rels/") + ".rels").decode("utf-8")
        m = re.search(r'Target="\.\./notesSlides/(notesSlide\d+\.xml)"', rels)
        if not m:
            continue
        xml = z.read("ppt/notesSlides/" + m.group(1)).decode("utf-8")
        paras = []
        # <a:p> vazio pode vir como <a:p/>; é ele que separa uma fala da outra
        for m2 in re.finditer(r"<a:p(?:\s[^>]*)?(?:/>|>(.*?)</a:p>)", xml, flags=re.S):
            corpo = m2.group(1) or ""
            paras.append("".join(re.findall(r"<a:t(?:\s[^>]*)?>(.*?)</a:t>", corpo, flags=re.S)))
        res.append((num, "\n".join(paras).replace("\r\n", "\n").replace("\r", "\n")))
    return res


def main():
    log = Log(__file__)
    jieba.setLogLevel(logging.ERROR)
    brutos = conferir_brutos([f"hsk{n}" for n in range(1, 7)])
    for a in brutos.values():
        log.entrada(a)
    log.entrada(PPTX)
    log.linha(f"jieba {jieba.__version__}")

    for n in range(1, 7):
        for w in json.load(open(brutos[f"hsk{n}"], encoding="utf-8")):
            jieba.add_word(w["hanzi"], freq=10 ** 6)
    for w in TERMOS_DO_TEMA:
        jieba.add_word(w, freq=10 ** 5)
    log.linha(f"Termos do tema somados ao dicionário: {' '.join(TERMOS_DO_TEMA)}")

    tokens, exemplos, falas = [], [], 0
    for slide, texto in notas_por_slide(PPTX):
        for grupo in texto.split("\n\n"):
            hz = grupo.strip().split("\n")[0]
            if not re.search(r"[一-鿿]", hz):
                continue
            falas += 1
            for q in re.findall(r"“([^”]+)”", hz):
                exemplos.append((slide, q, hz))
            plano = re.sub(r"“[^”]+”", " ", hz)
            for t in jieba.lcut(plano):
                if re.fullmatch(r"[一-鿿]+", t):
                    tokens.append((slide, t, hz))

    DERIVADOS.mkdir(parents=True, exist_ok=True)
    out = DERIVADOS / "vocabulario_apresentacao.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["slide", "palavra", "fala"])
        w.writerows(tokens)
    out2 = DERIVADOS / "vocabulario_exemplos_entre_aspas.csv"
    with open(out2, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["slide", "exemplo", "fala"])
        w.writerows(exemplos)
    log.linha(f"Falas em hanzi: {falas}")
    log.linha(f"Ocorrências de palavras: {len(tokens)} · palavras distintas: {len(set(t for _, t, _ in tokens))}")
    log.linha(f"Exemplos entre aspas (fora da contagem): {len(exemplos)}")
    log.saida(out)
    log.saida(out2)
    log.fechar()


if __name__ == "__main__":
    main()
