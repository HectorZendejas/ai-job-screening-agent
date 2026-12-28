"""Lê os e-mails de 'Alertas de vaga' do LinkedIn no Gmail via IMAP.

Nada é enviado ao LinkedIn: só lemos o seu e-mail. As vagas viram itens da
lista manual no relatório (candidatura automática no LinkedIn viola os termos
de uso e pode bloquear sua conta).
"""
import email
import imaplib
import os
import re
from datetime import date, timedelta
from email.header import decode_header, make_header

from bs4 import BeautifulSoup

from ..modelos import Vaga

_JOB_RE = re.compile(r"linkedin\.com/(?:comm/)?jobs/view/(\d+)")


def _html_do_email(msg) -> str:
    for parte in msg.walk():
        if parte.get_content_type() == "text/html":
            return parte.get_payload(decode=True).decode(parte.get_content_charset() or "utf-8", "replace")
    return ""


def coletar(conf: dict, cfg: dict) -> list[Vaga]:
    usuario, senha = os.getenv("GMAIL_ADDRESS"), os.getenv("GMAIL_APP_PASSWORD")
    if not usuario or not senha:
        raise RuntimeError("GMAIL_ADDRESS/GMAIL_APP_PASSWORD não configurados no .env")

    desde = (date.today() - timedelta(days=conf.get("dias", 3))).strftime("%d-%b-%Y")
    vagas: dict[str, Vaga] = {}
    with imaplib.IMAP4_SSL("imap.gmail.com") as M:
        M.login(usuario, senha)
        M.select("INBOX", readonly=True)
        _, dados = M.search(None, f'(FROM "jobalerts-noreply@linkedin.com" SINCE {desde})')
        for num in dados[0].split():
            _, partes = M.fetch(num, "(RFC822)")
            msg = email.message_from_bytes(partes[0][1])
            assunto = str(make_header(decode_header(msg.get("Subject", ""))))
            soup = BeautifulSoup(_html_do_email(msg), "html.parser")
            for a in soup.find_all("a", href=True):
                m = _JOB_RE.search(a["href"])
                texto = " ".join(a.get_text(" ").split())
                if not m or not texto:
                    continue
                jid = m.group(1)
                linhas = [l.strip() for l in a.get_text("\n").split("\n") if l.strip()]
                atual = vagas.get(f"linkedin:{jid}")
                if atual and len(atual.titulo) >= len(linhas[0]):
                    continue
                vagas[f"linkedin:{jid}"] = Vaga(
                    id=f"linkedin:{jid}",
                    fonte="linkedin",
                    titulo=linhas[0],
                    empresa=linhas[1] if len(linhas) > 1 else "",
                    local=linhas[2] if len(linhas) > 2 else "",
                    url=f"https://www.linkedin.com/jobs/view/{jid}/",
                    apply_url=f"https://www.linkedin.com/jobs/view/{jid}/",
                    descricao=f"(Vaga vinda de alerta do LinkedIn: '{assunto}'. Descrição completa só no site.)",
                )
    return list(vagas.values())
