from dataclasses import dataclass, field


@dataclass
class Vaga:
    id: str                 # "<fonte>:<id na fonte>" — chave única
    fonte: str              # remotive | remoteok | greenhouse | lever | linkedin
    titulo: str
    empresa: str
    local: str = ""
    url: str = ""           # página da vaga
    apply_url: str = ""     # página/formulário de candidatura
    descricao: str = ""     # texto puro
    email_contato: str = ""  # e-mail de recrutador encontrado na descrição
    publicada: str = ""
    extras: dict = field(default_factory=dict)
