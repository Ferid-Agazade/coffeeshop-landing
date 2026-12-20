"""
Video Builder for AI Flow Lab Content Factory.
Builds short-form videos for YouTube Shorts, Instagram Reels, TikTok.
Uses ElevenLabs (paid) with edge-tts fallback for voiceover.
ffmpeg for uniqueization: Ken Burns zoom, color correction, dynamic subtitles, ambient audio mixing.
Zero-cost fallback, free-tier compatible.
"""

import os
import json
import logging
import asyncio
import shutil
import subprocess
import hashlib
import random
import tempfile
import atexit
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from dataclasses import dataclass

try:
    import edge_tts
except ImportError:
    print("edge-tts not installed. Run: pip install edge-tts")

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
except ImportError:
    print("Pillow not installed. Run: pip install Pillow")

try:
    from elevenlabs import ElevenLabs
except ImportError:
    print("elevenlabs not installed. Run: pip install elevenlabs")
    ElevenLabs = None

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("content_factory.video_builder")

# Default output directory
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "content_factory/output"))
ASSETS_DIR = Path(os.getenv("ASSETS_DIR", "content_factory/assets"))
TEMP_DIR = Path(os.getenv("TEMP_DIR", "content_factory/temp"))

# Font for subtitles
DEFAULT_FONT = "Arial"
DEFAULT_FONT_SIZE = 28

# ElevenLabs configuration
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB")  # Default: Adam

# Track temp files for cleanup
_TEMP_FILES: List[Path] = []

def _cleanup_temp_files():
    """Cleanup all tracked temp files on exit."""
    for f in _TEMP_FILES:
        try:
            if f.exists():
                f.unlink()
        except Exception:
            pass

atexit.register(_cleanup_temp_files)

def _track_temp(file_path: Path):
    """Track a temp file for cleanup."""
    _TEMP_FILES.append(file_path)
    return file_path

# ─────────────────────────────────────────────────────────────────────────────
# Rotating English Voices for edge-tts (free, diverse, natural)
# ─────────────────────────────────────────────────────────────────────────────
ENGLISH_VOICES = [
    # US Voices
    "en-US-AriaNeural",        # Female, warm, conversational
    "en-US-GuyNeural",         # Male, confident, professional
    "en-US-JennyNeural",       # Female, upbeat, energetic
    "en-US-ChristopherNeural", # Male, deep, authoritative
    "en-US-EricNeural",        # Male, friendly, approachable
    "en-US-MichelleNeural",    # Female, clear, articulate
    "en-US-RogerNeural",       # Male, mature, trustworthy
    "en-US-SteffanNeural",     # Male, young, tech-savvy

    # UK Voices
    "en-GB-LibbyNeural",       # Female, British, polished
    "en-GB-RyanNeural",        # Male, British, modern
    "en-GB-SoniaNeural",       # Female, British, warm
    "en-GB-ThomasNeural",      # Male, British, confident

    # AU Voices (target audience)
    "en-AU-NatashaNeural",     # Female, Australian, natural
    "en-AU-WilliamNeural",     # Male, Australian, relaxed

    # CA Voices
    "en-CA-ClaraNeural",       # Female, Canadian, clear
    "en-CA-LiamNeural",        # Male, Canadian, friendly
]

# Voice rotation state
_voice_index = 0


def get_next_voice() -> str:
    """Get next voice in rotation for variety."""
    global _voice_index
    voice = ENGLISH_VOICES[_voice_index % len(ENGLISH_VOICES)]
    _voice_index += 1
    return voice


def unique_id(text: str) -> str:
    """Generate a unique hash for text."""
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:8]


# ─────────────────────────────────────────────────────────────────────────────
# Visual Card/Background Generation (Pillow)
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class VisualCard:
    """Configuration for a dynamic visual card."""
    title: str
    subtitle: str = ""
    bg_color: Tuple[int, int, int] = (15, 23, 42)       # Dark slate
    accent_color: Tuple[int, int, int] = (99, 102, 241) # Indigo
    text_color: Tuple[int, int, int] = (255, 255, 255)  # White
    width: int = 1080
    height: int = 1920
    font_size_title: int = 72
    font_size_subtitle: int = 36
    logo_text: str = "AI FLOW LAB"
    logo_color: Tuple[int, int, int] = (99, 102, 241)


