$ErrorActionPreference = "Stop"
$ProjectDir = "C:\Users\Fuad\Desktop\Coffeeshop landing"
$TargetFile = Join-Path $ProjectDir "scripts\bot_commands_upgrade.py"

$clip = Get-Clipboard -Raw
if ([string]::IsNullOrWhiteSpace($clip)) {
    Write-Host "[ERROR] Буфер обмена пуст. Сначала скопируйте Python-код от Claude Web (Ctrl+C)." -ForegroundColor Red
    exit 1
}

$cleanCode = $clip.Trim()
if ($cleanCode -match '(?s)^```(?:python|py)?\s*(.*?)\s*```$') {
    $cleanCode = $matches[1].Trim()
}

[System.IO.File]::WriteAllText($TargetFile, $cleanCode + "`n", (New-Object System.Text.UTF8Encoding($false)))
Write-Host "[OK] Код от Claude Web (3) сохранён в $TargetFile" -ForegroundColor Green

$notify = Join-Path $ProjectDir "scripts\notify_telegram.py"
if (Test-Path $notify) {
    & python $notify "Claude Web: код обновления бота (/sites, /lead, /morning, /health) сохранён в scripts/bot_commands_upgrade.py."
}
