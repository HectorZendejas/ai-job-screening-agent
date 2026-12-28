"""RemoteOK — API pública (https://remoteok.com/api). O 1º item é um aviso legal."""
import requests

from ..modelos import Vaga
from ..util import HEADERS, extrair_email_candidatura, html_para_texto

URL = "https://remoteok.com/api"


def coletar(conf: dict, cfg: dict) -> list[Vaga]:
    r = requests.get(URL, headers=HEADERS, timeout=30)
    r.raise_for_status()
    tags_alvo = {t.lower() for t in conf.get("tags", [])}
    vagas = []
    for j in r.json()[1:]:
        tags = {t.lower() for t in j.get("tags", [])}
        if tags_alvo and not (tags & tags_alvo):
            continue
        desc = html_para_texto(j.get("description", ""))
        vagas.append(Vaga(
            id=f"remoteok:{j['id']}",
            fonte="remoteok",
            titulo=j.get("position", ""),
            empresa=j.get("company", ""),
            local=j.get("location", ""),
            url=j.get("url", ""),
            apply_url=j.get("apply_url") or j.get("url", ""),
            descricao=desc,
            email_contato=extrair_email_candidatura(desc),
            publicada=j.get("date", ""),
        ))
    return vagas