# Preset color schemes for variety
CARD_THEMES = [
    VisualCard(title="AI Flow Lab", bg_color=(15, 23, 42), accent_color=(99, 102, 241), logo_color=(99, 102, 241)),    # Indigo/Slate
    VisualCard(title="AI Flow Lab", bg_color=(22, 27, 34), accent_color=(16, 185, 129), logo_color=(16, 185, 129)),     # Emerald/Dark
    VisualCard(title="AI Flow Lab", bg_color=(30, 10, 45), accent_color=(236, 72, 153), logo_color=(236, 72, 153)),     # Pink/Dark Purple
    VisualCard(title="AI Flow Lab", bg_color=(10, 30, 20), accent_color=(34, 197, 94), logo_color=(34, 197, 94)),       # Green/Dark
    VisualCard(title="AI Flow Lab", bg_color=(45, 15, 10), accent_color=(249, 115, 22), logo_color=(249, 115, 22)),     # Orange/Dark
    VisualCard(title="AI Flow Lab", bg_color=(10, 40, 45), accent_color=(6, 182, 212), logo_color=(6, 182, 212)),       # Cyan/Teal
    VisualCard(title="AI Flow Lab", bg_color=(40, 10, 40), accent_color=(168, 85, 247), logo_color=(168, 85, 247)),     # Purple
    VisualCard(title="AI Flow Lab", bg_color=(45, 35, 10), accent_color=(234, 179, 8), logo_color=(234, 179, 8)),       # Yellow/Amber
]


_card_theme_index = 0


def get_next_theme() -> VisualCard:
    """Get next color theme in rotation."""
    global _card_theme_index
    theme = CARD_THEMES[_card_theme_index % len(CARD_THEMES)]
    _card_theme_index += 1
    return theme


def generate_visual_card(card: VisualCard, output_path: Optional[str] = None) -> str:
    """
    Generate a dynamic visual card/background using Pillow.
    Creates unique gradient + noise + text per scene.
    """
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"card_{unique_id(card.title)}.png")

    try:
        # Create base image with gradient
        img = Image.new("RGB", (card.width, card.height), card.bg_color)
        draw = ImageDraw.Draw(img)

        # Add subtle gradient overlay
        for y in range(card.height):
            ratio = y / card.height
            r = int(card.bg_color[0] + (card.accent_color[0] - card.bg_color[0]) * ratio * 0.15)
            g = int(card.bg_color[1] + (card.accent_color[1] - card.bg_color[1]) * ratio * 0.15)
            b = int(card.bg_color[2] + (card.accent_color[2] - card.bg_color[2]) * ratio * 0.15)
            draw.line([(0, y), (card.width, y)], fill=(r, g, b))

        # Add noise texture for uniqueness
        noise = Image.effect_noise((card.width, card.height), 100).convert("L")
        noise = ImageEnhance.Brightness(noise).enhance(0.03)
        img = Image.composite(img, Image.new("RGB", img.size, card.accent_color), noise)

        # Add geometric accent shapes
        for i in range(3):
            x = random.randint(0, card.width)
            y = random.randint(0, card.height)
            size = random.randint(100, 300)
            alpha = random.randint(15, 35)
            shape_img = Image.new("RGBA", (card.width, card.height), (0, 0, 0, 0))
            shape_draw = ImageDraw.Draw(shape_img)
            shape_draw.ellipse([x, y, x + size, y + size],
                             fill=(*card.accent_color, alpha))
            img = Image.alpha_composite(img.convert("RGBA"), shape_img).convert("RGB")

        # Load font
        try:
            font_title = ImageFont.truetype("arial.ttf", card.font_size_title)
            font_subtitle = ImageFont.truetype("arial.ttf", card.font_size_subtitle)
            font_logo = ImageFont.truetype("arial.ttf", 24)
        except:
            font_title = ImageFont.load_default()
            font_subtitle = ImageFont.load_default()
            font_logo = ImageFont.load_default()

        # Draw title (centered, upper-third)
        title_bbox = draw.textbbox((0, 0), card.title, font=font_title)
        title_w = title_bbox[2] - title_bbox[0]
        title_h = title_bbox[3] - title_bbox[1]
        title_x = (card.width - title_w) // 2
        title_y = card.height // 3 - title_h // 2

        # Title shadow
        draw.text((title_x + 3, title_y + 3), card.title, font=font_title, fill=(0, 0, 0, 180))
        # Title main
        draw.text((title_x, title_y), card.title, font=font_title, fill=card.text_color)

        # Draw subtitle
        if card.subtitle:
            sub_bbox = draw.textbbox((0, 0), card.subtitle, font=font_subtitle)
            sub_w = sub_bbox[2] - sub_bbox[0]
            sub_h = sub_bbox[3] - sub_bbox[1]
            sub_x = (card.width - sub_w) // 2
            sub_y = title_y + title_h + 30
            draw.text((sub_x + 2, sub_y + 2), card.subtitle, font=font_subtitle, fill=(0, 0, 0, 180))
            draw.text((sub_x, sub_y), card.subtitle, font=font_subtitle, fill=card.accent_color)

        # Draw logo bottom-right
        logo_bbox = draw.textbbox((0, 0), card.logo_text, font=font_logo)
        logo_w = logo_bbox[2] - logo_bbox[0]
        logo_h = logo_bbox[3] - logo_bbox[1]
        logo_x = card.width - logo_w - 40
        logo_y = card.height - logo_h - 40
        draw.text((logo_x, logo_y), card.logo_text, font=font_logo, fill=card.logo_color)

        # Save
        img.save(output_path, quality=95)
        logger.info(f"Visual card generated: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Visual card generation failed: {e}")
        raise


