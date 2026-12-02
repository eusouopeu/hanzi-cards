"""Caminhos e utilidades comuns aos scripts de flashcards.

Reaproveita analises/scripts/comum.py (checksums, manifesto, Log) e redireciona
os logs para flashcards/logs/.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analises" / "scripts"))
import comum  # noqa: E402

RAIZ = comum.RAIZ
FC = RAIZ / "flashcards"
CURADORIA = FC / "curadoria"
CSV = FC / "csv"
MIDIA = FC / "midia"
FONTES_MIDIA = MIDIA / "_fontes"
APKG = FC / "apkg"
DERIVADOS = RAIZ / "_dados" / "derivados" / "flashcards"
comum.LOGS = FC / "logs"

sha256 = comum.sha256
conferir_brutos = comum.conferir_brutos
Log = comum.Log

# Níveis HSK 2.0 incluídos no baralho; cada leva acrescenta um.
NIVEIS = {"1", "2", "3", "4", "5", "6"}
PACOTE = "学中文_HSK1-6.apkg"


def pacote_nivel(nivel: str) -> str:
    """Pacote de um nível só: "3" -> "学中文_HSK3.apkg"."""
    return f"学中文_HSK{nivel}.apkg"

def sem_cloze(texto: str) -> str:
    """Tira a marcação de lacuna do Anki: "我{{c1::是}}学生" -> "我是学生"."""
    return re.sub(r"\{\{c\d+::(.*?)(::[^}]*)?\}\}", r"\1", texto)


IDC = set("⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻")

TONS = {
    "ā": 1, "á": 2, "ǎ": 3, "à": 4, "ē": 1, "é": 2, "ě": 3, "è": 4,
    "ī": 1, "í": 2, "ǐ": 3, "ì": 4, "ō": 1, "ó": 2, "ǒ": 3, "ò": 4,
    "ū": 1, "ú": 2, "ǔ": 3, "ù": 4, "ǖ": 1, "ǘ": 2, "ǚ": 3, "ǜ": 4,
}


def tom_da_silaba(s: str) -> int:
    """Tom de uma sílaba em pinyin com acento; 0 = neutro."""
    for c in s:
        if c in TONS:
            return TONS[c]
    return 0


def faixa_freq(posicao: int) -> str:
    """Faixa de 10 posições com quatro dígitos: 1 -> '0001-0010'."""
    ini = (posicao - 1) // 10 * 10 + 1
    return f"{ini:04d}-{ini + 9:04d}"


def ler_tsv(caminho: Path) -> list[dict]:
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    linhas = [l for l in linhas if l and not l.startswith("#")]
    cab = linhas[0].split("\t")
    # Editores apagam tabulações no fim da linha: coluna final vazia vira "".
    return [dict(zip(cab, l.split("\t") + [""] * (len(cab) - len(l.split("\t"))))) for l in linhas[1:]]


def escrever_tsv(caminho: Path, cab: list[str], linhas: list[dict], comentario: str = ""):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        for c in comentario.strip().splitlines():
            f.write(f"# {c}\n")
        f.write("\t".join(cab) + "\n")
        for l in linhas:
            f.write("\t".join(str(l.get(k, "")).replace("\t", " ").replace("\n", "<br>") for k in cab) + "\n")
