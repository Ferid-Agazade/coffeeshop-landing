import os
import json
import re
import sys
import time
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path

# Константы путей
ROOT = Path(__file__).resolve().parent.parent
GENERATED_DIR = ROOT / "ready_to_post" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

# OpenAI-совместимый шлюз
GATEWAY_URL = "http://127.0.0.1:8089/v1"
NOTIFY_SCRIPT = ROOT / "scripts" / "notify_telegram.py"

# Анти-ИИ фильтр (правило 80/20)
DASH_RX = re.compile(r"—|&mdash;|&#8212;|&#x2014;|(?<=\s)–(?=\s)")
STAMPS = [
    "не просто", "уникальный", "бесшовный", "погрузитесь", "откройте для себя",
    "идеальное решение", "инновационный", "передовой", "безупречный",
    "команда профессионалов", "широкий спектр", "на высшем уровне",
    "not just", "seamless", "elevate", "unlock", "nestled", "cutting-edge"
]

def clean_anti_ai(text: str) -> str:
    """Удаляет ИИ-штампы и длинные тире."""
    # Удаляем длинные тире
    text = DASH_RX.sub(", ", text)
    # Удаляем тройные прилагательные (упрощенно)
    text = re.sub(r"\b[а-яё]{4,}ый, [а-яё]{4,}ый, [а-яё]{4,}ый\b", lambda m: m.group(0).split(",")[0], text, flags=re.I)
    # Заменяем "не просто X, а Y"
    text = re.sub(r"\bне\s+просто\s+([^,]+),\s+а\s+([^.]+)", r"\1 и \2", text, flags=re.I)
    return text

def notify_tg(text: str):
    """Отправка в Telegram через существующий скрипт."""
    if NOTIFY_SCRIPT.exists():
        try:
            subprocess.run([sys.executable, str(NOTIFY_SCRIPT), text], check=False)
        except:
            pass

def call_ai(prompt: str, system: str = "Вы — опытный копирайтер из Баку. Пишете кратко, живо, без клише."):
    """Вызов локального AI с ретраями и фолбэком."""
    headers = {"Content-Type": "application/json"}
    data = {
        "model": "gpt-4o", # Или любой доступный через прокси
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1000
    }

    for attempt in range(3):
        try:
            req = urllib.request.Request(f"{GATEWAY_URL}/chat/completions",
                                       data=json.dumps(data).encode(),
                                       headers=headers)
            with urllib.request.urlopen(req, timeout=60) as resp:
                res = json.loads(resp.read().decode())
                content = res["choices"][0]["message"]["content"]
                return clean_anti_ai(content)
        except Exception as e:
            if attempt < 2:
                time.sleep(2)
                continue
            return None

def generate_whatsapp(niche: str, lang: str):
    prompt = f"Напиши 3 варианта короткого сообщения в WhatsApp для ниши '{niche}' в Баку. Язык: {lang}. Упомяни цены в AZN (30/60/90). Без длинных тире и воды."
    res = call_ai(prompt)
    if not res:
        res = "Ошибка генерации. Проверьте прокси 8089."
    return res

def generate_reels(niche: str):
    prompt = f"Напиши сценарий для Reels/TikTok для ниши '{niche}' в Баку. Кратко, динамично. + 3 промпта для генерации видео/фото."
    return call_ai(prompt)

def generate_site_copy(niche: str):
    prompt = f"Напиши блоки для сайта (H1, оффер, прайс 30/60/90 AZN, FAQ) для ниши '{niche}' в Баку."
    return call_ai(prompt)

def generate_daily(niche: str, lang: str):
    wa = generate_whatsapp(niche, lang)
    reels = generate_reels(niche)
    return f"--- WHATSAPP ---\n{wa}\n\n--- REELS ---\n{reels}"

if __name__ == "__main__":
    import argparse
    import subprocess
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["whatsapp_pack", "reels_pack", "site_copy", "daily_bundle"])
    parser.add_argument("--niche", default="кофейня")
    parser.add_argument("--lang", default="RU")
    args = parser.parse_args()

    result = ""
    if args.mode == "whatsapp_pack": result = generate_whatsapp(args.niche, args.lang)
    elif args.mode == "reels_pack": result = generate_reels(args.niche)
    elif args.mode == "site_copy": result = generate_site_copy(args.niche)
    elif args.mode == "daily_bundle": result = generate_daily(args.niche, args.lang)

    filename = f"{args.mode}_{int(time.time())}.txt"
    with open(GENERATED_DIR / filename, "w", encoding="utf-8") as f:
        f.write(result)

    print(result)
    notify_tg(f"Автопилот [{args.mode}]: {args.niche}\n\n{result[:1000]}")
