---
description: Push changes to GitHub via conduit
allowed-tools: Bash, Read, Write
---

# /push — Push to GitHub

Commit and push all autonomous work:

1. **Stage changes** excluding `.env` (protected)
2. **Commit** with: `Co-Authored-By: Claude Code <noreply@anthropic.com>`
3. **Push** to `main` branch of `ferid-aghazada/Coffeeshop landing`
4. **Create PR** if branch differs
5. **Notify** Telegram with commit hash & status
6. **Trigger** GitHub Actions if workflow changed

All commits reference work conduit: ferid.aghazada.work@gmail.com, GitHub: ferid-aghazada.
