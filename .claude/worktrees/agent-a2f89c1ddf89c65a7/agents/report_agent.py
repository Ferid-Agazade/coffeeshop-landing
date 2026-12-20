"""
Report Generation Agent - Creates and sends daily reports via Telegram.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class ReportAgent(BaseAgent):
    """
    Report Generation Agent - Specialized for creating and sending reports.
    """

    AGENT_NAME = "report"
    SPECIALIZATION = "report"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "reports"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, report_type: str = "daily", data: Optional[Dict[str, Any]] = None) -> AgentResult:
        """Generate report and send to Telegram."""
        try:
            self.logger.info(f"ReportAgent starting for {report_type}")

            if data is None:
                # Load all trend and morning data from memory
                report_data = self._load_recent_data()
            else:
                report_data = data

            # Generate report
            report_text = self._generate_report_text(report_type, report_data)

            self._send_to_telegram(report_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "report_type": report_type,
                "report_length": len(report_text),
                "sent": True
            })

        except Exception as e:
            self.logger.exception("ReportAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    def _load_recent_data(self) -> Dict[str, Any]:
        """Load recent trend and morning data from memory."""
        data = {}

        # Load most recent morning briefing
        morning_files = sorted(
            (self.memory_dir.parent / "morning").glob("morning_briefing_*.md"),
            reverse=True
        )
        if morning_files:
            data["morning"] = morning_files[0].read_text(encoding="utf-8")

        # Load most recent trends
        trend_files = sorted(
            (self.memory_dir.parent / "trends").glob("trends_*.md"),
            reverse=True
        )
        if trend_files:
            data["trends"] = trend_files[0].read_text(encoding="utf-8")

        return data

    def _generate_report_text(self, report_type: str, data: Dict[str, Any]) -> str:
        """Generate formatted report text."""
        sections = []

        if report_type == "daily":
            sections.append("📊 *Daily Report*")
            sections.append(f"📅 Date: {datetime.now().strftime('%Y-%m-%d')}")
            sections.append("")

            if "morning" in data:
                sections.append("## 🌅 Morning Briefing")
                sections.append(data["morning"][:1500])

            if "trends" in data:
                sections.append("\n## 📈 Trends")
                sections.append(data["trends"][:1500])

        return "\n".join(sections)