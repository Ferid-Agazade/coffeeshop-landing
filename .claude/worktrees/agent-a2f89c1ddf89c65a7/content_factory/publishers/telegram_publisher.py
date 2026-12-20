"""
Telegram Publisher for AI Flow Lab Content Factory.
Posts to @aiflowlab101 channel using existing bot token.
Zero-cost, free-tier compatible.
"""

import os
import json
import asyncio
import logging
import requests
from pathlib import Path
from typing import Dict, Any, Optional, List

from dotenv import load_dotenv

# Affiliate integration
try:
    from content_factory.affiliate_manager import get_affiliate_manager, Platform
    AFFILIATE_AVAILABLE = True
except ImportError:
    AFFILIATE_AVAILABLE = False

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")  # @aiflowlab101

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

logger = logging.getLogger("content_factory.telegram")


def send_text(text: str, parse_mode: str = "Markdown") -> dict:
    """Send text message to Telegram channel."""
    payload = {"chat_id": CHANNEL_ID, "text": text, "parse_mode": parse_mode}
    resp = requests.post(f"{API_URL}/sendMessage", json=payload)
    return resp.json()


def send_video(video_path: str, caption: str = "", parse_mode: str = "Markdown") -> dict:
    """Send video to Telegram channel (supports mp4, mov)."""
    # Telegram API: sendVideo with caption
    with open(video_path, "rb") as f:
        files = {"video": f}
        data = {"chat_id": CHANNEL_ID, "caption": caption, "parse_mode": parse_mode}
        resp = requests.post(f"{API_URL}/sendVideo", data=data, files=files)
    return resp.json()


def send_media_group(media_items: List[dict]) -> dict:
    """Send media group (multiple photos/video as one message)."""
    files = []
    payloads = []

    for i, item in enumerate(media_items):
        if item.get("type") == "photo":
            with open(item["path"], "rb") as f:
                files.append(("media", f))
            payload = {"chat_id": CHANNEL_ID, "caption": item.get("caption", ""), "parse_mode": "Markdown"}
            if i == 0:
                payload["parse_mode"] = "Markdown"
        elif item.get("type") == "video":
            with open(item["path"], "rb") as f:
                files.append(("media", f))
            payload = {"chat_id": CHANNEL_ID, "caption": item.get("caption", ""), "parse_mode": "Markdown"}
            if i == 0:
                payload["parse_mode"] = "Markdown"
        payloads.append(payload)

    # Telegram API supports up to 10 media group items
    results = []
    for i in range(0, len(files), 10):
        batch = files[i:i+10]
        payload_batch = payloads[i:i+10]
        # Use requests multipart
        resp = requests.post(f"{API_URL}/sendMediaGroup", data={}, files=batch)  # Simplified
        results.append(resp.json())

    return results[-1] if results else {"ok": False}


# Quick post functions for AI Flow Lab content
def post_welcome_post() -> dict:
    """Post welcome/intro post to @aiflowlab101."""
    text = (
        "🤖 *AI Flow Lab — Welcome!*\n\n"
        "Hi! I'm AI Flow Lab — your free AI automation lab.\n"
        "Here I share:\n"
        "• 🤖 Best AI tools for automation\n"
        "• 📈 Productivity hacks & workflows\n"
        "• 🎬 Content creation guides for YouTube/IG/TikTok\n"
        "• 💡 Ready-to-use prompts & templates\n\n"
        "Subscribe for weekly AI automation insights! 👇\n"
        "#AIFlowLab #Automation #AITools #ContentCreation"
    )
    return send_text(text)


def post_daily_brief() -> dict:
    """Post daily briefing to channel."""
    text = (
        "🌅 *Daily AI Automation Briefing*\n\n"
        "Top AI tools discovered today:\n"
        "• Tool 1 • Tool 2 • Tool 3\n\n"
        "Quick productivity tip: [Your tip here]\n"
        "🔥 Trending Reel idea: [Your idea]\n"
        "#AI #Automation #Productivity #AIFlowLab"
    )
    return send_text(text)


def post_ai_tool_review(tool_name: str, description: str, rating: float = 5.0) -> dict:
    """Post AI tool review to channel."""
    text = (
        f"🔧 *{tool_name} Review*\n\n"
        f"{description}\n\n"
        f"Rating: ⭐ {rating}/5\n\n"
        "💡 Try it free and automate your workflow!\n"
        "#AITools #Automation #Productivity #AIFlowLab"
    )
    return send_text(text)


# ─────────────────────────────────────────────────────────────────────────────
# Affiliate-Enhanced Posting Functions
# ─────────────────────────────────────────────────────────────────────────────

