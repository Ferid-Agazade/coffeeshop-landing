"""
Push Agent - Handles autonomous git push workflow.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class PushAgent(BaseAgent):
    """
    Push Agent - Handles autonomous git push workflow with conduit attribution.
    """

    AGENT_NAME = "push"
    SPECIALIZATION = "push"
    REQUIRED_API_KEYS = ["GITHUB_TOKEN"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.repo_path = Path(__file__).parent.parent

    async def run(self, branch: str = "main") -> AgentResult:
        """Push changes to GitHub."""
        try:
            self.logger.info(f"PushAgent starting: branch={branch}")

            # Stage all changes except .env
            import subprocess

            # Get list of changes
            status_result = await self._check_status()

            if not status_result.success or not status_result.data.get("modified_files"):
                return AgentResult.success_result(self.AGENT_NAME, {
                    "branch": branch,
                    "skipped": True,
                    "message": "No changes to push"
                })

            # Stage changes (excluding .env)
            for file in status_result.data.get("modified_files", []):
                if file.startswith("bot/.env") or file == "bot/.env" or "/.env" in file:
                    continue
                subprocess.run(["git", "add", file], cwd=self.repo_path, capture_output=True)

            # Commit with conduit attribution
            commit_msg = f"Autonomous update from {datetime.now().isoformat()[:19]}\n\nCo-Authored-By: Claude Code <noreply@anthropic.com>"
            commit_result = subprocess.run(
                ["git", "commit", "-m", commit_msg],
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=30
            )

            if commit_result.returncode != 0:
                # Check if nothing to commit
                if "nothing to commit" in commit_result.stderr.lower():
                    return AgentResult.success_result(self.AGENT_NAME, {
                        "branch": branch,
                        "skipped": True,
                        "message": "Nothing new to commit"
                    })
                return AgentResult.error_result(self.AGENT_NAME, f"Commit failed: {commit_result.stderr}")

            # Push to branch
            push_result = subprocess.run(
                ["git", "push", "origin", branch],
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=60
            )

            return AgentResult.success_result(self.AGENT_NAME, {
                "branch": branch,
                "commit": commit_result.stdout.strip(),
                "push_success": push_result.returncode == 0,
                "push_output": push_result.stdout.strip()
            })

        except Exception as e:
            self.logger.exception("PushAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _check_status(self) -> AgentResult:
        """Check git status."""
        try:
            import subprocess
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=30
            )

            files = result.stdout.strip().split("\n") if result.stdout.strip() else []
            modified = [f.split()[1] if len(f.split()) > 1 else f.split()[0] for f in files if f and not f.startswith("??")]

            return AgentResult.success_result(self.AGENT_NAME, {
                "status": result.stdout.strip(),
                "modified_files": modified,
                "has_changes": len(modified) > 0 or len(files) > 0
            })
        except Exception as e:
            return AgentResult.error_result(self.AGENT_NAME, str(e))