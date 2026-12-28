import re

from .util import contem_termo

_GENERICOS = {"remote", "remoto"}


def pre_filtro(vaga, cfg: dict) -> tuple[bool, str]:
    """Filtro barato por título e local, antes de gastar chamadas de IA.
    `vaga` é uma linha do banco (acesso por vaga["campo"])."""
    f = cfg["filtros"]
    titulo = vaga["titulo"] or ""

    termo = contem_termo(titulo, f["titulo_excluir"])
    if termo:
        return False, f"título contém '{termo}'"
    if not contem_termo(titulo, f["titulo_incluir"]):
        return False, "título fora da área"

    if vaga["fonte"] == "linkedin":  # alertas do LinkedIn já vêm filtrados pelo seu alerta
        return True, ""

    local = vaga["local"] or ""
    if not local.strip():
        return True, ""

    fortes = [t for t in f["locais_aceitos"] if t not in _GENERICOS]
    tem_forte = bool(contem_termo(local, fortes))

    bloqueados = list(f.get("locais_bloqueados", []))
    if not cfg["candidato"].get("autorizado_trabalhar_eua"):
        bloqueados += f.get("locais_eua", [])
    bloqueio = contem_termo(local, bloqueados)
    if bloqueio and not tem_forte:
        return False, f"local restrito ({local})"

    if tem_forte:
        return True, ""
    if contem_termo(local, _GENERICOS):
        # "Remote" sozinho é ok; "Remote, Poland" significa remoto SÓ na Polônia.
        resto = re.sub(r"(?i)\b(remote|remoto|hybrid|híbrido|full[- ]?time|anywhere in)\b|[^\w\s]", " ", local)
        if not resto.strip():
            return True, ""
    if cfg["candidato"].get("autorizado_trabalhar_eua") and contem_termo(local, f.get("locais_eua", [])):
        return True, ""
    return False, f"local não aceito ({local})"
