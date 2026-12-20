import os
import json
import glob
import urllib.request
import urllib.parse

BASE_DIR = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
ENV_PATH = os.path.join(BASE_DIR, ".env")
MATRIX_PATH = os.path.join(BASE_DIR, "content_matrix_12.json")
READY_DIR = os.path.join(BASE_DIR, "ready_to_post")
HISTORY_PATH = os.path.join(BASE_DIR, "published_history.json")
MD_OUT_PATH = os.path.join(READY_DIR, "POSTS_ALL_PLATFORMS.md")

def load_env():
    env = {}
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env

def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def generate_cheatsheet(matrix):
    os.makedirs(READY_DIR, exist_ok=True)
    items = matrix if isinstance(matrix, list) else matrix.get("videos", matrix.get("items", []))
    lines = ["# Готовые тексты для публикации Reels / Shorts / TikTok / Telegram\n"]
    for idx, item in enumerate(items[:6], 1):
        title = item.get("title") or item.get("drink") or f"Ролик {idx}"
        ig = item.get("instagram") or item.get("ig_caption") or ""
        tt = item.get("tiktok") or item.get("tiktok_caption") or ""
        yt = item.get("youtube") or item.get("yt_title") or ""
        tg = item.get("telegram") or item.get("tg_post") or ""
        lines.append(f"## {idx}. {title}\n")
        lines.append(f"**Instagram Reels:**\n{ig}\n")
        lines.append(f"**TikTok:**\n{tt}\n")
        lines.append(f"**YouTube Shorts:**\n{yt}\n")
        lines.append(f"**Telegram:**\n{tg}\n")
        lines.append("---\n")
    with open(MD_OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Шпаргалка сохранена: {MD_OUT_PATH}")

def send_telegram_message(token, chat_id, text):
    url = f"https://telegram.org{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text[:4000]}).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")

def send_telegram_video(token, chat_id, video_path, caption):
    import subprocess
    cmd = [
        "curl.exe", "-s", "-X", "POST",
        f"https://telegram.org{token}/sendVideo",
        "-F", f"chat_id={chat_id}",
        "-F", f"video=@{video_path}",
        "-F", f"caption={caption[:1000]}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout

def publish_next():
    env = load_env()
    token = env.get("TELEGRAM_BOT_TOKEN") or env.get("BOT_TOKEN")
    chat_id = env.get("TELEGRAM_CHAT_ID") or "1646307627"
    matrix = load_json(MATRIX_PATH, [])
    generate_cheatsheet(matrix)

    videos = sorted(glob.glob(os.path.join(READY_DIR, "*.mp4")))
    if not videos:
        print("В папке ready_to_post нет MP4 файлов.")
        return

    history = load_json(HISTORY_PATH, {"published": []})
    published_files = set(history.get("published", []))

    next_video = None
    next_idx = 0
    for i, v in enumerate(videos):
        name = os.path.basename(v)
        if name not in published_files:
            next_video = v
            next_idx = i
            break

    if not next_video:
        print("Все видео из ready_to_post уже отправлены. Очистите published_history.json для нового круга.")
        return

    items = matrix if isinstance(matrix, list) else matrix.get("videos", matrix.get("items", []))
    item = items[next_idx] if next_idx < len(items) else {}
    title = item.get("title") or item.get("drink") or os.path.basename(next_video)
    ig = item.get("instagram") or item.get("ig_caption") or "Свежий кофе в Баку: https://github.io"
    tt = item.get("tiktok") or item.get("tiktok_caption") or ig
    yt = item.get("youtube") or item.get("yt_title") or title
    tg = item.get("telegram") or item.get("tg_post") or ig

    if token:
        print(f"Отправляю в Telegram ролик: {os.path.basename(next_video)}...")
        send_telegram_video(token, chat_id, next_video, f"Новый ролик готов: {title}")
        full_text = (
            f"ТЕКСТЫ ДЛЯ ПУБЛИКАЦИИ ({title})\n\n"
            f"1. INSTAGRAM REELS:\n{ig}\n\n"
            f"2. TIKTOK:\n{tt}\n\n"
            f"3. YOUTUBE SHORTS:\n{yt}\n\n"
            f"4. TELEGRAM:\n{tg}"
        )
        send_telegram_message(token, chat_id, full_text)
        history["published"].append(os.path.basename(next_video))
        save_json(HISTORY_PATH, history)
        print("Успешно отправлено в Telegram и записано в published_history.json!")
    else:
        print("TELEGRAM_BOT_TOKEN не найден в .env, создана только шпаргалка POSTS_ALL_PLATFORMS.md")

if __name__ == "__main__":
    publish_next()
