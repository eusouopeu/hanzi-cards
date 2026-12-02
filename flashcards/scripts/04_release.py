"""Publica a leva atual dos baralhos como GitHub Release.

Entradas: flashcards/apkg/<PACOTE> e os pacotes por nível (03_pacote.py), flashcards/midia/ (02_midia.py, sem as
pastas _fontes e _preview) e flashcards/creditos.md.

Saídas:
- flashcards/apkg/学中文_midia_<leva>.zip: imagens e áudios da leva, para o site e para
  quem quiser a mídia solta (fora do git, como o .apkg).
- Release `baralhos-<leva>` em github.com/eusouopeu/hanzi-cards com o .apkg completo,
  um .apkg por nível (`xuezhongwen-hsk<N>.apkg`, que o site mostra como cards), o .zip de mídia e o creditos.md. Se o Release já existe, os arquivos são substituídos
  (mesma leva regerada); uma leva nova cria um Release novo.

O site (site/scripts/03_baixar_release.py) baixa a mídia do Release mais recente no build.

Regras:
- Leva = níveis de comum_fc.NIVEIS ("hsk1-2").
- Nomes dos arquivos no Release em ASCII (`xuezhongwen-...`): o GitHub apaga caracteres
  chineses do nome dos anexos.
- Arquivo anexado que não faz mais parte da leva é removido do Release.
- O zip é determinístico: arquivos em ordem alfabética e data fixa, para que o SHA-256 só
  mude quando a mídia mudar.
- Precisa do `gh` autenticado com permissão de escrita no repositório.

Uso: python3 flashcards/scripts/04_release.py
"""
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from comum_fc import APKG, FC, MIDIA, NIVEIS, PACOTE, Log, pacote_nivel, sha256

REPO = "eusouopeu/hanzi-cards"
DATA_FIXA = (2026, 1, 1, 0, 0, 0)


def leva() -> str:
    n = sorted(int(x) for x in NIVEIS)
    return f"hsk{n[0]}" if len(n) == 1 else f"hsk{n[0]}-{n[-1]}"


def zipar_midia(destino: Path) -> int:
    arquivos = sorted(p for p in MIDIA.iterdir() if p.is_file() and not p.name.startswith((".", "_")))
    with zipfile.ZipFile(destino, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in arquivos:
            info = zipfile.ZipInfo(p.name, date_time=DATA_FIXA)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    return len(arquivos)


def gh(*args: str, capturar: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], check=True, text=True, capture_output=capturar)


def main():
    log = Log(__file__)
    nome_leva = leva()
    tag = f"baralhos-{nome_leva}"
    apkg = APKG / PACOTE
    creditos = FC / "creditos.md"
    por_nivel = {} if len(NIVEIS) == 1 else {
        f"xuezhongwen-hsk{nv}.apkg": APKG / pacote_nivel(nv) for nv in sorted(NIVEIS, key=int)}
    for p in (apkg, creditos, *por_nivel.values()):
        if not p.exists():
            raise SystemExit(f"ERRO: falta {p}")
        log.entrada(p)

    zip_midia = APKG / f"学中文_midia_{nome_leva}.zip"
    n = zipar_midia(zip_midia)
    log.linha(f"Mídia: {n} arquivos em {zip_midia.name}")
    log.saida(zip_midia)

    locais = {f"xuezhongwen-{nome_leva}.apkg": apkg, **por_nivel,
              f"xuezhongwen-midia-{nome_leva}.zip": zip_midia, "creditos.md": creditos}
    pasta = Path(tempfile.mkdtemp())
    ativos = []
    for nome, origem in locais.items():
        shutil.copyfile(origem, pasta / nome)
        ativos.append(pasta / nome)
    existe = subprocess.run(["gh", "release", "view", tag, "-R", REPO], capture_output=True).returncode == 0
    if existe:
        gh("release", "upload", tag, *map(str, ativos), "-R", REPO, "--clobber")
        anexos = json.loads(gh("release", "view", tag, "-R", REPO, "--json", "assets", capturar=True).stdout)["assets"]
        for a in anexos:
            if a["name"] not in locais:
                gh("release", "delete-asset", tag, a["name"], "-R", REPO, "--yes")
                log.linha(f"Removido do Release: {a['name']}")
        log.linha(f"Release {tag} atualizado (arquivos substituídos)")
    else:
        notas = (f"Baralhos 学中文, níveis {', '.join(sorted(NIVEIS))} do HSK 2.0.\n\n"
                 f"- `xuezhongwen-{nome_leva}.apkg`: pacote do Anki com todos os baralhos da leva. Importar de novo atualiza as notas sem "
                 f"perder o histórico.\n"
                 f"- `xuezhongwen-hsk<N>.apkg`: um pacote por nível, para quem não quer os níveis que já domina. Usa os "
                 f"mesmos IDs do pacote completo: importar o completo depois não duplica notas.\n"
                 f"- `xuezhongwen-midia-{nome_leva}.zip`: imagens (WebP) e áudios (MP3) dos cartões.\n"
                 f"- `creditos.md`: autoria e licença de cada imagem.\n\n"
                 f"Gerado por `flashcards/scripts/04_release.py`.")
        gh("release", "create", tag, *map(str, ativos), "-R", REPO, "--title", f"Baralhos 学中文 · {nome_leva.upper()}",
           "--notes", notas, "--latest")
        log.linha(f"Release {tag} criado")

    info = json.loads(gh("release", "view", tag, "-R", REPO, "--json", "url,assets", capturar=True).stdout)
    log.linha(f"URL: {info['url']}")
    for a in info["assets"]:
        log.linha(f"  {a['name']}  {a['size']} bytes")
    for p in ativos:
        log.linha(f"PUBLICADO {p.name}  sha256={sha256(p)}")
    shutil.rmtree(pasta)
    log.fechar()


if __name__ == "__main__":
    main()
