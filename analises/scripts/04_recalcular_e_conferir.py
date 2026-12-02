"""Recalcula as fórmulas da planilha com o LibreOffice e registra a conferência no log.

O openpyxl grava as fórmulas sem valores; este passo calcula tudo (em cópia,
pelo recalc.py da skill xlsx), confere que não há erro de fórmula e copia
para o log o resultado da aba Verificação, indicador por indicador.

Requisitos: LibreOffice em /Applications e o recalc.py da skill xlsx do
Claude (caminho em RECALC abaixo; pode ser trocado pela variável de ambiente
HSK_RECALC).

Uso: <python do venv> analises/scripts/04_recalcular_e_conferir.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log  # noqa: E402

from openpyxl import load_workbook  # noqa: E402

PLANILHA = PLANILHAS / "hsk_dados_consolidados.xlsx"
RECALC = os.environ.get("HSK_RECALC", str(
    Path.home() / "Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/"
    "98fba75e-80ae-4700-98af-44ae01faa9cb/c7544b68-2998-4021-b897-aa7467dbd4eb/skills/xlsx/scripts/recalc.py"))
SOFFICE_DIR = "/Applications/LibreOffice.app/Contents/MacOS"


def main():
    log = Log(__file__)
    log.entrada(PLANILHA)
    env = {**os.environ, "PATH": SOFFICE_DIR + os.pathsep + os.environ.get("PATH", "")}
    r = subprocess.run([sys.executable, RECALC, str(PLANILHA), "300"], capture_output=True, text=True, env=env)
    try:
        res = json.loads(r.stdout)
    except json.JSONDecodeError:
        log.linha(f"ERRO     recalc.py não devolveu JSON:\n{r.stdout}\n{r.stderr}")
        log.fechar()
        sys.exit(1)
    log.linha(f"Recálculo: {res.get('status')} · fórmulas {res.get('total_formulas')} · erros {res.get('total_errors')}")
    if res.get("status") != "success":
        log.linha(json.dumps(res, ensure_ascii=False, indent=1))
        log.fechar()
        sys.exit(1)

    ws = load_workbook(PLANILHA, data_only=True)["Verificação"]
    ok = dif = 0
    log.linha("")
    log.linha("Conferência com a pesquisa (aba Verificação):")
    for linha in ws.iter_rows(min_row=2, values_only=True):
        nome, _, pub, calc, _, sit = linha[:6]
        if sit not in ("OK", "DIFERENTE"):
            continue
        ok += sit == "OK"
        dif += sit == "DIFERENTE"
        log.linha(f"  {sit:<9} {nome}: publicado {pub} · planilha {calc}")
    log.linha(f"Total: {ok} OK · {dif} diferentes (motivo de cada um na coluna Observação)")
    log.saida(PLANILHA)
    log.fechar()


if __name__ == "__main__":
    main()
