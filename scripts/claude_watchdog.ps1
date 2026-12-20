$Host.UI.RawUI.WindowTitle = "Claude Code & FreeLLMAPI Watchdog"
$projectDir = "C:\Users\Fuad\Desktop\Coffeeshop landing"
$proxyUrl = "http://" + "127.0.0.1:8080/v1/models"

Write-Host "🛡️ Агент-сторож запущен! Слежу за FreeLLMAPI (8080) и процессом Claude Code..." -ForegroundColor Green

while ($true) {
    # 1. Проверяем, жив ли прокси FreeLLMAPI на порту 8080
    $proxyAlive = $false
    try {
        $resp = Invoke-RestMethod -Uri $proxyUrl -TimeoutSec 4 -ErrorAction Stop
        if ($resp.data.Count -gt 0) {
            $proxyAlive = $true
        }
    } catch {
        $proxyAlive = $false
    }

    if (-not $proxyAlive) {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] ⚠️ FreeLLMAPI не отвечает или нет моделей. Перезапускаю прокси..." -ForegroundColor Yellow
        Get-Process -Name "*FreeLLM*" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
        $exe = Get-ChildItem "$env:LOCALAPPDATA\Programs", "$env:USERPROFILE\Desktop", "$env:USERPROFILE\OneDrive\Desktop" -Filter "*FreeLLM*.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($exe) {
            Start-Process $exe.FullName
            Start-Sleep -Seconds 6
        }
    }

    # 2. Проверяем, не упал ли процесс Claude Code (если был запущен)
    $claudeProcs = Get-Process -Name "claude*" -ErrorAction SilentlyContinue
    if (-not $claudeProcs) {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 🔄 Процесс Claude Code не найден. Поднимаю в лёгком режиме (--continue --strict-mcp-config)..." -ForegroundColor Cyan
        $cmd = "Set-Location '$projectDir'; claude --dangerously-skip-permissions --strict-mcp-config --continue"
        Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $cmd
        Start-Sleep -Seconds 10
    }

    Start-Sleep -Seconds 15
}