# Cria uma tarefa no Agendador de Tarefas do Windows que roda o robô uma vez por dia,
# na primeira oportunidade em que o PC estiver ligado e com internet.
#
# Uso (PowerShell):  .\agendar.ps1             -> tenta a partir das 08:00, a cada 2h, e ao fazer login
#                    .\agendar.ps1 -Hora 14:30  -> muda o horário da primeira tentativa
#                    .\agendar.ps1 -Remover
#
# O robô roda no máximo UMA vez por dia (main.py --agendado): as outras tentativas
# do mesmo dia só conferem e saem. Roda sem abrir janela (pythonw).
param(
    [string]$Hora = "08:00",
    [switch]$Remover
)

$nome = "TriagemVagas"
if ($Remover) {
    Unregister-ScheduledTask -TaskName $nome -Confirm:$false
    Write-Host "Tarefa '$nome' removida."
    return
}

$pasta   = $PSScriptRoot
$pythonw = Join-Path $pasta ".venv\Scripts\pythonw.exe"
if (-not (Test-Path $pythonw)) { throw "Ambiente .venv não encontrado. Siga a instalação do README." }

$acao = New-ScheduledTaskAction -Execute $pythonw -Argument "main.py executar --agendado" -WorkingDirectory $pasta

# 1) Todo dia a partir de $Hora, repetindo a cada 2 horas por 16 horas
$diario = New-ScheduledTaskTrigger -Daily -At $Hora
$diario.Repetition = (New-ScheduledTaskTrigger -Once -At $Hora `
    -RepetitionInterval (New-TimeSpan -Hours 2) -RepetitionDuration (New-TimeSpan -Hours 16)).Repetition

# 2) Ao fazer login no Windows (5 min depois, para a internet conectar)
$login = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$login.Delay = "PT5M"

$config = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 3)

$descricao = "Busca e faz a triagem de vagas com IA uma vez por dia (vagas-triagem)"
try {
    Register-ScheduledTask -TaskName $nome -Action $acao -Trigger @($diario, $login) -Settings $config `
        -Description $descricao -Force -ErrorAction Stop | Out-Null
    Write-Host "Tarefa '$nome' agendada: todo dia a partir das $Hora (a cada 2h) e ao fazer login."
} catch {
    # Gatilho de login pode exigir administrador; sem ele, fica só o diário.
    Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $diario -Settings $config `
        -Description $descricao -Force | Out-Null
    Write-Host "Tarefa '$nome' agendada: todo dia a partir das $Hora, a cada 2h."
    Write-Host "(Para rodar também ao fazer login, execute este script como administrador.)"
}
Write-Host "Roda no máximo uma vez por dia, mesmo na bateria. Se o PC estiver desligado, roda quando ligar."
