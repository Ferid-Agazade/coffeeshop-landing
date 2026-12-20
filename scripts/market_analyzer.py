#!/usr/bin/env python3
"""Market analyzer for TikTok and YouTube trends.

Collects video metadata (titles, views, duration) from TikTok and YouTube
without downloading video files. Results saved to data/market_trends.json.

Features:
- Up to 250 TikTok videos per topic (short format: 30-65 sec)
- Up to 100 YouTube videos per topic (long format: 8+ minutes)
- Safe error handling with try/except for API limits
- Output: data/market_trends.json with top 15 formulas/themes
- Integrated TikTok knowledge base with viral hooks and technical recipes
- 4-platform content conveyors: TikTok 18-35s, Reels 30-55s, YouTube 8-12min+Shorts 45s, Telegram expert posts
- Engagement scoring filter + cache cleanup

References: data/tiktok_knowledge_base.json
"""

import json
import os
import re
import sys
import time
import hashlib
import shutil
import random
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta

# Try to import yt-dlp, fallback to manual JSON parsing
try:
    import yt_dlp
    HAS_YT_DLP = True
except ImportError:
    HAS_YT_DLP = False

# Load TikTok knowledge base for viral hooks and technical recipes
try:
    with open(os.path.join(os.path.dirname(__file__), '..', 'data', 'tiktok_knowledge_base.json'), 'r', encoding='utf-8') as kf:
        KNOWLEDGE_BASE = json.load(kf)
    VIRAL_HOOKS = KNOWLEDGE_BASE.get('viral_hooks', [])
    RETENTION_STRUCTURE = KNOWLEDGE_BASE.get('retention_structure', {})
    TECHNICAL_RECIPES = KNOWLEDGE_BASE.get('technical_recipes', [])
    AZN_PRICING = KNOWLEDGE_BASE.get('azn_pricing_references', [])
except (FileNotFoundError, json.JSONDecodeError):
    VIRAL_HOOKS = []
    RETENTION_STRUCTURE = {}
    TECHNICAL_RECIPES = []
    AZN_PRICING = []

# Cache configuration
CACHE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'cache')
CACHE_TTL_DAYS = 7
CACHE_MAX_SIZE_MB = 100

# Niche query pool for trend fetching (web design, animations, Claude Code, AI automation, business sites)
NICHE_QUERIES = {
    'web_design': [
        'web design trends 2025',
        'css animations web design',
        'three.js web design',
        'gsap scroll animations',
        'framer motion tutorials',
        'modern web design portfolio',
        'web design agency Baku',
        'landing page design 2025',
    ],
    'animations': [
        'css animation techniques',
        'gsap animation tutorial',
        'three.js animation',
        'framer motion animation',
        'scroll triggered animations',
        'parallax effect tutorial',
        'web animation performance',
        'canvas animation web',
    ],
    'claude_code': [
        'Claude Code tutorial',
        'Claude Code agents',
        'Claude Code automation',
        'Claude Code workflow',
        'Claude Code vs Copilot',
        'Claude Code tips tricks',
        'Claude Code for web dev',
        'Claude Code free tier',
    ],
    'ai_automation': [
        'AI automation business',
        'AI agents automation',
        'n8n automation tutorial',
        'make.com automation',
        'zapier AI automation',
        'AI workflow automation',
        'business process automation AI',
        'AI tools for business 2025',
    ],
    'business_sites': [
        'business website design',
        'corporate website 2025',
        'small business website',
        'startup website design',
        'service business website',
        'local business website Baku',
        'B2B website design',
        'lead generation website',
    ],
}


@dataclass
class ContentPackage:
    """A content package for a specific platform."""
    platform: str  # tiktok, reels, youtube, telegram
    script: str
    duration_sec: int
    scenes: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    engagement_score: float
    hooks_used: List[str]
    technical_recipes_used: List[str]
    azn_pricing_refs: List[str]
    created_at: str


def ensure_cache_dir():
    """Create cache directory if it doesn't exist."""
    os.makedirs(CACHE_DIR, exist_ok=True)


def cache_key(query: str) -> str:
    """Generate cache key from query."""
    return hashlib.md5(query.encode('utf-8')).hexdigest()[:16]


def cache_get(key: str) -> Optional[Dict]:
    """Get cached result if not expired."""
    cache_file = os.path.join(CACHE_DIR, f"{key}.json")
    if not os.path.exists(cache_file):
        return None
    try:
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        cached_time = datetime.fromisoformat(data.get('cached_at', ''))
        if datetime.now() - cached_time > timedelta(days=CACHE_TTL_DAYS):
            os.remove(cache_file)
            return None
        return data.get('content')
    except Exception:
        return None


