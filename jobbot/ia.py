"""Avaliação de compatibilidade e escrita de carta de apresentação.

Provedores (config.yaml -> ia.provedor):
  - "gemini": Google Gemini (tem plano gratuito; chave GEMINI_API_KEY no .env)
  - "claude": Anthropic Claude (pago; chave ANTHROPIC_API_KEY no .env)
"""
import logging
import time
from typing import Literal

from pydantic import BaseModel, Field

log = logging.getLogger(__name__)

SYSTEM = """You are a career assistant helping one specific candidate apply to jobs.
You evaluate job postings against the candidate's profile and write application messages.

Hard rules:
- Use ONLY facts present in the candidate profile below. Never invent experience, skills,
  degrees, years of experience, work authorization or results.
- Be realistic about seniority: the candidate is an intern / entry-level profile.
- When a posting restricts location or work authorization to places the candidate cannot
  work from, mark it as not eligible.

<candidate_profile>
{perfil}
</candidate_profile>

<candidate_preferences>
{preferencias}
</candidate_preferences>
"""


class Avaliacao(BaseModel):
    score: int = Field(description="Compatibilidade de 0 a 100 entre o candidato e a vaga.")
    elegivel: bool = Field(description="False se a vaga exige localização, autorização de trabalho "
                                       "ou senioridade que o candidato não tem.")
    motivos: str = Field(description="2-3 frases em português explicando a nota.")
    idioma: Literal["en", "pt", "es"] = Field(description="Idioma em que a vaga está escrita.")


class Carta(BaseModel):
    assunto_email: str = Field(description="Assunto do e-mail de candidatura, no idioma da vaga.")
    carta: str = Field(description="Carta de apresentação em texto puro, no idioma da vaga.")


