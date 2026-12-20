---
name: "source-command-push"
description: "Push changes to GitHub via conduit"
---

# source-command-push

Use this skill when the user asks to run the migrated source command `push`.

## Command Template

# /push — Push to GitHub

Commit and push all autonomous work:

1. **Stage changes** excluding `.env` (protected)
2. **Commit** with: `Co-Authored-By: Codex <noreply@anthropic.com>`
3. **Push** to `main` branch of `ferid-aghazada/Coffeeshop landing`
4. **Create PR** if branch differs
5. **Notify** Telegram with commit hash & status
6. **Trigger** GitHub Actions if workflow changed

All commits reference work conduit: ferid.aghazada.work@gmail.com, GitHub: ferid-aghazada.
