# AGENTS.md — Coffeeshop Landing

## Mission
Fully autonomous management from Telegram. Laptop-off capable.

## Work Conduit
- Email: ferid.aghazada.work@gmail.com
- GitHub: ferid-aghazada
- Telegram ID: 1646307627

## Hard Rules
1. Autonomy: fully autonomous from Telegram, no human-in-loop; outputs self-contained.
2. Attribution: commit ends `Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>`; Telegram msgs tag `Project: Coffeeshop Landing`; workflows use conduit identity.
3. Reports: daily briefing 09:30 Baku (05:30 UTC) → Telegram 1646307627, Markdown. Never send elsewhere without approval.
4. Agents: 12 specialized agents + `base_agent.py`; separate free-tier keys each; never share in one process; free tiers = Groq (LLM), OpenRouter (fallback).
5. Keys: `.env` at root; `.env.example` template only; never commit `.env`.
6. Workflows: daily 05:30 UTC trends (AI/web/social) via Groq → Telegram by 09:30 Baku; secrets in GitHub Secrets.
7. Architecture: agents communicate via `memory/`; `start_swarm.ps1` launches all; `base_agent.py` shared base.
8. Bot: token in `bot/.env`; respects conduit ID; voice via Whisper; text via Codex; Windows resolves `Codex` via `shutil.which`.
9. Quality: Python `if __name__ == "__main__"` guard; shell `set -euo pipefail`; no hardcoded paths outside `.env`; validate before send.
10. Emergency: `/shutdown` on Telegram disables autonomy; state persists in `memory/`.
11. **Multi-AI SDK Rule**: For Google Gemini, **always use `google-genai` SDK** (`from google import genai`, `client = genai.Client()`). **Never use legacy `google-generativeai`**. Add `google-genai` to `requirements.txt` and `bot/requirements.txt`.
12. **MODULE 1 - TELEGRAM REPORTING RULE**: Any task, script, orchestrator, deployment, or agent launch MUST end with a structured report with links and statuses in Telegram via notify_tg.py. This is a hard system rule - no exceptions.

## Structure
`index.html` · `bot/` (bridge) · `agents/` (12+base) · `.github/workflows/` (main.yml, telegram_cloud_assistant.yml) · `memory/` · `.env`

## GitHub Secrets
`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `GROQ_API_KEY`, `OPENAROUTER_API_KEY` in repo settings.

## Quick Start (Telegram)
`/start` → text → `Codex -p`; voice → transcribed+executed; `/agent1`–`/agent12` routes to agents.
## ЖЕСТКОЕ ПРАВИЛО ПАМЯТИ И КОНТЕКСТА (ANTI-AUTOCOMPACT)
1. ЗАПРЕЩЕНО вызывать инструмент Read для файлов формата .html, .css и .js целиком или пачками.
2. Любой анализ структуры HTML и любые правки в сайтах выполняй ТОЛЬКО через короткие одноразовые Python-скрипты в Bash (после выполнения временный .py скрипт удаляй).
3. Если нужно посмотреть фрагмент файла, выводи через Python только нужные 20-30 строк по тегу или классу.
4. Никогда не изменяй ~/.claude/settings.json и настройку freeland.
5. Для git push очищай переменные GITHUB_TOKEN и GH_TOKEN и используй системный gh auth setup-git (без force push).

## SYSTEM OVERRIDE: NO LARGE FILE READS & NO 403 PUSH
- You are STRICTLY FORBIDDEN from reading .html, .css, .js files.
- Always inspect and modify website files using short one-liner Python scripts via Bash, then delete the temporary .py file.
- Never touch ~/.claude/settings.json or the freeland configuration.
- Before any git push, clear GITHUB_TOKEN and GH_TOKEN in the shell environment and use gh auth setup-git.
