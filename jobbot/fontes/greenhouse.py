"""Greenhouse Job Board API pública: boards-api.greenhouse.io/v1/boards/<token>/jobs."""
import html
import logging

import requests

from ..modelos import Vaga
from ..util import HEADERS, extrair_email_candidatura, html_para_texto

log = logging.getLogger(__name__)
URL = "https://boards-api.greenhouse.io/v1/boards/{token}/jobs"


def coletar(conf: dict, cfg: dict) -> list[Vaga]:
    vagas = []
    for token in conf.get("empresas", []):
        r = requests.get(URL.format(token=token), params={"content": "true"},
                         headers=HEADERS, timeout=30)
        if r.status_code == 404:
            log.warning("greenhouse: empresa '%s' não encontrada (confira o token)", token)
            continue
        r.raise_for_status()
        for j in r.json().get("jobs", []):
            desc = html_para_texto(html.unescape(j.get("content", "")))
            vagas.append(Vaga(
                id=f"greenhouse:{token}:{j['id']}",
                fonte="greenhouse",
                titulo=j.get("title", ""),
                empresa=j.get("company_name") or token,
                local=(j.get("location") or {}).get("name", ""),
                url=j.get("absolute_url", ""),
                apply_url=j.get("absolute_url", ""),
                descricao=desc,
                email_contato=extrair_email_candidatura(desc),
                publicada=j.get("updated_at", ""),
            ))
    return vagas
