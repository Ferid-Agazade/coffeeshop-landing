"""
Swarm Coordination Agent - Coordinates multiple specialized agents.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult, run_agent

class SwarmAgent(BaseAgent):
    """
    Swarm Coordination Agent - Orchestrates the 12 specialized agents.
    """

    AGENT_NAME = "swarm"
    SPECIALIZATION = "swarm"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.agents_registry = [
            "video", "morning", "trend", "report", "github",
            "web", "social", "memory", "push", "swarm", "research", "analytics"
        ]

    async def run(self, task: str = "full") -> AgentResult:
        """
        Coordinate swarm agents based on task type.
        Task options: 'full', 'briefing', 'video', 'push', 'trends'
        """
        try:
            self.logger.info(f"SwarmAgent starting for task: {task}")

            results = []

            if task == "full":
                # Run all agents in parallel
                agent_tasks = []
                for agent_name in self.agents_registry:
                    if agent_name == "swarm":
                        # Skip self-coordination
                        continue
                    if agent_name == "morning":
                        agent_tasks.append(
                            run_agent(f"agents.{agent_name}_agent.MorningAgent", task="briefing")
                        )
                    elif agent_name == "video":
                        agent_tasks.append(
                            run_agent(f"agents.{agent_name}_agent.VideoAgent")
                        )
                    elif agent_name == "push":
                        agent_tasks.append(
                            run_agent(f"agents.{agent_name}_agent.PushAgent")
                        )
                    elif agent_name == "trend":
                        agent_tasks.append(
                            run_agent(f"agents.{agent_name}_agent.TrendAgent")
                        )
                    else:
                        agent_tasks.append(
                            run_agent(f"agents.{agent_name}_agent.{self._get_agent_class_name(agent_name)}")
                        )

                # Await all tasks
                for task in agent_tasks:
                    results.append(await task)

            return AgentResult.success_result(self.AGENT_NAME, {
                "task": task,
                "completed": len(results),
                "results": [r.data for r in results]
            })

        except Exception as e:
            self.logger.exception("SwarmAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    def _get_agent_class_name(self, agent_name: str) -> str:
        """Get class name from agent name (snake_case to CamelCase)."""
        parts = agent_name.split('_')
        return "".join([p.capitalize() for p in parts]) + "Agent"

    async def spawn_agent(self, agent_name: str) -> AgentResult:
        """Spawn a specific agent."""
        try:
            agent_class_name = self._get_agent_class_name(agent_name)
            agent_class = self._import_agent_class(agent_class_name)
            agent = agent_class()
            return await agent.execute()
        except Exception as e:
            self.logger.error(f"Failed to spawn {agent_name}: {e}")
            return AgentResult.error_result(agent_name, str(e))

    def _import_agent_class(self, class_name: str):
        """Dynamically import agent class."""
        module_name = class_name.replace("Agent", "").lower()
        module_path = f"agents.{module_name}_agent"
        module = __import__(module_path, fromlist=[class_name])
        return getattr(module, class_name)
