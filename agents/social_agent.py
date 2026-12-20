"""
Social Media Agent - Handles social media analytics and posting.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class SocialAgent(BaseAgent):
    """
    Social Media Agent - Handles social media analytics and content distribution.
    """

    AGENT_NAME = "social"
    SPECIALIZATION = "social"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "social"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, platform: str = "all", task: str = "analyze") -> AgentResult:
        """
        Perform social media tasks.
        platforms: 'YouTube', 'TikTok', 'Instagram', 'all'
        task: 'analyze', 'post', 'schedule', 'optimize'
        """
        try:
            self.logger.info(f"SocialAgent starting: platform={platform}, task={task}")

            if task == "analyze":
                return await self._analyze_social(platform)
            elif task == "post":
                return await self._post_content(platform)
            elif task == "optimize":
                return await self._optimize_social(platform)
            else:
                return AgentResult.error_result(self.AGENT_NAME, f"Unknown task: {task}")

        except Exception as e:
            self.logger.exception("SocialAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _analyze_social(self, platform: str) -> AgentResult:
        """Analyze social media trends."""
        try:
            # Use Groq for analysis
            prompt = f"Analyze current trends for {platform} social media platform. Provide:\n" \
                    "1. Top performing content types\n" \
                    "2. Engagement patterns\n" \
                    "3. Algorithm changes\n" \
                    "4. Content strategy recommendations\n" \
                    "Use Markdown format with clear sections."

            messages = [
                {"role": "user", "content": prompt}
            ]

            result = self._make_groq_request(messages)
            analysis = result.get("choices", [{}])[0].get("message", {}).get("content", "No analysis")

            # Save to memory
            memory_file = self._save_to_memory(
                f"social_analysis_{platform}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"📱 *Social Analysis*\n\n{analysis[:800]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "platform": platform,
                "task": "analyze",
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("SocialAgent analyze failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _post_content(self, platform: str) -> AgentResult:
        """Prepare content for posting."""
        try:
            # For now, generate content ideas
            content_ideas = [
                "New AI tool demo video",
                "Morning routine optimization tips",
                "Web dev latest frameworks",
                "Productivity hacks for entrepreneurs",
                "Coffee shop content creation tips"
            ]

            # Save to memory
            memory_file = self._save_to_memory(
                f"social_content_{platform}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                f"# Content Ideas for {platform}\n\n" + "\n".join([f"- {idea}" for idea in content_ideas])
            )

            # Send to Telegram
            telegram_text = f"📝 *Content Ideas for {platform}*\n\n" + "\n".join([f"- {idea}" for idea in content_ideas[:3]])
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "platform": platform,
                "task": "post",
                "content_ideas": content_ideas,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("SocialAgent post failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _optimize_social(self, platform: str) -> AgentResult:
        """Optimize social media strategy."""
        try:
            # Generate optimization suggestions
            suggestions = [
                "Post consistently at optimal times (9AM, 1PM, 5PM)",
                "Use trending hashtags and challenges",
                "Create engaging thumbnails",
                "Utilize stories and reels more frequently",
                "Engage with audience via polls and Q&As"
            ]

            analysis = f"# Social Media Optimization for {platform}\n\n" + \
                      "\n".join([f"- {suggestion}" for suggestion in suggestions])

            # Save to memory
            memory_file = self._save_to_memory(
                f"social_optimization_{platform}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"⚡ *Social Optimization for {platform}*\n\n" + \
                           "\n".join([f"- {suggestion}" for suggestion in suggestions[:3]])
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "platform": platform,
                "task": "optimize",
                "suggestions": suggestions,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("SocialAgent optimize failed")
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