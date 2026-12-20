"""
Base Agent Class for all specialized agents.
Provides common functionality: config loading, logging, memory access, API clients.
"""

import os
import json
import logging
import asyncio
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass, asdict

import requests
from dotenv import load_dotenv

# Load environment variables from .env at project root
# Resolve PROJECT_ROOT: handle both package and direct imports
try:
    from agents.__init__ import PROJECT_ROOT as _PKG_ROOT
    PROJECT_ROOT = Path(_PKG_ROOT).parent
except ImportError:
    PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class AgentResult:
    """Standardized result structure for all agents."""
    agent_name: str
    success: bool
    data: Dict[str, Any]
    timestamp: str
    error: Optional[str] = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=2)

    @classmethod
    def success_result(cls, agent_name: str, data: Dict[str, Any]) -> "AgentResult":
        return cls(
            agent_name=agent_name,
            success=True,
            data=data,
            timestamp=datetime.now().isoformat()
        )

    @classmethod
    def error_result(cls, agent_name: str, error: str) -> "AgentResult":
        return cls(
            agent_name=agent_name,
            success=False,
            data={},
            timestamp=datetime.now().isoformat(),
            error=error
        )


class BaseAgent(ABC):
    """
    Abstract base class for all specialized agents.
    Each agent must implement run() method and define its specialization.
    """

    # Override in subclasses
    AGENT_NAME: str = "base"
    SPECIALIZATION: str = "general"
    REQUIRED_API_KEYS: List[str] = []

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.logger = self._setup_logger()
        self.memory_dir = PROJECT_ROOT / "memory"
        self.memory_dir.mkdir(exist_ok=True)

        # Validate API keys
        self._validate_api_keys()

    def _setup_logger(self) -> logging.Logger:
        """Setup agent-specific logger."""
        logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f"%(asctime)s - [%(name)s] - %(levelname)s - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger

    def _validate_api_keys(self):
        """Check that required API keys are available."""
        missing = [key for key in self.REQUIRED_API_KEYS if not os.getenv(key)]
        if missing:
            self.logger.warning(f"Missing API keys: {missing}. Agent may fail.")

    def _get_api_key(self, key_name: str) -> Optional[str]:
        """Get API key from environment."""
        return os.getenv(key_name)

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

    def _make_openrouter_request(
        self,
        messages: List[Dict[str, str]],
        model: str = "google/gemini-2.0-flash-exp:free",
        temperature: float = 0.7,
        max_tokens: int = 4000
    ) -> Dict[str, Any]:
        """Make request to OpenRouter API (fallback)."""
        api_key = self._get_api_key("OPENAROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENAROUTER_API_KEY not set in environment")

        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/ferid-aghazada",
            "X-Title": "Coffeeshop Landing Agent"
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

    def _send_to_telegram(self, text: str) -> bool:
        """Send message to Telegram via bot."""
        bot_token = self._get_api_key("TELEGRAM_BOT_TOKEN")
        chat_id = self._get_api_key("TELEGRAM_CHAT_ID")
        if not bot_token or not chat_id:
            self.logger.error("Telegram credentials not configured")
            return False

        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }

        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            return response.json().get("ok", False)
        except Exception as e:
            self.logger.error(f"Failed to send to Telegram: {e}")
            return False

    def _save_to_memory(self, filename: str, content: str) -> Path:
        """Save content to memory directory."""
        filepath = self.memory_dir / filename
        filepath.write_text(content, encoding="utf-8")
        self.logger.info(f"Saved to memory: {filepath}")
        return filepath

    def _read_from_memory(self, filename: str) -> Optional[str]:
        """Read content from memory directory."""
        filepath = self.memory_dir / filename
        if filepath.exists():
            return filepath.read_text(encoding="utf-8")
        return None

    def _list_memory(self) -> List[str]:
        """List all memory files."""
        return [f.name for f in self.memory_dir.glob("*.md")]

    @abstractmethod
    async def run(self, **kwargs) -> AgentResult:
        """Main execution method - must be implemented by subclasses."""
        pass

    async def execute(self, **kwargs) -> AgentResult:
        """Wrapper that handles errors and logging."""
        self.logger.info(f"Starting {self.AGENT_NAME} agent...")
        try:
            result = await self.run(**kwargs)
            self.logger.info(f"{self.AGENT_NAME} completed: success={result.success}")
            return result
        except Exception as e:
            self.logger.exception(f"{self.AGENT_NAME} failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))


# Convenience function for direct execution
async def run_agent(agent_class, **kwargs) -> AgentResult:
    """Instantiate and run an agent class."""
    agent = agent_class()
    return await agent.execute(**kwargs)