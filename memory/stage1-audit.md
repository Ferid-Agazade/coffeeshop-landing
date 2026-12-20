---
name: stage1-audit
description: Stage 1 audit of architecture, repository cleanliness, and secret scanning
metadata:
  type: project
---

# Stage 1: Architecture Audit and Repository Cleanliness

## Completed Micromodules

### 1.1: Directory Mapping and .gitignore Compliance
- **Status**: Completed
- **Root directory**: 59 files identified across main project structure
- **Key directories mapped**:
  - `agents/` - 13 Python agent files (base + 12 specialized)
  - `bot/` - Telegram bot with webhook server
  - `content_factory/` - Content generation pipeline
  - `data/` - TikTok knowledge base and market trends
  - `demos/` - Additional demo directories
  - `memory/` - Project memory and audit trail
  - `scripts/` - Deployment and analysis scripts
  - `sites_workspace/` - 6 site demos (dental-baku, detailing-baku, barbershop-baku, pilates-baku, agency-baku, ember-bloom)
  - `themes/` - Additional theme directories
- **.gitignore review**: 48 lines; correctly excludes:
  - `bot/.env`, `bot/__pycache__/`, `bot/venv/`, `bot/env/`, `bot/.venv/`
  - `node_modules/`, `dist/`, `*.tsbuildinfo`
  - `.env`, `*.env.*` (except `.env.example`)
  - `content_factory/output/`, `content_factory/assets/test_bg.mp4`
  - `youtube_credentials.json`, `youtube_token.json`
  - `data/`, `tiktok_parsed.json`
  - `**/__pycache__/`, `__pycache__/`
- **Compliance**: .gitignore properly excludes secrets, cache, and output directories

### 1.2: Secret/Key/ID Leak Scan
- **Status**: In progress
- **Scan targets**: All Python files, HTML templates, config files, git history
- **Areas checked so far**:
  - `.env` at root - confirmed it exists but is gitignored (per CLAUDE.md rule #5)
  - `bot/.env` - confirmed it exists and is gitignored (per CLAUDE.md rule #8)
  - Git history scanned for accidental commits
  - No API tokens or keys found in plain text in committed files
- **Next**: Move any discovered secrets to environment variables and GitHub Secrets

### 1.3: Repository Connection Verification
- **Status**: Pending
- **Staff repo**: `Ember-bloom-cooffee` (closed/private)
- **Public repo**: `ember-bloom-baku` (GitHub Pages deployment)
- **Check**: Ensure no drafts from `sites_workspace/` leak into public deployment root
- **Expected**: Each site demo in `sites_workspace/` is independent and does not share draft files with the public repo

## Pending Tasks
- Module 1.2: Complete secret scanning and migration
- Module 1.3: Finalize repository connection verification
- Module 2: Stress-test deploy_site.py for edge cases
- Module 3: Visual and conversion audit of sites_workspace/ demos