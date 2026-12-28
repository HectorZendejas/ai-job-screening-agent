# Agente de Busca e Triagem de Vagas com IA

Busca vagas de Dev / IA de nível de entrada, descarta as irrelevantes com regras simples, avalia cada uma com IA (Gemini ou Claude) contra o seu perfil e escreve uma carta de apresentação personalizada para as aprovadas.

**Ele não se candidata a nada.** As vagas aprovadas aparecem no relatório e no resumo diário por e-mail, com a carta pronta. A candidatura você faz.

Fontes: Greenhouse e Lever (cerca de 35 empresas no `config.yaml`), Remotive, RemoteOK, repositórios de vagas de comunidades brasileiras no GitHub e os e-mails de alerta do LinkedIn (somente leitura).

## Instalação (uma vez)

```powershell
cd C:\Users\hecto\vagas-triagem
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

No `.env`:
- `GEMINI_API_KEY` (grátis): crie em https://aistudio.google.com/apikey. É o provedor padrão.
- `ANTHROPIC_API_KEY` (pago, opcional): use se mudar `ia.provedor` para `"claude"`.
- `GMAIL_ADDRESS` e `GMAIL_APP_PASSWORD`: servem para ler os alertas do LinkedIn e mandar o resumo para você mesmo.

## Uso

```powershell
.\.venv\Scripts\python.exe main.py coletar     # testa as fontes e o filtro (sem custo de IA)
.\.venv\Scripts\python.exe main.py executar    # pipeline completo
.\.venv\Scripts\python.exe main.py relatorio   # só regenera o relatório
```

Abra `saida\relatorio.html` para ver as vagas aprovadas (com a carta pronta para copiar), os erros e as descartadas, com a nota e o motivo dados pela IA. A planilha `saida\vagas.csv` abre no Excel.

### Agendar todo dia

```powershell
.\agendar.ps1              # todo dia a partir das 08:00
.\agendar.ps1 -Hora 14:30
.\agendar.ps1 -Remover
```

## Fluxo

```
coletar (6 fontes) -> pré-filtro (regras) -> IA avalia (nota 0-100) -> IA escreve a carta -> relatório + e-mail
```

Estados de cada vaga no banco: `nova -> filtrada | pre_aprovada -> baixo_score | aprovada -> pronta | erro`.

## Estrutura

```
config.yaml              preferências, filtros, fontes e limites
perfil/perfil.md         seu perfil em texto (a IA só usa fatos daqui)
jobbot/fontes/           coletores de cada site
jobbot/filtros.py        pré-filtro por título e local
jobbot/ia.py             avaliação + carta (Gemini ou Claude)
jobbot/banco.py          SQLite (estado de cada vaga)
jobbot/relatorio.py      relatorio.html + vagas.csv
jobbot/resumo_email.py   resumo diário no seu Gmail
saida/                   banco, log e relatório
```

Atualize `perfil/perfil.md` sempre que mudar o currículo. A IA é instruída a não inventar nada além do que está nele.
