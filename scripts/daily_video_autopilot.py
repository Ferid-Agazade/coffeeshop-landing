#!/usr/bin/env python3
"""Дневной автопилот видео: 生成 Reels + отправка в Telegram (sendVideo)."""

import json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "1646307627")

def main():
    niche = sys.argv[1] if len(sys.argv) > 1 else "coffee"
    lang = sys.argv[2] if len(sys.argv) > 2 else "ru"
    out_name = f"reel_{niche}_{lang}.mp4"

    # 1. Генерация видео
    from scripts.reels_factory import build_video
    out = build_video(niche, lang, out_name)
    if not out or not Path(out).exists():
        print("Видео не сгенерировано")
        return 1

    # 2. Описание с хештегами и оффером wa.me
    pack_path = ROOT / "ready_to_post" / "baku_autopilot_pack.json"
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    whatsapp = pack.get("whatsapp_outreach", {}).get(niche, {})
    ru_text = whatsapp.get("ru", "")
    caption = (
        f"{ru_text}\n\n"
        f"Тарифы: 30 / 60 / 90 / 150 AZN + 30 AZN в месяц.\n"
        f"Запись: https://wa.me/\n"
        f"#baku #azerbaijan #{niche} #reels #бизнес"
    )[:1000]

    # 3. Отправка в Telegram
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Нет TELEGRAM_BOT_TOKEN в окружении")
        return 1

    import requests
    url = f"https://api.telegram.org/bot{token}/sendVideo"
    with open(out, "rb") as f:
        files = {"video": (Path(out).name, f, "video/mp4")}
        data = {"chat_id": CHAT_ID, "caption": caption}
        r = requests.post(url, files=files, data=data, timeout=180)
    print("sendVideo status:", r.status_code, r.text[:200])
    return 0 if r.status_code == 200 else 1

if __name__ == "__main__":
    sys.exit(main())
