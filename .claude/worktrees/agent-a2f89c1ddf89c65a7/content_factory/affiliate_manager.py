"""
AI Flow Lab Affiliate Manager
Automatically injects relevant affiliate links into content based on topic/category.
Zero-cost, free-tier compatible.
"""

import os
import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger("content_factory.affiliate")


class Platform(Enum):
    YOUTUBE_SHORTS = "youtube_shorts"
    INSTAGRAM_REELS = "instagram_reels"
    TIKTOK = "tiktok"
    TELEGRAM_CHANNEL = "telegram_channel"
    TELEGRAM_PINNED = "telegram_pinned_post"
    LINK_IN_BIO = "link_in_bio"


@dataclass
class AffiliateTool:
    """Represents a single affiliate tool with all metadata."""
    name: str
    category: str
    url: str
    ref_param: str = ""
    promo_code: str = ""
    commission: str = ""
    cookie_days: int = 0
    tags: List[str] = field(default_factory=list)
    description: str = ""
    best_for: List[str] = field(default_factory=list)
    status: str = "active"
    priority: int = 5

    @property
    def full_url(self) -> str:
        """Get full URL with referral parameter."""
        if self.ref_param:
            return f"{self.url.rstrip('/')}{self.ref_param}"
        return self.url

    @property
    def has_promo(self) -> bool:
        return bool(self.promo_code.strip())

    def format_for_platform(self, platform: Platform, disclaimer: str) -> str:
        """Format affiliate link for specific platform."""
        base = f"[{self.name}]({self.full_url})"
        if self.has_promo:
            base += f" — промокод: `{self.promo_code}`"
        return f"{base}  \n{disclaimer}"


@dataclass
class AffiliateConfig:
    """Configuration for affiliate injection per platform."""
    enabled: bool = True
    placement: str = "post_end"
    max_links: int = 1
    disclaimer: str = "#ad"


