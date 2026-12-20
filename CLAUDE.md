# ПРОТОКОЛ ПРОЕКТА (ОБНОВЛЕНО 20.12.2026)

1. СРЕДА И ЗАПРЕТЫ:
- Корень: C:\Users\Fuad\Desktop\Coffeeshop landing
- НИКОГДА не менять настройку `freeland` в ~/.claude/settings.json.
- ЗАПРЕЩЕНО читать большие .html/.css/.js через Read — только Python-скрипты через Bash.
- ЗАПРЕЩЕНО использовать `git push --force`.
- ЗАПРЕЩЕНО перезаписывать `sites_workspace/agency-baku/index.html` (эталон RENANDO: 30/60/90/150 AZN, AZ/RU/EN).

2. АРМИЯ АГЕНТОВ И УПРАВЛЕНИЕ:
- Все рутинные проверки и деплой идут через `python -m agent_army.orchestrator all --act --notify` или пульт `Agent_Army_Console.bat` на рабочем столе.
- Любой скрипт или агент при завершении или сбое (правило 95/5) отправляет отчет в Telegram (Chat ID: 1646307627) через `scripts/notify_telegram.py`.

3. СТИЛЬ ТЕКСТОВ (ФИЛЬТР 80/20 WP:AISIGNS):
- Писать кратко, живо, с конкретными цифрами. Запрещены ИИ-клише, канцелярит, конструкции «не просто X, а Y», тройки прилагательных и длинные тире.