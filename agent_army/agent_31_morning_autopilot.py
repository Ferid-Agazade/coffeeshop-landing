"""Агент 31: оркестратор утреннего выпуска 09:30.

Проверяет статус Render-бота, собирает 1 свежий ролик Reels/TikTok
через scripts/reels_factory.py и отправляет готовый .mp4 + утреннюю сводку
в Telegram (Chat ID: 1646307627).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from agent_army import common as C

NUM, NAME, TITLE = 31, "morning_autopilot", "Утренний автопилот 09:30"
CHAT_ID = "1646307627"


def check_render_bot() -> tuple[bool, str]:
    """Проверяет health эндпоинт Render-бота."""
    cfg = C.config()
    health_base = cfg.get("render_url") or C.env("RENDER_EXTERNAL_URL", "RENDER_URL")

    # Попробуем получить URL из webhook
    token = C.bot_token()
    if token and not health_base:
        import urllib.request, urllib.parse
        url = f"https://api.telegram.org/bot{token}/getWebhookInfo"
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                data = json.loads(r.read().decode())
                if data.get("ok") and data["result"].get("url"):
                    from urllib.parse import urlsplit
                    parts = urlsplit(data["result"]["url"])
                    health_base = f"{parts.scheme}://{parts.netloc}"
        except Exception:
            pass

    if not health_base:
        return False, "адрес Render неизвестен (задай config.json → render_url)"

    health_url = health_base.rstrip("/") + "/health"
    try:
        import urllib.request
        req = urllib.request.Request(health_url, headers={"User-Agent": "agent-army/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            if r.status == 200:
                return True, f"Render /health OK ({health_base})"
    except Exception as e:
        return False, f"Render /health недоступен: {e}"

    return False, f"Render /health вернул не-200"


def generate_reel(niche: str = "coffee", lang: str = "ru") -> tuple[bool, str, str]:
    """Генерирует ролик через reels_factory.py."""
    out_name = f"reel_{niche}_{lang}_{int(time.time())}.mp4"
    script = C.ROOT / "scripts" / "reels_factory.py"

    if not script.is_file():
        return False, "", "scripts/reels_factory.py не найден"

    rc, out = C.run([sys.executable, "-X", "utf8", str(script), niche, lang, out_name], 300)
    if rc != 0:
        return False, "", f"reels_factory код {rc}: {out.strip()[-300:]}"

    out_path = C.ROOT / "ready_to_post" / "reels_out" / out_name
    if not out_path.exists():
        return False, "", f"видео не создано: {out_path}"

    return True, str(out_path), "видео сгенерировано"


def build_briefing(niche: str, lang: str, video_path: str) -> str:
    """Строит текст утренней сводки."""
    pack_path = C.ROOT / "ready_to_post" / "baku_autopilot_pack.json"
    pack = json.loads(pack_path.read_text(encoding="utf-8")) if pack_path.is_file() else {}

    whatsapp = pack.get("whatsapp_outreach", {}).get(niche, {})
    ru_text = whatsapp.get("ru", [""])[0] if whatsapp.get("ru") else ""

    lines = [
        f"🌅 *УТРЕННИЙ АВТОПИЛОТ (09:30 Баку)*",
        f"",
        f"📊 *Ниша:* {niche} | *Язык:* {lang.upper()}",
        f"🎬 *Ролик:* {Path(video_path).name}",
        f"",
        f"📝 *Оффер:*",
        ru_text[:300] if ru_text else "см. baku_autopilot_pack.json",
        f"",
        f"💰 *Тарифы:* 30 / 60 / 90 / 150 AZN + 30 AZN в месяц",
        f"📱 *Запись:* https://wa.me/",
        f"#baku #azerbaijan #{niche} #reels #бизнес"
    ]
    return "\n".join(lines)


def send_video_telegram(video_path: str, caption: str) -> bool:
    """Отправляет видео в Telegram через sendVideo."""
    token = C.bot_token()
    if not token:
        print("TELEGRAM_BOT_TOKEN не найден")
        return False

    try:
        import requests
        url = f"https://api.telegram.org/bot{token}/sendVideo"
        with open(video_path, "rb") as f:
            files = {"video": (Path(video_path).name, f, "video/mp4")}
            data = {"chat_id": CHAT_ID, "caption": caption[:1024], "parse_mode": "Markdown"}
            r = requests.post(url, files=files, data=data, timeout=120)
        if r.status_code == 200:
            print(f"✅ sendVideo OK: {r.json().get('result', {}).get('message_id')}")
            return True
        else:
            print(f"❌ sendVideo failed: {r.status_code} {r.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ sendVideo error: {e}")
        return False


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)

    # 1. Проверка Render-бота
    bot_ok, bot_msg = check_render_bot()
    if bot_ok:
        res.details.append(f"✅ {bot_msg}")
    else:
        res.bump(C.WARN, f"Render бот: {bot_msg}")

    # 2. Генерация ролика (только с act)
    if not ctx.act:
        res.summary = f"проверка бота: {bot_msg}; для генерации ролика запусти с act"
        return res

    niche = "coffee"
    lang = "ru"
    if ctx.args:
        if len(ctx.args) >= 1:
            niche = ctx.args[0]
        if len(ctx.args) >= 2:
            lang = ctx.args[1]

    ok, video_path, msg = generate_reel(niche, lang)
    if not ok:
        res.bump(C.FAIL, f"генерация ролика: {msg}")
        res.summary = "ролик не сгенерирован"
        return res

    res.details.append(f"✅ {msg}: {video_path}")
    res.changed.append(video_path)

    # 3. Формируем сводку и отправляем в Telegram
    caption = build_briefing(niche, lang, video_path)
    if send_video_telegram(video_path, caption):
        res.details.append("✅ Видео + сводка отправлены в Telegram (1646307627)")
        res.summary = f"успех: ролик {Path(video_path).name} отправлен в Telegram"
    else:
        res.bump(C.FAIL, "не удалось отправить видео в Telegram")
        res.summary = "видео готово, но отправка в Telegram провалилась"

    return res
