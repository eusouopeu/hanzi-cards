"""Baixa as fontes brutas para _dados/brutos/ e registra cada uma no MANIFESTO.json.

Regras para não corromper nem perder dados:
- Nunca sobrescreve um arquivo bruto. Se ele já existe, só confere o SHA-256
  contra o manifesto e acusa qualquer diferença.
- Depois do download, o arquivo fica somente leitura (chmod 444).
- Para buscar uma versão nova de uma fonte, renomeie o arquivo antigo à mão
  (ex.: dictionary_2026-11-30.txt) e tire a entrada do manifesto; assim as
  duas versões ficam guardadas.

Uso: python3 analises/scripts/01_baixar_fontes.py
"""
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import BRUTOS, MANIFESTO, Log, ler_manifesto, sha256  # noqa: E402

FONTES = [
    {"id": "makemeahanzi", "arquivo": "makemeahanzi_dictionary.txt",
     "url": "https://raw.githubusercontent.com/skishore/makemeahanzi/master/dictionary.txt",
     "descricao": "Make Me a Hanzi: etimologia (象形/会意/形声), radical de significado e de som, "
                  "decomposição e pinyin de cada caractere. Uma linha JSON por caractere.",
     "licenca": "LGPL / Arphic Public License (ver repositório)"},
    *[{"id": f"hsk{n}", "arquivo": f"hsk20_nivel{n}.json",
       "url": f"https://raw.githubusercontent.com/clem109/hsk-vocabulary/master/hsk-vocab-json/hsk-level-{n}.json",
       "descricao": f"Lista de palavras do HSK 2.0, nível {n} (clem109/hsk-vocabulary).",
       "licenca": "MIT (ver repositório)"} for n in range(1, 7)],
    {"id": "tygf1", "arquivo": "tongyong_guifan_nivel1.txt",
     "url": "https://raw.githubusercontent.com/shengdoushi/common-standard-chinese-characters-table/master/level-1.txt",
     "descricao": "通用规范汉字表, nível 1 (3.500 caracteres comuns), um caractere por linha.",
     "licenca": "Tabela oficial (2013); repositório sem licença declarada"},
    {"id": "mmh_graphics", "arquivo": "makemeahanzi_graphics.txt",
     "url": "https://raw.githubusercontent.com/skishore/makemeahanzi/master/graphics.txt",
     "descricao": "Make Me a Hanzi: traços de cada caractere (um path SVG por traço). "
                  "Número de traços = tamanho da lista strokes. Uma linha JSON por caractere.",
     "licenca": "LGPL / Arphic Public License (ver repositório)"},
    {"id": "drkameleon", "arquivo": "complete_hsk_vocabulary.json",
     "url": "https://raw.githubusercontent.com/drkameleon/complete-hsk-vocabulary/main/complete.json",
     "descricao": "Lista completa HSK 2.0 e 3.0 (drkameleon). Usada na contagem de radicais "
                  "por nível de 30 de novembro de 2026.",
     "licenca": "MIT (ver repositório)"},
]

UA = "hsk-analise/1.0 (uso educacional)"


def main():
    log = Log(__file__)
    BRUTOS.mkdir(parents=True, exist_ok=True)
    man = ler_manifesto()
    problemas = 0
    for f in FONTES:
        arq = BRUTOS / f["arquivo"]
        if arq.exists():
            atual = sha256(arq)
            reg = man.get(f["id"])
            if reg is None:
                log.linha(f"AVISO    {arq.name} existe mas não está no manifesto; registrando como está.")
                man[f["id"]] = {**f, "sha256": atual, "baixado_em": "desconhecido",
                                "bytes": arq.stat().st_size}
            elif reg["sha256"] != atual:
                log.linha(f"ERRO     {arq.name}: SHA-256 mudou ({reg['sha256'][:12]} → {atual[:12]}). Nada foi alterado.")
                problemas += 1
            else:
                log.linha(f"OK       {arq.name} confere com o manifesto ({atual[:12]}…)")
            continue
        tmp = arq.with_suffix(arq.suffix + ".part")
        r = subprocess.run(["curl", "-sfL", "--max-time", "120", "-A", UA, "-o", str(tmp), f["url"]])
        if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size == 0:
            log.linha(f"ERRO     falha ao baixar {f['url']} (curl {r.returncode})")
            tmp.unlink(missing_ok=True)
            problemas += 1
            continue
        tmp.rename(arq)
        os.chmod(arq, 0o444)
        man[f["id"]] = {**f, "sha256": sha256(arq), "baixado_em": date.today().isoformat(),
                        "bytes": arq.stat().st_size}
        log.linha(f"BAIXADO  {arq.name}  {arq.stat().st_size} bytes  sha256={man[f['id']]['sha256']}")
    if MANIFESTO.exists():
        os.chmod(MANIFESTO, 0o644)
    MANIFESTO.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    os.chmod(MANIFESTO, 0o444)
    log.saida(MANIFESTO)
    log.linha(f"Problemas: {problemas}")
    log.fechar()
    sys.exit(1 if problemas else 0)


if __name__ == "__main__":
    main()
