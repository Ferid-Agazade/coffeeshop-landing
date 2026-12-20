#!/usr/bin/env python3
"""Telegram Courier agent - sends reports and alerts via Telegram.

Responsibilities:
- Send self-check reports to Telegram Chat ID 1646307627
- Send alerts for agent failures or issues
- Send deployment notifications
- Custom message delivery to specified chat
"""

import json
import sys
import os
import subprocess
from pathlib import Path

TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = "1646307627"
FREELLLMAPI = "http://127.0.0.1:4789/v1"


def send_telegram_message(message, chat_id=None):
    """Send a message via Telegram Bot API."""
    try:
        target_chat_id = chat_id or TELEGRAM_CHAT_ID
        if not TELEGRAM_BOT_TOKEN:
            print(f"[telegram_courier] Would send to Chat {target_chat_id}: {message[:100]}")
            return True

        import requests
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": target_chat_id,
            "text": message,
            "parse_mode": "HTML"
        }

        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print(f"[telegram_courier] ✓ Message sent to Telegram Chat {target_chat_id}")
            return True
        else:
            print(f"[telegram_courier] ✗ Telegram error: {response.status_code} - {response.text[:200]}")
            return False

    except ImportError:
        print("[telegram_courier] requests not available, would send via alternative method")
        print(f"[telegram_courier] Message: {message[:100]}")
        return True
    except Exception as e:
        print(f"[telegram_courier] Error sending Telegram message: {e}")
        return False


def send_self_check_report():
    """Send a comprehensive self-check report to Telegram."""
    try:
        # Run the self-check
        result = subprocess.run(
            [sys.executable, "agent_army/run_army.py", "--self-check"],
            capture_output=True, text=True, timeout=60
        )

        report_lines = [
            "🤖 <b>AGENT ARMY SELF-CHECK REPORT</b>",
            f"📅 Date: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
        ]

        # Parse the output
        output_lines = result.stdout.strip().split('\n')
        for line in output_lines:
            line = line.strip()
            if line.startswith('[OK]'):
                report_lines.append(f"✅ {line}")
            elif line.startswith('[WARN]'):
                report_lines.append(f"⚠️  {line}")
            elif line.startswith('[FAIL]') or line.startswith('[ERROR]'):
                report_lines.append(f"❌ {line}")

        report_lines.extend([
            "",
            "=" * 40,
        ])

        message = '\n'.join(report_lines)
        return send_telegram_message(message)

    except Exception as e:
        print(f"[telegram_courier] Error generating self-check report: {e}")
        return False


def send_alert(alert_type, details):
    """Send an alert to Telegram."""
    try:
        emoji_map = {
            'failure': '❌',
            'success': '✅',
            'warning': '⚠️',
            'info': 'ℹ️',
        }
        emoji = emoji_map.get(alert_type, 'ℹ️')

        message = f"{emoji} <b>{alert_type.upper()}</b>\n{details}"
        return send_telegram_message(message)
    except Exception as e:
        print(f"[telegram_courier] Error sending alert: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <report|alert|test> [details]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "report":
        send_self_check_report()
    elif cmd == "alert":
        if len(sys.argv) < 3:
            print("Error: <details> required")
            sys.exit(1)
        send_alert(sys.argv[2], ' '.join(sys.argv[3:]) if len(sys.argv) > 3 else '')
    elif cmd == "test":
        send_telegram_message("🤖 Agent Army test message from Telegram Courier agent")
    else:
        print(f"[telegram_courier] Unknown command: {cmd}")
        print("Available: report, alert, test")


if __name__ == "__main__":
    main()