def generate_scene_card(scene_text: str, scene_number: int, total_scenes: int,
                        output_path: Optional[str] = None) -> str:
    """Generate a visual card for a specific scene with dynamic content."""
    theme = get_next_theme()

    # Extract key phrase for title (first 40 chars or first sentence)
    title = scene_text[:40].strip()
    if "." in scene_text:
        title = scene_text.split(".")[0].strip()[:40]

    subtitle = f"Scene {scene_number} of {total_scenes}  |  @aiflowlab101"

    card = VisualCard(
        title=title,
        subtitle=subtitle,
        bg_color=theme.bg_color,
        accent_color=theme.accent_color,
        text_color=theme.text_color,
        logo_color=theme.logo_color
    )

    return generate_visual_card(card, output_path)


# ─────────────────────────────────────────────────────────────────────────────
# Voiceover Generation (ElevenLabs + edge-tts fallback)
# ─────────────────────────────────────────────────────────────────────────────

async def generate_voiceover_elevenlabs(text: str,
                                         voice_id: Optional[str] = None,
                                         output_path: Optional[str] = None,
                                         speed: float = 1.12) -> Optional[str]:
    """
    Generate voiceover using ElevenLabs API (paid).
    Applies +12% tempo for tighter pacing.
    """
    if not ELEVENLABS_API_KEY:
        logger.warning("ELEVENLABS_API_KEY not set, skipping ElevenLabs")
        return None

    if ElevenLabs is None:
        logger.warning("elevenlabs package not installed")
        return None

    if voice_id is None:
        voice_id = ELEVENLABS_VOICE_ID

    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(_track_temp(Path(OUTPUT_DIR) / f"voiceover_eleven_{unique_id(text)}.mp3"))

    try:
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

        # Generate with speed boost (+12% tempo = 1.12)
        audio = client.text_to_speech.convert(
            voice_id=voice_id,
            text=text,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            voice_settings={
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.2,
                "use_speaker_boost": True,
                "speed": speed
            }
        )

        # Save audio bytes
        with open(output_path, "wb") as f:
            for chunk in audio:
                f.write(chunk)

        logger.info(f"ElevenLabs voiceover generated: {output_path} (voice: {voice_id}, speed: {speed})")
        return output_path

    except Exception as e:
        logger.error(f"ElevenLabs voiceover failed: {e}")
        # Cleanup on failure
        try:
            Path(output_path).unlink(missing_ok=True)
        except Exception:
            pass
        return None


async def generate_voiceover(text: str, voice: Optional[str] = None,
                             output_path: Optional[str] = None,
                             use_elevenlabs: bool = True) -> str:
    """
    Generate voiceover with ElevenLabs (paid) + edge-tts (free fallback).
    Falls back automatically if ElevenLabs fails or key not set.
    """
    # Try ElevenLabs first
    if use_elevenlabs and ELEVENLABS_API_KEY:
        result = await generate_voiceover_elevenlabs(text, output_path=output_path)
        if result:
            return result
        logger.info("ElevenLabs failed, falling back to edge-tts")

    # Fallback to edge-tts
    if voice is None:
        voice = get_next_voice()

    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"voiceover_{unique_id(text)}.mp3")

    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_path)

        logger.info(f"Voiceover generated (edge-tts): {output_path} (voice: {voice})")
        return output_path

    except Exception as e:
        logger.error(f"Voiceover generation failed: {e}")
        raise


