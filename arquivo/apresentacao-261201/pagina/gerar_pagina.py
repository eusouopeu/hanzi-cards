"""Gera index.html (página do GitHub Pages, arquivada em arquivo/apresentacao-261201/pagina/) a partir do roteiro .docx.

Cada seção "2.N SLIDE M (x.y) – TÍTULO" vira um bloco com as falas (hanzi,
pinyin e português). As perguntas para a turma entram no fim. Rodar de novo
sempre que o roteiro mudar e fazer commit/push junto.

Uso: <python do venv> arquivo/apresentacao-261201/pagina/gerar_pagina.py
"""
import html
import re
from pathlib import Path

import docx

AQUI = Path(__file__).resolve().parent
ROTEIRO = AQUI.parent / "Roteiro da apresentação - 学中文，难不难.docx"
SAIDA = AQUI / "index.html"
SITE = "https://eusouopeu.github.io/hsk4-oral/"
REPO = "https://github.com/eusouopeu/estudos-china-mandarim"


def titulo_bonito(t):
    t = t.lower()
    t = re.sub(r"\bhsk\b", "HSK", t)
    t = re.sub(r"([?!]\s+)(\w)", lambda m: m.group(1) + m.group(2).upper(), t)
    return t[:1].upper() + t[1:]


def ler():
    secoes, atual = [], None
    for p in docx.Document(ROTEIRO).paragraphs:
        t = p.text.strip()
        m = re.match(r"^2\.\d+ SLIDE (\d+)(?: \(([\d.]+)\))? – (.+)$", t)
        if m:
            atual = {"n": m.group(1), "secao": m.group(2), "titulo": titulo_bonito(m.group(3)), "falas": []}
            secoes.append(atual)
            continue
        if t.startswith("3 PERGUNTAS"):
            atual = {"n": None, "secao": None, "titulo": "Perguntas para a turma", "falas": []}
            secoes.append(atual)
            continue
        if t.startswith("3 ") or t.startswith("4 "):
            atual = None if not t.startswith("3 PERGUNTAS") else atual
        linhas = [x.strip() for x in t.split("\n")]
        if atual is not None and len(linhas) >= 3 and re.search(r"[一-鿿]", linhas[0]):
            atual["falas"].append(linhas[:3])
    return secoes


def main():
    secoes = ler()
    e = html.escape
    blocos = []
    for s in secoes:
        rot = f"Slide {s['n']}" + (f" · {s['secao']}" if s["secao"] else "") if s["n"] else ""
        falas = "\n".join(
            f'<li><p class="hz" lang="zh-CN">{e(h)}</p><p class="py" lang="zh-Latn-pinyin">{e(p)}</p>'
            f'<p class="pt">{e(pt)}</p></li>' for h, p, pt in s["falas"])
        blocos.append(f'<section class="slide"><p class="num">{e(rot)}</p><h2>{e(s["titulo"])}</h2><ol>{falas}</ol></section>')
    total = sum(len(s["falas"]) for s in secoes)
    nslides = sum(1 for s in secoes if s["n"])
    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>学中文，难不难？ · Apresentação de mandarim</title>
<meta name="description" content="Roteiro da apresentação oral em mandarim 学中文，难不难？: {nslides} slides, {total} falas em hanzi, pinyin e português.">
<style>
@font-face {{ font-family: 'Montserrat'; font-weight: 400 800; font-display: swap; src: url('fonts/Montserrat-Variable.woff2') format('woff2'); }}
@font-face {{ font-family: 'Lato'; font-weight: 900; font-display: swap; src: url('fonts/Lato-900.woff2') format('woff2'); }}
:root {{ --paper:#f5f5f8; --card:#fff; --ink:#1e1b26; --caneta:#6d28d9; --caneta-soft:#f0e9fc; --line:#e3e2e8; --sub:#5b6472;
  --hanzi:'PingFang SC','Noto Sans SC','Hiragino Sans GB','Microsoft YaHei',sans-serif; color-scheme: light dark; }}
