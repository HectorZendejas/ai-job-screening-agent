"""Vagas publicadas como issues em repositórios de comunidades brasileiras no GitHub
(frontendbr/vagas, backend-br/vagas...). Recrutadores costumam pedir o currículo por e-mail
no corpo do anúncio: quando houver, o endereço aparece no relatório.

Títulos seguem o padrão "[Local] Cargo na Empresa".
"""
import logging
import re
from datetime import datetime, timedelta, timezone

import requests

from ..modelos import Vaga
from ..util import HEADERS, extrair_email_candidatura

log = logging.getLogger(__name__)
URL = "https://api.github.com/repos/{repo}/issues"
_LOCAL_RE = re.compile(r"^\s*\[([^\]]+)\]\s*")
_EMPRESA_RE = re.compile(r"\s(?:na|no|@|at)\s+(.+)$", re.I)


def coletar(conf: dict, cfg: dict) -> list[Vaga]:
    desde = datetime.now(timezone.utc) - timedelta(days=conf.get("dias", 30))
    vagas = []
    for repo in conf.get("repositorios", []):
        r = requests.get(URL.format(repo=repo), timeout=30,
                         params={"state": "open", "per_page": 100, "sort": "created"},
                         headers={**HEADERS, "Accept": "application/vnd.github+json"})
        if r.status_code == 404:
            log.warning("github_vagas: repositório '%s' não encontrado", repo)
            continue
        r.raise_for_status()
        for i in r.json():
            if "pull_request" in i:
                continue
            criada = datetime.fromisoformat(i["created_at"].replace("Z", "+00:00"))
            if criada < desde:
                continue
            titulo = i.get("title", "").strip()
            local = ""
            m = _LOCAL_RE.match(titulo)
            if m:
                local, titulo = m.group(1).strip(), titulo[m.end():].strip()
            empresa = ""
            m = _EMPRESA_RE.search(titulo)
            if m:
                empresa, titulo = m.group(1).strip(), titulo[:m.start()].strip()
            corpo = i.get("body") or ""
            vagas.append(Vaga(
                id=f"github:{repo}:{i['number']}",
                fonte="github",
                titulo=titulo,
                empresa=empresa or repo,
                local=local,
                url=i.get("html_url", ""),
                apply_url=i.get("html_url", ""),
                descricao=corpo,
                email_contato=extrair_email_candidatura(corpo),
                publicada=i.get("created_at", ""),
            ))
    return vagas
