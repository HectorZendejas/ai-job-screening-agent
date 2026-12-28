import re

from bs4 import BeautifulSoup

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_EMAIL_IGNORAR = ("noreply", "no-reply", "donotreply", "example.", "privacy", "legal@",
                  "accommodation", "accessibility", "security@", "abuse@", "support@",
                  "linkedin.com", "remotive", "remoteok", "greenhouse", "lever.co")
_CONTEXTO_CANDIDATURA = re.compile(
    r"(send|e-?mail|apply|submit|forward|envie|enviar|mande|currículo|curriculo|cv|resume|résumé)",
    re.I,
)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) candidaturas-auto/1.0"}


def html_para_texto(html: str) -> str:
    if not html:
        return ""
    texto = BeautifulSoup(html, "html.parser").get_text("\n")
    return re.sub(r"\n\s*\n+", "\n\n", texto).strip()


def extrair_email_candidatura(texto: str) -> str:
    """Devolve um e-mail de candidatura citado na descrição (ex.: 'send your CV to x@y.com')."""
    for m in _EMAIL_RE.finditer(texto or ""):
        email = m.group(0).rstrip(".").lower()
        if any(p in email for p in _EMAIL_IGNORAR):
            continue
        contexto = texto[max(0, m.start() - 150): m.start()]
        if _CONTEXTO_CANDIDATURA.search(contexto):
            return email
    return ""


def contem_termo(texto: str, termos) -> str:
    """Retorna o primeiro termo encontrado como palavra inteira (sem diferenciar maiúsculas)."""
    t = (texto or "").lower()
    for termo in termos:
        if re.search(r"(?<![\w])" + re.escape(str(termo).lower()) + r"(?![\w])", t):
            return termo
    return ""