async def generate_voiceover_for_script(script: str,
                                         output_dir: Optional[str] = None,
                                         use_elevenlabs: bool = True) -> List[str]:
    """
    Generate voiceover for each scene in a script.
    Script format: [0-2s: HOOK] [2-25s: STORY] [25-30s: CTA]
    Returns list of audio file paths.
    """
    if output_dir is None:
        output_dir = str(OUTPUT_DIR / f"voiceover_{unique_id(script)}")
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Parse scenes from brackets
    import re
    scenes = re.findall(r'\[([^\]]+)\]', script)
    if not scenes:
        scenes = [script]  # Fallback: treat whole script as one scene

    audio_files = []
    for i, scene in enumerate(scenes):
        # Clean scene text (remove timing prefix like "0-2s: HOOK")
        clean_text = re.sub(r'^\d+-\d+s:\s*', '', scene).strip()
        if not clean_text:
            continue

        voice = get_next_voice()
        out_path = Path(output_dir) / f"scene_{i+1}_{voice}.mp3"

        await generate_voiceover(clean_text, voice=voice, output_path=str(out_path), use_elevenlabs=use_elevenlabs)
        audio_files.append(str(out_path))

    return audio_files


# ─────────────────────────────────────────────────────────────────────────────
# Video Uniqueization (Ken Burns Zoom + Color Correction)
# ─────────────────────────────────────────────────────────────────────────────

def uniqueize_video_ken_burns(video_path: str, output_path: Optional[str] = None,
                               zoom_start: float = 1.0, zoom_end: float = 1.08,
                               duration: Optional[float] = None,
                               brightness: float = 1.03, contrast: float = 1.05,
                               saturation: float = 1.07) -> str:
    """
    Apply Ken Burns zoom effect + color correction for uniqueness.
    - Slow zoom from zoom_start to zoom_end over video duration
    - Per-video unique color grading (brightness/contrast/saturation)
    """
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"kenburns_{unique_id(video_path)}.mp4")

    try:
        # Get video duration if not provided
        if duration is None:
            probe_cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", video_path
            ]
            result = subprocess.run(probe_cmd, capture_output=True, text=True)
            duration = float(result.stdout.strip()) if result.stdout.strip() else 10.0

        # Ken Burns zoom filter: zoompan with linear zoom
        # zoompan=z='min(zoom+0.001,1.08)':d=duration*25:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'
        zoom_step = (zoom_end - zoom_start) / (duration * 25)  # 25 fps

        vf = (
            f"scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,"
            f"scale=w='trunc(iw*(1+0.06*t/{max(duration, 1.0):.2f})/2)*2':h='trunc(ih*(1+0.06*t/{max(duration, 1.0):.2f})/2)*2':eval=frame,"
            f"crop=1080:1920:(iw-1080)/2:(ih-1920)/2,"
            f"eq=brightness={brightness - 1:.3f}:contrast={contrast}:saturation={saturation}"
        )

        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", vf,
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-c:a", "copy",
            "-t", str(duration),
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg Ken Burns failed: {result.stderr[:500]}")

        logger.info(f"Ken Burns uniqueized: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Ken Burns uniqueization failed: {e}")
        raise


def uniqueize_video_simple(video_path: str, output_path: Optional[str] = None,
                           zoom: float = 1.05, brightness: float = 1.03,
                           contrast: float = 1.05, saturation: float = 1.07) -> str:
    """
    Simple uniqueization (faster, no Ken Burns).
    """
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"unique_{unique_id(video_path)}.mp4")

    try:
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", f"scale=iw*{zoom}:ih*{zoom},eq=brightness={brightness-1:.3f}:contrast={contrast}:saturation={saturation}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "copy",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg uniqueization failed: {result.stderr[:500]}")

        logger.info(f"Video uniqueized: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Video uniqueization failed: {e}")
        raise


# ─────────────────────────────────────────────────────────────────────────────
# Large Dynamic Subtitles (Burned In)
# ─────────────────────────────────────────────────────────────────────────────

