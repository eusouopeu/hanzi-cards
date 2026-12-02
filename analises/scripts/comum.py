"""Funções comuns aos scripts de análise: caminhos, log e checksums.

Cada script abre um log em analises/logs/ com data, hora, versões, entradas (com
SHA-256) e saídas, para que qualquer número possa ser rastreado até a fonte.
"""
import hashlib
import json
import platform
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]  # raiz do hub
SCRIPTS = RAIZ / "analises" / "scripts"
LOGS = RAIZ / "analises" / "logs"
BRUTOS = RAIZ / "_dados" / "brutos"
PLANILHAS = RAIZ / "analises" / "planilhas"
MANIFESTO = BRUTOS / "MANIFESTO.json"


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 16), b""):
            h.update(bloco)
    return h.hexdigest()


def ler_manifesto() -> dict:
    if MANIFESTO.exists():
        return json.loads(MANIFESTO.read_text(encoding="utf-8"))
    return {}


def conferir_brutos(ids: list[str]) -> dict:
    """Confere o SHA-256 de cada arquivo bruto contra o manifesto.

    Para o script com erro se algum arquivo faltar ou tiver mudado: os
    números só valem se a entrada for exatamente a registrada.
    """
    man = ler_manifesto()
    out = {}
    for i in ids:
        if i not in man:
            sys.exit(f"ERRO: fonte '{i}' não está no manifesto. Rode 01_baixar_fontes.py.")
        arq = BRUTOS / man[i]["arquivo"]
        if not arq.exists():
            sys.exit(f"ERRO: {arq.name} não existe. Rode 01_baixar_fontes.py.")
        atual = sha256(arq)
        if atual != man[i]["sha256"]:
            sys.exit(f"ERRO: {arq.name} mudou desde o download (SHA-256 diferente). "
                     "Não use os dados até descobrir o motivo.")
        out[i] = arq
    return out


class Log:
    """Escreve na tela e em analises/logs/AAAA-MM-DD_HHMMSS_<script>.log ao mesmo tempo."""

    def __init__(self, script: str):
        LOGS.mkdir(exist_ok=True)
        agora = datetime.now()
        self.caminho = LOGS / f"{agora:%Y-%m-%d_%H%M%S}_{Path(script).stem}.log"
        self.f = open(self.caminho, "w", encoding="utf-8")
        self.linha(f"Script: {Path(script).resolve().relative_to(RAIZ)}")
        self.linha(f"SHA-256 do script: {sha256(Path(script))}")
        self.linha(f"Início: {agora:%Y-%m-%d %H:%M:%S}")
        self.linha(f"Python {platform.python_version()} · {platform.platform()}")
        self.linha(f"Argumentos: {sys.argv[1:]}")
        self.linha("")

    def linha(self, texto: str = ""):
        print(texto)
        self.f.write(texto + "\n")
        self.f.flush()

    def entrada(self, caminho: Path):
        self.linha(f"ENTRADA  {caminho.relative_to(RAIZ)}  sha256={sha256(caminho)}")

    def saida(self, caminho: Path):
        self.linha(f"SAÍDA    {caminho.relative_to(RAIZ)}  sha256={sha256(caminho)}")

    def fechar(self):
        self.linha("")
        self.linha(f"Fim: {datetime.now():%Y-%m-%d %H:%M:%S}")
        self.f.close()
