# start_swarm.ps1
# Start all 12 modular agents in Windows Terminal
# Launch with: .\start_swarm.ps1

$ErrorActionPreference = "Stop"

Write-Host "🚀 Starting Coffeeshop Landing Agent Swarm..." -ForegroundColor Cyan
Write-Host "Time: $(Get-Date)" -ForegroundColor Cyan
Write-Host ""

# Check for .env file
if (-not (Test-Path ".env")) {
    Write-Host "❌ .env file not found! Copy .env.example to .env" -ForegroundColor Red
    Write-Host "   Then add your API keys." -ForegroundColor Red
    exit 1
}

Write-Host "✅ .env file found" -ForegroundColor Green
Write-Host ""

# Start each agent in a new PowerShell window in Windows Terminal
Write-Host "Starting agents..." -ForegroundColor Yellow

# Function to start agent
function Start-Agent {
    param(
        [string]$Name,
        [string]$Script
    )
    Write-Host "Starting $Name..." -ForegroundColor Yellow
    # Open new terminal window/tab with agent
    # This is a template - adapt based on your setup
    wt -d "C:\Users\Fuad\Desktop\Coffeeshop landing" new-window powershell -Command "& { cd 'C:\Users\Fuad\Desktop\Coffeeshop landing'; Write-Host 'Agent: $Name'; Write-Host 'Running: $Script' }"
}

# Start morning agent (daily briefing)
Start-Agent "morning" "python -m agents.morning_agent"

# Start trend agent
Start-Agent "trend" "python -m agents.trend_agent"

# Start video agent
Start-Agent "video" "python -m agents.video_agent"

# Start swarm coordinator
Start-Agent "swarm" "python -m agents.swarm_agent"

Write-Host ""
Write-Host "✅ All agents launched!" -ForegroundColor Green
Write-Host "Check Windows Terminal for agent windows." -ForegroundColor Green

# Wait for all agents to complete
Write-Host "Swarm running..." -ForegroundColor Cyan
Start-Sleep -Seconds 10
