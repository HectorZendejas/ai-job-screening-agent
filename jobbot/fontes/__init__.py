import logging

from ..modelos import Vaga
from . import github_vagas, greenhouse, lever, linkedin_alertas, remoteok, remotive

log = logging.getLogger(__name__)

FONTES = {
    "remotive": remotive.coletar,
    "remoteok": remoteok.coletar,
    "greenhouse": greenhouse.coletar,
    "lever": lever.coletar,
    "linkedin_alertas": linkedin_alertas.coletar,
    "github_vagas": github_vagas.coletar,
}


def coletar_todas(cfg: dict) -> list[Vaga]:
    vagas: list[Vaga] = []
    for nome, func in FONTES.items():
        conf = cfg["fontes"].get(nome, {})
        if not conf.get("ativo"):
            continue
        try:
            achadas = func(conf, cfg)
            log.info("%-17s %4d vagas", nome, len(achadas))
            vagas.extend(achadas)
        except Exception as e:  # uma fonte fora do ar não derruba as outras
            log.warning("%-17s falhou: %s", nome, e)
    return vagas