def add_dynamic_subtitles(video_path: str, subtitles: List[Dict[str, Any]],
                          output_path: Optional[str] = None,
                          font_size: int = 36,
                          font_color: str = "white",
                          outline_color: str = "black",
                          outline_width: int = 3,
                          position: str = "bottom",
                          box: bool = True,
                          box_color: str = "0x000000AA") -> str:
    """
    Add large, dynamic subtitles burned into video.
    subtitles: list of {"text": str, "start": float, "end": float}
    position: "bottom", "center", "top"
    box: semi-transparent background box behind text
    """
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"subtitled_{unique_id(video_path)}.mp4")

    try:
        filter_parts = []

        # Position calculations
        if position == "bottom":
            y_expr = "h - text_h - 100"
        elif position == "center":
            y_expr = "(h - text_h) / 2"
        else:  # top
            y_expr = "100"

        for i, sub in enumerate(subtitles):
            text = sub["text"].replace("'", "\\'").replace(":", "\\:")
            start = sub.get("start", 0)
            end = sub.get("end", start + 3)

            # Build drawtext filter with large font, outline, and optional box
            drawtext = (
                f"drawtext=fontfile='{DEFAULT_FONT}':"
                f"text='{text}':"
                f"fontsize={font_size}:"
                f"fontcolor={font_color}:"
                f"borderw={outline_width}:bordercolor={outline_color}:"
                f"x=(w-text_w)/2:y={y_expr}:"
            )
            if box:
                drawtext += f"box=1:boxcolor={box_color}:boxborderw=15:"
            drawtext += f"enable='between(t\\,{start}\\,{end})'"

            filter_parts.append(drawtext)

        vf = ",".join(filter_parts)

        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", vf,
            "-c:a", "copy",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg dynamic subtitles failed: {result.stderr[:500]}")

        logger.info(f"Dynamic subtitles added: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Dynamic subtitle addition failed: {e}")
        raise


def add_subtitles_from_srt(video_path: str, srt_path: str,
                           output_path: Optional[str] = None,
                           font_size: int = 32) -> str:
    """Add subtitles from an .srt file using ffmpeg subtitles filter with styling."""
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"subtitled_{unique_id(video_path)}.mp4")

    try:
        # Use subtitles filter with force_style for large, styled subs
        style = f"FontName={DEFAULT_FONT},FontSize={font_size},PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=3,Outline=3,Shadow=1,MarginV=100,Alignment=2"

        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", f"subtitles={srt_path}:force_style='{style}'",
            "-c:a", "copy",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg SRT subtitles failed: {result.stderr[:500]}")

        logger.info(f"SRT subtitles added: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"SRT subtitle addition failed: {e}")
        raise


def parse_script_to_subtitles(script: str, words_per_sub: int = 8) -> List[Dict[str, Any]]:
    """
    Parse script into timed subtitle chunks.
    Returns list of {"text": str, "start": float, "end": float}
    """
    import re

    # Remove bracket markers
    clean = re.sub(r'\[\d+-\d+s:\s*[A-Z]+\]\s*', '', script)
    words = clean.split()

    subtitles = []
    current_time = 0.0
    words_per_second = 2.5  # Average speaking pace

    for i in range(0, len(words), words_per_sub):
        chunk = words[i:i + words_per_sub]
        text = " ".join(chunk)
        duration = len(chunk) / words_per_second

        subtitles.append({
            "text": text,
            "start": current_time,
            "end": current_time + duration
        })
        current_time += duration

    return subtitles


# ─────────────────────────────────────────────────────────────────────────────
# Ambient Audio Track (Unique Per Video)
# ─────────────────────────────────────────────────────────────────────────────

def add_ambient_audio(video_path: str, ambient_path: Optional[str] = None,
                      output_path: Optional[str] = None,
                      ambient_volume: float = 0.12) -> str:
    """
    Mix unique ambient audio track under voiceover.
    ambient_path: path to ambient track, or None to use generated tone
    ambient_volume: volume level (0.0-1.0)
    """
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"ambient_{unique_id(video_path)}.mp4")

    try:
        # If no ambient provided, generate a subtle tone
        if ambient_path is None:
            ambient_path = str(OUTPUT_DIR / f"ambient_{unique_id('generated')}.wav")
            # Generate subtle ambient tone using ffmpeg
            gen_cmd = [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "sine=frequency=80:duration=30",
                "-af", f"volume={ambient_volume},lowpass=f=200",
                ambient_path
            ]
            subprocess.run(gen_cmd, capture_output=True, check=False)

        # Mix ambient with video audio
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-stream_loop", "-1", "-i", ambient_path,
            "-filter_complex",
            f"[1:a]volume={ambient_volume},aloop=loop=-1:size=2e+09[amb];"
            f"[0:a][amb]amix=inputs=2:duration=first:dropout_transition=3[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg ambient mix failed: {result.stderr[:500]}")

        logger.info(f"Ambient audio mixed: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Ambient audio mixing failed: {e}")
        raise


