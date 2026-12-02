"""Lê os Releases dos baralhos e prepara a mídia do site.

Entradas: Releases `baralhos-*` de github.com/eusouopeu/estudos-china-mandarim, publicados por
flashcards/scripts/04_release.py (lidos com o `gh`; no Actions, com o GITHUB_TOKEN do job).

Saídas (fora do git, refeitas a cada build):
- site/public/dados/releases.json: levas publicadas, da mais recente para a mais antiga, com
  os arquivos anexados (nome, tamanho, link de download). Lido pela página /baixar/.
- site/public/midia/: imagens e áudios do zip de mídia do Release mais recente. Se
  public/midia já é o atalho local para flashcards/midia (02_exportar_baralhos.py), fica
  como está, a menos que se passe --forcar.

Uso: python3 site/scripts/03_baixar_release.py [--forcar]
"""
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE.parent / "analises" / "scripts"))
import comum  # noqa: E402

comum.LOGS = SITE / "logs"
RAIZ = comum.RAIZ
REPO = "eusouopeu/estudos-china-mandarim"
DADOS = SITE / "public" / "dados"
MIDIA_SITE = SITE / "public" / "midia"


def gh_json(*args: str):
    r = subprocess.run(["gh", *args, "-R", REPO], check=True, text=True, capture_output=True)
    return json.loads(r.stdout)


def main():
    forcar = "--forcar" in sys.argv
    log = comum.Log(__file__)
    DADOS.mkdir(parents=True, exist_ok=True)

    lista = gh_json("release", "list", "--limit", "100", "--json", "tagName,isLatest,publishedAt")
    levas = []
    for r in lista:
        if not r["tagName"].startswith("baralhos-"):
            continue
        info = gh_json("release", "view", r["tagName"], "--json", "tagName,name,publishedAt,url,assets")
        levas.append({
            "tag": info["tagName"], "nome": info["name"], "publicado_em": info["publishedAt"], "url": info["url"],
            "arquivos": [{"nome": a["name"], "bytes": a["size"], "url": a["url"]} for a in info["assets"]],
        })
        log.linha(f"RELEASE  {info['tagName']}  {len(info['assets'])} arquivos  {info['publishedAt']}")
    levas.sort(key=lambda x: x["publicado_em"], reverse=True)

    destino = DADOS / "releases.json"
    destino.write_text(json.dumps({"repo": REPO, "levas": levas}, ensure_ascii=False, indent=1), encoding="utf-8")
    log.saida(destino)

    if not levas:
        log.linha("Nenhum Release de baralhos: site sem mídia")
    elif MIDIA_SITE.is_symlink() and not forcar:
        log.linha(f"MÍDIA    public/midia é atalho local para {MIDIA_SITE.resolve()}: mantido")
    else:
        atual = levas[0]
        zipm = next((a["nome"] for a in atual["arquivos"] if a["nome"].startswith("xuezhongwen-midia-")), None)
        if not zipm:
            raise SystemExit(f"ERRO: {atual['tag']} não tem zip de mídia")
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["gh", "release", "download", atual["tag"], "-R", REPO, "--pattern", zipm, "--dir", tmp],
                           check=True)
            arquivo = Path(tmp) / zipm
            log.linha(f"BAIXADO  {atual['tag']}/{zipm}  sha256={comum.sha256(arquivo)}")
            if MIDIA_SITE.is_symlink():
                MIDIA_SITE.unlink()
            elif MIDIA_SITE.exists():
                shutil.rmtree(MIDIA_SITE)
            MIDIA_SITE.mkdir(parents=True)
            with zipfile.ZipFile(arquivo) as z:
                for nome in z.namelist():
                    if "/" in nome or nome.startswith("."):
                        raise SystemExit(f"ERRO: caminho inesperado no zip: {nome}")
                z.extractall(MIDIA_SITE)
                log.linha(f"MÍDIA    {len(z.namelist())} arquivos em site/public/midia")
    log.fechar()


if __name__ == "__main__":
    main()
