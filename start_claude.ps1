$proxyRunning = Get-NetTCPConnection -LocalPort 31416 -ErrorAction SilentlyContinue
if (-not $proxyRunning) {
    Start-Process python -ArgumentList "scripts\safe_proxy.py" -WindowStyle Minimized
    Start-Sleep -Seconds 2
}
claude --dangerously-skip-permissions


