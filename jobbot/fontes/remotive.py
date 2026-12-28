"""Remotive — API pública de vagas remotas (https://remotive.com/api/remote-jobs)."""
import requests

from ..modelos import Vaga
from ..util import HEADERS, extrair_email_candidatura, html_para_texto

URL = "https://remotive.com/api/remote-jobs"


def coletar(conf: dict, cfg: dict) -> list[Vaga]:
    vagas = {}
    for cat in conf.get("categorias", ["software-dev"]):
        r = requests.get(URL, params={"category": cat}, headers=HEADERS, timeout=30)
        r.raise_for_status()
        for j in r.json().get("jobs", []):
            desc = html_para_texto(j.get("description", ""))
            vid = f"remotive:{j['id']}"
            vagas[vid] = Vaga(
                id=vid,
                fonte="remotive",
                titulo=j.get("title", ""),
                empresa=j.get("company_name", ""),
                local=j.get("candidate_required_location", ""),
                url=j.get("url", ""),
                apply_url=j.get("url", ""),
                descricao=desc,
                email_contato=extrair_email_candidatura(desc),
                publicada=j.get("publication_date", ""),
            )
    return list(vagas.values())