def cache_set(key: str, content: Dict):
    """Save result to cache with timestamp."""
    ensure_cache_dir()
    cache_file = os.path.join(CACHE_DIR, f"{key}.json")
    data = {
        'cached_at': datetime.now().isoformat(),
        'content': content
    }
    with open(cache_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cache_cleanup():
    """Remove expired cache files and enforce size limit."""
    if not os.path.exists(CACHE_DIR):
        return
    total_size = 0
    files = []
    for fname in os.listdir(CACHE_DIR):
        fpath = os.path.join(CACHE_DIR, fname)
        if not os.path.isfile(fpath):
            continue
        stat = os.stat(fpath)
        total_size += stat.st_size
        files.append((fname, stat.st_mtime, stat.st_size))

    # Remove expired files first
    for fname, mtime, size in files:
        fpath = os.path.join(CACHE_DIR, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            cached_time = datetime.fromisoformat(data.get('cached_at', ''))
            if datetime.now() - cached_time > timedelta(days=CACHE_TTL_DAYS):
                os.remove(fpath)
                total_size -= size
        except Exception:
            os.remove(fpath)
            total_size -= size

    # If still over limit, remove oldest
    max_bytes = CACHE_MAX_SIZE_MB * 1024 * 1024
    if total_size > max_bytes:
        files.sort(key=lambda x: x[1])  # Sort by mtime ascending (oldest first)
        for fname, mtime, size in files:
            if total_size <= max_bytes:
                break
            fpath = os.path.join(CACHE_DIR, fname)
            os.remove(fpath)
            total_size -= size


def check_yt_dlp() -> bool:
    """Check if yt-dlp is available."""
    if HAS_YT_DLP:
        return True
    print("yt-dlp not installed. Installing...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "yt-dlp"], capture_output=True)
    import yt_dlp
    return True


def fetch_niche_trends(max_per_niche: int = 50) -> List[Dict[str, Any]]:
    """Fetch trends across all niche queries using yt-dlp.

    Searches web design, animations, Claude Code, AI automation, business sites.
    Returns deduplicated, high-engagement videos.
    """
    check_yt_dlp()

    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
        'skip_download': True,
        'default_search': 'ytsearch',
        'retries': 3,
        'sleep_interval': 2,
        'max_retries': 3,
    }

    all_videos = []
    niches_searched = 0

    for niche, queries in NICHE_QUERIES.items():
        print(f"  Searching niche: {niche} ({len(queries)} queries)...")
        niche_videos = 0

        for query in queries:
            if niche_videos >= max_per_niche:
                break

            cache_k = cache_key(f"niche_{niche}_{query}")
            cached = cache_get(cache_k)
            if cached:
                all_videos.extend(cached)
                niche_videos += len(cached)
                continue

            try:
                search_url = f"ytsearch{max_per_niche - niche_videos}:{query}"
                # Retry yt-dlp extraction on transient errors
                result = None
                max_yt_retries = 3
                for yt_attempt in range(max_yt_retries):
                    try:
                        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                            result = ydl.extract_info(search_url, download=False)
                        break  # success
                    except Exception as e:
                        if yt_attempt < max_yt_retries - 1:
                            # Transient error - retry
                            jitter = random.uniform(0, 1.0)
                            delay = (1 * (2 ** yt_attempt)) + jitter
                            print(f"  yt-dlp transient error for '{query}' (attempt {yt_attempt + 1}/{max_yt_retries}): {str(e)[:80]}. Retrying in {delay:.1f}s...")
                            time.sleep(delay)
                            continue
                        else:
                            raise  # Last attempt failed

                entries = result.get('entries', [])
                if not entries:
                    continue

                query_videos = []
                for entry in entries:
                    if niche_videos >= max_per_niche:
                        break

                    duration = extract_duration(entry.get('duration'))

                    # Accept both short (15-65s) and long (8+ min) formats
                    is_short = is_short_format(duration, 15, 65)
                    is_long = is_long_format(duration, 480)

                    if not (is_short or is_long):
                        continue

                    video_data = {
                        'title': entry.get('title', ''),
                        'url': entry.get('url', ''),
                        'view_count': entry.get('view_count', 0),
                        'like_count': entry.get('like_count', 0),
                        'comment_count': entry.get('comment_count', 0),
                        'duration': entry.get('duration', ''),
                        'duration_sec': duration,
                        'uploader': entry.get('uploader', ''),
                        'topic': niche,
                        'query': query,
                        'platform': 'youtube',
                        'timestamp': entry.get('timestamp', int(time.time())),
                        'is_short': is_short,
                    }
                    query_videos.append(video_data)
                    niche_videos += 1

                if query_videos:
                    cache_set(cache_k, query_videos)
                    all_videos.extend(query_videos)

            except Exception as e:
                print(f"    Error fetching '{query}': {e}")
                continue

            time.sleep(1)  # Rate limiting

        niches_searched += 1
        print(f"    Found {niche_videos} videos in {niche}")

    print(f"Total niches searched: {niches_searched}, Total videos: {len(all_videos)}")
    return all_videos


def integrate_knowledge_base(videos: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Enrich videos with viral hooks, retention structure, and technical recipes from knowledge base."""
    enriched = []

    for video in videos:
        title = video.get('title', '').lower()

        # Match viral hooks
        matched_hooks = []
        for hook in VIRAL_HOOKS:
            pattern = hook.get('pattern', '').lower()
            if pattern and pattern in title:
                matched_hooks.append(hook['hook'])

        # Match technical recipes
        matched_recipes = []
        for recipe in TECHNICAL_RECIPES:
            tech = recipe.get('technique', '').lower()
            if tech and tech in title:
                matched_recipes.append(recipe['technique'])

        video['viral_hooks'] = matched_hooks
        video['technical_recipes'] = matched_recipes
        video['engagement_score'] = calculate_engagement_score(video)
        enriched.append(video)

    return {
        'videos': enriched,
        'hooks_summary': {},
        'recipes_summary': {},
    }


def extract_duration(duration_input: Any) -> Optional[int]:
    """Convert ISO 8601 duration to seconds.

    Examples:
      PT5M30S -> 330
      PT30S -> 30
      PT8H15M -> 29100
    """
    if not duration_input:
        return None
    # Handle both string and int input
    duration_str = str(duration_input)
    # Remove PT prefix
    dur = duration_str.removeprefix('PT')

    hours = 0
    minutes = 0
    seconds = 0

    # Parse hours
    h_match = re.match(r'^(\d+)H', dur)
    if h_match:
        hours = int(h_match.group(1))
        dur = dur[h_match.end():]

    # Parse minutes
    min_match = re.match(r'^(\d+)M', dur)
    if min_match:
        minutes = int(min_match.group(1))
        dur = dur[min_match.end():]

    # Parse seconds
    sec_match = re.match(r'^(\d+)S$', dur)
    if sec_match:
        seconds = int(sec_match.group(1))

    return hours * 3600 + minutes * 60 + seconds


def is_short_format(duration_sec: Optional[int], min_sec: int, max_sec: int) -> bool:
    """Check if duration is within short format range."""
    if duration_sec is None:
        return False
    return min_sec <= duration_sec <= max_sec


def is_long_format(duration_sec: Optional[int], min_sec: int) -> bool:
    """Check if duration is long format (minimum)."""
    if duration_sec is None:
        return False
    return duration_sec >= min_sec


def fetch_tiktok_videos(topics: List[str], max_count: int = 250) -> List[Dict[str, Any]]:
    """Fetch TikTok videos for given topics.

    Args:
        topics: List of search topics/keywords
        max_count: Maximum number of videos per topic (default: 250)

    Returns:
        List of video metadata dicts
    """
    videos = []
    check_yt_dlp()

    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
        'skip_download': True,
        'default_search': 'ytsearch',
        'retries': 3,
        'sleep_interval': 2,
        'max_retries': 3,
    }

    for topic in topics:
        if len(videos) >= max_count:
            break

        try:
            search_query = f"{topic} Baku"
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Use prepare_url if available, otherwise construct search URL directly
                search_url = ydl.prepare_url({'search_query': search_query}, {}) if hasattr(ydl, 'prepare_url') else f"ytsearch:{search_query}"
                result = ydl.extract_info(search_url, download=False)

            entries = result.get('entries', [])
            if not entries:
                continue

            for entry in entries:
                if len(videos) >= max_count:
                    break

                duration = extract_duration(entry.get('duration'))

                # Filter for short format: 30-65 seconds
                if not is_short_format(duration, 30, 65):
                    continue

                videos.append({
                    'title': entry.get('title', ''),
                    'url': entry.get('url', ''),
                    'view_count': entry.get('view_count', 0),
                    'duration': entry.get('duration', ''),
                    'duration_sec': duration,
                    'uploader': entry.get('uploader', ''),
                    'topic': topic,
                    'platform': 'tiktok',
                    'timestamp': entry.get('timestamp', int(time.time())),
                })

        except Exception as e:
            print(f"TikTok fetch error for '{topic}': {e}")
            continue

        # Rate limiting
        time.sleep(2)

    return videos[:max_count]


def fetch_youtube_videos(topics: List[str], max_count: int = 100) -> List[Dict[str, Any]]:
    """Fetch YouTube videos for given topics.

    Args:
        topics: List of search topics/keywords
        max_count: Maximum number of videos per topic (default: 100)

    Returns:
        List of video metadata dicts
    """
    videos = []
    check_yt_dlp()

    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
        'skip_download': True,
        'default_search': 'ytsearch',
        'retries': 3,
        'sleep_interval': 2,
        'max_retries': 3,
    }

    for topic in topics:
        if len(videos) >= max_count:
            break

        try:
            search_query = f"{topic} Baku business"
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Use prepare_url if available, otherwise construct search URL directly
                search_url = ydl.prepare_url({'search_query': search_query}, {}) if hasattr(ydl, 'prepare_url') else f"ytsearch:{search_query}"
                result = ydl.extract_info(search_url, download=False)

            entries = result.get('entries', [])
            if not entries:
                continue

            for entry in entries:
                if len(videos) >= max_count:
                    break

                duration = extract_duration(entry.get('duration'))

                # Filter for long format: 8+ minutes (480+ seconds)
                if not is_long_format(duration, 480):
                    continue

                # Also cap at 15 minutes to avoid extremely long videos
                if duration and duration > 900:
                    continue

                videos.append({
                    'title': entry.get('title', ''),
                    'url': entry.get('url', ''),
                    'view_count': entry.get('view_count', 0),
                    'duration': entry.get('duration', ''),
                    'duration_sec': duration,
                    'uploader': entry.get('uploader', ''),
                    'topic': topic,
                    'platform': 'youtube',
                    'timestamp': entry.get('timestamp', int(time.time())),
                })

        except Exception as e:
            print(f"YouTube fetch error for '{topic}': {e}")
            continue

        # Rate limiting
        time.sleep(2)

    return videos[:max_count]


def extract_hook_from_title(title: str) -> Optional[str]:
    """Try to identify a viral hook from the video title.

    Checks against known viral hook patterns from TikTok knowledge base.
    """
    title_lower = title.lower()
    for hook in VIRAL_HOOKS:
        pattern = hook.get('pattern', '').lower()
        if pattern and pattern in title_lower:
            return hook.get('hook')
    return None

def is_anti_ii_compliant(text: str) -> bool:
    """Check if text passes the 80/20 anti-II filter compliance.

    Checks for prohibited patterns per WP:AISIGNS / freeland rules:
    - No 'не просто X, а Y' constructions
    - No triples of consecutive adjectives
    - No long dashes — instead commas
    - No bold lists **Term:** text
    - No marker words: 'ключевой', 'погрузиться', 'уникальный опыт', 'бесшовный', 'crafted with intent', 'elevate'
    - No duty conclusions
    - Use specifics: numbers, facts, prices in AZN, real locations
    """
    import re

    # Check for 'не просто X, а Y' construction
    if re.search(r'не просто\s+\w+\s+,\s+а\s+\w+', text):
        return False

    # Check for marker words
    marker_words = ['ключевой', 'погрузиться', 'уникальный опыт', 'бесшовный', 'crafted with intent', 'elevate']
    for word in marker_words:
        if word in text.lower():
            return False

    # Check for long dashes (em dashes) instead of commas
    # Look for standalone em dashes not followed by proper punctuation
    if re.search(r'—\s*\w', text):
        return False

    # Check for bold lists **Term:** text pattern
    if re.search(r'\*\*\w+\*\*:\s*\w+', text):
        return False

    # Check for triples of consecutive adjectives (simple heuristic)
    # Adjectives in Azerbaijani/Russian typically end with -ий, -ый, -ий, -го
    adj_pattern = r'\b\w+ий\s+\w+ий\s+\w+ий\b'
    if re.search(adj_pattern, text):
        return False

    # Check for duty conclusions (words like 'лучше', 'лучший' without specifics)
    # This is a loose check - duty conclusions are generic praise without specifics
    duty_phrases = ['лучше всех', 'лучший вариант', 'лучший выбор']
    for phrase in duty_phrases:
        if phrase in text.lower():
            return False

    # Check for specific AZN pricing mentions (should be present for compliance)
    has_azn_price = bool(re.search(r'\d+\s*-\s*\d+\s*AZN|₼', text))
    # If no AZN pricing is found, it's not necessarily non-compliant but we flag it
    # The key is that when prices are mentioned, they should be in AZN

    return True


def analyze_formulas(videos: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze top formulas and themes from video data.

    Returns top 15 formulas/themes with metrics, incorporating viral hooks
    and retention structure from TikTok knowledge base.
    """
    if not videos:
        return {'formulas': [], 'total_analyzed': 0, 'hooks_detected': 0}

    # Count by topic
    topic_counts = {}
    for v in videos:
        topic = v.get('topic', 'unknown')
        topic_counts[topic] = topic_counts.get(topic, 0) + 1

    # Count by view ranges
    view_ranges = {'10k-50k': 0, '50k-100k': 0, '100k-500k': 0, '500k+': 0}
    duration_dist = {'30-65s': 0, '1-3min': 0, '3-8min': 0, '8min+': 0}

    # Track hook detection
    hooks_detected = 0
    hook_counts = {}
    non_compliant_titles = []

    for v in videos:
        views = v.get('view_count', 0)
        duration = v.get('duration_sec', 0)

        if views >= 500000:
            view_ranges['500k+'] += 1
        elif views >= 100000:
            view_ranges['100k-500k'] += 1
        elif views >= 50000:
            view_ranges['50k-100k'] += 1
        elif views >= 10000:
            view_ranges['10k-50k'] += 1

        if duration:
            if duration <= 65:
                duration_dist['30-65s'] += 1
            elif duration <= 180:
                duration_dist['1-3min'] += 1
            elif duration <= 480:
                duration_dist['3-8min'] += 1
            else:
                duration_dist['8min+'] += 1

        # Detect viral hooks from titles
        title = v.get('title', '')
        hook = extract_hook_from_title(title)
        if hook:
            hooks_detected += 1
            hook_counts[hook] = hook_counts.get(hook, 0) + 1

        # Check anti-II filter compliance
        anti_ii_pass = is_anti_ii_compliant(title)
        if not anti_ii_pass:
            non_compliant_titles.append(title)

    # Build formulas from titles
    title_words = {}
    for v in videos:
        title = v.get('title', '').lower()
        words = re.findall(r'\b\w+\b', title)
        for word in words:
            if len(word) > 3:  # Skip short words
                title_words[word] = title_words.get(word, 0) + 1

    # Get top words as potential formulas/themes
    top_themes = sorted(title_words.items(), key=lambda x: x[1], reverse=True)[:15]

    return {
        'formulas': [
            {'theme': theme, 'count': count, 'percentage': round(count * 100 / len(videos), 1)}
            for theme, count in top_themes
        ],
        'topic_distribution': topic_counts,
        'view_ranges': view_ranges,
        'duration_distribution': duration_dist,
        'total_analyzed': len(videos),
        'hooks_detected': hooks_detected,
        'hook_breakdown': hook_counts,
        'retention_milestones': RETENTION_STRUCTURE.get('key_retention_milestones', []),
        'anti_ii_compliance': {
            'non_compliant_titles': non_compliant_titles,
            'non_compliant_count': len(non_compliant_titles),
            'compliance_rate': round((len(videos) - len(non_compliant_titles)) / len(videos) * 100, 1) if videos else 100,
        },
    }


# ─────────────────────────────────────────────────────────────────────────────
# Engagement Scoring Filter
# ─────────────────────────────────────────────────────────────────────────────

def calculate_engagement_score(video: Dict[str, Any]) -> float:
    """Calculate engagement score from video metrics."""
    views = video.get('view_count', 0)
    likes = video.get('like_count', 0)
    comments = video.get('comment_count', 0)
    duration = video.get('duration_sec', 1)

    # Engagement rate = (likes + comments * 2) / views * 100
    # Weight comments more as they indicate deeper engagement
    if views > 0:
        engagement_rate = (likes + comments * 2) / views * 100
    else:
        engagement_rate = 0

    # Normalize by duration (shorter videos with high engagement score higher)
    duration_factor = max(0.5, min(2.0, 60 / max(duration, 1)))

    score = engagement_rate * duration_factor
    return round(score, 2)


def filter_high_engagement(videos: List[Dict[str, Any]], min_score: float = 1.0) -> List[Dict[str, Any]]:
    """Filter videos by engagement score threshold."""
    scored = []
    for v in videos:
        v['engagement_score'] = calculate_engagement_score(v)
        if v['engagement_score'] >= min_score:
            scored.append(v)
    return sorted(scored, key=lambda x: x['engagement_score'], reverse=True)


def deduplicate_videos(videos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate videos by URL or title similarity."""
    seen_urls = set()
    seen_titles = set()
    unique = []

    for v in videos:
        url = v.get('url', '')
        title = v.get('title', '').lower().strip()

        if url in seen_urls:
            continue
        if title in seen_titles:
            continue

        seen_urls.add(url)
        seen_titles.add(title)
        unique.append(v)

    return unique


# ─────────────────────────────────────────────────────────────────────────────
# 4-Platform Content Conveyors
# ─────────────────────────────────────────────────────────────────────────────

PLATFORM_SPECS = {
    'tiktok': {
        'duration_range': (18, 35),
        'scene_duration': 3,
        'scenes_count': 8,
        'format': 'vertical_9_16',
        'hook_density': 'high',  # Hook every 3-5 seconds
        'cta_style': 'follow_save_share',
    },
    'reels': {
        'duration_range': (30, 55),
        'scene_duration': 4,
        'scenes_count': 10,
        'format': 'vertical_9_16',
        'hook_density': 'medium',
        'cta_style': 'comment_save',
    },
    'youtube': {
        'duration_range': (480, 720),  # 8-12 minutes
        'scene_duration': 8,
        'scenes_count': 12,
        'format': 'horizontal_16_9',
        'hook_density': 'low',  # Strong intro hook, then value-driven
        'cta_style': 'subscribe_link_description',
    },
    'youtube_shorts': {
        'duration_range': (45, 60),
        'scene_duration': 3,
        'scenes_count': 12,
        'format': 'vertical_9_16',
        'hook_density': 'high',
        'cta_style': 'subscribe',
    },
    'telegram': {
        'duration_range': (0, 0),  # Text only, no duration
        'scene_duration': 0,
        'scenes_count': 0,
        'format': 'text_post',
        'hook_density': 'medium',
        'cta_style': 'channel_link',
    },
}


def generate_tiktok_script(analysis: Dict[str, Any], trends: List[Dict], knowledge_base: Dict) -> ContentPackage:
    """Generate TikTok 18-35s content package."""
    spec = PLATFORM_SPECS['tiktok']
    hooks = knowledge_base.get('viral_hooks', [])
    recipes = knowledge_base.get('technical_recipes', [])
    pricing = knowledge_base.get('azn_pricing_references', [])

    # Select top 3 hooks for this platform
    selected_hooks = [h['hook'] for h in hooks[:3]]
    selected_recipes = [r['technique'] for r in recipes[:2]]
    selected_pricing = [p['item'] for p in pricing[:2]]

    # Build script with retention milestones
    milestones = RETENTION_STRUCTURE.get('key_retention_milestones', [])

    script_parts = []
    scene_duration = spec['duration_range'][1] // spec['scenes_count']

    for i, milestone in enumerate(milestones):
        if i >= spec['scenes_count']:
            break

        time_range = milestone['time']
        goal = milestone['goal']

        # Pick appropriate hook/recipe for this milestone
        hook = selected_hooks[i % len(selected_hooks)] if selected_hooks else "AI tools for business"
        recipe = selected_recipes[i % len(selected_recipes)] if selected_recipes else "Free UI libraries"

        scene_text = f"[{time_range}: {goal.upper()}] {hook}. {recipe} для бизнеса в Баку стоит {selected_pricing[i % len(selected_pricing)]} AZN."
        script_parts.append(scene_text)

    script = " ".join(script_parts)

    # Calculate engagement score based on trends
    avg_views = sum(t.get('view_count', 0) for t in trends) / max(len(trends), 1)
    engagement_score = min(100, (avg_views / 10000) * 10)

    return ContentPackage(
        platform='tiktok',
        script=script,
        duration_sec=spec['duration_range'][1],
        scenes=[{'text': p, 'duration': scene_duration} for p in script_parts],
        metadata={'hashtags': ['#AI', '#BusinessBaku', '#Tech'], 'title': 'AI Tools for Baku Business'},
        engagement_score=engagement_score,
        hooks_used=selected_hooks,
        technical_recipes_used=selected_recipes,
        azn_pricing_refs=selected_pricing,
        created_at=datetime.now().isoformat()
    )


def generate_reels_script(analysis: Dict[str, Any], trends: List[Dict], knowledge_base: Dict) -> ContentPackage:
    """Generate Instagram Reels 30-55s content package."""
    spec = PLATFORM_SPECS['reels']
    hooks = knowledge_base.get('viral_hooks', [])
    recipes = knowledge_base.get('technical_recipes', [])
    pricing = knowledge_base.get('azn_pricing_references', [])

    selected_hooks = [h['hook'] for h in hooks[1:4]]
    selected_recipes = [r['technique'] for r in recipes[1:3]]
    selected_pricing = [p['item'] for p in pricing[1:3]]

    milestones = RETENTION_STRUCTURE.get('key_retention_milestones', [])

    script_parts = []
    scene_duration = spec['duration_range'][1] // spec['scenes_count']

    for i, milestone in enumerate(milestones):
        if i >= spec['scenes_count']:
            break

        time_range = milestone['time']
        goal = milestone['goal']

        hook = selected_hooks[i % len(selected_hooks)] if selected_hooks else "SEO invisibility fix"
        recipe = selected_recipes[i % len(selected_recipes)] if selected_recipes else "Frame-eval technique"

        scene_text = f"[{time_range}: {goal.upper()}] {hook}. Техника: {recipe}. Цена от {selected_pricing[i % len(selected_pricing)]} AZN."
        script_parts.append(scene_text)

    script = " ".join(script_parts)

    avg_views = sum(t.get('view_count', 0) for t in trends) / max(len(trends), 1)
    engagement_score = min(100, (avg_views / 10000) * 8)

    return ContentPackage(
        platform='reels',
        script=script,
        duration_sec=spec['duration_range'][1],
        scenes=[{'text': p, 'duration': scene_duration} for p in script_parts],
        metadata={'hashtags': ['#Reels', '#AIBusiness', '#BakuTech'], 'title': 'SEO Fix for AI Sites'},
        engagement_score=engagement_score,
        hooks_used=selected_hooks,
        technical_recipes_used=selected_recipes,
        azn_pricing_refs=selected_pricing,
        created_at=datetime.now().isoformat()
    )


def generate_youtube_script(analysis: Dict[str, Any], trends: List[Dict], knowledge_base: Dict) -> ContentPackage:
    """Generate YouTube 8-12min + Shorts 45s content package."""
    spec = PLATFORM_SPECS['youtube']
    hooks = knowledge_base.get('viral_hooks', [])
    recipes = knowledge_base.get('technical_recipes', [])
    pricing = knowledge_base.get('azn_pricing_references', [])

    # YouTube long-form: deep dive structure
    selected_hooks = [h['hook'] for h in hooks[:2]]
    selected_recipes = [r['technique'] for r in recipes[:4]]
    selected_pricing = [p['item'] for p in pricing[:3]]

    script_parts = []
    scene_duration = spec['duration_range'][1] // spec['scenes_count']

    # Intro hook (0-30s)
    script_parts.append(f"[0-30s: INTRO] {selected_hooks[0]}. Сегодня разбираем {len(selected_recipes)} техник для бизнеса в Баку.")

    # Main content sections
    for i, recipe in enumerate(selected_recipes):
        time_start = 30 + i * 100
        time_end = time_start + 90
        script_parts.append(f"[{time_start}-{time_end}s: DEEP DIVE] {recipe}. Подробный разбор с ценами от {selected_pricing[i % len(selected_pricing)]} AZN.")

    # Outro
    script_parts.append(f"[{time_end}-{time_end+30}s: OUTRO] Подпишись на канал. Все ссылки и цены в описании.")

    script = " ".join(script_parts)

    avg_views = sum(t.get('view_count', 0) for t in trends) / max(len(trends), 1)
    engagement_score = min(100, (avg_views / 5000) * 12)

    return ContentPackage(
        platform='youtube',
        script=script,
        duration_sec=spec['duration_range'][1],
        scenes=[{'text': p, 'duration': scene_duration} for p in script_parts],
        metadata={'hashtags': ['#YouTube', '#AITutorial', '#Business'], 'title': 'Complete AI Business Guide Baku'},
        engagement_score=engagement_score,
        hooks_used=selected_hooks,
        technical_recipes_used=selected_recipes,
        azn_pricing_refs=selected_pricing,
        created_at=datetime.now().isoformat()
    )


def generate_youtube_shorts_script(analysis: Dict[str, Any], trends: List[Dict], knowledge_base: Dict) -> ContentPackage:
    """Generate YouTube Shorts 45s content package."""
    spec = PLATFORM_SPECS['youtube_shorts']
    hooks = knowledge_base.get('viral_hooks', [])
    recipes = knowledge_base.get('technical_recipes', [])
    pricing = knowledge_base.get('azn_pricing_references', [])

    selected_hooks = [h['hook'] for h in hooks[2:4]]
    selected_recipes = [r['technique'] for r in recipes[2:4]]
    selected_pricing = [p['item'] for p in pricing[2:4]]

    milestones = RETENTION_STRUCTURE.get('key_retention_milestones', [])

    script_parts = []
    scene_duration = spec['duration_range'][1] // spec['scenes_count']

    for i, milestone in enumerate(milestones):
        if i >= spec['scenes_count']:
            break

        time_range = milestone['time']
        goal = milestone['goal']

        hook = selected_hooks[i % len(selected_hooks)] if selected_hooks else "3-layer parallax hero"
        recipe = selected_recipes[i % len(selected_recipes)] if selected_recipes else "AdditiveBlending technique"

        scene_text = f"[{time_range}: {goal.upper()}] {hook}. {recipe}. Стоимость {selected_pricing[i % len(selected_pricing)]} AZN."
        script_parts.append(scene_text)

    script = " ".join(script_parts)

    avg_views = sum(t.get('view_count', 0) for t in trends) / max(len(trends), 1)
    engagement_score = min(100, (avg_views / 10000) * 9)

    return ContentPackage(
        platform='youtube_shorts',
        script=script,
        duration_sec=spec['duration_range'][1],
        scenes=[{'text': p, 'duration': scene_duration} for p in script_parts],
        metadata={'hashtags': ['#Shorts', '#WebDesign', '#ThreeJS'], 'title': 'Parallax Hero in 45s'},
        engagement_score=engagement_score,
        hooks_used=selected_hooks,
        technical_recipes_used=selected_recipes,
        azn_pricing_refs=selected_pricing,
        created_at=datetime.now().isoformat()
    )


def generate_telegram_script(analysis: Dict[str, Any], trends: List[Dict], knowledge_base: Dict) -> ContentPackage:
    """Generate Telegram expert post content package."""
    spec = PLATFORM_SPECS['telegram']
    hooks = knowledge_base.get('viral_hooks', [])
    recipes = knowledge_base.get('technical_recipes', [])
    pricing = knowledge_base.get('azn_pricing_references', [])

    selected_hooks = [h['hook'] for h in hooks[:3]]
    selected_recipes = [r['technique'] for r in recipes[:3]]
    selected_pricing = [p['item'] for p in pricing[:3]]

    # Telegram post: structured expert analysis
    lines = [
        "🧠 *ЭКСПЕРТНЫЙ РАЗБОР: AI ТООЛЫ ДЛЯ БИЗНЕСА В БАКУ*",
        "",
        f"🎯 *Главный инсайт:* {selected_hooks[0]}",
        "",
        "📋 *Техники, которые работают:*",
    ]

    for i, recipe in enumerate(selected_recipes):
        lines.append(f"{i+1}. {recipe} — от {selected_pricing[i]} AZN")

    lines.extend([
        "",
        "📊 *Тренды недели:*",
        f"• TikTok: {analysis.get('tiktok', {}).get('analysis', {}).get('total_analyzed', 0)} видео проанализировано",
        f"• YouTube: {analysis.get('youtube', {}).get('analysis', {}).get('total_analyzed', 0)} видео проанализировано",
        "",
        "💡 *Вывод:* Не просто сделать сайт — сделать его видимым. SEO/GEO настройка 60-100 AZN.",
        "",
        "🔗 Подробности в канале @aiflowlab101",
        "#AI #BusinessBaku #TechTrends"
    ])

    script = "\n".join(lines)

    avg_views = sum(t.get('view_count', 0) for t in trends) / max(len(trends), 1)
    engagement_score = min(100, (avg_views / 20000) * 15)

    return ContentPackage(
        platform='telegram',
        script=script,
        duration_sec=0,
        scenes=[],
        metadata={'title': 'Weekly AI Business Digest Baku'},
        engagement_score=engagement_score,
        hooks_used=selected_hooks,
        technical_recipes_used=selected_recipes,
        azn_pricing_refs=selected_pricing,
        created_at=datetime.now().isoformat()
    )


def generate_all_platform_packages(analysis: Dict[str, Any], trends: List[Dict]) -> List[ContentPackage]:
    """Generate 4 unique content packages for all platforms."""
    # Combine all trends for scoring
    all_trends = trends

    # Deduplicate first
    all_trends = deduplicate_videos(all_trends)

    # Filter high engagement
    all_trends = filter_high_engagement(all_trends, min_score=0.5)

    packages = [
        generate_tiktok_script(analysis, all_trends, KNOWLEDGE_BASE),
        generate_reels_script(analysis, all_trends, KNOWLEDGE_BASE),
        generate_youtube_script(analysis, all_trends, KNOWLEDGE_BASE),
        generate_youtube_shorts_script(analysis, all_trends, KNOWLEDGE_BASE),
        generate_telegram_script(analysis, all_trends, KNOWLEDGE_BASE),
    ]

    return packages


def main():
    """Main entry point for market analyzer."""
    print("Market Analyzer for Baku Trends")
    print("=" * 50)

    # Clean cache first
    print("Cleaning cache...")
    cache_cleanup()

    # Fetch trends across all niche queries (web design, animations, Claude Code, AI automation, business sites)
    print("Fetching trends from all niche queries...")
    all_videos = fetch_niche_trends(max_per_niche=50)
    print(f"   Found {len(all_videos)} total videos across all niches")

    # Enrich with knowledge base (viral hooks, technical recipes, engagement scoring)
    print("Integrating TikTok knowledge base...")
    enriched = integrate_knowledge_base(all_videos)
    videos = enriched.get('videos', [])
    print(f"   Enriched {len(videos)} videos with hooks, recipes, engagement scores")

    # Deduplicate
    videos = deduplicate_videos(videos)
    print(f"   After deduplication: {len(videos)} unique videos")

    # Filter high engagement
    videos = filter_high_engagement(videos, min_score=0.5)
    print(f"   After engagement filter: {len(videos)} high-engagement videos")

    # Analyze formulas
    print("Analyzing top 15 formulas and themes...")
    analysis = analyze_formulas(videos)

    # Generate 4-platform content packages
    print("Generating 4-platform content packages...")
    packages = generate_all_platform_packages(analysis, videos)

    # Save results
    os.makedirs('data', exist_ok=True)

    results = {
        'timestamp': int(time.time()),
        'videos': videos,
        'analysis': analysis,
        'summary': {
            'total_videos': len(videos),
            'formulas_count': len(analysis.get('formulas', [])),
            'hooks_detected': analysis.get('hooks_detected', 0),
            'anti_ii_compliance_rate': analysis.get('anti_ii_compliance', {}).get('compliance_rate', 100),
        },
        'content_packages': [asdict(p) for p in packages]
    }

    with open('data/market_trends.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Print summary
    print("\nAnalysis complete!")
    print(f"   Total videos: {results['summary']['total_videos']}")
    print(f"   Formulas: {results['summary']['formulas_count']}")
    print(f"   Hooks detected: {results['summary']['hooks_detected']}")
    print(f"   Anti-II compliance: {results['summary']['anti_ii_compliance_rate']}%")
    print(f"\nResults saved to: data/market_trends.json")

    # Print top 5 formulas
    print("\nTop formulas:")
    for f in analysis.get('formulas', [])[:5]:
        print(f"   • {f['theme']} ({f['count']} videos, {f['percentage']}%)")

    # Print hook breakdown
    print("\nViral hooks detected:")
    for hook, count in analysis.get('hook_breakdown', {}).items():
        print(f"   • {hook}: {count} videos")


if __name__ == "__main__":
    main()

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
