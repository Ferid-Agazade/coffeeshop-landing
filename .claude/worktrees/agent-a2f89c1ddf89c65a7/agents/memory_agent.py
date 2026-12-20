"""
Memory Management Agent - Manages persistent project memory and state.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class MemoryAgent(BaseAgent):
    """
    Memory Management Agent - Handles project memory, state persistence, and cleanup.
    """

    AGENT_NAME = "memory"
    SPECIALIZATION = "memory"
    REQUIRED_API_KEYS = []

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = Path(__file__).parent.parent / "memory"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, action: str = "sync") -> AgentResult:
        """Manage memory directory."""
        try:
            self.logger.info(f"MemoryAgent starting: action={action}")

            if action == "sync":
                return await self._sync_memory()
            elif action == "list":
                return await self._list_memory_files()
            elif action == "clean":
                return await self._clean_old_memory()
            else:
                return AgentResult.error_result(self.AGENT_NAME, f"Unknown action: {action}")

        except Exception as e:
            self.logger.exception("MemoryAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _sync_memory(self) -> AgentResult:
        """Synchronize memory state."""
        try:
            # Check memory directory structure
            memory_structure = {
                "video": (self.memory_dir / "video").exists(),
                "morning": (self.memory_dir / "morning").exists(),
                "trends": (self.memory_dir / "trends").exists(),
                "reports": (self.memory_dir / "reports").exists(),
                "social": (self.memory_dir / "social").exists()
            }

            missing = [k for k, v in memory_structure.items() if not v]

            for item in missing:
                (self.memory_dir / item).mkdir(exist_ok=True)

            # Check for orphaned files in main memory
            main_files = list(self.memory_dir.glob("*.md"))
            orphan_count = len([f for f in main_files if not any(f.name.startswith(prefix) for prefix in ["memory_", "auto_"])])

            analysis = f"# Memory Sync Report\n\n" \
                      f"📁 Memory structure: {'✅ Complete' if not missing else '❌ Missing: ' + ', '.join(missing)}\n" \
                      f"📄 Main memory files: {len(main_files)}\n" \
                      f"🗑️ Potential orphaned files: {orphan_count}\n\n" \
                      "Recommendations:\n" \
                      "- Archive old memory files\n" \
                      "- Clean up orphaned files\n" \
                      "- Ensure all agents have access"

            # Save to memory
            memory_file = self._save_to_memory(
                f"memory_sync_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"🧠 *Memory Sync*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "action": "sync",
                "memory_structure": memory_structure,
                "missing": missing,
                "orphan_count": orphan_count,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("MemoryAgent sync failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _list_memory_files(self) -> AgentResult:
        """List all memory files."""
        try:
            files = []
            for root, dirs, filenames in os.walk(self.memory_dir):
                for filename in filenames:
                    if filename.endswith('.md'):
                        filepath = Path(root) / filename
                        size = filepath.stat().st_size
                        files.append({
                            "name": filename,
                            "path": str(filepath),
                            "size": size,
                            "size_kb": round(size / 1024, 1)
                        })

            # Sort by size descending
            files.sort(key=lambda x: x["size"], reverse=True)

            analysis = f"# Memory Files List\n\nTotal files: {len(files)}\n\n" + \
                      "\n".join([f"- {f['name']} ({f['size_kb']}KB)" for f in files[:20]])

            # Save to memory
            memory_file = self._save_to_memory(
                f"memory_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"📁 *Memory Files*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "action": "list",
                "files": files,
                "count": len(files),
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("MemoryAgent list failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _clean_old_memory(self) -> AgentResult:
        """Clean up old memory files (older than 30 days)."""
        try:
            from datetime import datetime, timedelta

            cutoff = datetime.now() - timedelta(days=30)
            old_files = []

            for root, dirs, filenames in os.walk(self.memory_dir):
                for filename in filenames:
                    if filename.endswith('.md'):
                        filepath = Path(root) / filename
                        file_time = datetime.fromtimestamp(filepath.stat().st_mtime)
                        if file_time < cutoff:
                            old_files.append(str(filepath))

            # Delete old files
            for filepath in old_files:
                Path(filepath).unlink()

            analysis = f"# Memory Cleanup Report\n\n" \
                      f"🗑️ Deleted old files: {len(old_files)}\n" \
                      "All files older than 30 days have been removed."

            # Save to memory
            memory_file = self._save_to_memory(
                f"memory_clean_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"🧹 *Memory Cleanup*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "action": "clean",
                "deleted_count": len(old_files),
                "deleted_files": old_files,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("MemoryAgent clean failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))