def post_affiliate_review(tool_name: str, topic: str, description: str = "",
                          rating: float = 5.0, platform: str = "telegram") -> dict:
    """
    Post AI tool review with auto-injected affiliate link.

    Args:
        tool_name: Name of the tool (or "auto" for auto-selection)
        topic: Content topic for relevance matching
        description: Optional custom description
        rating: Rating out of 5
        platform: Target platform for formatting
    """
    if not AFFILIATE_AVAILABLE:
        logger.warning("Affiliate manager not available, posting without affiliate link")
        return post_ai_tool_review(tool_name, description, rating)

    try:
        affiliate_mgr = get_affiliate_manager()

        # Find best tool
        tool = None
        if tool_name and tool_name.lower() != "auto":
            # Try to find specific tool
            all_tools = affiliate_mgr.get_all_tools_list()
            for t in all_tools:
                if t["name"].lower() == tool_name.lower():
                    from content_factory.affiliate_manager import AffiliateTool
                    tool = AffiliateTool(
                        name=t["name"],
                        category=t["category"],
                        url=t["url"],
                        ref_param="",
                        promo_code=t["promo_code"],
                        commission=t["commission"],
                        cookie_days=0,
                        tags=[],
                        description=t["description"],
                        best_for=[],
                        priority=t["priority"]
                    )
                    break

        if not tool:
            tool = affiliate_mgr.find_best_tool(topic)

        if not tool:
            logger.warning(f"No affiliate tool found for topic: {topic}")
            return post_ai_tool_review(tool_name, description, rating)

        # Build review content
        desc = description or tool.description
        text = (
            f"🔧 *{tool.name} Review*\n\n"
            f"{desc}\n\n"
            f"Rating: ⭐ {rating}/5\n\n"
            f"💡 *Why I use it:* {tool.description}\n"
            f"🎯 *Best for:* {', '.join(tool.best_for[:3])}\n\n"
        )

        # Inject affiliate link
        from content_factory.affiliate_manager import Platform
        platform_enum = Platform.TELEGRAM_CHANNEL
        final_text = affiliate_mgr.inject_into_content(text, topic, platform_enum)

        return send_text(final_text)

    except Exception as e:
        logger.error(f"Affiliate review post failed: {e}")
        return post_ai_tool_review(tool_name, description, rating)


def post_affiliate_tip(topic: str, tip: str, tool_hint: str = "auto") -> dict:
    """
    Post a quick tip with affiliate link.

    Args:
        topic: Topic for affiliate matching
        tip: The tip content
        tool_hint: Specific tool name or "auto"
    """
    if not AFFILIATE_AVAILABLE:
        logger.warning("Affiliate manager not available")
        text = f"💡 *Tip: {topic}*\n\n{tip}\n\n#AIFlowLab #AITools #Automation"
        return send_text(text)

    try:
        affiliate_mgr = get_affiliate_manager()

        # Find tool
        tool = None
        if tool_hint and tool_hint.lower() != "auto":
            all_tools = affiliate_mgr.get_all_tools_list()
            for t in all_tools:
                if t["name"].lower() == tool_hint.lower():
                    from content_factory.affiliate_manager import AffiliateTool
                    tool = AffiliateTool(
                        name=t["name"],
                        category=t["category"],
                        url=t["url"],
                        ref_param="",
                        promo_code=t["promo_code"],
                        commission=t["commission"],
                        cookie_days=0,
                        tags=[],
                        description=t["description"],
                        best_for=[],
                        priority=t["priority"]
                    )
                    break

        if not tool:
            tool = affiliate_mgr.find_best_tool(topic)

        text = f"💡 *Tip: {topic}*\n\n{tip}\n\n"

        if tool:
            text += f"🛠 *Tool:* {tool.name}\n"
            from content_factory.affiliate_manager import Platform
            final_text = affiliate_mgr.inject_into_content(text, topic, Platform.TELEGRAM_CHANNEL)
        else:
            final_text = text + "#AIFlowLab #AITools #Automation"

        return send_text(final_text)

    except Exception as e:
        logger.error(f"Affiliate tip post failed: {e}")
        text = f"💡 *Tip: {topic}*\n\n{tip}\n\n#AIFlowLab #AITools #Automation"
        return send_text(text)


def post_daily_brief_with_affiliates(brief_text: str, topics: List[str] = None) -> dict:
    """
    Post daily briefing with multiple affiliate links.

    Args:
        brief_text: Main briefing content
        topics: List of topics for affiliate matching (max 2 for Telegram)
    """
    if not AFFILIATE_AVAILABLE or not topics:
        text = brief_text + "\n\n#AI #Automation #Productivity #AIFlowLab"
        return send_text(text)

    try:
        affiliate_mgr = get_affiliate_manager()
        from content_factory.affiliate_manager import Platform

        # Get top 2 tools for the topics
        tools = affiliate_mgr.find_tools_for_topics(topics[:2], max_per_topic=1)

        if tools:
            affiliate_block = affiliate_mgr.format_affiliate_block(
                tools, Platform.TELEGRAM_CHANNEL,
                intro="\n🔗 *Tools mentioned today:*",
                outro=""
            )
            text = brief_text + "\n" + affiliate_block
        else:
            text = brief_text + "\n\n#AI #Automation #Productivity #AIFlowLab"

        return send_text(text)

    except Exception as e:
        logger.error(f"Daily brief with affiliates failed: {e}")
        text = brief_text + "\n\n#AI #Automation #Productivity #AIFlowLab"
        return send_text(text)


def post_pinned_affiliate_showcase() -> dict:
    """Post the full affiliate showcase as a pinned message for @aiflowlab101."""
    if not AFFILIATE_AVAILABLE:
        return send_text("❌ Affiliate manager not available")

    try:
        affiliate_mgr = get_affiliate_manager()
        pinned_content = affiliate_mgr.generate_telegram_pinned_post(5)
        return send_text(pinned_content)
    except Exception as e:
        logger.error(f"Pinned affiliate showcase failed: {e}")
        return send_text("❌ Failed to generate pinned post")