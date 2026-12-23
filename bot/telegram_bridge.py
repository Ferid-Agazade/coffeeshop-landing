"""
Telegram Bridge Bot for Claude Code
Allows controlling Claude Code from Telegram with text and voice messages.
Uses only standard library + requests (no aiogram, python-telegram-bot, pydantic).
"""

import asyncio
import json
import logging
import os
import re
import subprocess
import tempfile
import shutil
import time
from pathlib import Path
from urllib.parse import urlencode

import requests

# Load environment variables from bot/.env if present
def load_env():
    # Check bot/.env first (where it actually lives)
    env_path = Path(str(__file__)).parent / ".env"
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip())
    # Also check root .env as fallback
    env_path = Path(str(__file__)).parent.parent / ".env"
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip())

load_env()

# --- Register bot commands with Telegram API (sets Menu button) ---
def register_bot_commands():
    """Set the bot command list visible in Telegram's Menu button."""
    commands = [
        {"command": "start", "description": "Запустить бота"},
        {"command": "morning", "description": "Утренний брифинг"},
        {"command": "agents", "description": "Список 12 агентов"},
        {"command": "web", "description": "Web-агент"},
        {"command": "reels", "description": "Агент Reels/соцсети"},
        {"command": "seo", "description": "SEO-аналитика"},
        {"command": "auto", "description": "Автономный swarm"},
        {"command": "next_post", "description": "Следующий пост из матрицы"},
    ]
    api_request("setMyCommands", {"commands": commands})

BOT_TOKEN = os.getenv("BOT_TOKEN")
ALLOWED_USER_ID = int(os.getenv("ALLOWED_USER_ID", "1646307627"))
PROJECT_ROOT = Path(str(os.getenv("PROJECT_ROOT", "."))).resolve()

# Ensure project root is in Python path for imports from scripts/
import sys
sys.path.insert(0, str(PROJECT_ROOT))

# Safe import of bot_commands_upgrade.reply function
try:
    from scripts.bot_commands_upgrade import reply as bot_commands_reply
except ImportError:
    bot_commands_reply = None
    # logger not yet defined; just skip warning here

# --- Load agent system prompts from agents/ (docstring of each agent file) ---
AGENTS_DIR = PROJECT_ROOT / "agents"
AGENT_NAMES = [
    "📊 Analytics", "🐙 GitHub", "🧠 Memory", "🌅 Morning",
    "🚀 Push", "📝 Report", "🔬 Research", "📱 Social",
    "🤖 Swarm", "📈 Trend", "🎬 Video", "🌐 Web",
]
AGENT_PROMPTS = {}
# Real file names: <name>_agent.py (index 1..12 matches AGENT_NAMES order)
AGENT_FILES = [
    "analytics_agent.py", "github_agent.py", "memory_agent.py", "morning_agent.py",
    "push_agent.py", "report_agent.py", "research_agent.py", "social_agent.py",
    "swarm_agent.py", "trend_agent.py", "video_agent.py", "web_agent.py",
]
if AGENTS_DIR.is_dir():
    for i, fname in enumerate(AGENT_FILES, 1):
        agent_file = AGENTS_DIR / fname
        if not agent_file.exists():
            continue
        try:
            src = agent_file.read_text(encoding="utf-8")
            m = re.search(r'(?:^|\n)\s*"""(.*?)"""', src, re.DOTALL)
            AGENT_PROMPTS[i] = m.group(1).strip() if m and m.group(1).strip() else f"Agent {i} ({fname}) from agents/ folder"
        except Exception:
            AGENT_PROMPTS[i] = f"Agent {i} ({fname}) from agents/ folder"


# Resolve claude command - use shutil.which on Windows to find claude.cmd in PATH
_claude_path = shutil.which("claude")
if _claude_path:
    CLAUDE_CMD = _claude_path
else:
    CLAUDE_CMD = os.getenv("CLAUDE_CMD", "claude")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Check ffmpeg availability
FFMPEG_PATH = shutil.which("ffmpeg")
if not FFMPEG_PATH:
    logger.warning("ffmpeg not found in PATH. Voice messages will not work.")

# Telegram API base URL
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


