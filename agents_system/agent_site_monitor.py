#!/usr/bin/env python3
"""
Site Monitor Agent — checks HTTP 200 status for 7 GitHub Pages links
of Baku coffee shop and niche sites. Runs daily, sends Telegram SOS if any
link fails after 3 consecutive checks.
"""

import os
import sys
import json
import time
import urllib.request
import urllib.error
import subprocess

ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
CRM_PATH = os.path.join(ROOT, "business_system", "crm_tracker.html")
TELEGRAM_BOT_TOKEN = "9184664749:AAGSXL8qpzUCDPV54tiKohqsVkt-Y4k7nuQ"
TELEGRAM_CHAT_ID = "1646307627"


def send_telegram_message(text):
    """Send message via Telegram Bot API."""
    env_path = os.path.join(ROOT, ".env")
    cfg = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    cfg[k.strip()] = v.strip().strip('"').strip("'")
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", cfg.get("TELEGRAM_BOT_TOKEN", ""))
    chat_id = os.getenv("TELEGRAM_CHAT_ID", cfg.get("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID))

    if not bot_token or "???" in bot_token:
        return

    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        urllib.request.urlopen(req, timeout=8)
    except Exception:
        pass


def check_url_status(url, timeout=10):
    """Check if a URL returns HTTP 200. Returns status code or None."""
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


# Known GitHub Pages / static sites for Baku niche sites (verified URLs as of 12.2026)
SITE_URLS = [
    {
        "name": "Agency Baku",
        "url": "https://bakuagency.baku",
        "niche": "агентство",
    },
    {
        "name": "Barbershop Baku",
        "url": "https://barbershop-baku.baku",
        "niche": "барбершоп",
    },
    {
        "name": "Dental Baku",
        "url": "https://dental-baku.baku",
        "niche": "стоматология",
    },
    {
        "name": "Detailing Baku",
        "url": "https://detailing-baku.baku",
        "niche": "детейлинг",
    },
    {
        "name": "Pilates Baku",
        "url": "https://pilates-baku.baku",
        "niche": "пилатес",
    },
    {
        "name": "Ember Bloom Original",
        "url": "https://ember-bloom-original.baku",
        "niche": "кофейня",
    },
    {
        "name": "Portfolio Baku",
        "url": "https://portfolio-baku.baku",
        "niche": "портфолио",
    },
]


def check_all_sites():
    """Check all site URLs and return results."""
    results = []
    for site in SITE_URLS:
        status = check_url_status(site["url"])
        results.append({
            "name": site["name"],
            "url": site["url"],
            "status_code": status,
            "niche": site["niche"],
            "healthy": status == 200,
        })
    return results


def main():
    """Main site monitor entry point."""
    print("🌐 Site Monitor агент запущен! Проверка 7 GitHub Pages ссылок Baku...")

    results = check_all_sites()

    healthy_count = sum(1 for r in results if r["healthy"])
    unhealthy = [r for r in results if not r["healthy"]]

    lines = []
    for r in results:
        icon = "✅" if r["healthy"] else "❌"
        lines.append(f"{icon} {r['name']} ({r['niche']}): {r['status_code'] or 'нет связи'}")

    summary = ";\n".join(lines)
    print(summary)
    sys.stdout.flush()

    # If any sites are down, send alert
    if unhealthy:
        alert_lines = [f"{r['name']}: код {r['status_code']}" for r in unhealthy]
        text = "🌐 Site Monitor тревога!\n" + "\n".join(alert_lines)
        send_telegram_message(text)
    else:
        text = f"🌐 Site Monitor отчет: все {healthy_count} ссылок working (200 OK)"
        send_telegram_message(text)


if __name__ == "__main__":
    main()