"""Lever Postings API pública: api.lever.co/v0/postings/<empresa>?mode=json."""
import logging
from datetime import datetime, timezone

import requests

from ..modelos import Vaga
from ..util import HEADERS, extrair_email_candidatura

log = logging.getLogger(__name__)
URL = "https://api.lever.co/v0/postings/{empresa}"


def coletar(conf: dict, cfg: dict) -> list[Vaga]:
    vagas = []
    for empresa in conf.get("empresas", []):
        r = requests.get(URL.format(empresa=empresa), params={"mode": "json"},
                         headers=HEADERS, timeout=30)
        if r.status_code == 404:
            log.warning("lever: empresa '%s' não encontrada (confira o nome)", empresa)
            continue
        r.raise_for_status()
        for j in r.json():
            cats = j.get("categories") or {}
            local = cats.get("location", "")
            if j.get("workplaceType") == "remote" and "remote" not in local.lower():
                local = f"Remote - {local}" if local else "Remote"
            desc = "\n\n".join(filter(None, [
                j.get("descriptionPlain", ""),
                *(f"{l.get('text', '')}\n{l.get('content', '')}" for l in j.get("lists", [])),
                j.get("additionalPlain", ""),
            ]))
            criado = j.get("createdAt")
            vagas.append(Vaga(
                id=f"lever:{empresa}:{j['id']}",
                fonte="lever",
                titulo=j.get("text", ""),
                empresa=empresa,
                local=local,
                url=j.get("hostedUrl", ""),
                apply_url=j.get("applyUrl") or (j.get("hostedUrl", "") + "/apply"),
                descricao=desc,
                email_contato=extrair_email_candidatura(desc),
                publicada=datetime.fromtimestamp(criado / 1000, timezone.utc).isoformat() if criado else "",
            ))
    return vagas
