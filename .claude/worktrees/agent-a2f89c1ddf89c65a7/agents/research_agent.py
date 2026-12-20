"""
Research Agent - Specialized for deep research, data gathering, and analysis.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class ResearchAgent(BaseAgent):
    """
    Research Agent - Specialized for deep research, data gathering, and analysis.
    """

    AGENT_NAME = "research"
    SPECIALIZATION = "research"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "research"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, topic: str = "AI trends") -> AgentResult:
        """
        Perform research on specified topic.
        """
        try:
            self.logger.info(f"ResearchAgent starting: topic={topic}")

            # Create comprehensive research prompt
            prompt = (
                f"Conduct in-depth research on '{topic}'. Provide:\n"
                "1. Current state of the topic (2025-2026)\n"
                "2. Key developments and breakthroughs\n"
                "3. Major players and companies involved\n"
                "4. Market impact and adoption trends\n"
                "5. Future projections (1-3 years)\n"
                "6. Key challenges and risks\n"
                "7. Recommended resources and references\n"
                "Use Markdown format with clear sections and bullet points. Be comprehensive but concise."
            )

            messages = [
                {"role": "user", "content": prompt}
            ]

            # Use Groq API
            result = self._make_groq_request(
                messages,
                model="llama-3.1-405b-instruct",
                temperature=0.7,
                max_tokens=5000
            )

            analysis = result.get("choices", [{}])[0].get("message", {}).get("content", "No research found")

            # Save to memory
            memory_file = self._save_to_memory(
                f"research_{topic.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"🔍 *Research on {topic}*\n\n{analysis[:800]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "topic": topic,
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("ResearchAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    def _make_groq_request(
        self,
        messages: List[Dict[str, str]],
        model: str = "llama-3.3-70b-versatile",
        temperature: float = 0.7,
        max_tokens: int = 5000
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