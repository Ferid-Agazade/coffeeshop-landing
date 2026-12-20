# Eternal Autopilot for Baku Coffee Shop Landing.
# Launches 4 background agents, proxy, and Claude Code restart loop.

# Project root
$ROOT = "C:\Users\Fuad\Desktop\Coffeeshop landing"

Write-Host "=========================================="
Write-Host "Eternal Autopilot system start"
Write-Host "=========================================="
Write-Host ""

# Step 1: Launch Smart Shield Proxy (port 8089 -> 8080)
Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Starting Smart Shield Proxy on port 8089..."
pythonw.exe "$ROOT\scripts\smart_shield_proxy.py" > $null 2>&1
Write-Host "  Proxy running in background"
Start-Sleep -Seconds 3

# Step 2: Launch Watchdog agent (port monitoring 8080/8089)
Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Starting Watchdog agent..."
pythonw.exe "$ROOT\agents_system\agent_watchdog.py" > $null 2>&1
Write-Host "  Watchdog running in background"
Start-Sleep -Seconds 3

# Step 3: Launch Baku Hunter agent (daily CRM collection)
Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Starting Baku Hunter agent..."
pythonw.exe "$ROOT\agents_system\agent_baku_hunter.py" > $null 2>&1
Write-Host "  Baku Hunter running in background"
Start-Sleep -Seconds 3

# Step 4: Launch Reels Daily agent (daily scenarios for Telegram)
Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Starting Reels Daily agent..."
pythonw.exe "$ROOT\agents_system\agent_reels_daily.py" > $null 2>&1
Write-Host "  Reels Daily running in background"
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "[$(Get-Date -Format 'HH:mm:ss')] All 4 agents running in background."
Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Starting Claude Code restart loop..."
Write-Host ""

# Main loop: Claude Code restart loop
$claudeLoopCount = 0
while ($true) {
    $claudeLoopCount++
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Claude Code cycle #$claudeLoopCount — $(Get-Date -Format 'HH:mm:ss')"

    # Run Claude Code with flags
    $claudeArgs = "--dangerously-skip-permissions --strict-mcp-config"
    & claude $claudeArgs > $null 2>&1

    # After Claude Code ends — pause before restart
    $restartWait = 300  # 5 minutes
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Claude Code finished. Restarting in $($restartWait/60) min..."
    Start-Sleep -Seconds $restartWait
}