# ─────────────────────────────────────────────────────────────────────────────
# Video Concatenation
# ─────────────────────────────────────────────────────────────────────────────

def concatenate_videos(video_paths: List[str], output_path: Optional[str] = None) -> str:
    """Concatenate multiple video clips into one using ffmpeg."""
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = str(OUTPUT_DIR / f"concat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")

    try:
        concat_file = OUTPUT_DIR / "concat_list.txt"
        with open(concat_file, "w", encoding="utf-8") as f:
            for vp in video_paths:
                f.write(f"file '{Path(vp).resolve()}'\n")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg concatenation failed: {result.stderr[:500]}")

        concat_file.unlink(missing_ok=True)
        logger.info(f"Videos concatenated: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Video concatenation failed: {e}")
        raise


# ─────────────────────────────────────────────────────────────────────────────
# Full Pipeline: Build Complete Short-Form Video
# ─────────────────────────────────────────────────────────────────────────────

async def build_complete_video(script: str,
                               background_videos: List[str],
                               platform: str = "reels",
                               title: str = "",
                               use_ken_burns: bool = True,
                               add_ambient: bool = True) -> Dict[str, Any]:
    """
    Complete pipeline: Script → Voiceover per scene → Visual cards → Ken Burns → Subtitles → Ambient → Concat
    Returns dict with output_path and metadata.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    steps = []

    # Parse scenes from script
    import re
    scenes = re.findall(r'\[([^\]]+)\]', script)
    if not scenes:
        scenes = [script]

    scene_videos = []

    for i, scene in enumerate(scenes):
        scene_num = i + 1
        total = len(scenes)

        # Clean scene text
        clean_text = re.sub(r'^\d+-\d+s:\s*', '', scene).strip()
        if not clean_text:
            continue

        logger.info(f"Processing scene {scene_num}/{total}: {clean_text[:50]}...")

        # 1. Generate visual card for scene
        card_path = generate_scene_card(clean_text, scene_num, total)
        steps.append(("visual_card", card_path))

        # 2. Generate voiceover for scene
        voice_path = await generate_voiceover(clean_text)
        steps.append(("voiceover", voice_path))

        # 3. Get background video (cycle through provided)
        bg_video = background_videos[i % len(background_videos)]

        # 4. Apply Ken Burns + color correction to background
        if use_ken_burns:
            # Get voiceover duration for Ken Burns timing
            probe_cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", voice_path
            ]
            result = subprocess.run(probe_cmd, capture_output=True, text=True)
            voice_duration = float(result.stdout.strip()) if result.stdout.strip() else 5.0

            try:
                unique_bg = uniqueize_video_ken_burns(bg_video, duration=voice_duration + 0.5)
            except Exception:
                unique_bg = uniqueize_video_simple(bg_video)
        else:
            unique_bg = uniqueize_video_simple(bg_video)
        steps.append(("ken_burns", unique_bg))

        # 5. Create scene video: overlay card + voiceover on background
        scene_output = str(OUTPUT_DIR / f"scene_{scene_num}_{unique_id(clean_text)}.mp4")

        # Build filter: background + card overlay + voiceover audio
        filter_complex = (
            f"[0:v][1:v]overlay=(W-w)/2:(H-h)/2[vg];"
            f"[vg][2:a]amix=inputs=2:duration=first[aout]"
        )

        cmd = [
            "ffmpeg", "-y",
            "-i", unique_bg,
            "-i", card_path,
            "-i", voice_path,
            "-filter_complex", filter_complex,
            "-map", "[vg]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            scene_output
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg scene compose failed: {result.stderr[:500]}")

        scene_videos.append(scene_output)
        steps.append((f"scene_{scene_num}", scene_output))

    # 6. Concatenate all scenes
    if len(scene_videos) > 1:
        final_video = concatenate_videos(scene_videos)
    else:
        final_video = scene_videos[0]
    steps.append(("concatenated", final_video))

    # 7. Add dynamic subtitles (parse full script)
    subtitles = parse_script_to_subtitles(script)
    subtitled = add_dynamic_subtitles(final_video, subtitles, font_size=36)
    steps.append(("subtitles", subtitled))

    # 8. Add ambient audio
    if add_ambient:
        final_output = add_ambient_audio(subtitled, ambient_volume=0.1)
        steps.append(("ambient", final_output))
    else:
        final_output = subtitled

    return {
        "success": True,
        "output_path": final_output,
        "scene_count": len(scene_videos),
        "steps": steps,
        "title": title or f"AI Flow Lab Video {datetime.now().strftime('%Y%m%d')}",
        "created_at": datetime.now().isoformat()
    }


# Simplified builders for compatibility
def build_short(video_path: str, title: str, subtitle_text: Optional[str] = None,
                voice_text: Optional[str] = None, voice: Optional[str] = None,
                uniqueize: bool = True, add_subs: bool = True) -> Dict[str, Any]:
    """Build a complete short-form video (simplified)."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    steps = []
    current = video_path

    if voice_text:
        voice_path = asyncio.run(generate_voiceover(voice_text, voice=voice))
        steps.append(("voiceover", voice_path))

    if uniqueize:
        current = uniqueize_video_simple(current)
        steps.append(("uniqueize", current))

    if add_subs and subtitle_text:
        subs = parse_script_to_subtitles(subtitle_text)
        current = add_dynamic_subtitles(current, subs, font_size=32)
        steps.append(("subtitles", current))

    return {
        "success": True,
        "output_path": current,
        "original_path": video_path,
        "steps": steps,
        "title": title,
        "created_at": datetime.now().isoformat()
    }


