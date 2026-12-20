@echo off
"title AI Flow Lab - Agent Army Master Launcher"
cd /d "C:\Users\Fuad\Desktop\Coffeeshop landing"

echo.
echo ============================================
echo   AI FLOW LAB - Agent Army Master Launcher
echo ============================================
echo.
echo 1. Full agent army check and report
echo 2. Run all 12 agents
echo 3. Check GitHub Pages status
echo 4. Run reels factory
echo 5. Deploy niche-perfume-baku
echo 6. Deploy all sites
echo 7. Run morning briefing
echo 8. Run custom prompt
echo 0. Exit
echo.
set /p choice="Выберите опцию (0-8): "

goto %choice%

:1
echo.
echo Running full agent army check...
python -m agent_army.orchestrator all --act --notify
goto end

:2
echo.
echo Running all 12 agents...
python -m agent_army.orchestrator run all
goto end

:3
echo.
echo Checking GitHub Pages status...
python -c "import requests; sites=['agency-baku','barbershop-baku','dental-baku','detailing-baku','pilates-baku','portfolio-baku','ember-bloom','ember-bloom-baku','ember-bloom-original','niche-perfume-baku']; [print(f'{s}: {requests.get(f\"https://ferid-agazade.github.io/{s}/\",timeout=10).status_code}' ) for s in sites]"
goto end

:4
echo.
echo Running reels factory...
python scripts/reels_factory.py
goto end

:5
echo.
echo Deploying niche-perfume-baku...
python scripts/deploy_site.py niche-perfume-baku
goto end

:6
echo.
echo Deploying all sites...
for %s in (agency-baku barbershop-baku dental-baku detailing-baku pilates-baku portfolio-baku ember-bloom ember-bloom-baku ember-bloom-original niche-perfume-baku) do (
    echo.
    echo Deploying %s...
    python scripts/deploy_site.py %s
)
goto end

:7
echo.
echo Running morning briefing...
python -c "import asyncio; from agents.morning_agent import MorningAgent; asyncio.run(MorningAgent().run(task='briefing'))"
goto end

:8
echo.
echo Enter custom prompt number (1-40) from master_panel.py:
set /p custprompt="Ваш выбор: "
if defined custprompt (
    python -c "import sys; sys.path.insert(0, r'.'); exec(open('master_panel.py').read())" 2>&1 | findstr /i "выполнено\|успех\|задача" || echo Custom prompt processing...
)
goto end

:0
echo.
echo Exiting...
exit /b 0

:end
echo.
pause