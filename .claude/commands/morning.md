---
description: Generate daily morning briefing via Groq
allowed-tools: Bash, Read, Write, WebFetch
---

# /morning — Daily Morning Briefing

Generate today's autonomous morning report:

1. **Fetch trends** via Groq LLM (free tier):
   - AI developments
   - Web dev innovations
   - Social media trends (YouTube, TikTok, Instagram)
2. **Analyze** with specialized agents
3. **Generate** top 5 ideas & scenarios
4. **Send** to Telegram ID 1646307627
5. **Save** to memory

Workflow: GitHub Actions runs at 02:00 UTC → completes by 08:30 Baku time.
Use `--dangerously-skip-permissions` for autonomous execution.