@media (prefers-color-scheme: dark) {{ :root {{ --paper:#14181c; --card:#1d2226; --ink:#e9eae5; --caneta:#6c8eef; --caneta-soft:#1e2a4a; --line:#33383d; --sub:#98a0a6; }} }}
* {{ box-sizing: border-box; }}
body {{ margin:0; background:var(--paper); color:var(--ink); font-family:'Montserrat',system-ui,sans-serif; font-size:15px; line-height:1.55; }}
.coluna {{ max-width:720px; margin:0 auto; padding:calc(env(safe-area-inset-top) + 32px) 16px 48px; }}
h1 {{ font-family:var(--hanzi); font-weight:900; font-size:2.25rem; margin:0; }}
.sub {{ color:var(--sub); margin:4px 0 20px; }}
.acoes {{ display:flex; flex-wrap:wrap; gap:10px; margin-bottom:12px; }}
.acoes a {{ text-decoration:none; color:inherit; background:var(--card); border:1.5px solid var(--line); border-radius:8px; padding:10px 16px; font-weight:600; }}
.acoes a.primario {{ background:var(--caneta); border-color:var(--caneta); color:#fff; }}
.filtros {{ display:inline-flex; gap:2px; background:var(--card); border:1.5px solid var(--line); border-radius:99px; padding:3px; margin:16px 0 8px; position:sticky; top:8px; z-index:1; }}
.filtros button {{ font:inherit; font-size:13px; border:0; background:none; color:inherit; padding:6px 14px; border-radius:99px; cursor:pointer; }}
.filtros button[aria-pressed="true"] {{ background:var(--caneta-soft); color:var(--caneta); font-weight:700; }}
.slide {{ background:var(--card); border:1.5px solid var(--line); border-radius:12px; padding:18px 20px; margin-top:14px; }}
.num {{ margin:0; font-size:11px; letter-spacing:.8px; text-transform:uppercase; color:var(--caneta); font-weight:700; }}
h2 {{ font-family:'Lato',system-ui,sans-serif; font-weight:900; font-size:1.15rem; margin:2px 0 10px; }}
ol {{ margin:0; padding-left:1.3em; }}
li {{ margin:10px 0; }}
li p {{ margin:0; }}
.hz {{ font-family:var(--hanzi); font-size:1.2rem; }}
.py {{ color:var(--caneta); font-size:.9rem; }}
.pt {{ color:var(--sub); font-style:italic; font-size:.9rem; }}
body.sem-py .py, body.sem-pt .pt {{ display:none; }}
footer {{ color:var(--sub); font-size:12.5px; margin-top:32px; }}
footer a {{ color:var(--caneta); }}
</style>
</head>
<body>
<main class="coluna">
<h1>学中文，难不难？</h1>
<p class="sub">Apresentação oral de mandarim · {nslides} slides · {total} falas</p>
<nav class="acoes">
<a class="primario" href="{SITE}">Praticar as frases</a>
<a href="../{e(ROTEIRO.name)}" download>Baixar o roteiro (.docx)</a>
<a href="{REPO}">Dados e scripts</a>
</nav>
<div class="filtros" role="group" aria-label="Mostrar">
<button type="button" data-classe="sem-py" aria-pressed="true">Pinyin</button>
<button type="button" data-classe="sem-pt" aria-pressed="true">Português</button>
</div>
{chr(10).join(blocos)}
<footer>Gerado do roteiro por <code>arquivo/apresentacao-261201/pagina/gerar_pagina.py</code>. Contagens e fontes em <a href="{REPO}">{REPO.replace('https://', '')}</a>.</footer>
</main>
<script>
document.querySelectorAll('.filtros button').forEach((b) => b.onclick = () => {{
  const on = b.getAttribute('aria-pressed') !== 'true';
  b.setAttribute('aria-pressed', String(on));
  document.body.classList.toggle(b.dataset.classe, !on);
}});
</script>
</body>
</html>
"""
    SAIDA.write_text(pagina, encoding="utf-8")
    print(f"{nslides} slides, {total} falas → {SAIDA.name}")


if __name__ == "__main__":
    main()
