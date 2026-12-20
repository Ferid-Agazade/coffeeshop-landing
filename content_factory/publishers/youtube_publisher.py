"""
YouTube Shorts Publisher for AI Flow Lab Content Factory.
Uploads to YouTube Shorts via YouTube Data API v3.
Zero-cost, free-tier compatible (uses OAuth2 + service account).
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google.auth.transport.requests import Request
except ImportError:
    print("YouTube API dependencies not installed. Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("content_factory.youtube")

# YouTube API Scopes
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
API_SERVICE_NAME = "youtube"
API_VERSION = "v3"

# OAuth2 credentials file (download from Google Cloud Console)
CREDENTIALS_FILE = os.getenv("YOUTUBE_CREDENTIALS_FILE", "youtube_credentials.json")
TOKEN_FILE = os.getenv("YOUTUBE_TOKEN_FILE", "youtube_token.json")


def get_authenticated_service():
    """Get authenticated YouTube service."""
    creds = None

    # Load existing token
    if Path(TOKEN_FILE).exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    # If no valid credentials, run OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not Path(CREDENTIALS_FILE).exists():
                raise FileNotFoundError(f"Credentials file not found: {CREDENTIALS_FILE}")
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save credentials for next run
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build(API_SERVICE_NAME, API_VERSION, credentials=creds)


def upload_short(video_path: str, title: str, description: str = "", tags: List[str] = None) -> dict:
    """
    Upload a video as YouTube Short.
    YouTube Shorts are regular videos < 60s with #Shorts in title/description.
    """
    if tags is None:
        tags = ["Shorts", "AI", "Automation", "AIFlowLab"]

    # Add Shorts hashtag
    if "#Shorts" not in title:
        title = f"{title} #Shorts"
    if "#Shorts" not in description:
        description = f"{description}\n\n#Shorts #AI #Automation #AIFlowLab"

    try:
        youtube = get_authenticated_service()

        body = {
            "snippet": {
                "title": title[:100],  # Max 100 chars
                "description": description[:5000],
                "tags": tags[:30],  # Max 30 tags
                "categoryId": "28",  # Science & Technology
                "defaultLanguage": "en",
                "defaultAudioLanguage": "en"
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False
            }
        }

        # Media file upload
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True)

        request = youtube.videos().insert(
            part=",".join(body.keys()),
            body=body,
            media_body=media
        )

        response = request.execute()
        video_id = response.get("id")

        logger.info(f"YouTube Short uploaded: {video_id}")
        return {
            "success": True,
            "video_id": video_id,
            "url": f"https://youtube.com/shorts/{video_id}",
            "response": response
        }

    except Exception as e:
        logger.error(f"YouTube upload failed: {e}")
        return {"success": False, "error": str(e)}


def upload_video(video_path: str, title: str, description: str = "", tags: List[str] = None,
                 privacy: str = "public", category_id: str = "28") -> dict:
    """Upload a full-length YouTube video."""
    if tags is None:
        tags = ["AI", "Automation", "AIFlowLab"]

    try:
        youtube = get_authenticated_service()

        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": tags[:30],
                "categoryId": category_id,
                "defaultLanguage": "en",
                "defaultAudioLanguage": "en"
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False
            }
        }

        media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
        request = youtube.videos().insert(part=",".join(body.keys()), body=body, media_body=media)
        response = request.execute()
        video_id = response.get("id")

        logger.info(f"YouTube video uploaded: {video_id}")
        return {
            "success": True,
            "video_id": video_id,
            "url": f"https://youtube.com/watch?v={video_id}",
            "response": response
        }

    except Exception as e:
        logger.error(f"YouTube upload failed: {e}")
        return {"success": False, "error": str(e)}


# Quick post functions for AI Flow Lab
def post_daily_ai_tip_short(tip: str, video_path: str) -> dict:
    """Post a daily AI tip as a Short."""
    title = f"AI Tip: {tip[:50]}"
    description = f"Daily AI automation tip from AI Flow Lab.\n\n{tip}\n\n#AI #Automation #Productivity #AIFlowLab #Shorts"
    return upload_short(video_path, title, description)


def post_tool_review_short(tool_name: str, video_path: str, rating: float = 5.0) -> dict:
    """Post an AI tool review as a Short."""
    title = f"{tool_name} Review - ⭐{rating}/5 #Shorts"
    description = f"Quick review of {tool_name} - rating: {rating}/5 stars.\nTry it free and automate your workflow!\n\n#AITools #Automation #Productivity #AIFlowLab #Shorts"
    return upload_short(video_path, title, description)


def post_workflow_demo_short(workflow_name: str, video_path: str) -> dict:
    """Post a workflow automation demo as a Short."""
    title = f"Automation: {workflow_name} #Shorts"
    description = f"Watch how to automate {workflow_name} with AI tools.\nGet the template: link in bio\n\n#Automation #Workflow #AI #Productivity #AIFlowLab #Shorts"
    return upload_short(video_path, title, description)