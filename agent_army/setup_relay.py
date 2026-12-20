"""Одноразовая настройка моста Telegram -> ПК. Секреты не печатаются и не попадают в git.

  python -m agent_army.setup_relay

Что делает:
 1. Проверяет, что .env не отслеживается git (иначе останавливается) и есть в .gitignore.
 2. Создаёт в .env ARMY_SHARED_SECRET и TG_WEBHOOK_SECRET, если их нет (случайные, 256 бит).
 3. Определяет ARMY_RELAY_URL по адресу вебхука (getWebhookInfo) и пишет в .env.
 4. По очереди кладёт каждый секрет в буфер обмена, ты вставляешь его в Render → Environment,
    после Enter буфер очищается.
 5. После твоего подтверждения, что Render перезапущен, вызывает setWebhook с secret_token.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
import sys
import urllib.parse
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_army import common as C  # noqa: E402


def _ensure_var(name: str) -> bool:
    path = C.ROOT / ".env"
    text = path.read_text(encoding="utf-8", errors="ignore") if path.is_file() else ""
    if re.search(rf"^\s*{name}\s*=\s*\S", text, re.M):
        return False
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        if text and not text.endswith("\n"):
            f.write("\n")
        f.write(f"{name}={secrets.token_urlsafe(32)}\n")
    C.reset_env_cache()
    return True


def _set_var(name: str, value: str) -> None:
    path = C.ROOT / ".env"
    text = path.read_text(encoding="utf-8", errors="ignore") if path.is_file() else ""
    if re.search(rf"^\s*{name}\s*=", text, re.M):
        return
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        if text and not text.endswith("\n"):
            f.write("\n")
        f.write(f"{name}={value}\n")
    C.reset_env_cache()


def _clip(value: str) -> bool:
    if os.name != "nt":
        return False
    return subprocess.run(["clip"], input=value.encode("ascii"), check=False).returncode == 0


def _clip_clear() -> None:
    if os.name == "nt":
        subprocess.run("echo off | clip", shell=True, check=False)


def main() -> int:
    rc, _ = C.git("ls-files", "--error-unmatch", ".env")
    if rc == 0:
        print("СТОП: .env уже отслеживается git. Выполни `git rm --cached .env`, закоммить и запусти снова.")
        return 1
    C.ensure_gitignore([".env"])
    made = [n for n in ("ARMY_SHARED_SECRET", "TG_WEBHOOK_SECRET") if _ensure_var(n)]
    print(f"Секреты в .env: создано {len(made)}, остальные уже были.")
    token = C.bot_token()
    if not token:
        print("СТОП: токен бота не найден в .env (TELEGRAM_BOT_TOKEN / BOT_TOKEN / TELEGRAM_TOKEN).")
        return 1
    st, body, err = C.http(f"https://api.telegram.org/bot{token}/getWebhookInfo", 15)
    try:
        url = json.loads(body)["result"]["url"] if st == 200 else ""
    except (ValueError, KeyError):
        url = ""
    if not url:
        print(f"СТОП: не удалось получить адрес вебхука ({err or st}). Установи вебхук и повтори.")
        return 1
    parts = urllib.parse.urlsplit(url)
    _set_var("ARMY_RELAY_URL", f"{parts.scheme}://{parts.netloc}")
    print(f"ARMY_RELAY_URL = {parts.scheme}://{parts.netloc}")

    for name in ("ARMY_SHARED_SECRET", "TG_WEBHOOK_SECRET"):
        value = C.env(name)
        if _clip(value):
            input(f"\n{name} скопирован в буфер. Render → сервис → Environment → добавь {name}, вставь значение.\nEnter, когда вставил: ")
            _clip_clear()
            print("Буфер очищен.")
        else:
            print(f"\nНе Windows или clip недоступен: возьми {name} из .env вручную и добавь в Render.")
    print("\nОстались переменные на Render: ARMY_CHAT_ID необязательна (по умолчанию 1646307627).")
    print("Подключи bot/army_commands.py в webhook_server.py (см. инструкцию) и задеплой.")
    if input("Render уже перезапущен с новым кодом и переменными? [y/N]: ").strip().lower() != "y":
        print("Хорошо. Запусти скрипт снова после деплоя: setWebhook с secret_token выполнится тогда.")
        return 0
    data = urllib.parse.urlencode({"url": url, "secret_token": C.env("TG_WEBHOOK_SECRET")}).encode()
    st, body, err = C.http(f"https://api.telegram.org/bot{token}/setWebhook", 20, "POST", data,
                           {"Content-Type": "application/x-www-form-urlencoded"})
    print("setWebhook:", "готово" if st == 200 else f"ошибка {err or st}")
    return 0 if st == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
