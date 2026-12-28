"""Gera saida/relatorio.html (para revisar) e saida/vagas.csv (planilha de acompanhamento)."""
import csv
import html
from datetime import datetime
from pathlib import Path

COLUNAS_CSV = ["status", "score", "titulo", "empresa", "local", "fonte",
               "detalhe", "url", "email_contato", "motivos"]

SECOES = [
    ("pronta", "Aprovadas pela IA: carta pronta para você se candidatar"),
    ("erro", "Erros (serão tentadas de novo)"),
    ("baixo_score", "Descartadas pela IA"),
]

CSS = """
:root{--bg:#f7f7f5;--card:#fff;--tx:#1d1d1b;--mut:#6b6b66;--bd:#e3e3de;--ac:#2f6fdf}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#1f1f1d;--tx:#ececE8;--mut:#a0a09a;--bd:#33332f;--ac:#7aa7ff}}
body{background:var(--bg);color:var(--tx);font:15px/1.5 system-ui,Segoe UI,sans-serif;margin:0;padding:24px 16px}
main{max-width:980px;margin:auto}h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:32px 0 8px}
.mut{color:var(--mut)}.card{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:12px 14px;margin:8px 0}
.top{display:flex;gap:12px;justify-content:space-between;flex-wrap:wrap}.score{font-weight:600;font-variant-numeric:tabular-nums}
a{color:var(--ac)}details{margin-top:6px}pre{white-space:pre-wrap;font:13px/1.5 ui-monospace,Consolas,monospace;background:var(--bg);padding:10px;border-radius:8px}
"""


def _card(r) -> str:
    e = html.escape
    carta = (f"<details><summary>Carta / mensagem pronta</summary><pre>{e(r['carta'])}</pre></details>"
             if r["carta"] else "")
    return f"""<div class="card"><div class="top">
<div><strong>{e(r['titulo'] or '')}</strong> — {e(r['empresa'] or '')}<br>
<span class="mut">{e(r['local'] or '')} · {e(r['fonte'])}</span></div>
<div class="score">{r['score'] if r['score'] is not None else '–'}/100</div></div>
<div><a href="{e(r['apply_url'] or r['url'] or '#')}" target="_blank">Abrir vaga</a>
{(' · ' + e(r['detalhe'])) if r['detalhe'] else ''}</div>
<div class="mut">{e(r['motivos'] or '')}</div>{carta}</div>"""


def gerar(banco, pasta: Path) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = banco.todas()

    with open(pasta / "vagas.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(COLUNAS_CSV)
        for r in linhas:
            w.writerow([r[c] for c in COLUNAS_CSV])

    partes = [f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>"
              f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
              f"<title>Triagem de vagas</title><style>{CSS}</style></head><body><main>"
              f"<h1>Triagem de vagas</h1><p class='mut'>Atualizado em {datetime.now():%d/%m/%Y %H:%M} · "
              f"{len(linhas)} vagas no banco</p>"]
    for status, titulo in SECOES:
        grupo = sorted((r for r in linhas if r["status"] == status),
                       key=lambda r: -(r["score"] or 0))
        if status == "baixo_score":
            grupo = grupo[:30]
        partes.append(f"<h2>{titulo} ({len(grupo)})</h2>")
        partes.extend(_card(r) for r in grupo)
    partes.append("</main></body></html>")

    destino = pasta / "relatorio.html"
    destino.write_text("\n".join(partes), encoding="utf-8")
    return destino
