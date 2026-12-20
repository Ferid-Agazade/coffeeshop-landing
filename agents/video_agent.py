"""
Video Processing Agent - Handles video analysis, trend identification, and content generation.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

# Import required modules
from faster_whisper import WhisperModel
import requests

class VideoAgent(BaseAgent):
    """
    Video Processing Agent - Specialized for video analysis, trend identification, and content generation.
    """

    AGENT_NAME = "video"
    SPECIALIZATION = "video"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "video"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, video_path: Optional[str] = None, prompt: Optional[str] = None) -> AgentResult:
        """
        Process video content and generate insights.
        If no video path provided, will check for pending videos in memory.
        """
        try:
            self.logger.info("VideoAgent starting...")

            # Check for video files in memory
            video_files = list(self.memory_dir.glob("*.mp4"))
            if not video_files and video_path:
                video_path = video_path
            elif not video_files:
                video_path = self._find_video_in_project()

            if not video_path:
                return AgentResult.error_result(self.AGENT_NAME, "No video file found")

            self.logger.info(f"Processing video: {video_path}")

            # Transcribe video audio if available
            if video_path.endswith('.mp4'):
                # For now, assume we have audio to transcribe
                transcription = await self._transcribe_video(video_path)
            else:
                transcription = "Video file not processed"

            # Analyze with Groq
            if not prompt:
                prompt = "Analyze this video content and identify key trends, topics, and potential for social sharing"

            messages = [
                {"role": "user", "content": prompt},
                {"role": "user", "content": f"Video transcription: {transcription}"}
            ]

            # Use Groq API
            result = self._make_groq_request(
                messages,
                model="llama-3.1-405b-instruct",
                temperature=0.7,
                max_tokens=2000
            )

            analysis = result.get("choices", [{}])[0].get("message", {}).get("content", "No analysis")

            # Save to memory
            memory_file = self._save_to_memory(
                f"video_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                f"# Video Analysis\n\n{analysis}\n\nGenerated: {datetime.now().isoformat()}"
            )

            # Send to Telegram
            telegram_text = f"🎥 *Video Analysis Complete*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "video_path": video_path,
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("VideoAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _transcribe_video(self, video_path: str) -> str:
        """Transcribe video audio using Whisper."""
        try:
            # Convert video to audio using ffmpeg
            audio_path = video_path.replace('.mp4', '.wav')
            cmd = [
                "ffmpeg", "-y", "-i", video_path,
                "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
                audio_path
            ]
            result = os.system(cmd)
            if result != 0:
                raise Exception("ffmpeg failed")

            # Transcribe with Whisper
            model = WhisperModel("tiny", device="cpu", compute_type="int8")
            segments, info = model.transcribe(audio_path, language="ru")

            # Clean up
            Path(audio_path).unlink(missing_ok=True)

            text = " ".join([seg.text for seg in segments]).strip()
            return text if text else "No speech detected"

        except Exception as e:
            self.logger.error(f"Transcription failed: {e}")
            return f"Transcription error: {str(e)}"

    def _find_video_in_project(self) -> Optional[str]:
        """Find video files in project directory."""
        project_root = Path(__file__).parent.parent
        video_extensions = ['.mp4', '.mov', '.avi', '.mkv']

        for ext in video_extensions:
            matches = list(project_root.rglob(f"*{ext}"))
            if matches:
                return str(matches[0])

        return None