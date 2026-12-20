"""Агент 08: мониторинг бота @ferid_claude_helper_bot и /health на Render.

Проверки: getMe (бот жив, имя совпадает), getWebhookInfo (адрес, очередь, свежие ошибки доставки),
GET <render>/health (с повтором на холодный старт). Токен в вывод и логи не попадает.
Адрес Render берётся из config.render_url, RENDER_EXTERNAL_URL/RENDER_URL или из адреса вебхука.
"""
from __future__ import annotations

import json
import time
import urllib.parse

from agent_army import common as C

NUM, NAME, TITLE = 8, "bot_watchdog", "Бот и Render: getMe, вебхук, /health"


def _tg(token: str, method: str) -> dict:
    st, body, err = C.http(f"https://api.telegram.org/bot{token}/{method}", 15)
    try:
        data = json.loads(body) if body else {}
    except ValueError:
        data = {}
    if st != 200 or not data.get("ok"):
        return {"ok": False, "err": err or f"HTTP {st}: {data.get('description', '')}"}
    return data


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    cfg = C.config()
    token = C.bot_token()
    health_base = cfg.get("render_url") or C.env("RENDER_EXTERNAL_URL", "RENDER_URL")
    if token:
        me = _tg(token, "getMe")
        if not me["ok"]:
            res.bump(C.FAIL, f"getMe не прошёл: {me['err']}")
        else:
            uname = me["result"].get("username", "")
            if uname.lower() != cfg["bot_username"].lower():
                res.bump(C.WARN, f"токен принадлежит @{uname}, ожидался @{cfg['bot_username']}")
            else:
                res.details.append(f"✅ бот @{uname} отвечает")
        wh = _tg(token, "getWebhookInfo")
        if not wh["ok"]:
            res.bump(C.FAIL, f"getWebhookInfo: {wh['err']}")
        else:
            info = wh["result"]
            url = info.get("url", "")
            if not url:
                res.bump(C.FAIL, "вебхук не установлен (url пустой)")
            else:
                parts = urllib.parse.urlsplit(url)
                health_base = health_base or f"{parts.scheme}://{parts.netloc}"
                res.details.append(f"✅ вебхук: {parts.netloc}{parts.path}")
            pend = int(info.get("pending_update_count", 0))
            if pend > 5:
                res.bump(C.WARN, f"в очереди Telegram {pend} недоставленных апдейтов")
            if info.get("last_error_message") and time.time() - int(info.get("last_error_date", 0)) < 3600:
                res.bump(C.FAIL, f"ошибка доставки за последний час: {C.redact(info['last_error_message'])[:160]}")
    else:
        res.bump(C.WARN, "токен бота не найден в окружении и .env, проверки Telegram пропущены "
                         "(ждал TELEGRAM_BOT_TOKEN / BOT_TOKEN / TELEGRAM_TOKEN)")
    if not health_base:
        res.bump(C.WARN, "адрес Render неизвестен: задай config.json → render_url")
        res.summary = "проверен только Telegram" if token else "нечего проверять"
        return res
    url = health_base.rstrip("/") + "/health"
    t0 = time.time()
    st, body, err = C.http(url, 45)
    if st != 200:
        time.sleep(5)  # холодный старт Render
        st, body, err = C.http(url, 45)
    dt_s = time.time() - t0
    if st == 200:
        res.details.append(f"✅ /health 200 за {dt_s:.1f}с")
        if dt_s > 10:
            res.bump(C.WARN, f"/health отвечает {dt_s:.0f}с: похоже на холодный старт, проверь ping в cron-job.org")
    else:
        res.bump(C.FAIL, f"{url} → {err or st}")
    res.summary = ("бот и /health в порядке" if res.status == C.OK else f"есть проблемы ({res.status})")
    healthy = res.status != C.FAIL
    if ctx.notify:
        C.alert_on_change("bot_watchdog", healthy, f"🚨 Бот/Render: {res.summary}",
                          "✅ Бот и Render снова отвечают")
    return res
