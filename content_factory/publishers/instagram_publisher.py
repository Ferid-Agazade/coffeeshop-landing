"""
Instagram Reels Publisher for AI Flow Lab Content Factory.
Posts to Instagram via Instagram Graph API (free).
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

# Instagram Graph API configuration
INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN")
INSTAGRAM_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID")  # Instagram Business Account ID

# Instagram Graph API base
INSTAGRAM_API_BASE = "https://graph.facebook.com/v19.0"

logger = logging.getLogger("content_factory.instagram")


def _post_media(video_path: str, caption: str = "", is_reel: bool = True) -> dict:
    """Upload media to Instagram (Reel or Video)."""
    if not INSTAGRAM_ACCESS_TOKEN or not INSTAGRAM_ACCOUNT_ID:
        return {"success": False, "error": "Instagram credentials not configured"}

    try:
        # Step 1: Create container
        container_url = f"{INSTAGRAM_API_BASE}/{INSTAGRAM_ACCOUNT_ID}/media"

        # For Reels, media_type is REELS
        media_type = "REELS" if is_reel else "VIDEO"

        payload = {
            "media_type": media_type,
            "video_url": "",  # Will be set below
            "caption": caption[:2200]  # Max 2200 chars
        }

        # Upload video file first to get public URL (simplified approach)
        # In production, you'd upload to S3/CDN and use the public URL
        # For now, assume local file and use base64 or local server

        # Alternative: Use Graph API's resumable upload
        # This is a simplified version

        # Create media container
        data = {
            "access_token": INSTAGRAM_ACCESS_TOKEN,
            "media_type": media_type,
            "caption": caption[:2200]
        }

        # If we have a public URL for the video
        if os.getenv("INSTAGRAM_VIDEO_URL"):
            data["video_url"] = os.getenv("INSTAGRAM_VIDEO_URL")
        else:
            # Fallback: error since Instagram API requires public video URL
            return {
                "success": False,
                "error": "Instagram requires a public video URL. Set INSTAGRAM_VIDEO_URL or upload to CDN first."
            }

        response = requests.post(container_url, data=data, timeout=60)
        response.raise_for_status()
        container = response.json()

        container_id = container.get("id")
        if not container_id:
            return {"success": False, "error": "Failed to create media container"}

        # Step 2: Publish container
        publish_url = f"{INSTAGRAM_API_BASE}/{INSTAGRAM_ACCOUNT_ID}/media_publish"
        publish_data = {
            "creation_id": container_id,
            "access_token": INSTAGRAM_ACCESS_TOKEN
        }

        pub_response = requests.post(publish_url, data=publish_data, timeout=60)
        pub_response.raise_for_status()
        result = pub_response.json()

        media_id = result.get("id")
        logger.info(f"Instagram Reel published: {media_id}")

        return {
            "success": True,
            "media_id": media_id,
            "url": f"https://instagram.com/p/{media_id}",
            "response": result
        }

    except requests.HTTPError as e:
        logger.error(f"Instagram HTTP error: {e.response.status_code} - {e.response.text}")
        return {"success": False, "error": f"HTTP {e.response.status_code}: {e.response.text[:500]}"}
    except Exception as e:
        logger.error(f"Instagram post failed: {e}")
        return {"success": False, "error": str(e)}


def upload_reel(video_path: str, caption: str = "", hashtags: List[str] = None) -> dict:
    """Upload a video as Instagram Reel."""
    if hashtags is None:
        hashtags = ["AI", "Automation", "Productivity", "AIFlowLab", "Reels"]

    # Format caption with hashtags
    caption_text = caption[:2200]
    hashtag_text = " ".join([f"#{h}" for h in hashtags[:30]])  # Max 30 hashtags
    full_caption = f"{caption_text}\n\n{hashtag_text}"

    return _post_media(video_path, full_caption, is_reel=True)


def upload_video(video_path: str, caption: str = "", hashtags: List[str] = None) -> dict:
    """Upload a regular Instagram video."""
    if hashtags is None:
        hashtags = ["AI", "Automation", "Productivity", "AIFlowLab"]

    caption_text = caption[:2200]
    hashtag_text = " ".join([f"#{h}" for h in hashtags[:30]])
    full_caption = f"{caption_text}\n\n{hashtag_text}"

    return _post_media(video_path, full_caption, is_reel=False)


# Quick post functions for AI Flow Lab
def post_daily_ai_tip_reel(tip: str, video_path: str) -> dict:
    """Post a daily AI tip as a Reel."""
    caption = f"🔥 Daily AI Tip: {tip[:100]}\n\n#AI #Automation #Productivity #Reels #AIFlowLab"
    return upload_reel(video_path, caption)


def post_tool_review_reel(tool_name: str, video_path: str, rating: float = 5.0) -> dict:
    """Post an AI tool review as a Reel."""
    caption = f"🤖 {tool_name} Review ⭐{rating}/5\n\nTry it free and automate your workflow!\n\n#AITools #Automation #Productivity #Reels #AIFlowLab"
    return upload_reel(video_path, caption)


def post_workflow_demo_reel(workflow_name: str, video_path: str) -> dict:
    """Post a workflow automation demo as a Reel."""
    caption = f"⚡ Automation Demo: {workflow_name}\n\nGet the template: link in bio\n\n#Automation #Workflow #AI #Productivity #Reels #AIFlowLab"
    return upload_reel(video_path, caption)