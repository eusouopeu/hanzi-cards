"""Exporta os baralhos de flashcards para o site, em JSON.

Entradas: flashcards/csv/{radicais,caracteres,palavras,gramatica}.tsv (fonte da verdade dos
baralhos, gerada por flashcards/scripts/03_pacote.py).

Saídas (fora do git, refeitas a cada build):
- site/public/dados/baralhos/<slug>.json: um arquivo por baralho principal, com as notas
  (campos do Anki como estão no TSV), os cartões (nota, tipo de cartão, sub-baralho,
  posição de entrada) e a origem (script, SHA-256 do script e de cada TSV lido).
- site/public/dados/baralhos/index.json: lista dos baralhos com contagens, sub-baralhos e
  níveis, lida pelas páginas no build.
- site/public/dados/csv/<tipo>.tsv: cópia dos TSV, para download na página /baixar/.
- site/public/midia: atalho para flashcards/midia quando a pasta existe (só na máquina
  local; no Actions a mídia vem do Release, passo 3 da spec).

Regras (ver _specs/site/README.md e _specs/flashcards/README.md):
- Baralho principal = segundo nível do sub-baralho ("学中文::2 汉字 · Caracteres::...").
- Caractere: uma nota, dois cartões (义 no eixo do radical, 音 no eixo do fonético).
- Nível HSK = etiqueta hsk::N da nota.
- Nenhum campo é reescrito: o site interpreta [sound:...] e <img> na hora de mostrar.

Uso: python3 site/scripts/02_exportar_baralhos.py
"""
import csv
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE.parent / "analises" / "scripts"))
import comum  # noqa: E402

comum.LOGS = SITE / "logs"
RAIZ = comum.RAIZ
CSV = RAIZ / "flashcards" / "csv"
MIDIA = RAIZ / "flashcards" / "midia"
SAIDA = SITE / "public" / "dados" / "baralhos"
MIDIA_SITE = SITE / "public" / "midia"

# Arquivo TSV, tipo de nota, campo que identifica a nota, tipos de cartão (nome, coluna do sub-baralho).
TIPOS = [
    ("radicais.tsv", "radical", "Radical", [("Reconhecer", "deck")]),
    ("caracteres.tsv", "caractere", "Hanzi", [("义 Sentido", "deck"), ("音 Som", "deck_fonetico")]),
    ("palavras.tsv", "palavra", "Chave", [("Reconhecer", "deck")]),
    ("gramatica.tsv", "gramatica", "Id", [("Lacuna", "deck")]),
    ("foneticos.tsv", "fonetico", "Fonetico", [("Som", "deck")]),
    # Grade: um cartão por casa do cloze (c1, c2…), como no Anki; a lista sai do campo Texto.
    ("grades.tsv", "grade", "Id", None),
]
SLUGS = {"偏旁": "componentes", "汉字": "caracteres", "词汇": "palavras", "规律": "padroes", "语法": "gramatica"}
CONTROLE = {"deck", "deck_fonetico", "tags", "due"}


def ler_tsv(caminho: Path) -> list[dict]:
    linhas = [l for l in caminho.read_text(encoding="utf-8").splitlines() if not l.startswith("#")]
    return list(csv.DictReader(linhas, delimiter="\t", quoting=csv.QUOTE_NONE))


def separar_deck(deck: str) -> tuple[str, str]:
    """"学中文::2 汉字 · Caracteres::部首 · Por radical::口 口字旁" -> ("2 汉字 · Caracteres", "部首 · Por radical::口 口字旁")."""
    partes = deck.split("::")
    return partes[1], "::".join(partes[2:])


def slug_de(principal: str) -> str:
    zh = principal.split(" ")[1]
    return SLUGS[zh]


