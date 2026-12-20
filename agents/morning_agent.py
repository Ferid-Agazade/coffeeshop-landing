"""
Morning Briefing Agent - Generates daily autonomous briefing using Groq.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime, time
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

# Import required modules
from base_agent import run_agent

class MorningAgent(BaseAgent):
    """
    Morning Briefing Agent - Generates daily autonomous briefing using Groq.
    Runs daily at 02:00 UTC (06:00 Baku time) via GitHub Actions.
    """

    AGENT_NAME = "morning"
    SPECIALIZATION = "morning"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "morning"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, **kwargs) -> AgentResult:
        """
        Generate morning briefing with trends in AI, web dev, and social media.
        """
        try:
            self.logger.info("MorningAgent starting...")

            # Check if this should run (daily at 06:00 Baku time)
            now = datetime.now()
            baku_time = now.astimezone()  # This is tricky in Windows, better to use UTC

            # For now, assume we run daily
            self.logger.info("Generating morning briefing")

            # Create prompt for Groq
            prompt = (
                "Generate a comprehensive morning briefing for a tech entrepreneur covering:\n"
                "1. Top 3 AI developments from the past 24 hours\n"
                "2. Top 3 web development innovations\n"
                "3. Top 3 social media trends (YouTube, TikTok, Instagram)\n"
                "4. 5 actionable ideas/scenarios for content creation\n"
                "5. Key metrics to watch today\n"
                "Use Markdown format with clear sections and bullet points."
            )

            messages = [
                {"role": "user", "content": prompt}
            ]

            # Use Groq API
            result = self._make_groq_request(
                messages,
                model="llama-3.1-405b-instruct",
                temperature=0.7,
                max_tokens=3000
            )

            analysis = result.get("choices", [{}])[0].get("message", {}).get("content", "No analysis")

            # Save to memory
            memory_file = self._save_to_memory(
                f"morning_briefing_{datetime.now().strftime('%Y%m%d')}.md",
                f"# Daily Morning Briefing\n\n{analysis}\n\nGenerated: {datetime.now().isoformat()}"
            )

            # Send to Telegram
            telegram_text = f"🌅 *Daily Morning Briefing*\n\n{analysis[:1000]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("MorningAgent failed")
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