def build_reel(video_path: str, caption: str, voice_text: Optional[str] = None,
               voice: Optional[str] = None, uniqueize: bool = True) -> Dict[str, Any]:
    return build_short(video_path, caption, subtitle_text=caption,
                       voice_text=voice_text, voice=voice,
                       uniqueize=uniqueize, add_subs=True)


def build_tiktok(video_path: str, caption: str, voice_text: Optional[str] = None,
                 voice: Optional[str] = None, uniqueize: bool = True) -> Dict[str, Any]:
    return build_short(video_path, caption, subtitle_text=caption,
                       voice_text=voice_text, voice=voice,
                       uniqueize=uniqueize, add_subs=True)


# Quick helper functions
def build_ai_tip_video(tip: str, background_video: str, platform: str = "all") -> Dict[str, Any]:
    return build_short(
        video_path=background_video,
        title=f"AI Tip: {tip[:50]}",
        subtitle_text=tip,
        voice_text=tip,
        uniqueize=True,
        add_subs=True
    )


def build_tool_review_video(tool_name: str, description: str, rating: float,
                            background_video: str) -> Dict[str, Any]:
    text = f"{tool_name} review. Rating: {rating} out of 5. {description}"
    return build_short(
        video_path=background_video,
        title=f"{tool_name} Review ⭐{rating}/5",
        subtitle_text=text,
        voice_text=text,
        uniqueize=True,
        add_subs=True
    )


def build_workflow_demo_video(workflow_name: str, steps_text: str,
                              background_video: str) -> Dict[str, Any]:
    text = f"Automation demo: {workflow_name}. {steps_text}"
    return build_short(
        video_path=background_video,
        title=f"Automation: {workflow_name}",
        subtitle_text=text,
        voice_text=text,
        uniqueize=True,
        add_subs=True
    )


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        print("Usage: python video_builder.py (import as module)")
        print("Example: from content_factory.video_builder import build_complete_video")
    else:
        print("Video Builder module ready.")
        print(f"Available voices: {len(ENGLISH_VOICES)}")
        print(f"Available themes: {len(CARD_THEMES)}")

# SAFE_RETRY_HELPER_V1
import random as _random
import time as _time

def call_with_retry(fn, max_attempts=4, base_delay=1.0):
    for attempt in range(max_attempts):
        try:
            return fn()
        except Exception as exc:
            msg = str(exc)
            is_transient = any(code in msg for code in ("409", "429", "502", "503", "Timeout", "timed out", "Connection"))
            if not is_transient or attempt == max_attempts - 1:
                raise
            delay = (base_delay * (2 ** attempt)) + _random.uniform(0.2, 0.9)
            _time.sleep(delay)