class IA:
    def __init__(self, cfg: dict, perfil_md: str):
        self.provedor = cfg["ia"].get("provedor", "claude")
        self.candidato = cfg["candidato"]
        system_txt = SYSTEM.format(perfil=perfil_md, preferencias=cfg["ia"].get("preferencias", ""))

        if self.provedor == "gemini":
            from google import genai
            self.client = genai.Client()  # lê GEMINI_API_KEY do ambiente
            modelos = cfg["ia"].get("modelo_gemini", ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"])
            # Lista em ordem de preferência: se um modelo estiver sobrecarregado ou
            # sem cota, tenta o próximo.
            self.modelos = [modelos] if isinstance(modelos, str) else list(modelos)
            self.modelo = self.modelos[0]
            self.system_txt = system_txt
            # Plano gratuito tem limite de requisições por minuto: espaça as chamadas
            self.intervalo = float(cfg["ia"].get("intervalo_segundos", 5))
            self._ultima = 0.0
        elif self.provedor == "claude":
            import anthropic
            self.client = anthropic.Anthropic()
            self.modelo = cfg["ia"]["modelo"]
            # Bloco fixo e grande -> cache de prompt (fica mais barato a partir da 2ª vaga)
            self.system = [{
                "type": "text",
                "text": system_txt,
                "cache_control": {"type": "ephemeral"},
            }]
        else:
            raise ValueError(f"ia.provedor inválido: {self.provedor!r} (use 'gemini' ou 'claude')")

    def _chamar(self, prompt: str, formato):
        if self.provedor == "gemini":
            return self._chamar_gemini(prompt, formato)
        return self._chamar_claude(prompt, formato)

    def _chamar_gemini(self, prompt: str, formato):
        from google.genai import errors, types

        config = types.GenerateContentConfig(
            system_instruction=self.system_txt,
            response_mime_type="application/json",
            response_schema=formato,
        )
        resp = self._gerar_gemini(prompt, config, errors)
        if resp is None:
            return None
        if resp.parsed is None:
            motivo = resp.candidates[0].finish_reason if resp.candidates else resp.prompt_feedback
            log.warning("Gemini não devolveu resposta válida (%s)", motivo)
            return None
        return resp.parsed

    def _gerar_gemini(self, prompt, config, errors):
        """Tenta os modelos da lista em até 3 rodadas; o que funcionar vira o preferido.
        Modelo inexistente/descontinuado (404) sai da lista de vez."""
        for rodada in range(3):
            for modelo in list(self.modelos):
                espera = self.intervalo - (time.monotonic() - self._ultima)
                if espera > 0:
                    time.sleep(espera)
                self._ultima = time.monotonic()
                try:
                    resp = self.client.models.generate_content(
                        model=modelo, contents=prompt, config=config)
                except errors.APIError as e:
                    if e.code == 404 and len(self.modelos) > 1:
                        log.warning("Modelo %s indisponível — removido da lista", modelo)
                        self.modelos.remove(modelo)
                        continue
                    if e.code in (429, 500, 503):
                        log.warning("Gemini %s em %s (sobrecarga/limite) — tentando o próximo", e.code, modelo)
                        time.sleep(3)
                        continue
                    log.warning("Erro do Gemini (%s): %s", modelo, e)
                    return None
                except Exception as e:  # queda de conexão, timeout etc.: trata como instabilidade
                    log.warning("Falha de conexão com o Gemini (%s): %s — tentando o próximo",
                                modelo, type(e).__name__)
                    time.sleep(5)
                    continue
                if modelo != self.modelos[0]:
                    log.info("Usando %s a partir de agora", modelo)
                    self.modelos.remove(modelo)
                    self.modelos.insert(0, modelo)
                self.modelo = modelo
                return resp
            if rodada < 2:
                pausa = 45 * (rodada + 1)
                log.warning("Todos os modelos ocupados — nova rodada em %ds", pausa)
                time.sleep(pausa)
        log.warning("Gemini indisponível depois de 3 rodadas")
        return None

    def _chamar_claude(self, prompt: str, formato):
        resp = self.client.beta.messages.parse(
            model=self.modelo,
            max_tokens=16000,
            # Se o modelo recusar por engano (classificadores de segurança),
            # a API tenta automaticamente um modelo alternativo.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=self.system,
            messages=[{"role": "user", "content": prompt}],
            output_format=formato,
        )
        if resp.stop_reason == "refusal":
            log.warning("IA recusou a solicitação: %s", resp.stop_details)
            return None
        if resp.stop_reason == "max_tokens":
            log.warning("Resposta da IA cortada por max_tokens")
            return None
        return resp.parsed_output

    @staticmethod
    def _vaga_txt(v) -> str:
        return (f"<job_posting>\nTitle: {v['titulo']}\nCompany: {v['empresa']}\n"
                f"Location: {v['local']}\nSource: {v['fonte']}\n\n{(v['descricao'] or '')[:15000]}\n"
                f"</job_posting>")

    def avaliar(self, v) -> Avaliacao | None:
        prompt = (self._vaga_txt(v) +
                  "\n\nEvaluate how well the candidate fits this job. Consider required skills, "
                  "seniority/years of experience, location and work authorization restrictions, "
                  "student-enrollment requirements (internships for currently enrolled students are "
                  "NOT eligible: the candidate already graduated), "
                  "and the candidate's preferences. If the posting has little information "
                  "(e.g. only a title), score based on the title and say so in 'motivos'.")
        return self._chamar(prompt, Avaliacao)

    def escrever_carta(self, v, idioma: str) -> Carta | None:
        c = self.candidato
        nome = f"{c['nome']} {c['sobrenome']}"
        links = " | ".join(filter(None, [c.get("github"), c.get("linkedin")]))
        idioma_nome = {"en": "English", "pt": "Brazilian Portuguese", "es": "Spanish"}[idioma]
        prompt = (self._vaga_txt(v) +
                  f"\n\nWrite a short cover letter for this job in {idioma_nome} that will be "
                  "pasted into an application form or sent as the body of an email with the "
                  "resume attached.\n"
                  "- 120 to 200 words, plain text, no markdown, no placeholders like [Company].\n"
                  "- Format it as a real letter: a greeting line, 2-3 short paragraphs separated by a "
                  "blank line, then the sign-off, each signature item on its own line.\n"
                  "- Open by naming the role. Connect 2-3 concrete items from the profile "
                  "(experience at Deepful AI, specific projects, skills, trilingual) to what this "
                  "job asks for. Do not list everything.\n"
                  "- Confident and natural, not generic, no clichés, no exaggeration.\n"
                  f"- End with a sign-off and these lines:\n{nome}\n{c['email']} | {c['telefone']}\n{links}\n"
                  "Also write the email subject line.")
        return self._chamar(prompt, Carta)
