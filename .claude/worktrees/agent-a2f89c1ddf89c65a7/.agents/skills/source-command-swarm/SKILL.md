---
name: "source-command-swarm"
description: "Launch swarm of specialized agents"
---

# source-command-swarm

Use this skill when the user asks to run the migrated source command `swarm`.

## Command Template

# /swarm — Launch Multi-Agent Swarm

Deploy the full 12-agent swarm:

1. **Spawn all specialized agents** via Task tool
2. **Base class:** `agents/base_agent.py`
3. **Each agent** uses own free API key from `.env` (Groq/OpenRouter)
4. **Run tasks** in parallel where possible
5. **Consolidate** reports into single Telegram message
6. **Log** to memory directory

**Agent specializations:** video, morning, trend, report, github, web, social, memory, push, swarm, research, analytics.

Agent communication via shared `memory/` directory only. No direct inter-process state.
