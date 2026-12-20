"""
Trend Analysis Agent - Analyzes AI, web dev, and social media trends.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class TrendAgent(BaseAgent):
    """
    Trend Analysis Agent - Specialized for AI, web development, and social media trend analysis.
    Uses Groq API for free-tier LLM access.
    """

    AGENT_NAME = "trend"
    SPECIALIZATION = "trend"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "trends"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, focus: Optional[List[str]] = None) -> AgentResult:
        """
        Analyze trends in specified areas.
        focus: list of ['AI', 'web_dev', 'social_media'] - defaults to all
        """
        try:
            self.logger.info("TrendAgent starting...")

            if focus is None:
                focus = ["AI", "web_dev", "social_media"]

            # Create comprehensive prompt
            prompt = (
                "Analyze current trends across these areas:\n"
                f"1. Artificial Intelligence: Latest developments, model releases, industry shifts\n"
                f"2. Web Development: New frameworks, tools, best practices, CSS/JS innovations\n"
                f"3. Social Media: YouTube creator trends, TikTok format evolution, Instagram algorithm changes\n"
                "Provide: top 3 developments per area, impact assessment, and 5 actionable ideas.\n"
                "Use Markdown with clear sections and bullet points. Be concise but comprehensive."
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
                f"trends_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                f"# Trend Analysis\n\n{analysis}\n\nGenerated: {datetime.now().isoformat()}"
            )

            # Send to Telegram
            telegram_text = f"📈 *Trend Analysis*\n\n{analysis[:800]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("TrendAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    def _make_groq_request(
        self,
        messages: List[Dict[str, str]],
        model: str = "llama-3.3-70b-versatile",
        temperature: float = 0.7,
        max_tokens: int = 3000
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