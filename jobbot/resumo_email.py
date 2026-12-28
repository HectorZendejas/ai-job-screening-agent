"""Envia para o seu próprio Gmail um resumo de cada execução.

O e-mail usa HTML simples com estilos inline (o que Gmail e o Mail do iPhone
exibem bem) e leva o relatório completo em anexo.
"""
import html
import logging
import os
import smtplib
import ssl
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

log = logging.getLogger(__name__)

FONTE = {"linkedin": "LinkedIn", "greenhouse": "Greenhouse", "lever": "Lever",
         "remotive": "Remotive", "remoteok": "RemoteOK"}

COR = {"fg": "#16201d", "muted": "#5d6b66", "line": "#dde4e1", "accent": "#0f6e5c",
       "soft": "#eef5f2", "good": "#137a3f", "mid": "#8a5a00", "low": "#a3352c"}


def _e(t) -> str:
    return html.escape(str(t or ""))


def _nota(score) -> str:
    if score is None:
        return ""
    cor = COR["good"] if score >= 80 else COR["mid"] if score >= 65 else COR["low"]
    return (f'<span style="display:inline-block;min-width:34px;text-align:center;font-weight:700;'
            f'color:{cor};border:1px solid {cor};border-radius:6px;padding:2px 6px;font-size:14px">'
            f'{score}</span>')


def _cartao(v, com_carta: bool) -> str:
    url = v["apply_url"] or v["url"] or ""
    meta = " · ".join(filter(None, [FONTE.get(v["fonte"], v["fonte"]), v["local"]]))
    partes = [
        f'<tr><td style="padding:14px 16px;border:1px solid {COR["line"]};border-radius:10px;background:#ffffff">',
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>',
        f'<td style="font-size:16px;font-weight:600;color:{COR["fg"]};line-height:1.35">{_e(v["titulo"])}'
        f'<div style="font-size:14px;font-weight:400;color:{COR["muted"]}">{_e(v["empresa"])}</div></td>',
        f'<td width="50" align="right" valign="top">{_nota(v["score"])}</td></tr></table>',
        f'<div style="font-size:13px;color:{COR["muted"]};margin-top:6px">{_e(meta)}</div>',
    ]
    if v["detalhe"]:
        partes.append(f'<div style="font-size:13px;color:{COR["fg"]};margin-top:6px">{_e(v["detalhe"])}</div>')
    if com_carta and v["carta"]:
        partes.append(
            f'<div style="font-size:12px;color:{COR["muted"]};margin-top:10px;text-transform:uppercase;'
            f'letter-spacing:.04em">Carta pronta para copiar</div>'
            f'<div style="white-space:pre-wrap;font-size:14px;line-height:1.5;color:{COR["fg"]};'
            f'background:{COR["soft"]};border-radius:8px;padding:12px;margin-top:4px">{_e(v["carta"])}</div>')
    if url.startswith("http"):
        rotulo = "Candidatar-se no site" if v["status"] == "pronta" else "Abrir vaga"
        partes.append(
            f'<div style="margin-top:12px"><a href="{_e(url)}" style="display:inline-block;background:{COR["accent"]};'
            f'color:#ffffff;text-decoration:none;font-size:14px;font-weight:600;padding:9px 16px;'
            f'border-radius:8px">{rotulo}</a></div>')
    partes.append('</td></tr><tr><td style="height:10px;line-height:10px">&nbsp;</td></tr>')
    return "".join(partes)


def _secao(titulo: str, explica: str, vagas, com_carta: bool) -> str:
    if not vagas:
        return ""
    corpo = "".join(_cartao(v, com_carta) for v in vagas)
    return (f'<tr><td style="padding:22px 0 4px;font-size:18px;font-weight:700;color:{COR["fg"]}">'
            f'{_e(titulo)} ({len(vagas)})</td></tr>'
            f'<tr><td style="padding:0 0 10px;font-size:13px;color:{COR["muted"]}">{_e(explica)}</td></tr>'
            f'<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{corpo}</table></td></tr>')


def montar(vagas) -> tuple[str, str] | None:
    """Retorna (assunto, html) ou None se não houver nada para contar."""
    por = lambda s: sorted((v for v in vagas if v["status"] == s), key=lambda v: -(v["score"] or 0))
    prontas, erros = por("pronta"), por("erro")
    if not (prontas or erros):
        return None

    hoje = datetime.now().strftime("%d/%m")
    pedacos = []
    if prontas:
        pedacos.append(f"{len(prontas)} vaga{'s' if len(prontas) > 1 else ''} para você")
    if erros:
        pedacos.append(f"{len(erros)} com erro")
    assunto = f"Vagas {hoje}: " + ", ".join(pedacos)

    resumo = " · ".join(pedacos)
    html_ = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light">
</head><body style="margin:0;padding:0;background:#f5f7f6">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f5f7f6">
<tr><td align="center" style="padding:20px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"
 style="max-width:600px;font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif">
<tr><td style="font-size:22px;font-weight:700;color:{COR['fg']}">Vagas de hoje</td></tr>
<tr><td style="font-size:14px;color:{COR['muted']};padding:2px 0 14px">{datetime.now():%d/%m/%Y %H:%M} · {_e(resumo)}</td></tr>
{_secao("Para você se candidatar", "Aprovadas pela IA. A carta já está pronta para copiar.", prontas, True)}
{_secao("Com erro", "Serão tentadas de novo na próxima execução.", erros, False)}
<tr><td style="padding:18px 0 0;font-size:12px;color:{COR['muted']}">
O relatório completo, com as vagas descartadas e o motivo de cada nota, está em anexo.</td></tr>
</table></td></tr></table></body></html>"""
    return assunto, html_


def enviar(vagas, relatorio: Path | None, destino: str = "") -> bool:
    conteudo = montar(vagas)
    if conteudo is None:
        log.info("Resumo por e-mail: nada novo nesta execução")
        return False
    assunto, html_ = conteudo
    usuario, senha = os.getenv("GMAIL_ADDRESS"), os.getenv("GMAIL_APP_PASSWORD")
    if not usuario or not senha:
        log.warning("Resumo por e-mail não enviado: GMAIL_ADDRESS/GMAIL_APP_PASSWORD faltando no .env")
        return False

    msg = EmailMessage()
    msg["From"] = f"Triagem de vagas <{usuario}>"
    msg["To"] = destino or usuario
    msg["Subject"] = assunto
    msg.set_content("Abra este e-mail num app que mostre HTML para ver o resumo das vagas.")
    msg.add_alternative(html_, subtype="html")
    if relatorio and relatorio.exists():
        msg.add_attachment(relatorio.read_bytes(), maintype="text", subtype="html",
                           filename="relatorio-vagas.html")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
        s.login(usuario, senha)
        s.send_message(msg)
    log.info("Resumo enviado para %s: %s", destino or usuario, assunto)
    return True
