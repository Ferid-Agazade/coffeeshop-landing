"""
Content Factory Core Module for AI Flow Lab.
Orchestrates content generation across 4 platforms:
- YouTube Shorts
- Instagram Reels
- TikTok
- Telegram Channel (@aiflowlab101)

Uses Groq API for LLM generation (free tier).
Zero-cost, free-tier compatible.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

import requests
from dotenv import load_dotenv

# Import publishers
from content_factory.publishers.youtube_publisher import (
    upload_short as youtube_upload_short,
    upload_video as youtube_upload_video,
    post_daily_ai_tip_short,
    post_tool_review_short
)
from content_factory.publishers.instagram_publisher import (
    upload_reel as instagram_upload_reel,
    upload_video as instagram_upload_video,
    post_daily_ai_tip_reel,
    post_tool_review_reel
)
from content_factory.publishers.tiktok_publisher import (
    quick_post as tiktok_quick_post,
    post_daily_ai_tip_tiktok,
    post_tool_review_tiktok
)
from content_factory.publishers.telegram_publisher import (
    send_text as telegram_send_text,
    send_video as telegram_send_video,
    post_welcome_post,
    post_daily_brief,
    post_ai_tool_review
)

from content_factory.video_builder import (
    build_short,
    build_reel,
    build_tiktok,
    build_ai_tip_video,
    build_tool_review_video,
    build_workflow_demo_video,
    generate_voiceover,
    uniqueize_video_ken_burns,
    uniqueize_video_simple
)

load_dotenv()

logger = logging.getLogger("content_factory")

# Groq API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# Platform configuration
PLATFORMS = {
    "youtube": {"publisher": youtube_upload_short, "label": "YouTube Shorts"},
    "instagram": {"publisher": instagram_upload_reel, "label": "Instagram Reels"},
    "tiktok": {"publisher": tiktok_quick_post, "label": "TikTok"},
    "telegram": {"publisher": telegram_send_text, "label": "Telegram @aiflowlab101"}
}


def _groq_request(messages: List[Dict[str, str]], temperature: float = 0.7,
                  max_tokens: int = 4000) -> str:
    """Make a request to Groq API (OpenAI-compatible)."""
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in environment")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    response = requests.post(GROQ_URL, json=payload, headers=headers, timeout=60)
    response.raise_for_status()
    result = response.json()

    # Robust content extraction (same pattern as webhook_server.py)
    choices = result.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("Groq response has no choices")

    first = choices[0]
    content = first.get("message", {}).get("content")

    # Handle content as list of parts
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                parts.append(part["text"])
            elif isinstance(part, str):
                parts.append(part)
        content = "".join(parts)

    if not isinstance(content, str) or not content.strip():
        raise ValueError(f"Groq content is not a non-empty string: {type(content).__name__}")

    return content


def generate_content(idea: str, platform: str = "all",
                     content_type: str = "ai_tip") -> Dict[str, Any]:
    """
    Generate content using Groq AI.
    content_type: 'ai_tip', 'tool_review', 'workflow_demo', 'trend_analysis'
    """
    # Create platform-specific prompt
    prompts = {
        "ai_tip": f"Create a short, punchy AI automation tip (max 2 sentences) about: {idea}",
        "tool_review": f"Write a brief review of {idea} - what it does, why it's useful, rating out of 5",
        "workflow_demo": f"Describe a workflow automation using {idea} in 3-4 simple steps",
        "trend_analysis": f"Analyze the trend of {idea} in AI/automation. Provide 3 key points and predictions.",
        "reel_script": f"Write a 30-second Reel/Shorts script about {idea}. Include hook (first 3 sec), main content, CTA. Format as: [0-3s: Hook text] [3-25s: Main] [25-30s: CTA]"
    }

    prompt = prompts.get(content_type, prompts["ai_tip"])

    messages = [
        {"role": "system", "content": "You are a content creator for AI Flow Lab. Create engaging, concise content for social media."},
        {"role": "user", "content": prompt}
    ]

    try:
        content = _groq_request(messages, temperature=0.7, max_tokens=2000)

        result = {
            "success": True,
            "content": content,
            "content_type": content_type,
            "platform": platform,
            "generated_at": datetime.now().isoformat()
        }

        logger.info(f"Content generated: {content_type} for {platform}")
        return result

    except Exception as e:
        logger.error(f"Content generation failed: {e}")
        return {"success": False, "error": str(e)}


def publish_content(content: str, platform: str, video_path: Optional[str] = None,
                    title: Optional[str] = None) -> Dict[str, Any]:
    """
    Publish content to specified platform.
    """
    if platform == "youtube":
        if video_path and title:
            return post_tool_review_short(title, video_path)
        else:
            return {"success": False, "error": "YouTube requires video_path and title"}

    elif platform == "instagram":
        if video_path:
            return post_tool_review_reel(title or "AI Tool Review", video_path)
        else:
            return {"success": False, "error": "Instagram requires video_path"}

    elif platform == "tiktok":
        # TikTok requires video hosted on CDN
        return {"success": False, "error": "TikTok requires video on CDN. Use tiktok_publisher.quick_post() with hosted URL."}

    elif platform == "telegram":
        if video_path:
            return telegram_send_video(video_path, content)
        else:
            return telegram_send_text(content)

    elif platform == "all":
        results = {}
        for p in ["youtube", "instagram", "tiktok", "telegram"]:
            results[p] = publish_content(content, p, video_path, title)
        return {"success": all(r.get("success") for r in results.values()), "results": results}

    else:
        return {"success": False, "error": f"Unknown platform: {platform}"}


def run_content_factory(content_idea: str, platform: str = "telegram",
                        content_type: str = "ai_tip",
                        video_path: Optional[str] = None,
                        voiceover: bool = True) -> Dict[str, Any]:
    """
    Run the complete content factory pipeline:
    1. Generate content with Groq
    2. Optionally build video with voiceover/uniqueization
    3. Publish to platform(s)

    Returns dict with full pipeline results.
    """
    logger.info(f"Content Factory starting: idea={content_idea[:50]}... platform={platform}")

    results = {"pipeline": []}

    # Step 1: Generate content
    gen_result = generate_content(content_idea, platform, content_type)
    results["generation"] = gen_result
    results["pipeline"].append(("generation", gen_result.get("success", False)))

    if not gen_result.get("success"):
        return results

    content = gen_result["content"]

    # Step 2: Build video if needed
    if video_path and voiceover:
        try:
            if platform == "youtube":
                build_result = build_tiktok(video_path, content, voice_text=content)
            elif platform == "instagram":
                build_result = build_reel(video_path, content, voice_text=content)
            else:
                build_result = build_short(video_path, content, subtitle_text=content, voice_text=content)

            results["build"] = build_result
            results["pipeline"].append(("build", build_result.get("success", False)))
            video_path = build_result.get("output_path", video_path)
        except Exception as e:
            logger.warning(f"Video build failed, using original: {e}")
            results["build"] = {"success": False, "error": str(e)}
            results["pipeline"].append(("build", False))

    # Step 3: Publish
    pub_result = publish_content(content, platform, video_path, title=content_idea[:50])
    results["publish"] = pub_result
    results["pipeline"].append(("publish", pub_result.get("success", False)))

    logger.info(f"Content Factory complete: {content_idea[:50]} -> {platform}")
    return results


# Convenience functions for common AI Flow Lab content
def daily_ai_tip(idea: str, video_path: Optional[str] = None) -> Dict[str, Any]:
    """Generate and publish a daily AI tip."""
    return run_content_factory(idea, platform="telegram", content_type="ai_tip",
                               video_path=video_path, voiceover=True)


def tool_review(tool_name: str, video_path: Optional[str] = None) -> Dict[str, Any]:
    """Generate and publish a tool review."""
    return run_content_factory(tool_name, platform="telegram", content_type="tool_review",
                               video_path=video_path, voiceover=True)


def workflow_demo(workflow_name: str, video_path: Optional[str] = None) -> Dict[str, Any]:
    """Generate and publish a workflow demo."""
    return run_content_factory(workflow_name, platform="telegram", content_type="workflow_demo",
                               video_path=video_path, voiceover=True)


def trend_alert(trend_topic: str) -> Dict[str, Any]:
    """Generate a trend alert."""
    return run_content_factory(trend_topic, platform="telegram", content_type="trend_analysis",
                               video_path=None, voiceover=False)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        idea = sys.argv[1]
        platform = sys.argv[2] if len(sys.argv) > 2 else "telegram"
        result = run_content_factory(idea, platform=platform)
        print(json.dumps(result, indent=2))
    else:
        print("Content Factory ready. Use run_content_factory(idea, platform)")
        print("Platforms: youtube, instagram, tiktok, telegram, all")