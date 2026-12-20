---
description: Run video processing agent workflow
allowed-tools: Bash, Read, Write
---

# /video — Video Agent Swarm

Execute the full video processing pipeline:

1. **Check video assets** in `assets/videos/` or pending queue
2. **Run trend_agent** to identify best performing formats
3. **Generate script** via Claude Code based on trends
4. **Create thumbnail concept** via design sync
5. **Queue for publishing** via social_agent
6. **Notify** Telegram with status

Use specialized agents via Task tool where available.
Always log results to `memory/` and send Telegram report.