def groq_reply(prompt: str) -> str:
    """Call Groq API via claude -p using agent prompt."""
    try:
        result = subprocess.run(
            [CLAUDE_CMD, "-p", prompt, "--dangerously-skip-permissions"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode != 0:
            return f"❌ *Ошибка агента:*\n```\n{result.stderr.strip()}\n```"
        output = result.stdout.strip()
        if not output:
            return "✅ Агент выполнен, вывод пуст."
        if len(output) > 4000:
            output = output[:4000] + "\n\n... *(обрезано)*"
        return f"✅ *Результат агента:*\n```\n{output}\n```"
    except subprocess.TimeoutExpired:
        return "❌ *Таймаут выполнения агента (60с)*"
    except FileNotFoundError:
        return "❌ *Ошибка: команда `claude` не найдена.*"
    except Exception as e:
        return f"❌ *Ошибка:* {str(e)}"


def is_allowed_user(user_id: int) -> bool:
    """Check if user is allowed to use the bot."""
    return user_id == ALLOWED_USER_ID


def api_request(method: str, params: dict = None, files: dict = None, timeout: int = 30) -> dict:
    """Make a request to Telegram Bot API."""
    url = f"{API_URL}/{method}"
    try:
        if files:
            response = requests.post(url, data=params, files=files, timeout=timeout)
        else:
            response = requests.post(url, json=params, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        if not result.get("ok"):
            logger.error(f"Telegram API error: {result.get('description')}")
        return result
    except requests.RequestException as e:
        logger.error(f"Request failed for {method}: {e}")
        return {"ok": False, "error": str(e)}


def send_message(chat_id: int, text: str, parse_mode: str = "Markdown", reply_markup: str = None) -> dict:
    """Send a text message with fallback on parse_mode failure."""
    params = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode
    }
    if reply_markup:
        params["reply_markup"] = json.loads(reply_markup)
    result = api_request("sendMessage", params)
    # Fallback: if parse_mode fails (e.g., bad markdown), retry without it
    if parse_mode and not result.get("ok"):
        logger.warning(f"Telegram sendMessage failed with parse_mode={parse_mode}, retrying without...")
        params.pop("parse_mode", None)
        result = api_request("sendMessage", params)
    return result


def edit_message_text(chat_id: int, message_id: int, text: str, parse_mode: str = "Markdown") -> dict:
    """Edit a message text."""
    return api_request("editMessageText", {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": parse_mode
    })


def send_chat_action(chat_id: int, action: str = "typing") -> dict:
    """Send chat action."""
    return api_request("sendChatAction", {
        "chat_id": chat_id,
        "action": action
    })


def get_file(file_id: str) -> dict:
    """Get file info from Telegram."""
    return api_request("getFile", {"file_id": file_id})


def download_file(file_path: str, dest_path: Path) -> bool:
    """Download a file from Telegram servers."""
    url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
    try:
        response = requests.get(url, stream=True, timeout=60)
        response.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except requests.RequestException as e:
        logger.error(f"Failed to download file: {e}")
        return False


async def run_claude(prompt: str) -> str:
    """Run Claude Code with the given prompt and return the output."""
    try:
        # Prepare command
        # On Windows, use shell=True to find claude.cmd in PATH;
        # on Unix, use create_subprocess_exec directly
        if os.name == "nt":
            # Windows: use shell=True so cmd.exe finds claude.cmd
            cmd = f"{CLAUDE_CMD} -p {prompt} --dangerously-skip-permissions"
            shell_mode = True
        else:
            cmd = [
                CLAUDE_CMD,
                "-p", prompt,
                "--dangerously-skip-permissions"
            ]
            shell_mode = False

        logger.info(f"Running Claude: {' '.join(cmd[:2]) if isinstance(cmd, list) else cmd} --dangerously-skip-permissions")

        # Run in project root directory
        if os.name == "nt":
            process = await asyncio.create_subprocess_shell(
                cmd,
                cwd=str(PROJECT_ROOT),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
        else:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=PROJECT_ROOT,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            error_msg = stderr.decode().strip() if stderr else "Unknown error"
            logger.error(f"Claude failed with code {process.returncode}: {error_msg}")
            return f"❌ *Ошибка Claude (код {process.returncode}):*\n```\n{error_msg}\n```"

        output = stdout.decode().strip()
        if not output:
            return "✅ *Claude выполнен успешно, но вывод пуст.*"

        # Limit message length for Telegram (4096 chars)
        if len(output) > 4000:
            output = output[:4000] + "\n\n... *(вывод обрезан)*"

        return f"✅ *Результат:*\n```\n{output}\n```"

    except FileNotFoundError:
        return "❌ *Ошибка: команда `claude` не найдена.* Убедитесь, что Claude Code установлен и в PATH."
    except Exception as e:
        logger.exception("Error running Claude")
        return f"❌ *Неожиданная ошибка:*\n```\n{str(e)}\n```"


async def transcribe_voice(voice_file_path: Path) -> str:
    """Transcribe voice message using faster-whisper."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return "❌ *Ошибка: faster-whisper не установлен.* Установите: `pip install faster-whisper`"

    if not FFMPEG_PATH:
        return "❌ *Ошибка: ffmpeg не установлен.* Нужен для конвертации аудио."

    try:
        # Convert ogg to wav using ffmpeg
        wav_path = voice_file_path.with_suffix(".wav")
        cmd = [
            FFMPEG_PATH, "-y", "-i", str(voice_file_path),
            "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
            str(wav_path)
        ]
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()

        if not wav_path.exists():
            return "❌ *Ошибка конвертации аудио.*"

        # Load whisper model (using tiny for speed, can change to base/small/medium/large)
        model = WhisperModel("tiny", device="cpu", compute_type="int8")

        # Transcribe
        segments, info = model.transcribe(str(wav_path), language="ru")
        text = " ".join([seg.text for seg in segments]).strip()

        # Clean up
        wav_path.unlink(missing_ok=True)

        if not text:
            return "🔇 *Речь не распознана.*"

        return text

    except Exception as e:
        logger.exception("Error transcribing voice")
        return f"❌ *Ошибка распознавания:* {str(e)}"


async def handle_text_message(message: dict):
    """Handle incoming text message."""
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message.get("text", "").strip()

    if not is_allowed_user(user_id):
        logger.warning(f"Unauthorized access attempt from {user_id}")
        return

    if not text:
        return

    # Handle commands
    if text.startswith("/"):
        await handle_command(chat_id, user_id, text)
        return

    # Show typing action
    send_chat_action(chat_id, "typing")

    # Send confirmation
    status_result = send_message(chat_id, f"⏳ *Выполняю:* `{text[:100]}{'...' if len(text) > 100 else ''}`")
    status_msg_id = status_result.get("result", {}).get("message_id")

    # Run Claude
    result = await run_claude(text)

    # Update message with result
    if status_msg_id:
        edit_result = edit_message_text(chat_id, status_msg_id, result)
        if not edit_result.get("ok"):
            # If edit fails (e.g., message too long), send new
            send_message(chat_id, result)
    else:
        send_message(chat_id, result)


async def handle_command(chat_id: int, user_id: int, text: str):
    """Handle bot commands."""
    if text == "/start":
        register_bot_commands()
        send_agent_menu(chat_id)
    elif text == "/help":
        send_message(chat_id,
            "*Доступные команды:*\n"
            "/start — Приветствие\n"
            "/help — Эта справка\n"
            "/pwd — Текущая директория\n"
            "/ls — Список файлов\n\n"
            "*Просто напишите текст или отправьте голосовое.*"
        )
    elif text == "/pwd":
        send_message(chat_id, f"📁 `{PROJECT_ROOT}`")
    elif text == "/ls":
        try:
            files = list(PROJECT_ROOT.iterdir())
            files.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
            lines = []
            for f in files[:50]:
                prefix = "📁" if f.is_dir() else "📄"
                lines.append(f"{prefix} `{f.name}`")
            if len(files) > 50:
                lines.append(f"... и ещё {len(files) - 50} файлов")
            send_message(chat_id, "\n".join(lines) or "Папка пуста")
        except Exception as e:
            send_message(chat_id, f"❌ Ошибка: {e}")
    elif text == "/morning":
        send_message(chat_id, "🌅 *Утренний брифинг запущен...*")
    elif text == "/agents":
        send_agent_menu(chat_id)
    elif text == "/web":
        agent_prompt = route_command("/web")
        if agent_prompt:
            reply = groq_reply(agent_prompt)
            send_message(chat_id, reply)
    elif text == "/reels":
        agent_prompt = route_command("/reels")
        if agent_prompt:
            reply = groq_reply(agent_prompt)
            send_message(chat_id, reply)
    elif text == "/seo":
        agent_prompt = route_command("/seo")
        if agent_prompt:
            reply = groq_reply(agent_prompt)
            send_message(chat_id, reply)
    elif text == "/auto":
        agent_prompt = route_command("/auto")
        if agent_prompt:
            reply = groq_reply(agent_prompt)
            send_message(chat_id, reply)
    elif text == "/next_post":
        send_message(chat_id, "📋 *Получение следующего поста из контент-матрицы...*")
        # Simple round-robin: pick the first unposted video, or rotate
        # For now, pick id=1 and mark it as used
        with open("content_matrix_12.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Find first video with status not 'posted'
        selected = None
        for item in data:
            if not item.get('status') == 'posted':
                selected = item
                break
        if not selected:
            selected = data[0]  # fallback to first
            # Mark all as not posted
            for item in data:
                item['status'] = 'not_posted'
        # Mark as posted
        selected['status'] = 'posted'
        with open('content_matrix_12.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # Format the post for Telegram
        text = f"🎬 *Следующее видео*\n\n"
        text += f"*Напиток:* {selected['drink_name']}\n"
        text += f"*Цена:* {selected['price']} AZN\n"
        text += f"*Описание:* {selected['scenario_ru']}\n\n"
        text += f"*Instagram:* {selected['ig_caption']}\n"
        text += f"*TikTok:* {selected['tiktok_title']}\n"
        text += f"*YouTube:* {selected['youtube_title']}\n\n"
        text += f"*Ссылка:* {selected['youtube_description']}"

        # Save current state
        with open('content_matrix_12.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        send_message(chat_id, text)
    else:
        send_message(chat_id, "🤷 Неизвестная команда. Используйте /help для справки.")


async def handle_voice_message(message: dict):
    """Handle incoming voice message."""
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    voice = message.get("voice", {})

    if not is_allowed_user(user_id):
        logger.warning(f"Unauthorized voice from {user_id}")
        return

    if not FFMPEG_PATH:
        send_message(chat_id, "❌ *ffmpeg не установлен.* Голосовые сообщения не работают.")
        return

    file_id = voice.get("file_id")
    duration = voice.get("duration", 0)
    logger.info(f"Received voice: {file_id}, duration: {duration}s")

    # Show typing action
    send_chat_action(chat_id, "typing")
    status_result = send_message(chat_id, "📥 *Скачиваю голосовое сообщение...*")
    status_msg_id = status_result.get("result", {}).get("message_id")

    try:
        # Get file info
        file_info = get_file(file_id)
        if not file_info.get("ok"):
            if status_msg_id:
                edit_message_text(chat_id, status_msg_id, "❌ *Не удалось получить информацию о файле.*")
            else:
                send_message(chat_id, "❌ *Не удалось получить информацию о файле.*")
            return

        file_path = file_info["result"]["file_path"]

        # Create temp file
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
            tmp_path = Path(str(tmp.name))

        # Download file
        if not download_file(file_path, tmp_path):
            if status_msg_id:
                edit_message_text(chat_id, status_msg_id, "❌ *Ошибка скачивания файла.*")
            else:
                send_message(chat_id, "❌ *Ошибка скачивания файла.*")
            return

        if status_msg_id:
            edit_message_text(chat_id, status_msg_id, "🔄 *Распознаю речь...*")

        # Transcribe
        text = await transcribe_voice(tmp_path)

        # Clean up ogg
        tmp_path.unlink(missing_ok=True)

        if text.startswith("❌") or text.startswith("🔇"):
            if status_msg_id:
                edit_message_text(chat_id, status_msg_id, text)
            else:
                send_message(chat_id, text)
            return

        # Show recognized text
        if status_msg_id:
            edit_message_text(chat_id, status_msg_id, f"🎤 *Распознано:*\n```\n{text}\n```\n\n⏳ *Отправляю в Claude...*")

        # Run Claude
        result = await run_claude(text)

        # Send result
        send_message(chat_id, result)

    except Exception as e:
        logger.exception("Error handling voice")
        send_message(chat_id, f"❌ *Ошибка:* {str(e)}")


async def process_update(update: dict):
    """Process a single update from Telegram."""
    message = update.get("message") or update.get("edited_message")
    if not message:
        return

    if "text" in message:
        await handle_text_message(message)
    elif "voice" in message:
        await handle_voice_message(message)
    else:
        chat_id = message["chat"]["id"]
        user_id = message["from"]["id"]
        if is_allowed_user(user_id):
            send_message(chat_id, "🤷 Поддерживаются только текст и голосовые сообщения.")


# --- Agent menu functions ---
def build_agent_keyboard():
    """Build InlineKeyboardMarkup with 12 agents in 2 columns."""
    keyboard = []
    row = []
    for i, name in enumerate(AGENT_NAMES, 1):
        row.append({"text": name, "callback_data": f"agent_{i}"})
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    return {"inline_keyboard": keyboard}

def send_agent_menu(chat_id):
    """Send agent list with inline keyboard."""
    text = "🤖 *Доступные агенты:*\nВыберите агента кнопкой ниже или введите /agent1.../agent12"
    send_message(chat_id, text, reply_markup=json.dumps(build_agent_keyboard()))

async def handle_agent_command(chat_id: int, idx: int):
    """Run an agent by index."""
    prompt = AGENT_PROMPTS.get(idx)
    if not prompt:
        send_message(chat_id, f"❌ Агент {idx} не загружен.")
        return
    send_message(chat_id, f"🤖 *Агент {idx} ({AGENT_NAMES[idx-1]}):*\nЗапускаю...")
    reply = groq_reply(prompt)
    send_message(chat_id, reply)


async def handle_callback(callback):
    """Handle callback query from inline keyboard."""
    data = callback.get("data", "")
    chat_id = callback.get("message", {}).get("chat", {}).get("id")
    if not chat_id:
        return
    if data.startswith("agent_"):
        try:
            idx = int(data.split("_")[1])
            if 1 <= idx <= 12:
                await handle_agent_command(chat_id, idx)
        except (ValueError, IndexError):
            send_message(chat_id, "❌ Неверный выбор агента.")

def route_command(text):
    """Route special commands to agent indices."""
    cmd = text.strip().lower()
    mapping = {
        "/web": 12,      # web_agent
        "/reels": 8,     # social_agent (Reels)
        "/seo": 1,       # analytics_agent
        "/auto": 9,      # swarm_agent
    }
    return mapping.get(cmd)


async def main():
    """Main entry point - long polling."""
    logger.info("Starting Telegram Bridge Bot...")
    logger.info(f"Allowed user: {ALLOWED_USER_ID}")
    logger.info(f"Project root: {PROJECT_ROOT}")
    logger.info(f"Claude command: {CLAUDE_CMD}")

    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not set in environment!")
        return

    # Register bot commands (sets Menu button)
    register_bot_commands()

    offset = 0
    logger.info("Bot started, polling for updates...")

    while True:
        try:
            # Get updates with long polling (include callback queries for inline keyboard)
            result = api_request("getUpdates", {
                "offset": offset,
                "timeout": 30,
                "allowed_updates": ["message", "edited_message", "callback_query"]
            })

            if not result.get("ok"):
                logger.error(f"getUpdates failed: {result}")
                await asyncio.sleep(5)
                continue

            updates = result.get("result", [])
            for update in updates:
                update_id = update["update_id"]
                if update_id >= offset:
                    offset = update_id + 1
                if "callback_query" in update:
                    handle_callback(update["callback_query"])
                await process_update(update)

        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
            break
        except Exception as e:
            logger.exception("Error in main loop")
            await asyncio.sleep(5)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.exception("Fatal error")


