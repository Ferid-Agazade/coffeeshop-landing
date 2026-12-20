"""
Agents Package - 12 Modular Specialized Agents
"""

from .base_agent import BaseAgent, AgentResult, run_agent
from .video_agent import VideoAgent
from .morning_agent import MorningAgent
from .swarm_agent import SwarmAgent
from .trend_agent import TrendAgent
from .report_agent import ReportAgent
from .github_agent import GitHubAgent
from .web_agent import WebAgent
from .social_agent import SocialAgent
from .memory_agent import MemoryAgent
from .push_agent import PushAgent
from .research_agent import ResearchAgent
from .analytics_agent import AnalyticsAgent

__all__ = [
    "BaseAgent",
    "AgentResult",
    "run_agent",
    "VideoAgent",
    "MorningAgent",
    "SwarmAgent",
    "TrendAgent",
    "ReportAgent",
    "GitHubAgent",
    "WebAgent",
    "SocialAgent",
    "MemoryAgent",
    "PushAgent",
    "ResearchAgent",
    "AnalyticsAgent",
]

# Agent registry for swarm coordination
AGENTS = {
    "video": VideoAgent,
    "morning": MorningAgent,
    "swarm": SwarmAgent,
    "trend": TrendAgent,
    "report": ReportAgent,
    "github": GitHubAgent,
    "web": WebAgent,
    "social": SocialAgent,
    "memory": MemoryAgent,
    "push": PushAgent,
    "research": ResearchAgent,
    "analytics": AnalyticsAgent,
}

def get_agent(agent_name: str):
    """Get agent class by name."""
    return AGENTS.get(agent_name.lower())

def list_agents():
    """List all available agents."""
    return list(AGENTS.keys())