def main():
    log = comum.Log(__file__)
    SAIDA.mkdir(parents=True, exist_ok=True)
    script_sha = comum.sha256(Path(__file__))
    gerado_em = datetime.now().isoformat(timespec="seconds")

    baralhos: dict[str, dict] = {}
    for arquivo, tipo, chave, cartoes in TIPOS:
        caminho = CSV / arquivo
        if not caminho.exists():
            log.linha(f"AUSENTE  {caminho.relative_to(RAIZ)}: tipo '{tipo}' fica fora do site")
            continue
        log.entrada(caminho)
        copia = SITE / "public" / "dados" / "csv" / arquivo
        copia.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(caminho, copia)
        fonte = {"arquivo": str(caminho.relative_to(RAIZ)), "sha256": comum.sha256(caminho)}
        linhas = ler_tsv(caminho)
        ids = set()
        for linha in linhas:
            nota_id = f"{tipo}:{linha[chave]}"
            if nota_id in ids:
                raise SystemExit(f"Nota repetida em {arquivo}: {nota_id}")
            ids.add(nota_id)
            tags = linha["tags"].split()
            nivel = next((int(t.split("::")[1]) for t in tags if re.fullmatch(r"hsk::\d+", t)), None)
            campos = {k: v for k, v in linha.items() if k not in CONTROLE}
            tipos_cartao = cartoes or [(f"Casa {n}", "deck") for n in
                                       sorted({int(x) for x in re.findall(r"\{\{c(\d+)::", linha["Texto"])})]
            for ord_, (nome_cartao, coluna) in enumerate(tipos_cartao):
                principal, sub = separar_deck(linha[coluna])
                b = baralhos.setdefault(principal, {
                    "nome": principal, "slug": slug_de(principal), "notas": {}, "cartoes": [], "fontes": [],
                })
                if fonte not in b["fontes"]:
                    b["fontes"].append(fonte)
                b["notas"].setdefault(nota_id, {"tipo": tipo, "campos": campos, "tags": tags, "nivel": nivel})
                b["cartoes"].append({"id": f"{nota_id}:{ord_}", "nota": nota_id, "cartao": nome_cartao,
                                     "ord": ord_, "sub": sub, "due": int(linha["due"])})
        log.linha(f"         {len(linhas)} notas do tipo '{tipo}'")

    indice = []
    for principal in sorted(baralhos):
        b = baralhos[principal]
        b["cartoes"].sort(key=lambda c: (c["due"], c["ord"]))
        b["origem"] = {"script": str(Path(__file__).resolve().relative_to(RAIZ)), "script_sha256": script_sha,
                       "gerado_em": gerado_em}
        destino = SAIDA / f"{b['slug']}.json"
        destino.write_text(json.dumps(b, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        log.saida(destino)
        subs: dict[str, int] = {}
        niveis: dict[int, int] = {}
        for c in b["cartoes"]:
            subs[c["sub"]] = subs.get(c["sub"], 0) + 1
            n = b["notas"][c["nota"]]["nivel"]
            niveis[n] = niveis.get(n, 0) + 1
        indice.append({"nome": principal, "slug": b["slug"], "notas": len(b["notas"]), "cartoes": len(b["cartoes"]),
                       "subbaralhos": [{"nome": s, "cartoes": n} for s, n in sorted(subs.items())],
                       "niveis": {str(k): v for k, v in sorted(niveis.items(), key=lambda x: (x[0] is None, x[0] or 0))}})
        log.linha(f"         {principal}: {len(b['notas'])} notas, {len(b['cartoes'])} cartões, {len(subs)} sub-baralhos")

    destino = SAIDA / "index.json"
    destino.write_text(json.dumps({"baralhos": indice, "origem": {"script_sha256": script_sha, "gerado_em": gerado_em}},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
    log.saida(destino)

    if MIDIA.is_dir():
        if MIDIA_SITE.is_symlink() or not MIDIA_SITE.exists():
            if MIDIA_SITE.is_symlink():
                MIDIA_SITE.unlink()
            MIDIA_SITE.symlink_to(MIDIA, target_is_directory=True)
            log.linha(f"MÍDIA    site/public/midia aponta para {MIDIA.relative_to(RAIZ)}")
    else:
        log.linha("MÍDIA    flashcards/midia ausente: cartões sem imagem e áudio neste build")
    log.fechar()


if __name__ == "__main__":
    main()
