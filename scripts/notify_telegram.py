#!/usr/bin/env python3
"""Telegram notification script for the agent army system.

Sends alerts and final reports to Telegram Chat ID 1646307627.
Integrates with the agent army orchestration system.
"""

import sys
import os
import json
import subprocess
from pathlib import Path

# Telegram configuration
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = "1646307627"

# Fallback to direct API if bot token not set
USE_DIRECT_API = True if not TELEGRAM_BOT_TOKEN else False


def send_telegram_message(message, chat_id=None):
    """Send a message to Telegram chat."""
    target_chat = chat_id or TELEGRAM_CHAT_ID

    if USE_DIRECT_API:
        # Direct API approach
        try:
            import requests
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            payload = {"chat_id": target_chat, "text": message, "parse_mode": "HTML"}
            response = requests.post(url, json=payload, timeout=30)
            return response.status_code == 200
        except ImportError:
            print("requests not available for direct Telegram API")
            return False
        except Exception as e:
            print(f"Direct Telegram API error: {e}")
            return False
    else:
        # Use the bot/telegram_bridge.py
        try:
            bridge_path = Path("bot/telegram_bridge.py")
            if bridge_path.exists():
                result = subprocess.run(
                    [sys.executable, str(bridge_path), "--send", f"chat_id={target_chat}", f"message={message}"],
                    capture_output=True, text=True, timeout=30
                )
                return result.returncode == 0
        except Exception as e:
            print(f"Telegram bridge error: {e}")
    return False


def send_alert(alert_type, message):
    """Send an alert message to Telegram."""
    timestamp = subprocess.run(
        ["date", "+%Y-%m-%d %H:%M:%S"],
        capture_output=True, text=True
    ).stdout.strip()
    full_message = f"🚨 <b>{alert_type}</b>\n🕐 {timestamp}\n{message}"
    return send_telegram_message(full_message)


def send_report(report_type, content):
    """Send a formatted report to Telegram."""
    if report_type == "self_check":
        title = "🤖 <b>Agent Army Self-Check Report</b>"
    elif report_type == "deployment":
        title = "📦 <b>Site Deployment Report</b>"
    elif report_type == "task_completion":
        title = "✅ <b>Task Completion Report</b>"
    else:
        title = "ℹ️ <b>Report</b>"

    formatted = f"{title}\n<code>{content}</code>"
    return send_telegram_message(formatted)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python notify_telegram.py --self-check | --alert \"type: message\" | --report \"type: content\"")
        sys.exit(1)

    arg = sys.argv[1]

    if arg == "--self-check":
        # Run self-check and report
        result = subprocess.run(
            [sys.executable, "C:/Users/Fuad/Desktop/Coffeeshop landing/agent_army/run_army.py", "--self-check"],
            capture_output=True, text=True
        )
        report = result.stdout + "\n" + result.stderr
        send_report("self_check", report)

    elif arg == "--alert":
        # Format: --alert "type: message"
        msg = sys.argv[2] if len(sys.argv) > 2 else ""
        if ":" in msg:
            alert_type, alert_msg = msg.split(":", 1)
            send_alert(alert_type.strip(), alert_msg.strip())
        else:
            send_alert("General", msg)

    elif arg == "--report":
        # Format: --report "type: content"
        msg = sys.argv[2] if len(sys.argv) > 2 else ""
        if ":" in msg:
            report_type, report_content = msg.split(":", 1)
            send_report(report_type.strip(), report_content.strip())
        else:
            send_report("general", msg)