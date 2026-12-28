import json
import sqlite3
from dataclasses import asdict
from datetime import datetime

from .modelos import Vaga

# Status possíveis:
#   nova -> filtrada | pre_aprovada -> baixo_score | aprovada -> pronta | erro
SCHEMA = """
CREATE TABLE IF NOT EXISTS vagas (
    id TEXT PRIMARY KEY,
    fonte TEXT, titulo TEXT, empresa TEXT, local TEXT,
    url TEXT, apply_url TEXT, descricao TEXT, email_contato TEXT,
    publicada TEXT, extras TEXT,
    coletada_em TEXT,
    status TEXT DEFAULT 'nova',
    score INTEGER, motivos TEXT, idioma TEXT,
    assunto TEXT, carta TEXT,
    detalhe TEXT, atualizada_em TEXT
);
"""


class Banco:
    def __init__(self, caminho: str):
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(SCHEMA)

    def inserir_novas(self, vagas: list[Vaga]) -> int:
        agora = datetime.now().isoformat(timespec="seconds")
        novas = 0
        for v in vagas:
            d = asdict(v)
            d["extras"] = json.dumps(d["extras"], ensure_ascii=False)
            cur = self.con.execute(
                """INSERT OR IGNORE INTO vagas
                   (id, fonte, titulo, empresa, local, url, apply_url, descricao, email_contato,
                    publicada, extras, coletada_em, atualizada_em)
                   VALUES (:id, :fonte, :titulo, :empresa, :local, :url, :apply_url, :descricao,
                           :email_contato, :publicada, :extras, :agora, :agora)""",
                {**d, "agora": agora},
            )
            novas += cur.rowcount
        self.con.commit()
        return novas

    def por_status(self, status: str, ordem: str = "coletada_em") -> list[sqlite3.Row]:
        return self.con.execute(
            f"SELECT * FROM vagas WHERE status = ? ORDER BY {ordem}", (status,)
        ).fetchall()

    def atualizar(self, vaga_id: str, **campos):
        campos["atualizada_em"] = datetime.now().isoformat(timespec="seconds")
        sets = ", ".join(f"{k} = :{k}" for k in campos)
        self.con.execute(f"UPDATE vagas SET {sets} WHERE id = :id", {**campos, "id": vaga_id})
        self.con.commit()

    def atualizadas_desde(self, quando: str) -> list[sqlite3.Row]:
        return self.con.execute(
            "SELECT * FROM vagas WHERE atualizada_em >= ? ORDER BY score DESC", (quando,)
        ).fetchall()

    def todas(self) -> list[sqlite3.Row]:
        return self.con.execute("SELECT * FROM vagas ORDER BY atualizada_em DESC").fetchall()
