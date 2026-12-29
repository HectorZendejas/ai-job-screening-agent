# Agente de Busca e Triagem de Vagas com IA

🇺🇸 [Read in English](README.md)

Agente em Python que roda uma vez por dia. Ele coleta vagas de software e IA de nível de entrada em várias fontes e descarta as irrelevantes com regras simples. Depois, usa um modelo de linguagem (Google Gemini ou Anthropic Claude) para dar uma nota a cada vaga restante, comparando-a com o perfil real do candidato, e escreve uma carta de apresentação personalizada para cada vaga aprovada.

**Ele não se candidata a nada.** Você recebe um relatório em HTML e um e-mail diário com as melhores vagas, cada uma com a carta pronta. Você decide onde se candidatar.

---

## Por que existe

Os sites de vagas escondem as poucas vagas relevantes no meio de milhares de vagas sênior, presenciais ou restritas a outros países. Ler tudo à mão leva horas, e mandar tudo para uma IA custa caro e esbarra em limites de uso. Por isso, o agente trabalha em camadas:

1. **Coleta** cerca de 5.000 vagas por execução, de APIs e feeds públicos.
2. **Pré-filtra** com regras de palavras-chave no título e no local. Isso descarta cerca de 95% das vagas sem nenhum custo.
3. **Avalia com IA** só as poucas centenas que sobram, comparando cada uma com o perfil do candidato. A IA dá uma nota de 0 a 100 e verifica a elegibilidade.
4. **Escreve a carta** só para as aprovadas, usando apenas fatos que estão no perfil.

## Como funciona

```
┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ 1. Coleta    │──▶│ 2. Pré-filtro│──▶│ 3. IA avalia │──▶│ 4. IA escreve│──▶│ 5. Relatório │
│  6 fontes    │   │ regras título│   │  nota 0-100 +│   │   a carta    │   │  + e-mail    │
│              │   │ e local (0 $)│   │  elegível?   │   │              │   │   diário     │
└──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
```

| Etapa | O que acontece | Código |
|---|---|---|
| **Coleta** | Busca as vagas de todas as fontes ativas. As novas são salvas no SQLite, sem duplicar (a URL identifica a vaga). | `jobbot/fontes/` |
| **Pré-filtro** | Mantém a vaga se o título tiver uma palavra de *incluir* (developer, python, júnior, estágio…) e nenhuma de *excluir* (senior, lead, manager, III…). Também só aceita vagas remotas, na América Latina, no Brasil ou nos EUA (os EUA entram porque o candidato é cidadão americano). | `jobbot/filtros.py` |
| **Avaliação por IA** | A IA lê a vaga, o `perfil/perfil.md` e as preferências do `config.yaml`. Ela devolve um JSON estruturado (Pydantic) com `score`, `elegivel`, `motivos` e o idioma da vaga. A vaga é aprovada se for elegível e tiver nota maior ou igual a `score_minimo` (padrão: 65). | `jobbot/ia.py` |
| **Carta** | Para cada vaga aprovada, a IA escreve uma carta no idioma da vaga, usando apenas fatos do perfil. | `jobbot/ia.py` |
| **Relatório** | Gera `saida/relatorio.html` e `saida/vagas.csv` e manda para o seu Gmail um resumo das vagas novas, com as cartas. | `jobbot/relatorio.py`, `jobbot/resumo_email.py` |

### Fontes de vagas

| Fonte | Como funciona |
|---|---|
| **Greenhouse** | API pública de vagas de cerca de 30 empresas (Nubank, GitLab, Figma, Databricks…) |
| **Lever** | API pública de vagas (Toptal, CI&T) |
| **Remotive** | API pública de vagas remotas |
| **RemoteOK** | Feed JSON público |
| **Vagas no GitHub** | Issues de comunidades brasileiras (`frontendbr/vagas`, `backend-br/vagas`…). Se o anúncio pede o currículo por e-mail, o endereço aparece no relatório. |
| **Alertas do LinkedIn** | Lê os e-mails de alerta de vagas do LinkedIn no seu Gmail via IMAP (somente leitura) |

As empresas e os repositórios ficam listados no `config.yaml`, e você pode adicionar ou remover à vontade.

### Estados de cada vaga

Cada vaga passa por uma pequena máquina de estados no SQLite. Assim, cada execução continua de onde a anterior parou, e nenhuma vaga é avaliada duas vezes.

```
nova ─┬─▶ filtrada        (descartada pelas regras)
      └─▶ pre_aprovada ─┬─▶ baixo_score   (IA: nota baixa ou não elegível)
                        └─▶ aprovada ──▶ pronta   (carta escrita)
                                     └─▶ erro     (tenta de novo na próxima execução)
```

### Destaques técnicos

