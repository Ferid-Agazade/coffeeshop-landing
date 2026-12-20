"""
Analytics Agent - Specialized for metrics, performance analysis, and data insights.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class AnalyticsAgent(BaseAgent):
    """
    Analytics Agent - Specialized for metrics, performance analysis, and data insights.
    """

    AGENT_NAME = "analytics"
    SPECIALIZATION = "analytics"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "analytics"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, report_type: str = "daily") -> AgentResult:
        """
        Generate analytics report.
        """
        try:
            self.logger.info(f"AnalyticsAgent starting: report_type={report_type}")

            # Create analytics prompt
            prompt = (
                f"Generate a comprehensive analytics report for {report_type} period covering:\n"
                "1. Website performance metrics (traffic, engagement, conversions)\n"
                "2. Social media engagement metrics (likes, shares, comments)\n"
                "3. Content performance analysis\n"
                "4. Trend analysis and forecasting\n"
                "5. Key performance indicators (KPIs) to track\n"
                "6. Recommendations for improvement\n"
                "Use Markdown format with clear sections, tables, and bullet points."
            )

            messages = [
                {"role": "user", "content": prompt}
            ]

            # Use Groq API
            result = self._make_groq_request(
                messages,
                model="llama-3.1-405b-instruct",
                temperature=0.7,
                max_tokens=4000
            )

            analysis = result.get("choices", [{}])[0].get("message", {}).get("content", "No analytics available")

            # Save to memory
            memory_file = self._save_to_memory(
                f"analytics_{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"📊 *Analytics Report ({report_type})*\n\n{analysis[:800]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "report_type": report_type,
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("AnalyticsAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    def _make_groq_request(
        self,
        messages: List[Dict[str, str]],
        model: str = "llama-3.3-70b-versatile",
        temperature: float = 0.7,
        max_tokens: int = 4000
    ) -> Dict[str, Any]:
        """Make request to Groq API (OpenAI-compatible endpoint)."""
        api_key = self._get_api_key("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not set in environment")

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        response = requests.post(url, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        return response.json()