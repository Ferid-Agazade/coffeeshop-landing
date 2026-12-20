Set-Location "C:\Users\Fuad\Desktop\Coffeeshop landing"

# Поднимаем бронещит 8089 (анти-429/422/502/503 + Telegram SOS)
$proxyAlive = Test-NetConnection -ComputerName 127.0.0.1 -Port 8089 -InformationLevel Quiet -WarningAction SilentlyContinue
if (-not $proxyAlive) {
    Start-Process pythonw.exe -ArgumentList "scripts\smart_shield_proxy.py" -WorkingDirectory "C:\Users\Fuad\Desktop\Coffeeshop landing"
    Start-Sleep -Seconds 2
}

# Включаем максимальный бюджет глубокого размышления (аналог High/Extra High) и направляем через бронещит
$env:ANTHROPIC_BASE_URL = "http://127.0.0.1:8089"
$env:MAX_THINKING_TOKENS = "32000"

Write-Host "=== CLAUDE CODE PRO (9/10 MODE + MAX THINKING + SHIELD 8089) ===" -ForegroundColor Green
claude --dangerously-skip-permissions --strict-mcp-config
