"""Exporta as planilhas de analises/planilhas/ para o site, em JSON.

Entradas: analises/planilhas/*.xlsx da lista ANALISES abaixo (geradas pelos scripts de
analises/scripts/).

Saídas (versionadas, porque o Actions não tem LibreOffice para recalcular):
- site/public/dados-analises/<slug>.json: LEIA-ME em linhas, e cada aba com as linhas
  como valores calculados; abas de até LIMITE_FORMATO linhas levam também o formato
  numérico de cada célula (porcentagem, casas decimais), lido da própria planilha.
- site/public/dados-analises/index.json: lista das análises com título, resumo e origem.

Regras:
- Cada planilha é recalculada numa cópia temporária pelo LibreOffice (recalc.py da skill
  xlsx, o mesmo de 04_recalcular_e_conferir.py) antes de ler os valores; a planilha do
  repositório não muda. Erro de fórmula para o script.
- Linhas e colunas vazias no fim de cada aba são cortadas.
- Nenhum número é digitado aqui: o JSON leva os valores da planilha e a origem (SHA-256
  da planilha e do script).

Uso: ~/.venvs/hsk/bin/python site/scripts/01_exportar_analises.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE.parent / "analises" / "scripts"))
import comum  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

comum.LOGS = SITE / "logs"
RAIZ = comum.RAIZ
PLANILHAS = RAIZ / "analises" / "planilhas"
SAIDA = SITE / "public" / "dados-analises"
LIMITE_FORMATO = 400
RECALC = os.environ.get("HSK_RECALC", str(
    Path.home() / "Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/"
    "98fba75e-80ae-4700-98af-44ae01faa9cb/c7544b68-2998-4021-b897-aa7467dbd4eb/skills/xlsx/scripts/recalc.py"))
SOFFICE_DIR = "/Applications/LibreOffice.app/Contents/MacOS"

# slug, arquivo, título no site, abas que ficam fora (específicas da apresentação de 2026)
ANALISES = [
    ("tipos-de-caracteres", "hsk_dados_consolidados.xlsx", "Frequência de caracteres por tipo", ["Vocabulário", "Verificação"]),
    ("radicais-por-nivel", "radicais_por_nivel.xlsx", "Componentes semânticos mais comuns", []),
    ("silabas-e-familias", "silabas_e_familias.xlsx", "Frequência de palavras por número de sílabas", []),
    ("conexoes", "conexoes_hsk1a6.xlsx", "Caracteres que mais formam palavras", []),
    ("grade-fonetica", "grade_fonetica.xlsx", "Grades de fonético × semântico", []),
    ("colunas-radicais", "colunas_radicais.xlsx", "Mesmo fonético, radicais diferentes", []),
    ("radicais-consistencia", "radicais_consistencia.xlsx", "Preservação de sentido nos componentes semânticos", []),
    ("fonetico-regularidade", "fonetico_regularidade.xlsx", "Preservação de som nos componentes fonéticos", []),
    ("tons", "tons.xlsx", "Pares de tons", []),
    ("radicais-familias", "radicais_familias.xlsx", "Famílias de radical", []),
    ("afixos", "afixos.xlsx", "Afixos: 家, 可, 反, 非, 有", []),
    ("roteiro-niveis", "roteiro_niveis.xlsx", "Caracteres difíceis no roteiro da apresentação", []),
]


def recalcular(origem: Path, pasta: Path, log) -> Path:
    copia = pasta / origem.name
    shutil.copyfile(origem, copia)
    env = {**os.environ, "PATH": SOFFICE_DIR + os.pathsep + os.environ.get("PATH", "")}
    r = subprocess.run([sys.executable, RECALC, str(copia), "300"], capture_output=True, text=True, env=env)
    try:
        res = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise SystemExit(f"ERRO: recalc.py não devolveu JSON para {origem.name}:\n{r.stdout}\n{r.stderr}")
    log.linha(f"         recálculo: {res.get('status')} · fórmulas {res.get('total_formulas')} · erros {res.get('total_errors')}")
    if res.get("status") != "success":
        raise SystemExit(f"ERRO: fórmulas com erro em {origem.name}: {json.dumps(res, ensure_ascii=False)[:500]}")
    return copia


def valor(v):
    if isinstance(v, float) and v.is_integer() and abs(v) < 1e15:
        return int(v)
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, datetime):
        return v.date().isoformat()
    return v


def formato(fmt: str | None) -> str | None:
    """Reduz o formato numérico do Excel a 'pct:N' ou 'dec:N' (N casas); None para o geral."""
    if not fmt or fmt == "General":
        return None
    base = fmt.split(";")[0]
    casas = sum(ch in "0#" for ch in base.split(".")[1]) if "." in base else 0
    return f"pct:{casas}" if "%" in base else f"dec:{casas}"


def exportar_aba(ws_val, ws_fmt) -> dict:
    linhas = [[valor(c) for c in row] for row in ws_val.iter_rows(values_only=True)]
    while linhas and all(c in (None, "") for c in linhas[-1]):
        linhas.pop()
    largura = max((max((i + 1 for i, c in enumerate(l) if c not in (None, "")), default=0) for l in linhas), default=0)
    linhas = [l[:largura] + [None] * (largura - len(l[:largura])) for l in linhas]
    aba = {"nome": ws_val.title, "linhas": linhas}
    if len(linhas) <= LIMITE_FORMATO:
        fmts = []
        for row in ws_fmt.iter_rows(max_row=len(linhas), max_col=largura):
            fmts.append([formato(c.number_format) if isinstance(c.value, (int, float)) or str(c.value or "").startswith("=") else None
                         for c in row])
        if any(f for r in fmts for f in r):
            aba["formatos"] = fmts
    return aba


def main():
    log = comum.Log(__file__)
    SAIDA.mkdir(parents=True, exist_ok=True)
    script_sha = comum.sha256(Path(__file__))
    gerado_em = datetime.now().isoformat(timespec="seconds")
    indice = []
    with tempfile.TemporaryDirectory() as tmp:
        for slug, arquivo, titulo, fora in ANALISES:
            origem = PLANILHAS / arquivo
            log.entrada(origem)
            copia = recalcular(origem, Path(tmp), log)
            wb_val = load_workbook(copia, data_only=True)
            wb_fmt = load_workbook(origem)
            leia = []
            abas = []
            for ws in wb_val.worksheets:
                if ws.title == "LEIA-ME":
                    leia = [str(r[0]) if r and r[0] is not None else "" for r in ws.iter_rows(values_only=True)]
                    while leia and not leia[-1]:
                        leia.pop()
                elif ws.title not in fora:
                    abas.append(exportar_aba(ws, wb_fmt[ws.title]))
            resumo = next((l for l in leia if l), "")
            dado = {
                "slug": slug, "titulo": titulo, "resumo": resumo, "leia_me": leia, "abas": abas,
                "origem": {"planilha": str(origem.relative_to(RAIZ)), "planilha_sha256": comum.sha256(origem),
                           "script": str(Path(__file__).resolve().relative_to(RAIZ)), "script_sha256": script_sha,
                           "gerado_em": gerado_em},
            }
            destino = SAIDA / f"{slug}.json"
            destino.write_text(json.dumps(dado, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            log.saida(destino)
            log.linha(f"         {len(abas)} abas: " + ", ".join(f"{a['nome']} ({len(a['linhas'])})" for a in abas))
            indice.append({"slug": slug, "titulo": titulo, "resumo": resumo, "planilha": dado["origem"]["planilha"],
                           "abas": [{"nome": a["nome"], "linhas": len(a["linhas"])} for a in abas]})
    destino = SAIDA / "index.json"
    destino.write_text(json.dumps({"analises": indice, "origem": {"script_sha256": script_sha, "gerado_em": gerado_em}},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
    log.saida(destino)
    log.fechar()


if __name__ == "__main__":
    main()
