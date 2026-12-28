"""Agente de busca e triagem de vagas — uso:

    python main.py executar      # coleta, filtra, avalia com IA e escreve as cartas
    python main.py coletar       # só coleta e pré-filtra (sem custo de IA) — bom para testar
    python main.py relatorio     # regenera saida/relatorio.html e saida/vagas.csv

Nada é enviado a empresas: as vagas aprovadas ficam no relatório, com a carta
pronta, para você se candidatar.
"""
import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

import yaml
from dotenv import load_dotenv

from jobbot import relatorio
from jobbot.banco import Banco
from jobbot.filtros import pre_filtro
from jobbot.fontes import coletar_todas

RAIZ = Path(__file__).parent
SAIDA = RAIZ / "saida"
log = logging.getLogger("robo")


def carregar_config() -> dict:
    load_dotenv(RAIZ / ".env")
    return yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf-8"))


def etapa_coleta(cfg, banco):
    vagas = coletar_todas(cfg)
    log.info("Coletadas %d vagas, %d novas", len(vagas), banco.inserir_novas(vagas))
    passaram = 0
    for v in banco.por_status("nova"):
        ok, motivo = pre_filtro(v, cfg)
        if ok:
            banco.atualizar(v["id"], status="pre_aprovada")
            passaram += 1
        else:
            banco.atualizar(v["id"], status="filtrada", detalhe=motivo)
    log.info("Pré-filtro: %d vagas seguem para a IA", passaram)


def etapa_ia(cfg, banco, ia):
    limite = cfg["execucao"]["max_avaliacoes_ia_por_execucao"]
    minimo = cfg["ia"]["score_minimo"]
    # Erros temporários (IA fora do ar / sem cota) voltam para a fila
    banco.con.execute("UPDATE vagas SET status='pre_aprovada', detalhe=NULL "
                      "WHERE status='erro' AND score IS NULL")
    banco.con.execute("UPDATE vagas SET status='aprovada', detalhe=NULL "
                      "WHERE status='erro' AND score IS NOT NULL")
    banco.con.commit()
    pendentes = banco.por_status("pre_aprovada", ordem="publicada DESC")[:limite]
    for i, v in enumerate(pendentes, 1):
        try:
            av = ia.avaliar(v)
        except Exception as e:  # uma vaga com problema não derruba a execução
            log.warning("Erro avaliando %s: %s", v["titulo"], e)
            continue
        if av is None:
            banco.atualizar(v["id"], status="erro", detalhe="IA não avaliou")
            continue
        aprovada = av.elegivel and av.score >= minimo
        banco.atualizar(v["id"], score=av.score, motivos=av.motivos, idioma=av.idioma,
                        status="aprovada" if aprovada else "baixo_score")
        log.info("[%d/%d] %3d %s %s — %s", i, len(pendentes), av.score,
                 "✔" if aprovada else "✘", v["titulo"], v["empresa"])


def etapa_cartas(banco, ia):
    """Escreve a carta de apresentação de cada vaga aprovada e a marca como pronta."""
    for v in banco.por_status("aprovada", ordem="score DESC"):
        try:
            carta = ia.escrever_carta(v, v["idioma"] or "en")
        except Exception as e:
            log.warning("Erro escrevendo carta para %s: %s", v["titulo"], e)
            carta = None
        if carta is None:
            banco.atualizar(v["id"], status="erro", detalhe="IA não gerou a carta")
            continue
        detalhe = "LinkedIn: candidate-se pelo site" if v["fonte"] == "linkedin" else None
        if v["email_contato"]:
            detalhe = f"o anúncio pede candidatura por e-mail: {v['email_contato']}"
        banco.atualizar(v["id"], status="pronta", carta=carta.carta, assunto=carta.assunto_email,
                        detalhe=detalhe)
        log.info("PRONTA  %3d %s — %s", v["score"], v["titulo"], v["empresa"])


_trava = None


def _travar_execucao() -> bool:
    """Trava de arquivo: só uma execução por vez. O sistema solta a trava se o processo morrer."""
    global _trava
    _trava = open(SAIDA / "robo.lock", "a+")
    try:
        if sys.platform == "win32":
            import msvcrt
            _trava.seek(0)
            msvcrt.locking(_trava.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(_trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def main():
    ap = argparse.ArgumentParser(description="Agente de busca e triagem de vagas")
    ap.add_argument("comando", choices=["executar", "coletar", "relatorio"])
    ap.add_argument("--agendado", action="store_true",
                    help="execução automática: roda no máximo uma vez por dia")
    args = ap.parse_args()

    SAIDA.mkdir(exist_ok=True)
    handlers = [logging.FileHandler(SAIDA / "robo.log", encoding="utf-8")]
    if sys.stderr is not None:  # pythonw (sem janela) não tem console
        handlers.append(logging.StreamHandler())
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s", datefmt="%H:%M:%S",
        handlers=handlers,
    )

    if args.comando == "executar" and not _travar_execucao():
        log.info("Outra execução já está rodando — saindo")
        return

    marca = SAIDA / "ultima_execucao.txt"
    hoje = datetime.now().date().isoformat()
    if args.agendado:
        if marca.exists() and marca.read_text().strip() == hoje:
            log.info("Agendado: já rodou hoje (%s) — nada a fazer", hoje)
            return
        log.info("===== Execução agendada %s =====", datetime.now().strftime("%d/%m/%Y %H:%M"))
    for ruidoso in ("httpx", "httpx2", "google_genai"):  # esconde logs internos das bibliotecas
        logging.getLogger(ruidoso).setLevel(logging.WARNING)
    cfg = carregar_config()
    banco = Banco(str(SAIDA / "vagas.db"))

    inicio = datetime.now().isoformat(timespec="seconds")
    if args.comando in ("executar", "coletar"):
        etapa_coleta(cfg, banco)
    if args.comando == "executar":
        from jobbot.ia import IA
        ia = IA(cfg, (RAIZ / "perfil" / "perfil.md").read_text(encoding="utf-8"))
        etapa_ia(cfg, banco, ia)
        etapa_cartas(banco, ia)

    destino = relatorio.gerar(banco, SAIDA)
    log.info("Relatório: %s", destino)

    if args.comando == "executar" and cfg["execucao"].get("email_resumo", True):
        from jobbot import resumo_email
        try:
            resumo_email.enviar(banco.atualizadas_desde(inicio), destino,
                                cfg["execucao"].get("email_resumo_para", ""))
        except Exception as e:
            log.warning("Falha ao enviar o resumo por e-mail: %s", e)

    if args.comando == "executar":
        marca.write_text(hoje)


if __name__ == "__main__":
    main()
