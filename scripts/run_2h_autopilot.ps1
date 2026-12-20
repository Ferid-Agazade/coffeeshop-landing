﻿$ErrorActionPreference = "Continue"
$root = "C:\Users\Fuad\Desktop\Coffeeshop landing"
Set-Location $root

# Запрещаем Windows уходить в сон на время работы от сети
powercfg /change standby-timeout-ac 0 | Out-Null
powercfg /change monitor-timeout-ac 30 | Out-Null

function Send-Tg($msg) {
    $bot = "9184664749:AAGSXL8qpzUCDPV54tiKohqsVkt-Y4k7nuQ"
    if ($bot) {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes("chat_id=1646307627&text=" + [System.Uri]::EscapeDataString($msg))
        try {
            Invoke-RestMethod -Uri ("https://" + "api.telegram.org/bot$bot/sendMessage") -Method Post -Body $bytes -ContentType "application/x-www-form-urlencoded; charset=utf-8" -TimeoutSec 10 | Out-Null
        } catch {}
    }
}

# Проверяем и при необходимости поднимаем Smart Shield Proxy (8089)
$shieldUp = $false
try { Invoke-RestMethod -Uri ("http://" + "127.0.0.1:8089/v1/models") -TimeoutSec 2 | Out-Null; $shieldUp = $true } catch {}
if (-not $shieldUp -and (Test-Path "$root\scripts\smart_shield_proxy.py")) {
    Start-Process pythonw.exe -ArgumentList "`"$root\scripts\smart_shield_proxy.py`"" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    try { Invoke-RestMethod -Uri ("http://" + "127.0.0.1:8089/v1/models") -TimeoutSec 3 | Out-Null; $shieldUp = $true } catch {}
}

if (-not $shieldUp) {
    Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."🚨 СБОЙ АВТОПИЛОТА: Не удалось запустить Smart Shield Proxy на порту 8089. Проверьте FreeLLMAPI."
    Write-Host "🚨 Прокси 8089 не отвечает!" -ForegroundColor Red
    exit 1
}

# Подгружаем переменные прокси (8089) только в текущий процесс (settings.json и freeland не трогаем)
$cfg = Get-Content "$env:USERPROFILE\.claude\settings.json" | ConvertFrom-Json
if ($cfg.env) {
    $cfg.env.PSObject.Properties | ForEach-Object {
        $val = $_.Value -replace "127\.0\.0\.1:8080", "127.0.0.1:8089" -replace "localhost:8080", "127.0.0.1:8089"
        [Environment]::SetEnvironmentVariable($_.Name, $val, "Process")
    }
}

Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."🚀 Старт 2-часового автопилота (11:10 - 13:10). В очереди 5 задач. При любом сбое сразу напишу."

$tasks = Get-ChildItem "$root\autonomous_tasks\*.txt" | Sort-Object Name
$idx = 0
$failedCount = 0

foreach ($t in $tasks) {
    $idx++
    $promptText = Get-Content $t.FullName -Raw -Encoding UTF8
    $logFile = "$root\logs\$($t.BaseName)_$(Get-Date -Format 'HHmm').log"
    Write-Host "`n▶ Выполняю [$idx/$($tasks.Count)]: $($t.Name)" -ForegroundColor Cyan

    # Запускаем Claude Code с жёстким контролем времени (максимум 25 минут на 1 блок)
    $job = Start-Job -ScriptBlock {
        param($dir, $prompt, $log)
        Set-Location $dir
        claude -p $prompt --dangerously-skip-permissions --strict-mcp-config *>&1 | Out-File -FilePath $log -Encoding UTF8
        return $LASTEXITCODE
    } -ArgumentList $root, $promptText, $logFile

    $finished = Wait-Job $job -Timeout 1500
    if (-not $finished) {
        Stop-Job $job -ErrorAction SilentlyContinue
        Remove-Job $job -Force -ErrorAction SilentlyContinue
        $failedCount++
        Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."⚠️ СБОЙ на этапе [$idx/$($tasks.Count)] ($($t.BaseName)): задача зависла дольше 25 минут и была принудительно перезапущена. Перехожу к следующей."
        Start-Sleep -Seconds 10
        continue
    }

    $exitCode = Receive-Job $job
    Remove-Job $job -Force -ErrorAction SilentlyContinue

    $logTail = if (Test-Path $logFile) { (Get-Content $logFile -Tail 8) -join "`n" } else { "Лог пуст" }
    $hasFatal = ($exitCode -ne 0) -or ($logTail -match "API Error|Context limit reached|Shield exhausted retries|422|429")

    if ($hasFatal) {
        $failedCount++
        $shortErr = ($logTail -replace "`r","" -replace "`n"," | ")
        if ($shortErr.Length -gt 280) { $shortErr = $shortErr.Substring($shortErr.Length - 280) }
        Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."❌ ОШИБКА на этапе [$idx/$($tasks.Count)] ($($t.BaseName)):`n$shortErr`nПерехожу к следующей задаче."
    } else {
        Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."✅ Готов этап [$idx/$($tasks.Count)]: $($t.BaseName). Перехожу к следующему."
    }

    Start-Sleep -Seconds 15
}

if ($failedCount -eq 0) {
    Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."🏁 2-часовой автопилот завершил ВСЕ 5 этапов без единой ошибки!"
} else {
    Send-Tg "????? 1 (5 ??????: ?????, 20 ????? CRM ? ?????????) ????????? ?????????! ???????? ? ????? 2."🏁 2-часовой автопилот завершён. Этапов с ошибками: $failedCount из $($tasks.Count). Подробности в папке logs\."
}