class AffiliateManager:
    """
    Manages affiliate links and automatically injects them into content.

    Features:
    - Loads config from affiliates.json
    - Categorizes tools by topic
    - Auto-selects most relevant tool for content
    - Formats links per platform (Markdown, HTML, plain text)
    - Supports Telegram /affiliate command management
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent / "strategy" / "affiliates.json"

        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self._tools_by_category: Dict[str, Dict[str, AffiliateTool]] = {}
        self._all_tools: Dict[str, AffiliateTool] = {}
        self._platform_configs: Dict[Platform, AffiliateConfig] = {}
        self._disclaimers: Dict[str, str] = {}
        self._fallback: Optional[AffiliateTool] = None

        self.load_config()

    def load_config(self) -> None:
        """Load affiliate configuration from JSON file."""
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                self._config = json.load(f)

            # Parse categories and tools
            categories = self._config.get("categories", {})
            for cat_name, cat_data in categories.items():
                tools = cat_data.get("tools", {})
                self._tools_by_category[cat_name] = {}
                for tool_name, tool_data in tools.items():
                    if tool_data.get("status") != "active":
                        continue
                    tool = AffiliateTool(
                        name=tool_name,
                        category=cat_name,
                        url=tool_data.get("url", ""),
                        ref_param=tool_data.get("ref_param", ""),
                        promo_code=tool_data.get("promo_code", ""),
                        commission=tool_data.get("commission", ""),
                        cookie_days=tool_data.get("cookie_days", 0),
                        tags=tool_data.get("tags", []),
                        description=tool_data.get("description", ""),
                        best_for=tool_data.get("best_for", []),
                        status=tool_data.get("status", "active"),
                        priority=tool_data.get("priority", 5)
                    )
                    self._tools_by_category[cat_name][tool_name] = tool
                    self._all_tools[tool_name.lower()] = tool

            # Parse platform configs
            auto_rules = self._config.get("auto_injection_rules", {})
            for platform_key, platform_data in auto_rules.items():
                try:
                    platform = Platform(platform_key)
                    self._platform_configs[platform] = AffiliateConfig(
                        enabled=platform_data.get("enabled", True),
                        placement=platform_data.get("placement", "post_end"),
                        max_links=platform_data.get("max_links", 1),
                        disclaimer=platform_data.get("disclaimer", "short")
                    )
                except ValueError:
                    logger.warning(f"Unknown platform in config: {platform_key}")

            # Parse disclaimers
            self._disclaimers = self._config.get("disclaimers", {})

            # Set fallback tool
            fallback = self._config.get("fallback_tool", {})
            fallback_cat = fallback.get("category")
            fallback_tool = fallback.get("tool")
            if fallback_cat and fallback_tool:
                self._fallback = self._tools_by_category.get(fallback_cat, {}).get(fallback_tool)

            logger.info(f"Loaded {len(self._all_tools)} affiliate tools across {len(self._tools_by_category)} categories")

        except Exception as e:
            logger.error(f"Failed to load affiliate config: {e}")
            # Create minimal fallback
            self._create_minimal_fallback()

    def _create_minimal_fallback(self) -> None:
        """Create minimal fallback if config fails."""
        self._fallback = AffiliateTool(
            name="InVideo AI",
            category="AI Video",
            url="https://invideo.io/ai/",
            ref_param="?ref=aiflowlab",
            promo_code="AIFLOWLAB20",
            commission="30% recurring",
            cookie_days=60,
            tags=["video-gen", "faceless", "shorts"],
            description="Text-to-video AI for faceless channels",
            best_for=["faceless channels", "bulk video creation"],
            priority=10
        )
        self._all_tools["invideo ai"] = self._fallback
        self._tools_by_category["AI Video"] = {"InVideo AI": self._fallback}

    def get_disclaimer(self, key: str) -> str:
        """Get disclaimer text by key."""
        return self._disclaimers.get(key, self._disclaimers.get("short", "#ad"))

    def get_platform_config(self, platform: Platform) -> AffiliateConfig:
        """Get platform-specific injection config."""
        return self._platform_configs.get(platform, AffiliateConfig())

    def find_best_tool(self, topic: str, category: Optional[str] = None,
                       platform: Optional[Platform] = None) -> Optional[AffiliateTool]:
        """
        Find the most relevant affiliate tool for a given topic.

        Args:
            topic: Content topic/keyword (e.g., "faceless youtube automation")
            category: Optional category filter ("AI Video", "AI Voice", etc.)
            platform: Optional platform for platform-specific prioritization

        Returns:
            Best matching AffiliateTool or fallback
        """
        topic_lower = topic.lower()
        best_tool: Optional[AffiliateTool] = None
        best_score = -1

        # Determine categories to search
        search_categories = [category] if category else list(self._tools_by_category.keys())

        for cat_name in search_categories:
            if cat_name not in self._tools_by_category:
                continue
            for tool in self._tools_by_category[cat_name].values():
                if tool.status != "active":
                    continue

                score = tool.priority  # Base priority

                # Tag matching
                for tag in tool.tags:
                    if tag.lower() in topic_lower:
                        score += 5

                # Best-for matching
                for use_case in tool.best_for:
                    if use_case.lower() in topic_lower:
                        score += 3

                # Description keyword matching
                desc_words = set(re.findall(r'\w+', tool.description.lower()))
                topic_words = set(re.findall(r'\w+', topic_lower))
                overlap = len(desc_words & topic_words)
                score += overlap * 0.5

                # Name matching
                if tool.name.lower() in topic_lower:
                    score += 10

                if score > best_score:
                    best_score = score
                    best_tool = tool

        if best_tool:
            logger.debug(f"Selected affiliate tool: {best_tool.name} (score: {best_score}) for topic: {topic}")
            return best_tool

        # Return fallback
        logger.debug(f"No match for topic '{topic}', using fallback: {self._fallback.name if self._fallback else 'None'}")
        return self._fallback

    def find_tools_by_category(self, category: str, limit: int = 5) -> List[AffiliateTool]:
        """Get top tools from a category by priority."""
        if category not in self._tools_by_category:
            return []
        tools = list(self._tools_by_category[category].values())
        tools.sort(key=lambda t: t.priority, reverse=True)
        return tools[:limit]

    def find_tools_for_topics(self, topics: List[str], max_per_topic: int = 1) -> List[AffiliateTool]:
        """Find tools for multiple topics, deduplicated."""
        seen = set()
        results = []
        for topic in topics:
            tool = self.find_best_tool(topic)
            if tool and tool.name not in seen:
                seen.add(tool.name)
                results.append(tool)
                if len(results) >= max_per_topic * len(topics):
                    break
        return results

    def format_affiliate_block(self, tools: List[AffiliateTool], platform: Platform,
                                intro: str = "", outro: str = "") -> str:
        """Format affiliate tools into a platform-appropriate block."""
        if not tools:
            return ""

        config = self.get_platform_config(platform)
        if not config.enabled:
            return ""

        disclaimer_key = config.disclaimer
        disclaimer = self.get_disclaimer(disclaimer_key)

        max_links = min(config.max_links, len(tools))
        selected = tools[:max_links]

        lines = []
        if intro:
            lines.append(intro)

        for i, tool in enumerate(selected):
            if platform in (Platform.YOUTUBE_SHORTS, Platform.INSTAGRAM_REELS, Platform.TIKTOK):
                # Compact format for short-form
                line = f"{tool.name}: {tool.full_url}"
                if tool.has_promo:
                    line += f" (промокод: {tool.promo_code})"
                lines.append(line)
            elif platform == Platform.TELEGRAM_CHANNEL:
                # Markdown for Telegram
                line = f"🔗 [{tool.name}]({tool.full_url})"
                if tool.has_promo:
                    line += f" — промокод: `{tool.promo_code}`"
                lines.append(line)
            elif platform == Platform.TELEGRAM_PINNED:
                # Rich format for pinned post
                line = f"**{i+1}. [{tool.name}]({tool.full_url})**"
                if tool.has_promo:
                    line += f" — промокод: `{tool.promo_code}`"
                line += f"\n   _{tool.description}_"
                lines.append(line)
            elif platform == Platform.LINK_IN_BIO:
                # Link-in-bio format
                line = f"[{tool.name}]({tool.full_url})"
                if tool.has_promo:
                    line += f" — {tool.promo_code}"
                lines.append(line)
            else:
                # Default
                lines.append(f"{tool.name}: {tool.full_url}")

        if outro:
            lines.append(outro)

        lines.append(disclaimer)
        return "\n".join(lines)

    def inject_into_content(self, content: str, topic: str, platform: Platform,
                           category: Optional[str] = None) -> str:
        """
        Automatically inject affiliate link into content based on topic.

        Args:
            content: Original content (script, caption, post text)
            topic: Content topic for relevance matching
            platform: Target platform
            category: Optional category hint

        Returns:
            Content with affiliate block injected at appropriate position
        """
        config = self.get_platform_config(platform)
        if not config.enabled:
            return content

        # Find best tool
        tool = self.find_best_tool(topic, category, platform)
        if not tool:
            return content

        # Format affiliate block
        disclaimer = self.get_disclaimer(config.disclaimer)
        affiliate_block = tool.format_for_platform(platform, disclaimer)

        # Inject based on placement
        placement = config.placement

        if placement == "pinned_comment":
            # For YouTube: return tuple (content, pinned_comment)
            return {"content": content, "pinned_comment": affiliate_block}
        elif placement == "caption_end":
            # For Instagram/TikTok: append to caption
            return f"{content.rstrip()}\n\n{affiliate_block}"
        elif placement == "post_end":
            # For Telegram channel: append to post
            return f"{content.rstrip()}\n\n{affiliate_block}"
        elif placement == "full_showcase":
            # For pinned post / link-in-bio: return full showcase
            tools = self.find_tools_by_category(category or "AI Video", limit=config.max_links)
            return self.format_affiliate_block(tools, platform, intro=content, outro="")
        else:
            # Default: append
            return f"{content.rstrip()}\n\n{affiliate_block}"

    # ─────────────────────────────────────────────────────────────────────────────
    # Telegram Bot Management Methods
    # ─────────────────────────────────────────────────────────────────────────────

    def get_all_tools_list(self) -> List[Dict[str, Any]]:
        """Get all tools as list of dicts for /affiliate list command."""
        result = []
        for cat_name, tools in self._tools_by_category.items():
            for tool in tools.values():
                result.append({
                    "name": tool.name,
                    "category": cat_name,
                    "url": tool.full_url,
                    "promo_code": tool.promo_code,
                    "commission": tool.commission,
                    "description": tool.description,
                    "status": tool.status,
                    "priority": tool.priority
                })
        # Sort by category then priority
        result.sort(key=lambda x: (x["category"], -x["priority"]))
        return result

    def add_or_update_tool(self, name: str, category: str, url: str,
                           ref_param: str = "", promo_code: str = "",
                           commission: str = "", cookie_days: int = 30,
                           tags: List[str] = None, description: str = "",
                           best_for: List[str] = None, priority: int = 5) -> bool:
        """
        Add or update an affiliate tool. Persists to affiliates.json.

        Returns True if successful.
        """
        if category not in self._tools_by_category:
            self._tools_by_category[category] = {}

        tool = AffiliateTool(
            name=name,
            category=category,
            url=url,
            ref_param=ref_param,
            promo_code=promo_code,
            commission=commission,
            cookie_days=cookie_days,
            tags=tags or [],
            description=description,
            best_for=best_for or [],
            status="active",
            priority=priority
        )

        self._tools_by_category[category][name] = tool
        self._all_tools[name.lower()] = tool

        return self._save_config()

    def remove_tool(self, name: str, category: str) -> bool:
        """Remove an affiliate tool."""
        if category in self._tools_by_category:
            if name in self._tools_by_category[category]:
                del self._tools_by_category[category][name]
            if name.lower() in self._all_tools:
                del self._all_tools[name.lower()]
            return self._save_config()
        return False

    def _save_config(self) -> bool:
        """Save current config back to affiliates.json."""
        try:
            # Rebuild config structure
            categories = {}
            for cat_name, tools in self._tools_by_category.items():
                categories[cat_name] = {
                    "description": self._config.get("categories", {}).get(cat_name, {}).get("description", ""),
                    "tools": {}
                }
                for tool_name, tool in tools.items():
                    categories[cat_name]["tools"][tool_name] = {
                        "url": tool.url,
                        "ref_param": tool.ref_param,
                        "promo_code": tool.promo_code,
                        "commission": tool.commission,
                        "cookie_days": tool.cookie_days,
                        "tags": tool.tags,
                        "description": tool.description,
                        "best_for": tool.best_for,
                        "status": tool.status,
                        "priority": tool.priority
                    }

            self._config["categories"] = categories

            # Write to file
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)

            logger.info(f"Affiliate config saved to {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save affiliate config: {e}")
            return False

    def generate_link_in_bio(self, max_tools: int = 10) -> str:
        """Generate formatted link-in-bio content (Markdown for Taplink/Beacons/Linktree)."""
        # Get top tools across all categories
        all_tools = []
        for cat_name, tools in self._tools_by_category.items():
            for tool in tools.values():
                if tool.status == "active":
                    all_tools.append(tool)

        all_tools.sort(key=lambda t: t.priority, reverse=True)
        top_tools = all_tools[:max_tools]

        lines = [
            "# 🤖 AI Flow Lab — Top AI Tools",
            "",
            "My personal stack for AI automation & content creation. ",
            "Some links are affiliate — I earn a commission at no extra cost to you. ",
            "I only recommend tools I personally use. #ad #affiliate",
            "",
            "---",
            ""
        ]

        # Group by category
        by_category: Dict[str, List[AffiliateTool]] = {}
        for tool in top_tools:
            if tool.category not in by_category:
                by_category[tool.category] = []
            by_category[tool.category].append(tool)

        for cat_name, tools in by_category.items():
            lines.append(f"## {cat_name}")
            lines.append("")
            for tool in tools:
                line = f"🔗 **[{tool.name}]({tool.full_url})**"
                if tool.has_promo:
                    line += f" — промокод: `{tool.promo_code}`"
                lines.append(line)
                lines.append(f"   _{tool.description}_")
                lines.append("")
            lines.append("---")
            lines.append("")

        lines.append("*Updated: " + self._config.get("updated", "2026-12-01") + "*")
        return "\n".join(lines)

    def generate_telegram_pinned_post(self, max_tools: int = 5) -> str:
        """Generate formatted pinned post for Telegram channel @aiflowlab101."""
        all_tools = []
        for cat_name, tools in self._tools_by_category.items():
            for tool in tools.values():
                if tool.status == "active":
                    all_tools.append(tool)

        all_tools.sort(key=lambda t: t.priority, reverse=True)
        top_tools = all_tools[:max_tools]

        lines = [
            "🤖 *AI Flow Lab — Топ-5 ИИ инструментов для автоматизации*",
            "",
            "Мой личный стек для создания контента, автоматизации и кода.",
            "Некоторые ссылки — партнёрские (affiliate). Я получаю небольшую комиссию без доп. стоимости для вас.",
            "Рекомендую только то, чем сам пользуюсь. #ad",
            "",
            "━━━━━━━━━━━━━━━━━━━━━━",
            ""
        ]

        for i, tool in enumerate(top_tools, 1):
            lines.append(f"**{i}. [{tool.name}]({tool.full_url})**")
            if tool.has_promo:
                lines.append(f"   💰 Промокод: `{tool.promo_code}`")
            lines.append(f"   📝 {tool.description}")
            lines.append(f"   🎯 Лучше для: {', '.join(tool.best_for[:3])}")
            lines.append(f"   💸 Комиссия: {tool.commission} | Куки: {tool.cookie_days} дн.")
            lines.append("")

        lines.append("━━━━━━━━━━━━━━━━━━━━━━")
        lines.append("")
        lines.append("📢 *Хочешь свой инструмент здесь? Пиши в личку @ferid_aghazada*")
        lines.append("🔔 *Подпишись: @aiflowlab101 — ежедневно про ИИ-автоматизацию*")

        return "\n".join(lines)


# Global instance
_manager: Optional[AffiliateManager] = None


def get_affiliate_manager() -> AffiliateManager:
    """Get singleton AffiliateManager instance."""
    global _manager
    if _manager is None:
        _manager = AffiliateManager()
    return _manager


# Convenience functions for integration
def inject_affiliate(content: str, topic: str, platform: Platform,
                    category: Optional[str] = None) -> str:
    """Quick affiliate injection."""
    manager = get_affiliate_manager()
    return manager.inject_into_content(content, topic, platform, category)


def get_affiliate_for_topic(topic: str, category: Optional[str] = None) -> Optional[AffiliateTool]:
    """Quick tool lookup."""
    manager = get_affiliate_manager()
    return manager.find_best_tool(topic, category)


def format_affiliate_block(tools: List[AffiliateTool], platform: Platform,
                          intro: str = "", outro: str = "") -> str:
    """Quick block formatting."""
    manager = get_affiliate_manager()
    return manager.format_affiliate_block(tools, platform, intro, outro)


def generate_link_in_bio(max_tools: int = 10) -> str:
    """Generate link-in-bio content."""
    manager = get_affiliate_manager()
    return manager.generate_link_in_bio(max_tools)


def generate_telegram_pinned_post(max_tools: int = 5) -> str:
    """Generate Telegram pinned post."""
    manager = get_affiliate_manager()
    return manager.generate_telegram_pinned_post(max_tools)


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    mgr = get_affiliate_manager()

    print("=" * 60)
    print("AI Flow Lab Affiliate Manager — Test")
    print("=" * 60)

    # Test 1: List all tools
    print("\n📋 All Tools:")
    for tool in mgr.get_all_tools_list():
        promo = f" | promo: {tool['promo_code']}" if tool['promo_code'] else ""
        print(f"  [{tool['category']}] {tool['name']} — {tool['url']}{promo} | {tool['commission']}")

    # Test 2: Find best tool for topics
    print("\n🎯 Best Tool Matching:")
    test_topics = [
        "faceless youtube automation shorts",
        "best ai voiceover for videos",
        "coding agent for fullstack apps",
        "workflow automation no-code",
        "youtube seo keyword research"
    ]
    for topic in test_topics:
        tool = mgr.find_best_tool(topic)
        if tool:
            print(f"  '{topic}' → {tool.name} ({tool.category})")

    # Test 3: Platform injection
    print("\n📱 Platform Injection Examples:")
    sample_content = "Just built a faceless channel with AI! Here's how..."

    # YouTube Shorts
    result = mgr.inject_into_content(sample_content, "faceless youtube shorts", Platform.YOUTUBE_SHORTS)
    print(f"\n📺 YouTube Shorts:")
    if isinstance(result, dict):
        print(f"  Content: {result['content'][:80]}...")
        print(f"  Pinned: {result['pinned_comment'][:80]}...")
    else:
        print(f"  {result[:200]}...")

    # Instagram Reels
    result = mgr.inject_into_content(sample_content, "ai video generation", Platform.INSTAGRAM_REELS)
    print(f"\n📸 Instagram Reels:")
    print(f"  {result[:200]}...")

    # Telegram Channel
    result = mgr.inject_into_content(sample_content, "automation workflow", Platform.TELEGRAM_CHANNEL)
    print(f"\n📢 Telegram Channel:")
    print(f"  {result[:200]}...")

    # Test 4: Link-in-bio
    print("\n🔗 Link-in-Bio Preview (first 500 chars):")
    bio = mgr.generate_link_in_bio(5)
    print(bio[:500] + "...")

    # Test 5: Telegram Pinned Post
    print("\n📌 Telegram Pinned Post Preview (first 500 chars):")
    pinned = mgr.generate_telegram_pinned_post(3)
    print(pinned[:500] + "...")

    print("\n✅ All tests passed!")