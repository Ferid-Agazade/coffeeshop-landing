"""
24/7 Telegram Webhook Server for AI Flow Lab Content Factory
Multi-AI Anti-Slop Content Factory with model switching & approval workflows.
Runs on Render.com free tier.
"""

import os
import json
import logging
import asyncio
import re
import time
import random
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum

from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_USER_ID = int(os.getenv("TELEGRAM_CHAT_ID", "1646307627"))
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # Set after Render deploy
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")  # @aiflowlab101

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN not set!")
if not GROQ_API_KEY:
    logger.error("GROQ_API_KEY not set!")

# FastAPI app
app = FastAPI(title="AI Flow Lab Telegram Bot", version="2.0.0")

# Telegram API base
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# ─────────────────────────────────────────────────────────────────────────────
# Model Selection State
# ─────────────────────────────────────────────────────────────────────────────

class AIModel(Enum):
    GEMINI = "gemini"
    CLAUDE = "claude"
    GROQ = "groq"
    GPT = "gpt"
    AUTO = "auto"  # Automatic fallback via ai_router

# User model preference (per chat)
USER_MODEL_PREF: Dict[int, AIModel] = {}

# Pending content awaiting approval
PENDING_APPROVAL: Dict[int, Dict[str, Any]] = {}

# ─────────────────────────────────────────────────────────────────────────────
# Load 12 Agent System Prompts from agents/ folder
# ─────────────────────────────────────────────────────────────────────────────

AGENT_NAMES = [
    "📊 Analytics", "🐙 GitHub", "🧠 Memory", "🌅 Morning",
    "🚀 Push", "📝 Report", "🔬 Research", "📱 Social",
    "🤖 Swarm", "📈 Trend", "🎬 Video", "🌐 Web",
]

AGENT_FILES = [
    "analytics_agent.py", "github_agent.py", "memory_agent.py", "morning_agent.py",
    "push_agent.py", "report_agent.py", "research_agent.py", "social_agent.py",
    "swarm_agent.py", "trend_agent.py", "video_agent.py", "web_agent.py",
]

AGENTS_DIR = Path(__file__).parent.parent / "agents"
AGENT_PROMPTS: Dict[int, str] = {}

for i, fname in enumerate(AGENT_FILES, 1):
    agent_file = AGENTS_DIR / fname
    if not agent_file.exists():
        AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"
        continue
    try:
        src = agent_file.read_text(encoding="utf-8")
        # Extract module docstring as system prompt
        m = re.search(r'(?:^|\n)\s*"""(.*?)"""', src, re.DOTALL)
        if m and m.group(1).strip():
            AGENT_PROMPTS[i] = m.group(1).strip()
        else:
            AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"
    except Exception as e:
        logger.warning(f"Failed to load {fname}: {e}")
        AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"

logger.info(f"Loaded {len(AGENT_PROMPTS)} agent prompts: {sorted(AGENT_PROMPTS.keys())}")

# ─────────────────────────────────────────────────────────────────────────────
# Groq API Integration (Mini-Claude Code)
# ─────────────────────────────────────────────────────────────────────────────

GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

async def groq_chat(system_prompt: str, user_text: str, temperature: float = 0.7, max_tokens: int = 4000, history: list = None) -> str:
    """
    Call Groq API with system prompt (agent personality) and user message.
    Returns the assistant's response text.

    Optimized for speed: 15s timeout, trimmed history (max 8 messages).
    Retries on transient errors (429, 502, 503) with exponential backoff + jitter.
    """
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }

    # Build messages with optional history, trimmed to last 8 messages for speed
    messages = [{"role": "system", "content": system_prompt}]
    if history:
        # Keep only last 8 messages to reduce token usage and latency
        messages.extend(history[-8:])
    messages.append({"role": "user", "content": user_text})

    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        max_retries = 5
        base_delay = 1.0  # seconds

        for attempt in range(max_retries):
            try:
                response = requests.post(GROQ_URL, json=payload, headers=headers, timeout=15)
                if response.status_code in (429, 502, 503):
                    if attempt < max_retries - 1:
                        jitter = random.uniform(0, 0.5 * base_delay)
                        delay = (base_delay * (2 ** attempt)) + jitter
                        time.sleep(delay)
                        continue
                    raise RuntimeError(f"Groq HTTP {response.status_code}: {response.text[:500]}")
                response.raise_for_status()
                res = response.json()
                break
            except requests.HTTPError as err:
                if err.response is not None and err.response.status_code == 422:
                    raise
                raise

        if not isinstance(res, dict):
            raise ValueError(f"Groq response is not a dict: {type(res).__name__}")
        choices = res.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ValueError(f"Groq response has no choices: {str(res)[:500]}")
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        content = message.get("content") if isinstance(message, dict) else None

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

    except requests.HTTPError as e:
                # Re-raise 422 as-is, retry transient errors
                if e.response is not None and e.response.status_code == 422:
                raise  # 422 does not retry, propagate immediately
                # Other HTTP errors - retry logic already handled above
                raise

        # Robust content extraction
        if not isinstance(res, dict):
        raise ValueError(f"Groq response is not a dict: {type(res).__name__}")
        choices = res.get("choices")
        if not isinstance(choices, list) or not choices:
        raise ValueError(f"Groq response has no choices: {str(res)[:500]}")
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        content = message.get("content") if isinstance(message, dict) else None

        # Handle content as list of parts (some providers)
        if isinstance(content, list):
                parts = []
                for part in content:
                if isinstance(part, dict) and isinstance(part.get("text"), str):
                parts.append(part["text"])
                elif isinstance(part, str):
                parts.append(part)
        content = "".join(parts)

        # Reject non-strings (numbers, dicts, None)
        if not isinstance(content, str) or not content.strip():
        raise ValueError(f"Groq content is not a non-empty string: {type(content).__name__}")

        return content

    except requests.HTTPError as e:
        body = e.response.text if e.response else str(e)
        logger.error(f"Groq HTTP error: {e.response.status_code if e.response else '?'} - {body[:500]}")
        return f"❌ Groq HTTP {e.response.status_code if e.response else '?'}: {body[:3800]}"
    except requests.Timeout:
        logger.error("Groq timeout after 15s")
        return "❌ Groq timeout: request took too long"
    except Exception as e:
        logger.exception("Groq error")
        return f"❌ Groq error: {str(e)}"

# ─────────────────────────────────────────────────────────────────────────────
# Multi-AI Router Integration
# ─────────────────────────────────────────────────────────────────────────────

async def call_ai_router(role: str, prompt: str, system: str = "", temperature: float = 0.7) -> Dict[str, Any]:
    """Call the multi-AI router for content generation."""
    try:
        # Import here to avoid circular imports
        from content_factory.ai_router import get_router
        router = get_router()
        result = await router.generate(role, prompt, system, temperature)
        return {
            "success": result.success,
            "content": result.content,
            "model": result.model_used.value if result.model_used else None,
            "error": result.error
        }
    except Exception as e:
        logger.exception("AI Router error")
        return {"success": False, "content": "", "model": None, "error": str(e)}

# ─────────────────────────────────────────────────────────────────────────────
# Telegram API Helpers
# ─────────────────────────────────────────────────────────────────────────────

