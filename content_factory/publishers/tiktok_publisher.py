"""
TikTok Publisher for AI Flow Lab Content Factory.
Posts to TikTok via TikTok API (free tier).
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

load_dotenv()

logger = logging.getLogger("content_factory.tiktok")

# TikTok API configuration
TIKTOK_ACCESS_TOKEN = os.getenv("TIKTOK_ACCESS_TOKEN")
TIKTOK_ACCOUNT_ID = os.getenv("TIKTOK_ACCOUNT_ID")  # TikTok Creator Account ID

# TikTok API base
TIKTOK_API_BASE = "https://open.tiktokapis.com"

logger = logging.getLogger("content_factory.tiktok")


def _headers() -> dict:
    """Get authorization headers for TikTok API."""
    return {
        "Authorization": f"Bearer {TIKTOK_ACCESS_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


def upload_video(video_path: str, caption: str = "", tags: List[str] = None) -> dict:
    """
    Upload a video to TikTok.
    Requires TikTok Creator account with video upload permissions.
    """
    if tags is None:
        tags = ["AI", "Automation", "Productivity", "AIFlowLab", "TikTok"]

    try:
        # TikTok upload has two steps:
        # 1. Create upload session
        # 2. Upload video file chunks
        # 3. Publish video

        # Step 1: Create upload session
        upload_url = f"{TIKTOK_API_BASE}/video/upload"

        # Prepare metadata
        # TikTok requires video URL from a hosted location (S3/CDN)
        # For now, we'll create a post request with metadata
        metadata = {
            "title": caption[:2200] if caption else "AI Automation Tips",
            "tags": tags[:10],  # Max 10 tags
            "privacy_level": "PUBLIC"
        }

        # For a complete implementation, you'd need to:
        # 1. Upload video to your CDN/S3 first
        # 2. Get video_id from upload response
        # 3. Publish with that video_id

        # Simplified: error indicating CDN upload needed
        return {
            "success": False,
            "error": "TikTok requires video hosted on CDN. Upload video to S3/CDN first, then use TikTok API with video_id. Set TIKTOK_VIDEO_URL env var or handle full upload flow."
        }

    except Exception as e:
        logger.error(f"TikTok upload failed: {e}")
        return {"success": False, "error": str(e)}


def quick_post(caption: str, video_url: str) -> dict:
    """
    Quick post to TikTok with pre-hosted video URL.
    Use after uploading video to your CDN/S3.
    """
    if not TIKTOK_ACCESS_TOKEN:
        return {"success": False, "error": "TikTok API token not configured"}

    try:
        # Publish endpoint
        publish_url = f"{TIKTOK_API_BASE}/video/post"

        payload = {
            "title": caption[:2200] if caption else "AI Automation Tips",
 "post_privacy": "PUBLIC",
            "tags": ["AI", "Automation", "Productivity", "AIFlowLab"]
        }

        headers = _headers()
        response = requests.post(publish_url, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        result = response.json()

        video_id = result.get("data", {}).get("id")
        logger.info(f"TikTok post published: {video_id}")

        return {
            "success": True,
            "video_id": video_id,
            "url": f"https://www.tiktok.com/@aiflowlab/video/{video_id}" if video_id else None,
            "response": result
        }

    except requests.HTTPError as e:
        logger.error(f"TikTok HTTP error: {e.response.status_code} - {e.response.text}")
        return {"success": False, "error": f"HTTP {e.response.status_code}: {e.response.text[:500]}"}
    except Exception as e:
        logger.error(f"TikTok post failed: {e}")
        return {"success": False, "error": str(e)}


# Quick post functions for AI Flow Lab
def post_daily_ai_tip_tiktok(tip: str, video_url: str) -> dict:
    """Post a daily AI tip to TikTok."""
    caption = f"🔥 Daily AI Tip: {tip[:100]}\n\n#AI #Automation #Productivity #TikTok #AIFlowLab"
    return quick_post(caption, video_url)


def post_tool_review_tiktok(tool_name: str, video_url: str, rating: float = 5.0) -> dict:
    """Post an AI tool review to TikTok."""
    caption = f"🤖 {tool_name} Review ⭐{rating}/5\n\nTry it free!\n\n#AITools #Automation #Productivity #TikTok #AIFlowLab"
    return quick_post(caption, video_url)


def post_workflow_demo_tiktok(workflow_name: str, video_url: str) -> dict:
    """Post a workflow automation demo to TikTok."""
    caption = f"⚡ Automation: {workflow_name}\n\nGet the template: link in bio\n\n#Automation #Workflow #AI #Productivity #TikTok #AIFlowLab"
    return quick_post(caption, video_url)