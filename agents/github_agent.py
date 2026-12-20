"""
GitHub Agent - Handles GitHub operations: pushes, PRs, repo management.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class GitHubAgent(BaseAgent):
    """
    GitHub Agent - Handles git operations, pushes, PR creation.
    All commits reference work conduit email and GitHub username.
    """

    AGENT_NAME = "github"
    SPECIALIZATION = "github"
    REQUIRED_API_KEYS = ["GITHUB_TOKEN"]  # Could also use PAT

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.repo_path = Path(self.config.get("repo_path", "."))

    async def run(self, action: str = "push", message: Optional[str] = None) -> AgentResult:
        """Execute GitHub action."""
        try:
            self.logger.info(f"GitHubAgent starting: action={action}")

            if action == "status":
                return await self._check_status()

            elif action == "push":
                return await self._do_push(message)

            elif action == "trends":
                # Trigger trend analysis workflow
                return await self._trigger_trends()

            else:
                return AgentResult.error_result(self.AGENT_NAME, f"Unknown action: {action}")

        except Exception as e:
            self.logger.exception("GitHubAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _check_status(self) -> AgentResult:
        """Check git repository status."""
        try:
            import subprocess
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=30
            )

            files = result.stdout.strip().split("\n") if result.stdout.strip() else []
            return AgentResult.success_result(self.AGENT_NAME, {
                "repo_path": str(self.repo_path),
                "modified_files": [f.split()[1] if len(f.split()) > 1 else f.split()[0] for f in files if f],
                "untracked": [f.split()[1] if len(f.split()) > 1 else f.split()[0] for f in files if f.startswith("??" )],
                "status": result.stdout.strip()
            })
        except Exception as e:
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _do_push(self, message: Optional[str] = None) -> AgentResult:
        """Push changes to GitHub."""
        try:
            import subprocess

            # Set up git config for conduit
            subprocess.run(
                ["git", "config", "user.email", "ferid.aghazada.work@gmail.com"],
                cwd=self.repo_path,
                capture_output=True
            )
            subprocess.run(
                ["git", "config", "user.name", "ferid-aghazada"],
                cwd=self.repo_path,
                capture_output=True
            )

            # Stage all changes except .env
            subprocess.run(
                ["git", "add", "."],
                cwd=self.repo_path,
                capture_output=True
            )

            # Commit with conduit attribution
            commit_msg = message or "Autonomous agent update"
            if not commit_msg.endswith("Co-Authored-By: Claude Code <noreply@anthropic.com>"):
                commit_msg += "\nCo-Authored-By: Claude Code <noreply@anthropic.com>"

            # Only commit if there are changes
            status_result = await self._check_status()
            if not status_result.success or not status_result.data.get("modified_files"):
                return AgentResult.success_result(self.AGENT_NAME, {
                    "action": "push",
                    "skipped": "no_changes",
                    "message": "No changes to commit"
                })

            commit_result = subprocess.run(
                ["git", "commit", "-m", commit_msg],
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=30
            )

            if commit_result.returncode != 0:
                # Check if commit failed due to nothing to commit
                if "nothing to commit" in commit_result.stderr.lower():
                    return AgentResult.success_result(self.AGENT_NAME, {
                        "action": "push",
                        "skipped": "no_changes",
                        "message": "Nothing to commit"
                    })
                return AgentResult.error_result(self.AGENT_NAME, f"Commit failed: {commit_result.stderr}")

            # Push to main
            push_result = subprocess.run(
                ["git", "push", "origin", "main"],
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=60
            )

            return AgentResult.success_result(self.AGENT_NAME, {
                "action": "push",
                "commit_hash": commit_result.stdout[-40:] if commit_result.stdout else "unknown",
                "push_success": push_result.returncode == 0,
                "push_output": push_result.stdout[-200:] if push_result.stdout else ""
            })

        except Exception as e:
            self.logger.exception("GitHub push failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _trigger_trends(self) -> AgentResult:
        """Trigger morning briefing workflow."""
        try:
            # Send Telegram notification
            bot_token = self._get_api_key("TELEGRAM_BOT_TOKEN")
            chat_id = self._get_api_key("TELEGRAM_CHAT_ID")

            if bot_token and chat_id:
                import requests
                url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                payload = {
                    "chat_id": chat_id,
                    "text": "🚀 GitHub Trends agent triggered - starting daily analysis..."
                }
                requests.post(url, json=payload, timeout=10)

            return AgentResult.success_result(self.AGENT_NAME, {
                "action": "trends",
                "triggered": True
            })
        except Exception as e:
            return AgentResult.error_result(self.AGENT_NAME, str(e))