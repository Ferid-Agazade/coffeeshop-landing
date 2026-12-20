# CLAUDE.md — Coffeeshop Landing

## Mission
Fully autonomous management from Telegram. Laptop-off capable.

## Work Conduit
- Email: ferid.aghazada.work@gmail.com
- GitHub: ferid-aghazada
- Telegram ID: 1646307627

## Hard Rules
1. Autonomy: fully autonomous from Telegram, no human-in-loop; outputs self-contained.
2. Attribution: commit ends `Co-Authored-By: Claude Code <noreply@anthropic.com>`; Telegram msgs tag `Project: Coffeeshop Landing`; workflows use conduit identity.
3. Reports: daily briefing 09:30 Baku (05:30 UTC) → Telegram 1646307627, Markdown. Never send elsewhere without approval.
4. Agents: 12 specialized agents + `base_agent.py`; separate free-tier keys each; never share in one process; free tiers = Groq (LLM), OpenRouter (fallback).
5. Keys: `.env` at root; `.env.example` template only; never commit `.env`.
6. Workflows: daily 05:30 UTC trends (AI/web/social) via Groq → Telegram by 09:30 Baku; secrets in GitHub Secrets.
7. Architecture: agents communicate via `memory/`; `start_swarm.ps1` launches all; `base_agent.py` shared base.
8. Bot: token in `bot/.env`; respects conduit ID; voice via Whisper; text via Claude Code; Windows resolves `claude` via `shutil.which`.
9. Quality: Python `if __name__ == "__main__"` guard; shell `set -euo pipefail`; no hardcoded paths outside `.env`; validate before send.
10. Emergency: `/shutdown` on Telegram disables autonomy; state persists in `memory/`.
11. **Multi-AI SDK Rule**: For Google Gemini, **always use `google-genai` SDK** (`from google import genai`, `client = genai.Client()`). **Never use legacy `google-generativeai`**. Add `google-genai` to `requirements.txt` and `bot/requirements.txt`.

## Structure
`index.html` · `bot/` (bridge) · `agents/` (12+base) · `.github/workflows/` (main.yml, telegram_cloud_assistant.yml) · `memory/` · `.env`

## GitHub Secrets
`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `GROQ_API_KEY`, `OPENAROUTER_API_KEY` in repo settings.

## Quick Start (Telegram)
`/start` → text → `claude -p`; voice → transcribed+executed; `/agent1`–`/agent12` routes to agents.