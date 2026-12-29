# AI Job Search & Screening Agent

🇧🇷 [Leia em português](README.pt-BR.md)

A Python agent that runs once a day. It collects entry-level software and AI job postings from several sources and drops the irrelevant ones with cheap rules. Then it uses an LLM (Google Gemini or Anthropic Claude) to score each remaining posting against the candidate's real profile and writes a tailored cover letter for every posting that passes.

**It never applies to anything.** You get an HTML report and a daily email with the best matches, each with a ready-to-use cover letter. You decide where to apply.

---

## Why

Job boards bury the few relevant postings under thousands of senior, on-site or region-locked ones. Reading all of them by hand takes hours. Sending all of them to an LLM costs money and runs into rate limits. This agent works in layers:

1. **Collect** about 5,000 postings per run from public APIs and feeds.
2. **Pre-filter** with keyword rules (title and location). This drops about 95% of postings at zero cost.
3. **Score with AI** only the remaining few hundred, each against the candidate's profile (0–100 score plus an eligibility check).
4. **Write a cover letter** only for the approved postings, using only facts that appear in the profile.

## How it works

```
┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ 1. Collect   │──▶│ 2. Pre-filter│──▶│ 3. AI score  │──▶│ 4. AI cover  │──▶│ 5. Report +  │
│  6 sources   │   │  title/place │   │  0-100 +     │   │    letter    │   │  daily email │
│              │   │  rules (free)│   │  eligibility │   │              │   │              │
└──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
```

| Stage | What happens | Code |
|---|---|---|
| **Collect** | Fetches postings from every enabled source. New ones are stored in SQLite and deduplicated by URL. | `jobbot/fontes/` |
| **Pre-filter** | Keeps postings whose title has an *include* keyword (developer, python, junior, intern…) and no *exclude* keyword (senior, lead, manager, III…). It also accepts only remote, LATAM, Brazil, or US locations (US because the candidate is a US citizen). | `jobbot/filtros.py` |
| **AI scoring** | The LLM reads the posting plus `perfil/perfil.md` and the preferences in `config.yaml`. It returns structured JSON (Pydantic): `score`, `elegivel` (eligible), `motivos` (reasons) and the posting's language. A posting is approved when it is eligible and its score is at least `score_minimo` (default 65). | `jobbot/ia.py` |
| **Cover letter** | For each approved posting, the LLM writes a letter in the posting's language, using only facts from the profile. | `jobbot/ia.py` |
| **Report** | Generates `saida/relatorio.html` and `saida/vagas.csv`, then emails a summary of the new matches, with their letters, to your Gmail. | `jobbot/relatorio.py`, `jobbot/resumo_email.py` |

### Job sources

| Source | How |
|---|---|
| **Greenhouse** | Public job board API for about 30 companies (Nubank, GitLab, Figma, Databricks…) |
| **Lever** | Public postings API (Toptal, CI&T) |
| **Remotive** | Public remote-jobs API |
| **RemoteOK** | Public JSON feed |
| **GitHub job boards** | Issues from Brazilian dev communities (`frontendbr/vagas`, `backend-br/vagas`…). If a post asks for a CV by email, the address appears in the report. |
| **LinkedIn alerts** | Reads LinkedIn job alert emails from your Gmail over IMAP (read-only) |

Companies and repositories are listed in `config.yaml`. Add or remove them freely.

### State of each posting

Each posting moves through a small state machine in SQLite. Every run continues where the last one stopped, and nothing is evaluated twice.

```
nova ─┬─▶ filtrada        (dropped by rules)
      └─▶ pre_aprovada ─┬─▶ baixo_score   (AI: low score / not eligible)
                        └─▶ aprovada ──▶ pronta   (cover letter written)
                                     └─▶ erro     (retried on the next run)
```

### Technical highlights

- **Two LLM providers.** Gemini is the default (free tier) and Claude is optional (paid). You switch with a single config value.
- **Structured outputs.** Pydantic schemas (`Avaliacao`, `Carta`) give typed, validated responses with no fragile text parsing.
- **Rate-limit resilience.** A list of fallback Gemini models with backoff, a pause between calls, and a cap on AI evaluations per run to control cost.
- **No hallucinated experience.** The model may use only facts from `perfil/perfil.md`.
- **Safe scheduling.** A file lock prevents overlapping runs, and the `--agendado` flag runs at most once per day. A Windows Task Scheduler script is included.
- **Secrets in `.env` only.** API keys and the Gmail app password are never committed.

---

## Getting started

### Requirements

- Python 3.10+
- A Gemini API key (free), or an Anthropic API key
- *(Optional)* A Gmail account with an [app password](https://myaccount.google.com/apppasswords), used to read LinkedIn alerts and to receive the daily summary

### Install

```powershell
git clone https://github.com/HectorZendejas/ai-job-screening-agent.git
cd ai-job-screening-agent
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

On Linux or macOS, use `python3 -m venv .venv`, `.venv/bin/python` and `cp`.

### Configure

1. **`.env`**: fill in your secrets.
   - `GEMINI_API_KEY`: get one for free at https://aistudio.google.com/apikey
   - `ANTHROPIC_API_KEY`: needed only if `ia.provedor: "claude"`
   - `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD`: for LinkedIn alerts and the summary email
2. **`perfil/perfil.md`**: your résumé as plain text. The AI uses only what is written here, so keep it up to date.
3. **`config.yaml`**: your contact data, job preferences (in plain language, for the AI), filter keywords, minimum score and sources.

### Run

```powershell
.\.venv\Scripts\python.exe main.py coletar     # collect + pre-filter only (no AI cost), good for testing
.\.venv\Scripts\python.exe main.py executar    # full pipeline: collect, filter, score, letters, report, email
.\.venv\Scripts\python.exe main.py relatorio   # rebuild the report from the database
```

Then open `saida\relatorio.html`. It has three sections:
- **Approved**: the posting, its score, the AI's reasons, and a cover letter to copy
- **Errors**: postings that failed, retried on the next run
- **Low score**: postings the AI dropped, each with the reason

`saida\vagas.csv` opens in Excel or Google Sheets.

### Schedule it daily (Windows)

```powershell
.\agendar.ps1              # every day from 08:00
.\agendar.ps1 -Hora 14:30  # custom time
.\agendar.ps1 -Remover     # remove the scheduled task
```

If the computer is off at that time, the task runs as soon as it turns on, at most once per day.

---

## Project structure

```
main.py                  CLI and pipeline (collect → filter → AI → letters → report)
config.yaml              profile data, preferences, filters, sources and limits
perfil/perfil.md         candidate profile, the AI's only source of facts
perfil/*.pdf             résumé (PT / EN)
jobbot/fontes/           one collector per source (greenhouse, lever, remotive, remoteok,
                         github_vagas, linkedin_alertas)
jobbot/filtros.py        rule-based pre-filter (title and location)
jobbot/ia.py             AI scoring + cover letters (Gemini or Claude, Pydantic schemas)
jobbot/banco.py          SQLite storage and the state of each posting
jobbot/relatorio.py      HTML report + CSV
jobbot/resumo_email.py   daily summary email (Gmail SMTP)
agendar.ps1              Windows Task Scheduler setup
saida/                   database, log and report (generated, not committed)
```

## Tech stack

Python · Google Gemini API · Anthropic Claude API · Pydantic · SQLite · Requests · IMAP/SMTP (Gmail) · PyYAML · Windows Task Scheduler

## Author

**Hector Zendejas Rebouças**: [GitHub](https://github.com/HectorZendejas) · [LinkedIn](https://www.linkedin.com/in/hector-zendejas-rebou%C3%A7as-717964327/)