- **Dois provedores de IA.** O Gemini é o padrão (plano gratuito) e o Claude é opcional (pago). Para trocar, basta mudar um valor na configuração.
- **Saídas estruturadas.** Os esquemas Pydantic (`Avaliacao`, `Carta`) garantem respostas tipadas e validadas, sem precisar interpretar texto livre.
- **Resistência a limites de uso.** O agente tem uma lista de modelos Gemini reserva com espera entre tentativas, faz uma pausa entre as chamadas e limita o número de avaliações por execução para controlar o custo.
- **Sem experiência inventada.** A IA só pode usar fatos que estão em `perfil/perfil.md`.
- **Agendamento seguro.** Uma trava de arquivo impede duas execuções ao mesmo tempo, e a opção `--agendado` roda no máximo uma vez por dia. Um script para o Agendador de Tarefas do Windows já vem incluído.
- **Segredos só no `.env`.** As chaves de API e a senha de app do Gmail nunca vão para o repositório.

---

## Como usar

### Requisitos

- Python 3.10 ou mais recente
- Uma chave da API do Gemini (grátis) ou da Anthropic
- *(Opcional)* Uma conta Gmail com uma [senha de app](https://myaccount.google.com/apppasswords), para ler os alertas do LinkedIn e receber o resumo diário

### Instalação

```powershell
git clone https://github.com/HectorZendejas/ai-job-screening-agent.git
cd ai-job-screening-agent
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

No Linux ou macOS, use `python3 -m venv .venv`, `.venv/bin/python` e `cp`.

### Configuração

1. **`.env`**: preencha os segredos.
   - `GEMINI_API_KEY`: crie de graça em https://aistudio.google.com/apikey
   - `ANTHROPIC_API_KEY`: só é necessária se `ia.provedor: "claude"`
   - `GMAIL_ADDRESS` e `GMAIL_APP_PASSWORD`: servem para ler os alertas do LinkedIn e mandar o e-mail de resumo
2. **`perfil/perfil.md`**: o seu currículo em texto. A IA só usa o que está escrito aqui, então mantenha o arquivo atualizado.
3. **`config.yaml`**: os seus dados de contato, as preferências de vaga (em linguagem natural, para a IA), as palavras dos filtros, a nota mínima e as fontes.

### Execução

```powershell
.\.venv\Scripts\python.exe main.py coletar     # só coleta e pré-filtra (sem custo de IA), bom para testar
.\.venv\Scripts\python.exe main.py executar    # pipeline completo: coleta, filtro, IA, cartas, relatório e e-mail
.\.venv\Scripts\python.exe main.py relatorio   # regenera o relatório a partir do banco
```

Depois, abra o `saida\relatorio.html`. Ele tem três seções:
- **Aprovadas**: a vaga, a nota, os motivos da IA e a carta pronta para copiar
- **Erros**: vagas que falharam (o agente tenta de novo na próxima execução)
- **Nota baixa**: vagas descartadas pela IA, cada uma com o motivo

O `saida\vagas.csv` abre no Excel ou no Google Planilhas.

### Agendar todo dia (Windows)

```powershell
.\agendar.ps1              # todo dia a partir das 08:00
.\agendar.ps1 -Hora 14:30  # outro horário
.\agendar.ps1 -Remover     # remove o agendamento
```

Se o computador estiver desligado no horário, a tarefa roda assim que ele ligar, no máximo uma vez por dia.

---

## Estrutura do projeto

```
main.py                  linha de comando e pipeline (coleta → filtro → IA → cartas → relatório)
config.yaml              dados do perfil, preferências, filtros, fontes e limites
perfil/perfil.md         perfil do candidato, a única fonte de fatos da IA
perfil/*.pdf             currículo (PT / EN)
jobbot/fontes/           um coletor por fonte (greenhouse, lever, remotive, remoteok,
                         github_vagas, linkedin_alertas)
jobbot/filtros.py        pré-filtro por regras (título e local)
jobbot/ia.py             avaliação + carta (Gemini ou Claude, esquemas Pydantic)
jobbot/banco.py          banco SQLite e estado de cada vaga
jobbot/relatorio.py      relatório HTML + CSV
jobbot/resumo_email.py   e-mail de resumo diário (Gmail SMTP)
agendar.ps1              agendamento no Windows
saida/                   banco, log e relatório (gerados, não vão para o Git)
```

## Tecnologias

Python · API do Google Gemini · API da Anthropic (Claude) · Pydantic · SQLite · Requests · IMAP/SMTP (Gmail) · PyYAML · Agendador de Tarefas do Windows

## Autor

**Hector Zendejas Rebouças**: [GitHub](https://github.com/HectorZendejas) · [LinkedIn](https://www.linkedin.com/in/hector-zendejas-rebou%C3%A7as-717964327/)