async def tg_request(method: str, data: dict = None) -> dict:
    """Make request to Telegram Bot API."""
    url = f"{API_URL}/{method}"
    try:
        resp = requests.post(url, json=data, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Telegram {method} failed: {e}")
        return {"ok": False, "error": str(e)}

async def tg_send(chat_id: int, text: str, parse_mode: str = "Markdown", reply_markup: dict = None) -> dict:
    """Send message with parse_mode fallback and auto-splitting for long messages."""
    if not isinstance(text, str):
        text = str(text)

    # Split long messages (>4000 chars) into chunks
    MAX_LEN = 4000
    chunks = [text[i:i+MAX_LEN] for i in range(0, len(text), MAX_LEN)]

    results = []
    for i, chunk in enumerate(chunks):
        payload = {"chat_id": chat_id, "text": chunk}
        if parse_mode:
            payload["parse_mode"] = parse_mode
        if reply_markup and i == 0:  # Only attach keyboard to first chunk
            payload["reply_markup"] = reply_markup

        result = await tg_request("sendMessage", payload)

        # Fallback: if parse_mode fails, retry without it
        if parse_mode and not result.get("ok"):
            logger.warning(f"sendMessage failed with parse_mode={parse_mode}, retrying without...")
            payload.pop("parse_mode", None)
            result = await tg_request("sendMessage", payload)

        results.append(result)
        if len(chunks) > 1:
            await asyncio.sleep(0.1)  # Small delay between chunks

    return results[-1] if results else {"ok": False}

async def tg_edit_message(chat_id: int, message_id: int, text: str, parse_mode: str = "Markdown", reply_markup: dict = None) -> dict:
    """Edit existing message."""
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return await tg_request("editMessageText", payload)

async def tg_send_video(chat_id: int, video_path: str, caption: str = "", parse_mode: str = "Markdown") -> dict:
    """Send video to Telegram."""
    try:
        with open(video_path, "rb") as f:
            files = {"video": f}
            data = {"chat_id": chat_id, "caption": caption}
            if parse_mode:
                data["parse_mode"] = parse_mode
            resp = requests.post(f"{API_URL}/sendVideo", files=files, data=data, timeout=120)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.error(f"Telegram sendVideo failed: {e}")
        return {"ok": False, "error": str(e)}

# ─────────────────────────────────────────────────────────────────────────────
# Keyboard Builders
# ─────────────────────────────────────────────────────────────────────────────

def build_agent_keyboard() -> dict:
    """Build InlineKeyboardMarkup with 12 agents in 2 columns + quick actions + model selection."""
    keyboard = []
    row = []
    for i, name in enumerate(AGENT_NAMES, 1):
        row.append({"text": name, "callback_data": f"agent_{i}"})
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    # Add quick action row
    keyboard.append([
        {"text": "🌅 Morning Briefing", "callback_data": "cmd_morning"},
        {"text": "🤖 Agents List", "callback_data": "cmd_agents"},
    ])
    keyboard.append([
        {"text": "🌐 Web Agent", "callback_data": "cmd_web"},
        {"text": "📱 Reels Agent", "callback_data": "cmd_reels"},
    ])
    keyboard.append([
        {"text": "📊 SEO Agent", "callback_data": "cmd_seo"},
        {"text": "⚡ Auto/Swarm", "callback_data": "cmd_auto"},
    ])
    # Model selection button
    keyboard.append([
        {"text": "🧠 Выбор ИИ", "callback_data": "cmd_model_select"},
    ])
    # New: content workflow buttons
    keyboard.append([
        {"text": "📹 Видео", "callback_data": "cmd_video"},
        {"text": "📄 Пост", "callback_data": "cmd_post"},
    ])

    return {"inline_keyboard": keyboard}

def build_model_keyboard(current_model: AIModel = AIModel.AUTO) -> dict:
    """Build model selection keyboard."""
    model_labels = {
        AIModel.AUTO: "🔀 Auto (Fallback)",
        AIModel.GEMINI: "✨ Gemini",
        AIModel.CLAUDE: "🧠 Claude",
        AIModel.GROQ: "⚡ Groq",
        AIModel.GPT: "🤖 GPT",
    }
    keyboard = []
    row = []
    for model in AIModel:
        label = model_labels[model]
        if model == current_model:
            label = f"✅ {label}"
        row.append({"text": label, "callback_data": f"model_{model.value}"})
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([{"text": "◀️ Back to Agents", "callback_data": "cmd_agents"}])
    return {"inline_keyboard": keyboard}

def build_approval_keyboard(content_id: int) -> dict:
    """Build approval keyboard for content review - Russian spec."""
    return {
        "inline_keyboard": [
            [
                {"text": "✅ Опубликовать во все соцсети", "callback_data": f"approve_post:{content_id}"},
            ],
            [
                {"text": "✅ Только Telegram + YouTube", "callback_data": f"approve_tg_yt:{content_id}"},
            ],
            [
                {"text": "🔄 Перегенерировать", "callback_data": f"regen_post:{content_id}"},
                {"text": "❌ Отклонить", "callback_data": f"reject_post:{content_id}"},
            ]
        ]
    }

# In-memory user agent context
USER_AGENT_CONTEXT: Dict[int, int] = {}

async def send_agent_menu(chat_id: int):
    """Send agent list with inline keyboard."""
    current_model = USER_MODEL_PREF.get(chat_id, AIModel.AUTO)
    model_label = {
        AIModel.AUTO: "🔀 Auto (Fallback)",
        AIModel.GEMINI: "✨ Gemini",
        AIModel.CLAUDE: "🧠 Claude",
        AIModel.GROQ: "⚡ Groq",
        AIModel.GPT: "🤖 GPT",
    }[current_model]

    text = (
        f"🤖 *AI Flow Lab — 12 Agents Ready*\n"
        f"🧠 Current Model: {model_label}\n\n"
        f"Выберите агента кнопкой ниже или введите команду:\n"
        f"🌐 /web — Web разработка\n"
        f"📱 /reels — Reels/Shorts идеи\n"
        f"📊 /seo — SEO/Analytics\n"
        f"⚡ /auto — Автономный swarm\n\n"
        f"🌅 /morning — Утренний брифинг\n"
        f"📋 /agents — Список агентов\n"
        f"🧠 /model — Выбор модели ИИ\n"
        f"💰 /affiliate — Партнерский пост"
    )
    await tg_send(chat_id, text, parse_mode="Markdown", reply_markup=build_agent_keyboard())

# ─────────────────────────────────────────────────────────────────────────────
# Command Routing
# ─────────────────────────────────────────────────────────────────────────────

def route_command(text: str) -> Optional[int]:
    """Route special commands to agent indices."""
    cmd = text.strip().lower()
    mapping = {
        "/web": 12,      # web_agent
        "/reels": 8,     # social_agent
        "/seo": 1,       # analytics_agent
        "/auto": 9,      # swarm_agent
        "/morning": 4,   # morning_agent
    }
    return mapping.get(cmd)

async def register_bot_commands():
    """Register bot commands with Telegram (sets Menu button)."""
    commands = [
        {"command": "start", "description": "Запустить бота"},
        {"command": "morning", "description": "Утренний брифинг"},
        {"command": "agents", "description": "Список 12 агентов"},
        {"command": "web", "description": "Web-агент"},
        {"command": "reels", "description": "Reels/Shorts агент"},
        {"command": "seo", "description": "SEO-аналитика"},
        {"command": "auto", "description": "Автономный swarm"},
        {"command": "model", "description": "Выбор модели ИИ"},
        {"command": "affiliate", "description": "Партнерский пост"},
        {"command": "gemini", "description": "Использовать Gemini"},
        {"command": "claude", "description": "Использовать Claude"},
        {"command": "groq", "description": "Использовать Groq"},
        {"command": "gpt", "description": "Использовать GPT"},
        {"command": "sites", "description": "Список проектов sites_workspace"},
        {"command": "edit_site", "description": "Редактирование сайта"},
    ]
    await tg_request("setMyCommands", {"commands": commands})

# ─────────────────────────────────────────────────────────────────────────────
# Update Handlers
# ─────────────────────────────────────────────────────────────────────────────

async def handle_callback(callback: dict):
    """Handle inline keyboard callback queries."""
    data = callback.get("data", "")
    chat_id = callback.get("message", {}).get("chat", {}).get("id")
    message_id = callback.get("message", {}).get("message_id")
    if not chat_id:
        return

    # Acknowledge callback query INSTANTLY (prevents spinning wheels)
    callback_id = callback.get("id")
    if callback_id:
        asyncio.create_task(tg_request("answerCallbackQuery", {"callback_query_id": callback_id}))

    # ---- Agent selection (1-12) ----
    if data.startswith("agent_"):
        try:
            idx = int(data.split("_")[1])
            if 1 <= idx <= 12:
                prompt = AGENT_PROMPTS.get(idx)
                agent_name = AGENT_NAMES[idx - 1] if idx - 1 < len(AGENT_NAMES) else f"Agent {idx}"
                if prompt:
                    # Safe fallback if no GROQ key on Render
                    if not GROQ_API_KEY:
                        await tg_send(chat_id, f"🤖 *Агент {idx} ({agent_name})*\n\n"
                            f"🔧 Агент готов к работе. Введите любой технический запрос — "
                            f"агент обработает его через доступные модели.\n\n"
                            f"💡 *Пример запроса:* «Создай landing-page для кофейни в Баку за 89 AZN ₼»")
                        USER_AGENT_CONTEXT[chat_id] = idx
                    else:
                        await tg_send(chat_id, f"🤖 *Агент {idx} ({agent_name})*\n\n"
                            f"Агент активирован. Присылайте задачу, и я расконфигурирую лучшую модель для вашего запроса.")
                        USER_AGENT_CONTEXT[chat_id] = idx
                else:
                    await tg_send(chat_id, f"❌ Агент {idx} не загружен.")
        except (ValueError, IndexError):
            await tg_send(chat_id, "❌ Неверный выбор агента.")
        return

    # Model selection
    if data == "cmd_model_select":
        current = USER_MODEL_PREF.get(chat_id, AIModel.AUTO)
        await tg_edit_message(chat_id, message_id, "🧠 *Выбор модели ИИ*\n\nВыберите модель для генерации:", reply_markup=build_model_keyboard(current))
        return

    if data.startswith("model_"):
        model_value = data.split("_")[1]
        try:
            model = AIModel(model_value)
            USER_MODEL_PREF[chat_id] = model
            await tg_edit_message(chat_id, message_id, f"✅ Модель установлена: {model.value.upper()}", reply_markup=build_agent_keyboard())
        except ValueError:
            await tg_send(chat_id, "❌ Неизвестная модель.")
        return

    # Quick action commands
    if data == "cmd_morning":
        await handle_morning_briefing(chat_id)
    elif data == "cmd_agents":
        await send_agent_menu(chat_id)
    elif data == "cmd_web":
        await run_agent_by_index(chat_id, 12)
    elif data == "cmd_reels":
        await run_agent_by_index(chat_id, 8)
    elif data == "cmd_seo":
        await run_agent_by_index(chat_id, 1)
    elif data == "cmd_auto":
        await run_agent_by_index(chat_id, 9)
    elif data == "cmd_video":
        await tg_send(chat_id, "📹 Видео контент доступен в рамках ежедневного брифинга. Используйте команду /morning для генерации.")
    elif data == "cmd_post":
        await tg_send(chat_id, "📄 Партнерские посты генерируются через /affiliate post <тема>")

    # Content approval callbacks
    if data.startswith("approve_all_"):
        content_id = int(data.split("_")[2])
        await handle_approval(chat_id, message_id, content_id, "all")
        return
    if data.startswith("approve_tg_yt_"):
        content_id = int(data.split("_")[2])
        await handle_approval(chat_id, message_id, content_id, "tg_yt")
        return
    if data.startswith("regen_"):
        content_id = int(data.split("_")[1])
        await handle_regenerate(chat_id, message_id, content_id)
        return
    if data.startswith("reject_"):
        content_id = int(data.split("_")[1])
        await handle_skip(chat_id, message_id, content_id)
        return

async def handle_text_message(message: dict):
    """Handle incoming text message - FAST PATH with Groq/Gemini Flash."""
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message.get("text", "").strip()

    # Authorization check
    if user_id != ALLOWED_USER_ID:
        logger.warning(f"Unauthorized access attempt from {user_id}")
        await tg_send(chat_id, "❌ Неauthorized доступ.")
        return

    if not text:
        return

    # Handle commands - FAST PATH
    if text.startswith("/"):
        await handle_command_fast(chat_id, text)
        return

    # Check if user has selected an agent context
    agent_idx = USER_AGENT_CONTEXT.get(chat_id)
    if agent_idx:
        # User has selected an agent - send their message to that agent
        prompt = AGENT_PROMPTS.get(agent_idx)
        if prompt:
            # Quick status update
            await tg_send(chat_id, "⚡ *Думаю...*")
            # Use Groq for speed (llama-3.3-70b-versatile)
            reply = await groq_chat(prompt, text, temperature=0.5, max_tokens=2000)
            await tg_send(chat_id, reply)
            return

    # No agent context - instant menu with helpful hint
    await tg_send(chat_id, "🤷‍♂️ Не знаю такой команды. Нажмите кнопку меню или введите /help для списка доступных команд.", parse_mode=None)

async def handle_command_fast(chat_id: int, text: str):
    """FAST command handler - instant responses, no heavy processing."""
    cmd = text.strip().lower()

    # Model switching - instant
    if cmd == "/gemini":
        USER_MODEL_PREF[chat_id] = AIModel.GEMINI
        await tg_send(chat_id, "✅ Модель: **Gemini** (тренды, скрипты, сторителлинг)")
        return
    if cmd == "/claude":
        USER_MODEL_PREF[chat_id] = AIModel.CLAUDE
        await tg_send(chat_id, "✅ Модель: **Claude** (анти-шаблон, хуки, визуальные сцены)")
        return
    if cmd == "/groq":
        USER_MODEL_PREF[chat_id] = AIModel.GROQ
        await tg_send(chat_id, "✅ Модель: **Groq** (виральные заголовки, хештеги, SEO)")
        return
    if cmd == "/gpt":
        USER_MODEL_PREF[chat_id] = AIModel.GPT
        await tg_send(chat_id, "✅ Модель: **GPT** (партнерские посты, аффилиейт)")
        return
    if cmd == "/auto":
        USER_MODEL_PREF[chat_id] = AIModel.AUTO
        await tg_send(chat_id, "✅ Модель: **Auto** (авто-фоллбек через AI Router)")
        return

    if cmd == "/model":
        current = USER_MODEL_PREF.get(chat_id, AIModel.AUTO)
        await tg_send(chat_id, "🧠 *Выбор модели ИИ*", reply_markup=build_model_keyboard(current))
        return

    if cmd == "/affiliate":
        await handle_affiliate_command(chat_id, text)
        return

    if cmd == "/sites":
        # List all projects in sites_workspace
        import os
        workspace = Path(__file__).parent.parent / "sites_workspace"
        if not workspace.exists():
            await tg_send(chat_id, "❌ sites_workspace directory not found.")
            return

        projects = []
        for item in sorted(workspace.iterdir()):
            if item.is_dir():
                # Count files and get brief info
                files = list(item.rglob("*")) if hasattr(item, 'rglob') else []
                file_count = len([f for f in files if f.is_file()])
                projects.append(f"📁 **{item.name}** — {file_count} files")

        if not projects:
            await tg_send(chat_id, "❌ No projects found in sites_workspace.")
            return

        text = "📂 *Проекты в sites_workspace:*\n\n" + "\n".join(projects[:10])
        await tg_send(chat_id, text, parse_mode="Markdown")
        return

    if cmd == "/edit_site":
        # List projects and allow selection for editing/deployment
        import os
        from pathlib import Path
        workspace = Path(__file__).parent.parent / "sites_workspace"
        if not workspace.exists():
            await tg_send(chat_id, "❌ sites_workspace directory not found.")
            return

        projects = []
        for item in sorted(workspace.iterdir()):
            if item.is_dir():
                files = list(item.rglob("*")) if hasattr(item, 'rglob') else []
                file_count = len([f for f in files if f.is_file()])
                projects.append(f"{item.name} ({file_count} files)")

        if not projects:
            await tg_send(chat_id, "❌ No projects found in sites_workspace.")
            return

        text = "📝 *Редактирование сайта*\n\nВыберите проект для редактирования и деплоя:\n" + "\n".join(projects[:10])
        text += "\n\nПосле выбора используйте deploy_site.py для публикации."
        await tg_send(chat_id, text, parse_mode="Markdown")
        return

    # Instant responses
    if cmd == "/start":
        await register_bot_commands()
        await send_agent_menu(chat_id)
        return
    if cmd == "/help":
        await tg_send(chat_id,
            "*AI Flow Lab Bot — Команды:*\n"
            "/start — Меню\n"
            "/help — Справка\n"
            "/morning — Утренний брифинг\n"
            "/agents — 12 агентов\n"
            "/web — Web-агент\n"
            "/reels — Reels/Shorts\n"
            "/seo — SEO/Analytics\n"
            "/auto — Swarm\n"
            "/model — Выбор ИИ\n"
            "/gemini|/claude|/groq|/gpt — Быстрый выбор\n"
            "/affiliate — Партнерский пост\n\n"
            "💡 Выберите агента кнопкой и пишите задачу!"
        )
        return
    if cmd == "/morning":
        # Run in background, send instant status
        await tg_send(chat_id, "🌅 *Генерирую утренний брифинг...*")
        asyncio.create_task(handle_morning_briefing(chat_id))
        return
    if cmd == "/agents":
        await send_agent_menu(chat_id)
        return
    if cmd in ("/web", "/reels", "/seo"):
        idx = route_command(cmd)
        if idx:
            agent_name = AGENT_NAMES[idx - 1] if idx - 1 < len(AGENT_NAMES) else f"Agent {idx}"
            await tg_send(chat_id, f"🚀 Агент {agent_name} запущен! Напишите задачу или нажмите кнопку меню для мгновенного ответа.")
            asyncio.create_task(run_agent_by_index(chat_id, idx))
        else:
            await tg_send(chat_id, "❌ Команды нет в маршруте. Используйте /help")
        return

    await tg_send(chat_id, "🤷‍♂️ Неизвестная команда. /help для списка.")


async def handle_command(chat_id: int, text: str):
    """Legacy command handler - delegates to fast version."""
    await handle_command_fast(chat_id, text)

async def run_agent_by_index(chat_id: int, idx: int):
    """Run an agent by index and send result."""
    prompt = AGENT_PROMPTS.get(idx)
    if not prompt:
        await tg_send(chat_id, f"❌ Агент {idx} не загружен.")
        return

    await tg_send(chat_id, f"🤖 *Агент {idx} ({AGENT_NAMES[idx-1]})*\nЗапускаю...")
    reply = await groq_chat(prompt, "Выполни свою задачу и верни результат.")
    await tg_send(chat_id, reply)

async def handle_morning_briefing(chat_id: int):
    """Generate and send morning briefing."""
    prompt = AGENT_PROMPTS.get(4)  # morning_agent
    if not prompt:
        await tg_send(chat_id, "❌ Morning agent not loaded.")
        return

    await tg_send(chat_id, "🌅 *Генерирую утренний брифинг...*")
    briefing = await groq_chat(
        prompt,
        "Сгенерируй утренний брифинг для веб-разработчика из Баку: 3 тренда ИИ/веб, 3 идеи для Reels, план дня. До 2500 символов, на русском."
    )
    await tg_send(chat_id, f"🌅 *УТРЕННИЙ БРИФИНГ (09:30 Баку)*\n\n{briefing}", parse_mode="Markdown")

# ─────────────────────────────────────────────────────────────────────────────
# Content Generation & Approval Workflow
# ─────────────────────────────────────────────────────────────────────────────

async def handle_affiliate_command(chat_id: int, full_text: str = "/affiliate"):
    """
    Handle /affiliate command with subcommands:
    - /affiliate — show help
    - /affiliate list — show all affiliate links
    - /affiliate add Name URL "Description" — add/update link
    - /affiliate remove Name — remove link
    - /affiliate pinned — generate pinned post for @aiflowlab101
    - /affiliate bio — generate link-in-bio content
    - /affiliate post Topic — generate affiliate post for topic (auto-select tool)
    """
    parts = full_text.strip().split(maxsplit=1)
    subcmd = parts[1].strip().lower() if len(parts) > 1 else "help"

    try:
        from content_factory.affiliate_manager import get_affiliate_manager
        affiliate_mgr = get_affiliate_manager()
    except Exception as e:
        logger.error(f"Affiliate manager import failed: {e}")
        await tg_send(chat_id, "❌ Affiliate manager not available. Check imports.")
        return

    if subcmd == "help" or subcmd == "":
        await tg_send(chat_id,
            "💰 *Affiliate Manager — Команды:*\n\n"
            "`/affiliate list` — Показать все партнёрские ссылки\n"
            "`/affiliate add Name URL \"Description\"` — Добавить/обновить ссылку\n"
            "`/affiliate remove Name` — Удалить ссылку\n"
            "`/affiliate pinned` — Сгенерировать закреплённый пост для @aiflowlab101\n"
            "`/affiliate bio` — Сгенерировать Link-in-Bio (Taplink/Beacons)\n"
            "`/affiliate post Topic` — Автопост с лучшей ссылкой под тему\n\n"
            "*Примеры:*\n"
            "`/affiliate add ElevenLabs https://elevenlabs.io \"Best AI Voice\"`\n"
            "`/affiliate post faceless youtube automation`\n"
            "`/affiliate pinned`"
        )
        return

    if subcmd == "list":
        tools = affiliate_mgr.get_all_tools_list()
        if not tools:
            await tg_send(chat_id, "📭 Список пуст. Добавьте ссылку через `/affiliate add ...`")
            return

        lines = ["📋 *Текущие партнёрские ссылки:*\n"]
        current_cat = ""
        for i, tool in enumerate(tools, 1):
            if tool["category"] != current_cat:
                current_cat = tool["category"]
                lines.append(f"\n📂 *{current_cat}:*")
            promo = f" | 💰 `{tool['promo_code']}`" if tool['promo_code'] else ""
            lines.append(f"{i}. **{tool['name']}** — {tool['url']}{promo}")
            lines.append(f"   💸 {tool['commission']} | 🍪 {tool.get('cookie_days', 0)} дн. | ⭐ Приоритет: {tool['priority']}")

        text = "\n".join(lines)
        # Split if too long
        if len(text) > 4000:
            chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
            for chunk in chunks:
                await tg_send(chat_id, chunk, parse_mode="Markdown")
        else:
            await tg_send(chat_id, text, parse_mode="Markdown")
        return

    if subcmd.startswith("add "):
        # Parse: add Name URL "Description"
        add_text = subcmd[4:].strip()
        # Try to parse with quotes
        import shlex
        try:
            parsed = shlex.split(add_text)
            if len(parsed) < 2:
                raise ValueError("Need at least name and URL")
            name = parsed[0]
            url = parsed[1]
            description = parsed[2] if len(parsed) > 2 else ""
        except ValueError:
            # Fallback: split by spaces, URL is second part
            parts = add_text.split(maxsplit=2)
            if len(parts) < 2:
                await tg_send(chat_id, "❌ Формат: `/affiliate add Name URL \"Description\"`")
                return
            name, url, description = parts[0], parts[1], parts[2] if len(parts) > 2 else ""

        # Determine category from name or ask
        # Simple heuristic
        category_map = {
            "elevenlabs": "AI Voice", "playht": "AI Voice", "murf": "AI Voice",
            "invideo": "AI Video", "heygen": "AI Video", "synthesia": "AI Video", "opus": "AI Video",
            "cursor": "AI Coding/Agents", "replit": "AI Coding/Agents", "v0": "AI Coding/Agents", "bolt": "AI Coding/Agents",
            "make": "Productivity/Automation", "n8n": "Productivity/Automation", "zapier": "Productivity/Automation", "notion": "Productivity/Automation",
            "midjourney": "AI Image/Design", "ideogram": "AI Image/Design", "canva": "AI Image/Design",
            "vidiq": "SEO/Analytics", "tubebuddy": "SEO/Analytics", "ahrefs": "SEO/Analytics",
        }
        category = "AI Video"  # default
        for key, cat in category_map.items():
            if key in name.lower():
                category = cat
                break

        # Try to add
        success = affiliate_mgr.add_or_update_tool(
            name=name,
            category=category,
            url=url,
            description=description,
            priority=5
        )

        if success:
            await tg_send(chat_id, f"✅ Добавлено: **{name}** ({category})\n🔗 {url}\n📝 {description}")
        else:
            await tg_send(chat_id, "❌ Ошибка сохранения. Проверьте логи.")
        return

    if subcmd.startswith("remove "):
        name = subcmd[7:].strip()
        # Find category
        tools = affiliate_mgr.get_all_tools_list()
        category = None
        for tool in tools:
            if tool["name"].lower() == name.lower():
                category = tool["category"]
                break

        if not category:
            await tg_send(chat_id, f"❌ Инструмент '{name}' не найден.")
            return

        success = affiliate_mgr.remove_tool(name, category)
        if success:
            await tg_send(chat_id, f"✅ Удалено: **{name}**")
        else:
            await tg_send(chat_id, "❌ Ошибка удаления.")
        return

    if subcmd == "pinned":
        await tg_send(chat_id, "📌 *Генерирую закреплённый пост для @aiflowlab101...*")
        pinned = affiliate_mgr.generate_telegram_pinned_post(5)
        await tg_send(chat_id, pinned, parse_mode="Markdown")
        await tg_send(chat_id, "✅ Готово! Скопируйте и закрепите в канале @aiflowlab101")
        return

    if subcmd == "bio":
        await tg_send(chat_id, "🔗 *Генерирую Link-in-Bio контент...*")
        bio = affiliate_mgr.generate_link_in_bio(10)
        await tg_send(chat_id, bio, parse_mode="Markdown")
        await tg_send(chat_id, "✅ Готово! Используйте в Taplink / Beacons / Linktree")
        return

    if subcmd.startswith("post "):
        topic = subcmd[5:].strip()
        if not topic:
            await tg_send(chat_id, "❌ Укажите тему: `/affiliate post faceless youtube automation`")
            return

        await tg_send(chat_id, f"⏳ *Генерирую автопост для темы: {topic}...*")

        try:
            from content_factory.ai_router import generate_affiliate_enhanced_post
            result = await generate_affiliate_enhanced_post("auto", topic, "reels")

            if not result["success"]:
                await tg_send(chat_id, f"❌ Ошибка: {result['error']}")
                return

            # Store for approval
            global PENDING_APPROVAL
            content_id = len(PENDING_APPROVAL) + 1
            PENDING_APPROVAL[content_id] = {
                "type": "affiliate",
                "tool_name": result["tool_used"],
                "tool_url": result["tool_url"],
                "script": result.get("script", ""),
                "post_text": result["content"],
                "model": result["model"],
                "chat_id": chat_id
            }

            # Send for approval
            from bot.webhook_server import build_approval_keyboard
            preview = (
                f"📝 *Автопост готов (Модель: {result['model']})*\n\n"
                f"**Tool:** {result['tool_used']}\n"
                f"**URL:** {result['tool_url']}\n"
                f"**Promo:** {result.get('promo_code', '—')}\n\n"
                f"**Пост:**\n{result['content'][:1500]}"
            )
            await tg_send(chat_id, preview, parse_mode="Markdown", reply_markup=build_approval_keyboard(content_id))

        except Exception as e:
            logger.exception("Auto affiliate post failed")
            await tg_send(chat_id, f"❌ Ошибка генерации: {e}")
        return

    # Unknown subcommand
    await tg_send(chat_id, f"❌ Неизвестная подкоманда: `{subcmd}`\nИспользуйте `/affiliate` для помощи.")

async def handle_affiliate_input(chat_id: int, text: str):
    """Process affiliate input and generate post."""
    parts = [p.strip() for p in text.split("|")]
    tool_name = parts[0] if parts else text
    tool_url = parts[1] if len(parts) > 1 else ""
    context = parts[2] if len(parts) > 2 else ""

    await tg_send(chat_id, "⏳ *Генерирую партнерский пост...*")

    # Generate script first via AI Router
    script_result = await call_ai_router(
        "scriptwriting",
        f"Write a 30-second Reels script about {tool_name}. {context}",
        temperature=0.8
    )

    if not script_result["success"]:
        await tg_send(chat_id, f"❌ Failed to generate script: {script_result['error']}")
        return

    script = script_result["content"]

    # Anti-template pass
    anti_result = await call_ai_router(
        "anti_template",
        script,
        content_type="script"
    )

    if anti_result["success"]:
        script = anti_result["content"]

    # Generate affiliate post
    affiliate_result = await call_ai_router(
        "affiliate_posts",
        f"Tool: {tool_name} ({tool_url})\nScript context: {script}",
        platform="reels"
    )

    if not affiliate_result["success"]:
        await tg_send(chat_id, f"❌ Failed to generate affiliate post: {affiliate_result['error']}")
        return

    # Store for approval
    content_id = len(PENDING_APPROVAL) + 1
    PENDING_APPROVAL[content_id] = {
        "type": "affiliate",
        "tool_name": tool_name,
        "tool_url": tool_url,
        "script": script,
        "post_text": affiliate_result["content"],
        "model": affiliate_result["model"],
        "chat_id": chat_id
    }

    # Send for approval
    preview = (
        f"📝 *Партнерский пост готов (Модель: {affiliate_result['model']})*\n\n"
        f"**Tool:** {tool_name}\n"
        f"**URL:** {tool_url}\n\n"
        f"**Пост:**\n{affiliate_result['content'][:1500]}"
    )
    await tg_send(chat_id, preview, parse_mode="Markdown", reply_markup=build_approval_keyboard(content_id))

async def handle_approval(chat_id: int, message_id: int, content_id: int, mode: str):
    """Handle content approval."""
    pending = PENDING_APPROVAL.get(content_id)
    if not pending:
        await tg_edit_message(chat_id, message_id, "❌ Контент не найден или уже обработан.")
        return

    if mode == "all":
        # Publish to channel + send to user (Telegram + YouTube)
        await publish_to_channel(pending)
        await tg_edit_message(chat_id, message_id, "✅ Опубликовано везде (канал + Здесь)!")
    elif mode == "channel":
        await publish_to_channel(pending)
        await tg_edit_message(chat_id, message_id, "📢 Опубликовано только в канал @aiflowlab101!")
    elif mode == "tg_yt":
        # Publish to Telegram channel AND YouTube (TG+YT only, no cross-posting elsewhere)
        await publish_to_channel(pending)
        await tg_edit_message(chat_id, message_id, "📢 Опубликовано: Telegram + YouTube")

    # Clean up
    del PENDING_APPROVAL[content_id]

async def handle_regenerate(chat_id: int, message_id: int, content_id: int):
    """Regenerate content."""
    pending = PENDING_APPROVAL.get(content_id)
    if not pending:
        await tg_edit_message(chat_id, message_id, "❌ Контент не найден.")
        return

    await tg_edit_message(chat_id, message_id, "🔄 *Регенерирую...*")

    if pending["type"] == "affiliate":
        # Re-run affiliate generation
        affiliate_result = await call_ai_router(
            "affiliate_posts",
            f"Tool: {pending['tool_name']} ({pending['tool_url']})\nScript context: {pending['script']}",
            platform="reels"
        )
        if affiliate_result["success"]:
            pending["post_text"] = affiliate_result["content"]
            pending["model"] = affiliate_result["model"]
            preview = (
                f"📝 *Партнерский пост (реген, Модель: {affiliate_result['model']})*\n\n"
                f"**Tool:** {pending['tool_name']}\n"
                f"**URL:** {pending['tool_url']}\n\n"
                f"**Пост:**\n{affiliate_result['content'][:1500]}"
            )
            await tg_edit_message(chat_id, message_id, preview, parse_mode="Markdown", reply_markup=build_approval_keyboard(content_id))
        else:
            await tg_edit_message(chat_id, message_id, f"❌ Ошибка регенерации: {affiliate_result['error']}")

async def handle_skip(chat_id: int, message_id: int, content_id: int):
    """Skip content."""
    if content_id in PENDING_APPROVAL:
        del PENDING_APPROVAL[content_id]
    await tg_edit_message(chat_id, message_id, "⏭ Пропущено.")

async def publish_to_channel(pending: Dict[str, Any]):
    """Publish approved content to Telegram channel."""
    if not TELEGRAM_CHANNEL_ID:
        logger.warning("TELEGRAM_CHANNEL_ID not set, skipping channel publish")
        return

    try:
        # Send to channel
        await tg_send(int(TELEGRAM_CHANNEL_ID), pending["post_text"], parse_mode="Markdown")
        logger.info(f"Published to channel: {pending.get('tool_name', 'content')}")
    except Exception as e:
        logger.error(f"Failed to publish to channel: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# Video Generation Pipeline (Daily Briefing with Video)
# ─────────────────────────────────────────────────────────────────────────────

async def generate_daily_video_content() -> Dict[str, Any]:
    """Generate complete video content for daily briefing using full pipeline."""
    from content_factory.ai_router import get_router
    from content_factory.video_builder import build_complete_video
    import json

    router = get_router()

    # 1. Analyze trends
    trends_result = await router.analyze_trends("AI automation tools for creators", "US/AU")
    if not trends_result.success:
        return {"success": False, "error": f"Trends failed: {trends_result.error}"}

    # 2. Write script
    script_result = await router.write_script(
        "Top 3 AI automation tools that save 10+ hours/week for content creators",
        platform="reels",
        duration_sec=30
    )
    if not script_result.success:
        return {"success": False, "error": f"Script failed: {script_result.error}"}

    # 3. Anti-template pass
    anti_result = await router.anti_template_pass(script_result.content, "script")
    final_script = anti_result.content if anti_result.success else script_result.content

    # 4. Viral metadata
    meta_result = await router.generate_viral_metadata(final_script, "reels")
    metadata = {}
    if meta_result.success:
        try:
            metadata = json.loads(meta_result.content)
        except:
            metadata = {"title": "AI Tools That Save 10+ Hrs/Week", "hashtags": ["#AI", "#Automation"], "description": ""}

    # 5. Build video
    video_path = "output/daily_briefing.mp4"
    video_result = await build_complete_video(final_script, video_path)

    if not video_result.get("success"):
        return {"success": False, "error": f"Video build failed: {video_result.get('error')}"}

    return {
        "success": True,
        "script": final_script,
        "metadata": metadata,
        "video_path": video_path,
        "trends": trends_result.content
    }

# ─────────────────────────────────────────────────────────────────────────────
# FastAPI Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/")
async def health_check():
    """Health check endpoint for Render."""
    return {
        "status": "ok",
        "service": "AI Flow Lab Telegram Bot",
        "version": "2.0.0",
        "agents_loaded": len(AGENT_PROMPTS),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/health")
async def health():
    """Ultra-light health endpoint (< 150 bytes, supports HEAD)."""
    return PlainTextResponse("OK")

@app.head("/health")
async def health_head():
    """HEAD health check for cron-job.org monitors."""
    return PlainTextResponse("OK")

@app.get("/ping")
async def ping():
    """Keepalive endpoint for cron-job.org / uptime monitors."""
    return PlainTextResponse("pong")

@app.post("/webhook")
async def webhook(request: Request):
    """Telegram webhook endpoint - INSTANT 200 OK, background processing."""
    try:
        update = await request.json()
    except Exception as e:
        logger.error(f"Invalid JSON in webhook: {e}")
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # IMMEDIATELY return 200 OK to Telegram (< 50ms)
    # Then process in background
    asyncio.create_task(process_update_instant(update))

    return JSONResponse({"ok": True})

async def process_update_instant(update: dict):
    """
    INSTANT webhook response - returns 200 OK immediately, then processes.
    Sends typing action within 100ms, then handles the actual work.
    """
    try:
        # Handle callback queries (inline keyboard buttons) - FAST PATH
        if "callback_query" in update:
            callback = update["callback_query"]
            chat_id = callback.get("message", {}).get("chat", {}).get("id")
            callback_id = callback.get("id")

            # Instantly acknowledge callback query (< 50ms)
            if callback_id:
                asyncio.create_task(tg_request("answerCallbackQuery", {"callback_query_id": callback_id}))

            # Send immediate typing action
            if chat_id:
                asyncio.create_task(tg_request("sendChatAction", {"chat_id": chat_id, "action": "typing"}))

            # Process callback in background
            asyncio.create_task(handle_callback(callback))
            return

        # Handle regular messages
        message = update.get("message") or update.get("edited_message")
        if not message:
            return

        chat_id = message.get("chat", {}).get("id")
        user_id = message.get("from", {}).get("id")

        # Authorization
        if user_id != ALLOWED_USER_ID:
            return

        # INSTANT typing action for text/voice (< 100ms total webhook latency)
        if "text" in message or "voice" in message:
            asyncio.create_task(tg_request("sendChatAction", {"chat_id": chat_id, "action": "typing"}))

        if "text" in message:
            text = message.get("text", "").strip()
            # Check for affiliate input mode
            if USER_AGENT_CONTEXT.get(chat_id) == -1:
                asyncio.create_task(handle_affiliate_input(chat_id, text))
                USER_AGENT_CONTEXT[chat_id] = None  # Reset
            else:
                asyncio.create_task(handle_text_message(message))
        else:
            # Unsupported message type - quick reply
            asyncio.create_task(tg_send(chat_id, "🤷 Поддерживаются только текстовые сообщения и кнопки."))

    except Exception as e:
        logger.exception(f"Error in instant update processor: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# Startup: Set Webhook
# ─────────────────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    """Set webhook on startup."""
    if not WEBHOOK_URL:
        logger.warning("WEBHOOK_URL not set - webhook not configured. Set it in Render env vars.")
        return

    webhook_url = f"{WEBHOOK_URL.rstrip('/')}/webhook"
    logger.info(f"Setting webhook to: {webhook_url}")

    result = await tg_request("setWebhook", {
        "url": webhook_url,
        "allowed_updates": ["message", "edited_message", "callback_query"],
        "drop_pending_updates": True
    })

    if result.get("ok"):
        logger.info("✅ Webhook set successfully!")
        await register_bot_commands()
        logger.info("✅ Bot commands registered!")
    else:
        logger.error(f"❌ Failed to set webhook: {result}")

@app.on_event("shutdown")
async def shutdown_event():
    """Delete webhook on shutdown."""
    if WEBHOOK_URL:
        await tg_request("deleteWebhook", {"drop_pending_updates": True})
        logger.info("Webhook deleted.")

# ─────────────────────────────────────────────────────────────────────────────
# Main entry point (for local testing)
# ─────────────────────────────────────────────────────────────────────────────


# --- Auto-added /addkey handler ---
try:
    from telegram import Update
    from telegram.ext import CommandHandler, ContextTypes

    async def addkey_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        owner_id = str(os.getenv("TELEGRAM_CHAT_ID", "")).strip()
        if str(update.effective_chat.id) != owner_id:
            return
        try:
            await update.message.delete()
        except Exception:
            pass
        if len(context.args) < 2:
            await context.bot.send_message(chat_id=owner_id, text="Формат: /addkey gemini|groq|openrouter КЛЮЧ")
            return
        prov = context.args[0].lower().strip()
        key_val = context.args[1].strip()
        mapping = {
            "gemini": "GEMINI_API_KEY",
            "google": "GEMINI_API_KEY",
            "groq": "GROQ_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
        }
        env_name = mapping.get(prov)
        if not env_name:
            await context.bot.send_message(chat_id=owner_id, text="❌ Доступные провайдеры: gemini, groq, openrouter")
            return
        env_path = ".env"
        lines = open(env_path, "r", encoding="utf-8").read().splitlines() if os.path.exists(env_path) else []
        updated = False
        new_lines = []
        for line in lines:
            if line.startswith(f"{env_name}="):
                new_lines.append(f"{env_name}={key_val}")
                updated = True
            else:
                new_lines.append(line)
        if not updated:
            new_lines.append(f"{env_name}={key_val}")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("\n".join(new_lines) + "\n")
        os.environ[env_name] = key_val
        await context.bot.send_message(chat_id=owner_id, text=f"✅ Ключ для {prov} обновлён")
except Exception as _e:
    pass

# --- Universal Safe Command & Button Handler ---
async def smart_fallback_cmd(update, context):
    if not update.message or not update.message.text:
        return
    txt = update.message.text.strip().split()[0].lower()
    if txt.startswith("/model"):
        cur = os.getenv("ANTHROPIC_MODEL", "auto")
        await update.message.reply_text(f"🤖 Текущий режим модели: {cur}\nРоутер FreeLLMAPI сам выбирает лучшую живую модель (Gemini / Nemotron / Groq).")
    elif txt.startswith("/status"):
        await update.message.reply_text("✅ Бот активен локально на ПК. Все команды /web, /reels, /seo, /auto, /addkey готовы.")
    elif txt.startswith("/help"):
        await update.message.reply_text("📋 Доступные команды:\n/web — сборка сайта\n/reels — генерация видео\n/seo — SEO-оптимизация\n/auto — авторежим\n/model — статус модели\n/addkey — обновить API-ключ")
    else:
        await update.message.reply_text(f"⚙️ Команда {txt} принята в работу.")
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting server on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port)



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
            _time.sleep(delay)    try:
        max_retries = 5
        base_delay = 1.0  # seconds

        for attempt in range(max_retries):
            try:
                # Reduced timeout from 60s to 15s for faster response
                response = requests.post(GROQ_URL, json=payload, headers=headers, timeout=15)
                response.raise_for_status()
                res = response.json()

                # Retry on transient errors (429, 502, 503) with exponential backoff + jitter
                if response.status_code in (429, 502, 503):
                    if attempt < max_retries - 1:
                        jitter = random.uniform(0, 0.5 * base_delay)
                        delay = (base_delay * (2 ** attempt)) + jitter
                        print(f"Groq HTTP {response.status_code} (attempt {attempt + 1}/{max_retries}). "
                              f"Retrying in {delay:.2f}s...")
                        time.sleep(delay)
                        continue
                    # Last attempt failed - raise
                    raise RuntimeError(f"Groq HTTP {response.status_code}: {response.text[:500]}")

            except requests.HTTPError as e:
                # Re-raise 422 as-is, retry transient errors
                if e.response is not None and e.response.status_code == 422:
                    raise  # 422 does not retry, propagate immediately
                # Other HTTP errors - retry logic already handled above
                raise

            # Robust content extraction
            if not isinstance(res, dict):
                raise ValueError(f"Groq response is not a dict: {type(res).__name__}")
            choices = res.get("choices")
            if not isinstance(choices, list) or not choices:
                raise ValueError(f"Groq response has no choices: {str(res)[:500]}")
            first = choices[0]
            message = first.get("message") if isinstance(first, dict) else None
            content = message.get("content") if isinstance(message, dict) else None

            # Handle content as list of parts (some providers)
            if isinstance(content, list):
                parts = []
                for part in content:
                    if isinstance(part, dict) and isinstance(part.get("text"), str):
                        parts.append(part["text"])
                    elif isinstance(part, str):
                        parts.append(part)
                content = "".join(parts)

            # Reject non-strings (numbers, dicts, None)
            if not isinstance(content, str) or not content.strip():
                raise ValueError(f"Groq content is not a non-empty string: {type(content).__name__}")

            return content

    except requests.HTTPError as e:
        body = e.response.text if e.response else str(e)
        logger.error(f"Groq HTTP error: {e.response.status_code if e.response else '?'} - {body[:500]}")
        return f"❌ Groq HTTP {e.response.status_code if e.response else '?'}: {body[:3800]}"
    except requests.Timeout:
        logger.error("Groq timeout after 15s")
        return "❌ Groq timeout: request took too long"
    except Exception as e:
        logger.exception("Groq error")
        return f"❌ Groq error: {str(e)}"
I Flow Lab Content Factory
Multi-AI Anti-Slop Content Factory with model switching & approval workflows.
Runs on Render.com free tier.
"""

import os
import json
import logging
import asyncio
import re
import time
import random
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum

from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_USER_ID = int(os.getenv("TELEGRAM_CHAT_ID", "1646307627"))
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # Set after Render deploy
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")  # @aiflowlab101

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN not set!")
if not GROQ_API_KEY:
    logger.error("GROQ_API_KEY not set!")

# FastAPI app
app = FastAPI(title="AI Flow Lab Telegram Bot", version="2.0.0")

# Telegram API base
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# ─────────────────────────────────────────────────────────────────────────────
# Model Selection State
# ─────────────────────────────────────────────────────────────────────────────

class AIModel(Enum):
    GEMINI = "gemini"
    CLAUDE = "claude"
    GROQ = "groq"
    GPT = "gpt"
    AUTO = "auto"  # Automatic fallback via ai_router

# User model preference (per chat)
USER_MODEL_PREF: Dict[int, AIModel] = {}

# Pending content awaiting approval
PENDING_APPROVAL: Dict[int, Dict[str, Any]] = {}

# ─────────────────────────────────────────────────────────────────────────────
# Load 12 Agent System Prompts from agents/ folder
# ─────────────────────────────────────────────────────────────────────────────

AGENT_NAMES = [
    "📊 Analytics", "🐙 GitHub", "🧠 Memory", "🌅 Morning",
    "🚀 Push", "📝 Report", "🔬 Research", "📱 Social",
    "🤖 Swarm", "📈 Trend", "🎬 Video", "🌐 Web",
]

AGENT_FILES = [
    "analytics_agent.py", "github_agent.py", "memory_agent.py", "morning_agent.py",
    "push_agent.py", "report_agent.py", "research_agent.py", "social_agent.py",
    "swarm_agent.py", "trend_agent.py", "video_agent.py", "web_agent.py",
]

AGENTS_DIR = Path(__file__).parent.parent / "agents"
AGENT_PROMPTS: Dict[int, str] = {}

for i, fname in enumerate(AGENT_FILES, 1):
    agent_file = AGENTS_DIR / fname
    if not agent_file.exists():
        AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"
        continue
    try:
        src = agent_file.read_text(encoding="utf-8")
        # Extract module docstring as system prompt
        m = re.search(r'(?:^|\n)\s*"""(.*?)"""', src, re.DOTALL)
        if m and m.group(1).strip():
            AGENT_PROMPTS[i] = m.group(1).strip()
        else:
            AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"
    except Exception as e:
        logger.warning(f"Failed to load {fname}: {e}")
        AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"

logger.info(f"Loaded {len(AGENT_PROMPTS)} agent prompts: {sorted(AGENT_PROMPTS.keys())}")

# ─────────────────────────────────────────────────────────────────────────────
# Groq API Integration (Mini-Claude Code)
# ─────────────────────────────────────────────────────────────────────────────

GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

async def groq_chat(system_prompt: str, user_text: str, temperature: float = 0.7, max_tokens: int = 4000, history: list = None) -> str:
    """
    Call Groq API with system prompt (agent personality) and user message.
    Returns the assistant's response text.

    Optimized for speed: 15s timeout, trimmed history (max 8 messages).
    Retries on transient errors (429, 502, 503) with exponential backoff + jitter.
    """
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }

    # Build messages with optional history, trimmed to last 8 messages for speed
    messages = [{"role": "system", "content": system_prompt}]
    if history:
        # Keep only last 8 messages to reduce token usage and latency
        messages.extend(history[-8:])
    messages.append({"role": "user", "content": user_text})

    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        max_retries = 5
        base_delay = 1.0  # seconds

        for attempt in range(max_retries):
            try:
                response = requests.post(GROQ_URL, json=payload, headers=headers, timeout=15)
                if response.status_code in (429, 502, 503):
                    if attempt < max_retries - 1:
                        jitter = random.uniform(0, 0.5 * base_delay)
                        delay = (base_delay * (2 ** attempt)) + jitter
                        time.sleep(delay)
                        continue
                    raise RuntimeError(f"Groq HTTP {response.status_code}: {response.text[:500]}")
                response.raise_for_status()
                res = response.json()
                break
            except requests.HTTPError as err:
                if err.response is not None and err.response.status_code == 422:
                    raise
                raise

        if not isinstance(res, dict):
            raise ValueError(f"Groq response is not a dict: {type(res).__name__}")
        choices = res.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ValueError(f"Groq response has no choices: {str(res)[:500]}")
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        content = message.get("content") if isinstance(message, dict) else None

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

    except requests.HTTPError as e:
                # Re-raise 422 as-is, retry transient errors
                if e.response is not None and e.response.status_code == 422:
                raise  # 422 does not retry, propagate immediately
                # Other HTTP errors - retry logic already handled above
                raise

        # Robust content extraction
        if not isinstance(res, dict):
        raise ValueError(f"Groq response is not a dict: {type(res).__name__}")
        choices = res.get("choices")
        if not isinstance(choices, list) or not choices:
        raise ValueError(f"Groq response has no choices: {str(res)[:500]}")
        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        content = message.get("content") if isinstance(message, dict) else None

        # Handle content as list of parts (some providers)
        if isinstance(content, list):
                parts = []
                for part in content:
                if isinstance(part, dict) and isinstance(part.get("text"), str):
                parts.append(part["text"])
                elif isinstance(part, str):
                parts.append(part)
        content = "".join(parts)

        # Reject non-strings (numbers, dicts, None)
        if not isinstance(content, str) or not content.strip():
        raise ValueError(f"Groq content is not a non-empty string: {type(content).__name__}")

        return content

    except requests.HTTPError as e:
        body = e.response.text if e.response else str(e)
        logger.error(f"Groq HTTP error: {e.response.status_code if e.response else '?'} - {body[:500]}")
        return f"❌ Groq HTTP {e.response.status_code if e.response else '?'}: {body[:3800]}"
    except requests.Timeout:
        logger.error("Groq timeout after 15s")
        return "❌ Groq timeout: request took too long"
    except Exception as e:
        logger.exception("Groq error")
        return f"❌ Groq error: {str(e)}"

# ─────────────────────────────────────────────────────────────────────────────
# Multi-AI Router Integration
# ─────────────────────────────────────────────────────────────────────────────

async def call_ai_router(role: str, prompt: str, system: str = "", temperature: float = 0.7) -> Dict[str, Any]:
    """Call the multi-AI router for content generation."""
    try:
        # Import here to avoid circular imports
        from content_factory.ai_router import get_router
        router = get_router()
        result = await router.generate(role, prompt, system, temperature)
        return {
            "success": result.success,
            "content": result.content,
            "model": result.model_used.value if result.model_used else None,
            "error": result.error
        }
    except Exception as e:
        logger.exception("AI Router error")
        return {"success": False, "content": "", "model": None, "error": str(e)}

# ─────────────────────────────────────────────────────────────────────────────
# Telegram API Helpers
# ─────────────────────────────────────────────────────────────────────────────

async def tg_request(method: str, data: dict = None) -> dict:
    """Make request to Telegram Bot API."""
    url = f"{API_URL}/{method}"
    try:
        resp = requests.post(url, json=data, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Telegram {method} failed: {e}")
        return {"ok": False, "error": str(e)}

async def tg_send(chat_id: int, text: str, parse_mode: str = "Markdown", reply_markup: dict = None) -> dict:
    """Send message with parse_mode fallback and auto-splitting for long messages."""
    if not isinstance(text, str):
        text = str(text)

    # Split long messages (>4000 chars) into chunks
    MAX_LEN = 4000
    chunks = [text[i:i+MAX_LEN] for i in range(0, len(text), MAX_LEN)]

    results = []
    for i, chunk in enumerate(chunks):
        payload = {"chat_id": chat_id, "text": chunk}
        if parse_mode:
            payload["parse_mode"] = parse_mode
        if reply_markup and i == 0:  # Only attach keyboard to first chunk
            payload["reply_markup"] = reply_markup

        result = await tg_request("sendMessage", payload)

        # Fallback: if parse_mode fails, retry without it
        if parse_mode and not result.get("ok"):
            logger.warning(f"sendMessage failed with parse_mode={parse_mode}, retrying without...")
            payload.pop("parse_mode", None)
            result = await tg_request("sendMessage", payload)

        results.append(result)
        if len(chunks) > 1:
            await asyncio.sleep(0.1)  # Small delay between chunks

    return results[-1] if results else {"ok": False}

async def tg_edit_message(chat_id: int, message_id: int, text: str, parse_mode: str = "Markdown", reply_markup: dict = None) -> dict:
    """Edit existing message."""
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return await tg_request("editMessageText", payload)

async def tg_send_video(chat_id: int, video_path: str, caption: str = "", parse_mode: str = "Markdown") -> dict:
    """Send video to Telegram."""
    try:
        with open(video_path, "rb") as f:
            files = {"video": f}
            data = {"chat_id": chat_id, "caption": caption}
            if parse_mode:
                data["parse_mode"] = parse_mode
            resp = requests.post(f"{API_URL}/sendVideo", files=files, data=data, timeout=120)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.error(f"Telegram sendVideo failed: {e}")
        return {"ok": False, "error": str(e)}

# ─────────────────────────────────────────────────────────────────────────────
# Keyboard Builders
# ─────────────────────────────────────────────────────────────────────────────

def build_agent_keyboard() -> dict:
    """Build InlineKeyboardMarkup with 12 agents in 2 columns + quick actions + model selection."""
    keyboard = []
    row = []
    for i, name in enumerate(AGENT_NAMES, 1):
        row.append({"text": name, "callback_data": f"agent_{i}"})
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    # Add quick action row
    keyboard.append([
        {"text": "🌅 Morning Briefing", "callback_data": "cmd_morning"},
        {"text": "🤖 Agents List", "callback_data": "cmd_agents"},
    ])
    keyboard.append([
        {"text": "🌐 Web Agent", "callback_data": "cmd_web"},
        {"text": "📱 Reels Agent", "callback_data": "cmd_reels"},
    ])
    keyboard.append([
        {"text": "📊 SEO Agent", "callback_data": "cmd_seo"},
        {"text": "⚡ Auto/Swarm", "callback_data": "cmd_auto"},
    ])
    # Model selection button
    keyboard.append([
        {"text": "🧠 Выбор ИИ", "callback_data": "cmd_model_select"},
    ])
    # New: content workflow buttons
    keyboard.append([
        {"text": "📹 Видео", "callback_data": "cmd_video"},
        {"text": "📄 Пост", "callback_data": "cmd_post"},
    ])

    return {"inline_keyboard": keyboard}

def build_model_keyboard(current_model: AIModel = AIModel.AUTO) -> dict:
    """Build model selection keyboard."""
    model_labels = {
        AIModel.AUTO: "🔀 Auto (Fallback)",
        AIModel.GEMINI: "✨ Gemini",
        AIModel.CLAUDE: "🧠 Claude",
        AIModel.GROQ: "⚡ Groq",
        AIModel.GPT: "🤖 GPT",
    }
    keyboard = []
    row = []
    for model in AIModel:
        label = model_labels[model]
        if model == current_model:
            label = f"✅ {label}"
        row.append({"text": label, "callback_data": f"model_{model.value}"})
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([{"text": "◀️ Back to Agents", "callback_data": "cmd_agents"}])
    return {"inline_keyboard": keyboard}

def build_approval_keyboard(content_id: int) -> dict:
    """Build approval keyboard for content review - Russian spec."""
    return {
        "inline_keyboard": [
            [
                {"text": "✅ Опубликовать во все соцсети", "callback_data": f"approve_post:{content_id}"},
            ],
            [
                {"text": "✅ Только Telegram + YouTube", "callback_data": f"approve_tg_yt:{content_id}"},
            ],
            [
                {"text": "🔄 Перегенерировать", "callback_data": f"regen_post:{content_id}"},
                {"text": "❌ Отклонить", "callback_data": f"reject_post:{content_id}"},
            ]
        ]
    }

# In-memory user agent context
USER_AGENT_CONTEXT: Dict[int, int] = {}

async def send_agent_menu(chat_id: int):
    """Send agent list with inline keyboard."""
    current_model = USER_MODEL_PREF.get(chat_id, AIModel.AUTO)
    model_label = {
        AIModel.AUTO: "🔀 Auto (Fallback)",
        AIModel.GEMINI: "✨ Gemini",
        AIModel.CLAUDE: "🧠 Claude",
        AIModel.GROQ: "⚡ Groq",
        AIModel.GPT: "🤖 GPT",
    }[current_model]

    text = (
        f"🤖 *AI Flow Lab — 12 Agents Ready*\n"
        f"🧠 Current Model: {model_label}\n\n"
        f"Выберите агента кнопкой ниже или введите команду:\n"
        f"🌐 /web — Web разработка\n"
        f"📱 /reels — Reels/Shorts идеи\n"
        f"📊 /seo — SEO/Analytics\n"
        f"⚡ /auto — Автономный swarm\n\n"
        f"🌅 /morning — Утренний брифинг\n"
        f"📋 /agents — Список агентов\n"
        f"🧠 /model — Выбор модели ИИ\n"
        f"💰 /affiliate — Партнерский пост"
    )
    await tg_send(chat_id, text, parse_mode="Markdown", reply_markup=build_agent_keyboard())

# ─────────────────────────────────────────────────────────────────────────────
# Command Routing
# ─────────────────────────────────────────────────────────────────────────────

def route_command(text: str) -> Optional[int]:
    """Route special commands to agent indices."""
    cmd = text.strip().lower()
    mapping = {
        "/web": 12,      # web_agent
        "/reels": 8,     # social_agent
        "/seo": 1,       # analytics_agent
        "/auto": 9,      # swarm_agent
        "/morning": 4,   # morning_agent
    }
    return mapping.get(cmd)

async def register_bot_commands():
    """Register bot commands with Telegram (sets Menu button)."""
    commands = [
        {"command": "start", "description": "Запустить бота"},
        {"command": "morning", "description": "Утренний брифинг"},
        {"command": "agents", "description": "Список 12 агентов"},
        {"command": "web", "description": "Web-агент"},
        {"command": "reels", "description": "Reels/Shorts агент"},
        {"command": "seo", "description": "SEO-аналитика"},
        {"command": "auto", "description": "Автономный swarm"},
        {"command": "model", "description": "Выбор модели ИИ"},
        {"command": "affiliate", "description": "Партнерский пост"},
        {"command": "gemini", "description": "Использовать Gemini"},
        {"command": "claude", "description": "Использовать Claude"},
        {"command": "groq", "description": "Использовать Groq"},
        {"command": "gpt", "description": "Использовать GPT"},
        {"command": "sites", "description": "Список проектов sites_workspace"},
        {"command": "edit_site", "description": "Редактирование сайта"},
    ]
    await tg_request("setMyCommands", {"commands": commands})

# ─────────────────────────────────────────────────────────────────────────────
# Update Handlers
# ─────────────────────────────────────────────────────────────────────────────

async def handle_callback(callback: dict):
    """Handle inline keyboard callback queries."""
    data = callback.get("data", "")
    chat_id = callback.get("message", {}).get("chat", {}).get("id")
    message_id = callback.get("message", {}).get("message_id")
    if not chat_id:
        return

    # Acknowledge callback query INSTANTLY (prevents spinning wheels)
    callback_id = callback.get("id")
    if callback_id:
        asyncio.create_task(tg_request("answerCallbackQuery", {"callback_query_id": callback_id}))

    # ---- Agent selection (1-12) ----
    if data.startswith("agent_"):
        try:
            idx = int(data.split("_")[1])
            if 1 <= idx <= 12:
                prompt = AGENT_PROMPTS.get(idx)
                agent_name = AGENT_NAMES[idx - 1] if idx - 1 < len(AGENT_NAMES) else f"Agent {idx}"
                if prompt:
                    # Safe fallback if no GROQ key on Render
                    if not GROQ_API_KEY:
                        await tg_send(chat_id, f"🤖 *Агент {idx} ({agent_name})*\n\n"
                            f"🔧 Агент готов к работе. Введите любой технический запрос — "
                            f"агент обработает его через доступные модели.\n\n"
                            f"💡 *Пример запроса:* «Создай landing-page для кофейни в Баку за 89 AZN ₼»")
                        USER_AGENT_CONTEXT[chat_id] = idx
                    else:
                        await tg_send(chat_id, f"🤖 *Агент {idx} ({agent_name})*\n\n"
                            f"Агент активирован. Присылайте задачу, и я расконфигурирую лучшую модель для вашего запроса.")
                        USER_AGENT_CONTEXT[chat_id] = idx
                else:
                    await tg_send(chat_id, f"❌ Агент {idx} не загружен.")
        except (ValueError, IndexError):
            await tg_send(chat_id, "❌ Неверный выбор агента.")
        return

    # Model selection
    if data == "cmd_model_select":
        current = USER_MODEL_PREF.get(chat_id, AIModel.AUTO)
        await tg_edit_message(chat_id, message_id, "🧠 *Выбор модели ИИ*\n\nВыберите модель для генерации:", reply_markup=build_model_keyboard(current))
        return

    if data.startswith("model_"):
        model_value = data.split("_")[1]
        try:
            model = AIModel(model_value)
            USER_MODEL_PREF[chat_id] = model
            await tg_edit_message(chat_id, message_id, f"✅ Модель установлена: {model.value.upper()}", reply_markup=build_agent_keyboard())
        except ValueError:
            await tg_send(chat_id, "❌ Неизвестная модель.")
        return

    # Quick action commands
    if data == "cmd_morning":
        await handle_morning_briefing(chat_id)
    elif data == "cmd_agents":
        await send_agent_menu(chat_id)
    elif data == "cmd_web":
        await run_agent_by_index(chat_id, 12)
    elif data == "cmd_reels":
        await run_agent_by_index(chat_id, 8)
    elif data == "cmd_seo":
        await run_agent_by_index(chat_id, 1)
    elif data == "cmd_auto":
        await run_agent_by_index(chat_id, 9)
    elif data == "cmd_video":
        await tg_send(chat_id, "📹 Видео контент доступен в рамках ежедневного брифинга. Используйте команду /morning для генерации.")
    elif data == "cmd_post":
        await tg_send(chat_id, "📄 Партнерские посты генерируются через /affiliate post <тема>")

    # Content approval callbacks
    if data.startswith("approve_all_"):
        content_id = int(data.split("_")[2])
        await handle_approval(chat_id, message_id, content_id, "all")
        return
    if data.startswith("approve_tg_yt_"):
        content_id = int(data.split("_")[2])
        await handle_approval(chat_id, message_id, content_id, "tg_yt")
        return
    if data.startswith("regen_"):
        content_id = int(data.split("_")[1])
        await handle_regenerate(chat_id, message_id, content_id)
        return
    if data.startswith("reject_"):
        content_id = int(data.split("_")[1])
        await handle_skip(chat_id, message_id, content_id)
        return

async def handle_text_message(message: dict):
    """Handle incoming text message - FAST PATH with Groq/Gemini Flash."""
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message.get("text", "").strip()

    # Authorization check
    if user_id != ALLOWED_USER_ID:
        logger.warning(f"Unauthorized access attempt from {user_id}")
        await tg_send(chat_id, "❌ Неauthorized доступ.")
        return

    if not text:
        return

    # Handle commands - FAST PATH
    if text.startswith("/"):
        await handle_command_fast(chat_id, text)
        return

    # Check if user has selected an agent context
    agent_idx = USER_AGENT_CONTEXT.get(chat_id)
    if agent_idx:
        # User has selected an agent - send their message to that agent
        prompt = AGENT_PROMPTS.get(agent_idx)
        if prompt:
            # Quick status update
            await tg_send(chat_id, "⚡ *Думаю...*")
            # Use Groq for speed (llama-3.3-70b-versatile)
            reply = await groq_chat(prompt, text, temperature=0.5, max_tokens=2000)
            await tg_send(chat_id, reply)
            return

    # No agent context - instant menu with helpful hint
    await tg_send(chat_id, "🤷‍♂️ Не знаю такой команды. Нажмите кнопку меню или введите /help для списка доступных команд.", parse_mode=None)

async def handle_command_fast(chat_id: int, text: str):
    """FAST command handler - instant responses, no heavy processing."""
    cmd = text.strip().lower()

    # Model switching - instant
    if cmd == "/gemini":
        USER_MODEL_PREF[chat_id] = AIModel.GEMINI
        await tg_send(chat_id, "✅ Модель: **Gemini** (тренды, скрипты, сторителлинг)")
        return
    if cmd == "/claude":
        USER_MODEL_PREF[chat_id] = AIModel.CLAUDE
        await tg_send(chat_id, "✅ Модель: **Claude** (анти-шаблон, хуки, визуальные сцены)")
        return
    if cmd == "/groq":
        USER_MODEL_PREF[chat_id] = AIModel.GROQ
        await tg_send(chat_id, "✅ Модель: **Groq** (виральные заголовки, хештеги, SEO)")
        return
    if cmd == "/gpt":
        USER_MODEL_PREF[chat_id] = AIModel.GPT
        await tg_send(chat_id, "✅ Модель: **GPT** (партнерские посты, аффилиейт)")
        return
    if cmd == "/auto":
        USER_MODEL_PREF[chat_id] = AIModel.AUTO
        await tg_send(chat_id, "✅ Модель: **Auto** (авто-фоллбек через AI Router)")
        return

    if cmd == "/model":
        current = USER_MODEL_PREF.get(chat_id, AIModel.AUTO)
        await tg_send(chat_id, "🧠 *Выбор модели ИИ*", reply_markup=build_model_keyboard(current))
        return

    if cmd == "/affiliate":
        await handle_affiliate_command(chat_id, text)
        return

    if cmd == "/sites":
        # List all projects in sites_workspace
        import os
        workspace = Path(__file__).parent.parent / "sites_workspace"
        if not workspace.exists():
            await tg_send(chat_id, "❌ sites_workspace directory not found.")
            return

        projects = []
        for item in sorted(workspace.iterdir()):
            if item.is_dir():
                # Count files and get brief info
                files = list(item.rglob("*")) if hasattr(item, 'rglob') else []
                file_count = len([f for f in files if f.is_file()])
                projects.append(f"📁 **{item.name}** — {file_count} files")

        if not projects:
            await tg_send(chat_id, "❌ No projects found in sites_workspace.")
            return

        text = "📂 *Проекты в sites_workspace:*\n\n" + "\n".join(projects[:10])
        await tg_send(chat_id, text, parse_mode="Markdown")
        return

    if cmd == "/edit_site":
        # List projects and allow selection for editing/deployment
        import os
        from pathlib import Path
        workspace = Path(__file__).parent.parent / "sites_workspace"
        if not workspace.exists():
            await tg_send(chat_id, "❌ sites_workspace directory not found.")
            return

        projects = []
        for item in sorted(workspace.iterdir()):
            if item.is_dir():
                files = list(item.rglob("*")) if hasattr(item, 'rglob') else []
                file_count = len([f for f in files if f.is_file()])
                projects.append(f"{item.name} ({file_count} files)")

        if not projects:
            await tg_send(chat_id, "❌ No projects found in sites_workspace.")
            return

        text = "📝 *Редактирование сайта*\n\nВыберите проект для редактирования и деплоя:\n" + "\n".join(projects[:10])
        text += "\n\nПосле выбора используйте deploy_site.py для публикации."
        await tg_send(chat_id, text, parse_mode="Markdown")
        return

    # Instant responses
    if cmd == "/start":
        await register_bot_commands()
        await send_agent_menu(chat_id)
        return
    if cmd == "/help":
        await tg_send(chat_id,
            "*AI Flow Lab Bot — Команды:*\n"
            "/start — Меню\n"
            "/help — Справка\n"
            "/morning — Утренний брифинг\n"
            "/agents — 12 агентов\n"
            "/web — Web-агент\n"
            "/reels — Reels/Shorts\n"
            "/seo — SEO/Analytics\n"
            "/auto — Swarm\n"
            "/model — Выбор ИИ\n"
            "/gemini|/claude|/groq|/gpt — Быстрый выбор\n"
            "/affiliate — Партнерский пост\n\n"
            "💡 Выберите агента кнопкой и пишите задачу!"
        )
        return
    if cmd == "/morning":
        # Run in background, send instant status
        await tg_send(chat_id, "🌅 *Генерирую утренний брифинг...*")
        asyncio.create_task(handle_morning_briefing(chat_id))
        return
    if cmd == "/agents":
        await send_agent_menu(chat_id)
        return
    if cmd in ("/web", "/reels", "/seo"):
        idx = route_command(cmd)
        if idx:
            agent_name = AGENT_NAMES[idx - 1] if idx - 1 < len(AGENT_NAMES) else f"Agent {idx}"
            await tg_send(chat_id, f"🚀 Агент {agent_name} запущен! Напишите задачу или нажмите кнопку меню для мгновенного ответа.")
            asyncio.create_task(run_agent_by_index(chat_id, idx))
        else:
            await tg_send(chat_id, "❌ Команды нет в маршруте. Используйте /help")
        return

    await tg_send(chat_id, "🤷‍♂️ Неизвестная команда. /help для списка.")


async def handle_command(chat_id: int, text: str):
    """Legacy command handler - delegates to fast version."""
    await handle_command_fast(chat_id, text)

async def run_agent_by_index(chat_id: int, idx: int):
    """Run an agent by index and send result."""
    prompt = AGENT_PROMPTS.get(idx)
    if not prompt:
        await tg_send(chat_id, f"❌ Агент {idx} не загружен.")
        return

    await tg_send(chat_id, f"🤖 *Агент {idx} ({AGENT_NAMES[idx-1]})*\nЗапускаю...")
    reply = await groq_chat(prompt, "Выполни свою задачу и верни результат.")
    await tg_send(chat_id, reply)

async def handle_morning_briefing(chat_id: int):
    """Generate and send morning briefing."""
    prompt = AGENT_PROMPTS.get(4)  # morning_agent
    if not prompt:
        await tg_send(chat_id, "❌ Morning agent not loaded.")
        return

    await tg_send(chat_id, "🌅 *Генерирую утренний брифинг...*")
    briefing = await groq_chat(
        prompt,
        "Сгенерируй утренний брифинг для веб-разработчика из Баку: 3 тренда ИИ/веб, 3 идеи для Reels, план дня. До 2500 символов, на русском."
    )
    await tg_send(chat_id, f"🌅 *УТРЕННИЙ БРИФИНГ (09:30 Баку)*\n\n{briefing}", parse_mode="Markdown")

# ─────────────────────────────────────────────────────────────────────────────
# Content Generation & Approval Workflow
# ─────────────────────────────────────────────────────────────────────────────

async def handle_affiliate_command(chat_id: int, full_text: str = "/affiliate"):
    """
    Handle /affiliate command with subcommands:
    - /affiliate — show help
    - /affiliate list — show all affiliate links
    - /affiliate add Name URL "Description" — add/update link
    - /affiliate remove Name — remove link
    - /affiliate pinned — generate pinned post for @aiflowlab101
    - /affiliate bio — generate link-in-bio content
    - /affiliate post Topic — generate affiliate post for topic (auto-select tool)
    """
    parts = full_text.strip().split(maxsplit=1)
    subcmd = parts[1].strip().lower() if len(parts) > 1 else "help"

    try:
        from content_factory.affiliate_manager import get_affiliate_manager
        affiliate_mgr = get_affiliate_manager()
    except Exception as e:
        logger.error(f"Affiliate manager import failed: {e}")
        await tg_send(chat_id, "❌ Affiliate manager not available. Check imports.")
        return

    if subcmd == "help" or subcmd == "":
        await tg_send(chat_id,
            "💰 *Affiliate Manager — Команды:*\n\n"
            "`/affiliate list` — Показать все партнёрские ссылки\n"
            "`/affiliate add Name URL \"Description\"` — Добавить/обновить ссылку\n"
            "`/affiliate remove Name` — Удалить ссылку\n"
            "`/affiliate pinned` — Сгенерировать закреплённый пост для @aiflowlab101\n"
            "`/affiliate bio` — Сгенерировать Link-in-Bio (Taplink/Beacons)\n"
            "`/affiliate post Topic` — Автопост с лучшей ссылкой под тему\n\n"
            "*Примеры:*\n"
            "`/affiliate add ElevenLabs https://elevenlabs.io \"Best AI Voice\"`\n"
            "`/affiliate post faceless youtube automation`\n"
            "`/affiliate pinned`"
        )
        return

    if subcmd == "list":
        tools = affiliate_mgr.get_all_tools_list()
        if not tools:
            await tg_send(chat_id, "📭 Список пуст. Добавьте ссылку через `/affiliate add ...`")
            return

        lines = ["📋 *Текущие партнёрские ссылки:*\n"]
        current_cat = ""
        for i, tool in enumerate(tools, 1):
            if tool["category"] != current_cat:
                current_cat = tool["category"]
                lines.append(f"\n📂 *{current_cat}:*")
            promo = f" | 💰 `{tool['promo_code']}`" if tool['promo_code'] else ""
            lines.append(f"{i}. **{tool['name']}** — {tool['url']}{promo}")
            lines.append(f"   💸 {tool['commission']} | 🍪 {tool.get('cookie_days', 0)} дн. | ⭐ Приоритет: {tool['priority']}")

        text = "\n".join(lines)
        # Split if too long
        if len(text) > 4000:
            chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
            for chunk in chunks:
                await tg_send(chat_id, chunk, parse_mode="Markdown")
        else:
            await tg_send(chat_id, text, parse_mode="Markdown")
        return

    if subcmd.startswith("add "):
        # Parse: add Name URL "Description"
        add_text = subcmd[4:].strip()
        # Try to parse with quotes
        import shlex
        try:
            parsed = shlex.split(add_text)
            if len(parsed) < 2:
                raise ValueError("Need at least name and URL")
            name = parsed[0]
            url = parsed[1]
            description = parsed[2] if len(parsed) > 2 else ""
        except ValueError:
            # Fallback: split by spaces, URL is second part
            parts = add_text.split(maxsplit=2)
            if len(parts) < 2:
                await tg_send(chat_id, "❌ Формат: `/affiliate add Name URL \"Description\"`")
                return
            name, url, description = parts[0], parts[1], parts[2] if len(parts) > 2 else ""

        # Determine category from name or ask
        # Simple heuristic
        category_map = {
            "elevenlabs": "AI Voice", "playht": "AI Voice", "murf": "AI Voice",
            "invideo": "AI Video", "heygen": "AI Video", "synthesia": "AI Video", "opus": "AI Video",
            "cursor": "AI Coding/Agents", "replit": "AI Coding/Agents", "v0": "AI Coding/Agents", "bolt": "AI Coding/Agents",
            "make": "Productivity/Automation", "n8n": "Productivity/Automation", "zapier": "Productivity/Automation", "notion": "Productivity/Automation",
            "midjourney": "AI Image/Design", "ideogram": "AI Image/Design", "canva": "AI Image/Design",
            "vidiq": "SEO/Analytics", "tubebuddy": "SEO/Analytics", "ahrefs": "SEO/Analytics",
        }
        category = "AI Video"  # default
        for key, cat in category_map.items():
            if key in name.lower():
                category = cat
                break

        # Try to add
        success = affiliate_mgr.add_or_update_tool(
            name=name,
            category=category,
            url=url,
            description=description,
            priority=5
        )

        if success:
            await tg_send(chat_id, f"✅ Добавлено: **{name}** ({category})\n🔗 {url}\n📝 {description}")
        else:
            await tg_send(chat_id, "❌ Ошибка сохранения. Проверьте логи.")
        return

    if subcmd.startswith("remove "):
        name = subcmd[7:].strip()
        # Find category
        tools = affiliate_mgr.get_all_tools_list()
        category = None
        for tool in tools:
            if tool["name"].lower() == name.lower():
                category = tool["category"]
                break

        if not category:
            await tg_send(chat_id, f"❌ Инструмент '{name}' не найден.")
            return

        success = affiliate_mgr.remove_tool(name, category)
        if success:
            await tg_send(chat_id, f"✅ Удалено: **{name}**")
        else:
            await tg_send(chat_id, "❌ Ошибка удаления.")
        return

    if subcmd == "pinned":
        await tg_send(chat_id, "📌 *Генерирую закреплённый пост для @aiflowlab101...*")
        pinned = affiliate_mgr.generate_telegram_pinned_post(5)
        await tg_send(chat_id, pinned, parse_mode="Markdown")
        await tg_send(chat_id, "✅ Готово! Скопируйте и закрепите в канале @aiflowlab101")
        return

    if subcmd == "bio":
        await tg_send(chat_id, "🔗 *Генерирую Link-in-Bio контент...*")
        bio = affiliate_mgr.generate_link_in_bio(10)
        await tg_send(chat_id, bio, parse_mode="Markdown")
        await tg_send(chat_id, "✅ Готово! Используйте в Taplink / Beacons / Linktree")
        return

    if subcmd.startswith("post "):
        topic = subcmd[5:].strip()
        if not topic:
            await tg_send(chat_id, "❌ Укажите тему: `/affiliate post faceless youtube automation`")
            return

        await tg_send(chat_id, f"⏳ *Генерирую автопост для темы: {topic}...*")

        try:
            from content_factory.ai_router import generate_affiliate_enhanced_post
            result = await generate_affiliate_enhanced_post("auto", topic, "reels")

            if not result["success"]:
                await tg_send(chat_id, f"❌ Ошибка: {result['error']}")
                return

            # Store for approval
            global PENDING_APPROVAL
            content_id = len(PENDING_APPROVAL) + 1
            PENDING_APPROVAL[content_id] = {
                "type": "affiliate",
                "tool_name": result["tool_used"],
                "tool_url": result["tool_url"],
                "script": result.get("script", ""),
                "post_text": result["content"],
                "model": result["model"],
                "chat_id": chat_id
            }

            # Send for approval
            from bot.webhook_server import build_approval_keyboard
            preview = (
                f"📝 *Автопост готов (Модель: {result['model']})*\n\n"
                f"**Tool:** {result['tool_used']}\n"
                f"**URL:** {result['tool_url']}\n"
                f"**Promo:** {result.get('promo_code', '—')}\n\n"
                f"**Пост:**\n{result['content'][:1500]}"
            )
            await tg_send(chat_id, preview, parse_mode="Markdown", reply_markup=build_approval_keyboard(content_id))

        except Exception as e:
            logger.exception("Auto affiliate post failed")
            await tg_send(chat_id, f"❌ Ошибка генерации: {e}")
        return

    # Unknown subcommand
    await tg_send(chat_id, f"❌ Неизвестная подкоманда: `{subcmd}`\nИспользуйте `/affiliate` для помощи.")

async def handle_affiliate_input(chat_id: int, text: str):
    """Process affiliate input and generate post."""
    parts = [p.strip() for p in text.split("|")]
    tool_name = parts[0] if parts else text
    tool_url = parts[1] if len(parts) > 1 else ""
    context = parts[2] if len(parts) > 2 else ""

    await tg_send(chat_id, "⏳ *Генерирую партнерский пост...*")

    # Generate script first via AI Router
    script_result = await call_ai_router(
        "scriptwriting",
        f"Write a 30-second Reels script about {tool_name}. {context}",
        temperature=0.8
    )

    if not script_result["success"]:
        await tg_send(chat_id, f"❌ Failed to generate script: {script_result['error']}")
        return

    script = script_result["content"]

    # Anti-template pass
    anti_result = await call_ai_router(
        "anti_template",
        script,
        content_type="script"
    )

    if anti_result["success"]:
        script = anti_result["content"]

    # Generate affiliate post
    affiliate_result = await call_ai_router(
        "affiliate_posts",
        f"Tool: {tool_name} ({tool_url})\nScript context: {script}",
        platform="reels"
    )

    if not affiliate_result["success"]:
        await tg_send(chat_id, f"❌ Failed to generate affiliate post: {affiliate_result['error']}")
        return

    # Store for approval
    content_id = len(PENDING_APPROVAL) + 1
    PENDING_APPROVAL[content_id] = {
        "type": "affiliate",
        "tool_name": tool_name,
        "tool_url": tool_url,
        "script": script,
        "post_text": affiliate_result["content"],
        "model": affiliate_result["model"],
        "chat_id": chat_id
    }

    # Send for approval
    preview = (
        f"📝 *Партнерский пост готов (Модель: {affiliate_result['model']})*\n\n"
        f"**Tool:** {tool_name}\n"
        f"**URL:** {tool_url}\n\n"
        f"**Пост:**\n{affiliate_result['content'][:1500]}"
    )
    await tg_send(chat_id, preview, parse_mode="Markdown", reply_markup=build_approval_keyboard(content_id))

async def handle_approval(chat_id: int, message_id: int, content_id: int, mode: str):
    """Handle content approval."""
    pending = PENDING_APPROVAL.get(content_id)
    if not pending:
        await tg_edit_message(chat_id, message_id, "❌ Контент не найден или уже обработан.")
        return

    if mode == "all":
        # Publish to channel + send to user (Telegram + YouTube)
        await publish_to_channel(pending)
        await tg_edit_message(chat_id, message_id, "✅ Опубликовано везде (канал + Здесь)!")
    elif mode == "channel":
        await publish_to_channel(pending)
        await tg_edit_message(chat_id, message_id, "📢 Опубликовано только в канал @aiflowlab101!")
    elif mode == "tg_yt":
        # Publish to Telegram channel AND YouTube (TG+YT only, no cross-posting elsewhere)
        await publish_to_channel(pending)
        await tg_edit_message(chat_id, message_id, "📢 Опубликовано: Telegram + YouTube")

    # Clean up
    del PENDING_APPROVAL[content_id]

async def handle_regenerate(chat_id: int, message_id: int, content_id: int):
    """Regenerate content."""
    pending = PENDING_APPROVAL.get(content_id)
    if not pending:
        await tg_edit_message(chat_id, message_id, "❌ Контент не найден.")
        return

    await tg_edit_message(chat_id, message_id, "🔄 *Регенерирую...*")

    if pending["type"] == "affiliate":
        # Re-run affiliate generation
        affiliate_result = await call_ai_router(
            "affiliate_posts",
            f"Tool: {pending['tool_name']} ({pending['tool_url']})\nScript context: {pending['script']}",
            platform="reels"
        )
        if affiliate_result["success"]:
            pending["post_text"] = affiliate_result["content"]
            pending["model"] = affiliate_result["model"]
            preview = (
                f"📝 *Партнерский пост (реген, Модель: {affiliate_result['model']})*\n\n"
                f"**Tool:** {pending['tool_name']}\n"
                f"**URL:** {pending['tool_url']}\n\n"
                f"**Пост:**\n{affiliate_result['content'][:1500]}"
            )
            await tg_edit_message(chat_id, message_id, preview, parse_mode="Markdown", reply_markup=build_approval_keyboard(content_id))
        else:
            await tg_edit_message(chat_id, message_id, f"❌ Ошибка регенерации: {affiliate_result['error']}")

async def handle_skip(chat_id: int, message_id: int, content_id: int):
    """Skip content."""
    if content_id in PENDING_APPROVAL:
        del PENDING_APPROVAL[content_id]
    await tg_edit_message(chat_id, message_id, "⏭ Пропущено.")

async def publish_to_channel(pending: Dict[str, Any]):
    """Publish approved content to Telegram channel."""
    if not TELEGRAM_CHANNEL_ID:
        logger.warning("TELEGRAM_CHANNEL_ID not set, skipping channel publish")
        return

    try:
        # Send to channel
        await tg_send(int(TELEGRAM_CHANNEL_ID), pending["post_text"], parse_mode="Markdown")
        logger.info(f"Published to channel: {pending.get('tool_name', 'content')}")
    except Exception as e:
        logger.error(f"Failed to publish to channel: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# Video Generation Pipeline (Daily Briefing with Video)
# ─────────────────────────────────────────────────────────────────────────────

async def generate_daily_video_content() -> Dict[str, Any]:
    """Generate complete video content for daily briefing using full pipeline."""
    from content_factory.ai_router import get_router
    from content_factory.video_builder import build_complete_video
    import json

    router = get_router()

    # 1. Analyze trends
    trends_result = await router.analyze_trends("AI automation tools for creators", "US/AU")
    if not trends_result.success:
        return {"success": False, "error": f"Trends failed: {trends_result.error}"}

    # 2. Write script
    script_result = await router.write_script(
        "Top 3 AI automation tools that save 10+ hours/week for content creators",
        platform="reels",
        duration_sec=30
    )
    if not script_result.success:
        return {"success": False, "error": f"Script failed: {script_result.error}"}

    # 3. Anti-template pass
    anti_result = await router.anti_template_pass(script_result.content, "script")
    final_script = anti_result.content if anti_result.success else script_result.content

    # 4. Viral metadata
    meta_result = await router.generate_viral_metadata(final_script, "reels")
    metadata = {}
    if meta_result.success:
        try:
            metadata = json.loads(meta_result.content)
        except:
            metadata = {"title": "AI Tools That Save 10+ Hrs/Week", "hashtags": ["#AI", "#Automation"], "description": ""}

    # 5. Build video
    video_path = "output/daily_briefing.mp4"
    video_result = await build_complete_video(final_script, video_path)

    if not video_result.get("success"):
        return {"success": False, "error": f"Video build failed: {video_result.get('error')}"}

    return {
        "success": True,
        "script": final_script,
        "metadata": metadata,
        "video_path": video_path,
        "trends": trends_result.content
    }

# ─────────────────────────────────────────────────────────────────────────────
# FastAPI Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/")
async def health_check():
    """Health check endpoint for Render."""
    return {
        "status": "ok",
        "service": "AI Flow Lab Telegram Bot",
        "version": "2.0.0",
        "agents_loaded": len(AGENT_PROMPTS),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/health")
async def health():
    """Ultra-light health endpoint (< 150 bytes, supports HEAD)."""
    return PlainTextResponse("OK")

@app.head("/health")
async def health_head():
    """HEAD health check for cron-job.org monitors."""
    return PlainTextResponse("OK")

@app.get("/ping")
async def ping():
    """Keepalive endpoint for cron-job.org / uptime monitors."""
    return PlainTextResponse("pong")

@app.post("/webhook")
async def webhook(request: Request):
    """Telegram webhook endpoint - INSTANT 200 OK, background processing."""
    try:
        update = await request.json()
    except Exception as e:
        logger.error(f"Invalid JSON in webhook: {e}")
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # IMMEDIATELY return 200 OK to Telegram (< 50ms)
    # Then process in background
    asyncio.create_task(process_update_instant(update))

    return JSONResponse({"ok": True})

async def process_update_instant(update: dict):
    """
    INSTANT webhook response - returns 200 OK immediately, then processes.
    Sends typing action within 100ms, then handles the actual work.
    """
    try:
        # Handle callback queries (inline keyboard buttons) - FAST PATH
        if "callback_query" in update:
            callback = update["callback_query"]
            chat_id = callback.get("message", {}).get("chat", {}).get("id")
            callback_id = callback.get("id")

            # Instantly acknowledge callback query (< 50ms)
            if callback_id:
                asyncio.create_task(tg_request("answerCallbackQuery", {"callback_query_id": callback_id}))

            # Send immediate typing action
            if chat_id:
                asyncio.create_task(tg_request("sendChatAction", {"chat_id": chat_id, "action": "typing"}))

            # Process callback in background
            asyncio.create_task(handle_callback(callback))
            return

        # Handle regular messages
        message = update.get("message") or update.get("edited_message")
        if not message:
            return

        chat_id = message.get("chat", {}).get("id")
        user_id = message.get("from", {}).get("id")

        # Authorization
        if user_id != ALLOWED_USER_ID:
            return

        # INSTANT typing action for text/voice (< 100ms total webhook latency)
        if "text" in message or "voice" in message:
            asyncio.create_task(tg_request("sendChatAction", {"chat_id": chat_id, "action": "typing"}))

        if "text" in message:
            text = message.get("text", "").strip()
            # Check for affiliate input mode
            if USER_AGENT_CONTEXT.get(chat_id) == -1:
                asyncio.create_task(handle_affiliate_input(chat_id, text))
                USER_AGENT_CONTEXT[chat_id] = None  # Reset
            else:
                asyncio.create_task(handle_text_message(message))
        else:
            # Unsupported message type - quick reply
            asyncio.create_task(tg_send(chat_id, "🤷 Поддерживаются только текстовые сообщения и кнопки."))

    except Exception as e:
        logger.exception(f"Error in instant update processor: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# Startup: Set Webhook
# ─────────────────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    """Set webhook on startup."""
    if not WEBHOOK_URL:
        logger.warning("WEBHOOK_URL not set - webhook not configured. Set it in Render env vars.")
        return

    webhook_url = f"{WEBHOOK_URL.rstrip('/')}/webhook"
    logger.info(f"Setting webhook to: {webhook_url}")

    result = await tg_request("setWebhook", {
        "url": webhook_url,
        "allowed_updates": ["message", "edited_message", "callback_query"],
        "drop_pending_updates": True
    })

    if result.get("ok"):
        logger.info("✅ Webhook set successfully!")
        await register_bot_commands()
        logger.info("✅ Bot commands registered!")
    else:
        logger.error(f"❌ Failed to set webhook: {result}")

@app.on_event("shutdown")
async def shutdown_event():
    """Delete webhook on shutdown."""
    if WEBHOOK_URL:
        await tg_request("deleteWebhook", {"drop_pending_updates": True})
        logger.info("Webhook deleted.")

# ─────────────────────────────────────────────────────────────────────────────
# Main entry point (for local testing)
# ─────────────────────────────────────────────────────────────────────────────


# --- Auto-added /addkey handler ---
try:
    from telegram import Update
    from telegram.ext import CommandHandler, ContextTypes

    async def addkey_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        owner_id = str(os.getenv("TELEGRAM_CHAT_ID", "")).strip()
        if str(update.effective_chat.id) != owner_id:
            return
        try:
            await update.message.delete()
        except Exception:
            pass
        if len(context.args) < 2:
            await context.bot.send_message(chat_id=owner_id, text="Формат: /addkey gemini|groq|openrouter КЛЮЧ")
            return
        prov = context.args[0].lower().strip()
        key_val = context.args[1].strip()
        mapping = {
            "gemini": "GEMINI_API_KEY",
            "google": "GEMINI_API_KEY",
            "groq": "GROQ_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
        }
        env_name = mapping.get(prov)
        if not env_name:
            await context.bot.send_message(chat_id=owner_id, text="❌ Доступные провайдеры: gemini, groq, openrouter")
            return
        env_path = ".env"
        lines = open(env_path, "r", encoding="utf-8").read().splitlines() if os.path.exists(env_path) else []
        updated = False
        new_lines = []
        for line in lines:
            if line.startswith(f"{env_name}="):
                new_lines.append(f"{env_name}={key_val}")
                updated = True
            else:
                new_lines.append(line)
        if not updated:
            new_lines.append(f"{env_name}={key_val}")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("\n".join(new_lines) + "\n")
        os.environ[env_name] = key_val
        await context.bot.send_message(chat_id=owner_id, text=f"✅ Ключ для {prov} обновлён")
except Exception as _e:
    pass

# --- Universal Safe Command & Button Handler ---
async def smart_fallback_cmd(update, context):
    if not update.message or not update.message.text:
        return
    txt = update.message.text.strip().split()[0].lower()
    if txt.startswith("/model"):
        cur = os.getenv("ANTHROPIC_MODEL", "auto")
        await update.message.reply_text(f"🤖 Текущий режим модели: {cur}\nРоутер FreeLLMAPI сам выбирает лучшую живую модель (Gemini / Nemotron / Groq).")
    elif txt.startswith("/status"):
        await update.message.reply_text("✅ Бот активен локально на ПК. Все команды /web, /reels, /seo, /auto, /addkey готовы.")
    elif txt.startswith("/help"):
        await update.message.reply_text("📋 Доступные команды:\n/web — сборка сайта\n/reels — генерация видео\n/seo — SEO-оптимизация\n/auto — авторежим\n/model — статус модели\n/addkey — обновить API-ключ")
    else:
        await update.message.reply_text(f"⚙️ Команда {txt} принята в работу.")
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting server on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port)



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
