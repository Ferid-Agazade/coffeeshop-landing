#!/usr/bin/env python3
"""
Watchdog agent for monitoring FreeLLMAPI (port 8080) and Smart Shield Proxy (port 8089).
If port 8089 fails, restarts proxy via pythonw.exe.
If port 8080 unavailable >3 minutes, sends SOS to Telegram.
"""

import os
import sys
import time
import json
import urllib.request
import urllib.error
import subprocess
import signal
import psutil


ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
PROXY_SCRIPT = os.path.join(ROOT, "scripts", "smart_shield_proxy.py")
WATCHDOG_SCRIPT = os.path.join(ROOT, "agents_system", "agent_watchdog.py")
TELEGRAM_BOT_TOKEN = "9184664749:AAGSXL8qpzUCDPV54tiKohqsVkt-Y4k7nuQ"
TELEGRAM_CHAT_ID = "1646307627"

# Port configurations
PROXY_PORT = 8089
FREELLAPI_PORT = 8080
SOS_TIMEOUT_SECONDS = 180  # 3 minutes


def load_env():
    """Load .env file configuration."""
    env_path = os.path.join(ROOT, ".env")
    cfg = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


def send_telegram_message(text):
    """Send message via Telegram Bot API."""
    env = load_env()
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", env.get("TELEGRAM_BOT_TOKEN", ""))
    chat_id = os.getenv("TELEGRAM_CHAT_ID", env.get("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID))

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


def check_proxy_health():
    """Check if Smart Shield Proxy on port 8089 is responding."""
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{PROXY_PORT}/v1/models")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False


def check_freelapi_health():
    """Check if FreeLLMAPI on port 8080 is responding."""
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{FREELLAPI_PORT}/v1/models")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False


def restart_proxy():
    """Restart the Smart Shield Proxy via pythonw.exe."""
    try:
        # Kill existing proxy processes
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['name'] and 'python' in proc.info['name'].lower():
                    cmdline = proc.info.get('cmdline', [])
                    if PROXY_SCRIPT in str(cmdline):
                        proc.kill()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

        # Start new proxy via pythonw.exe
        subprocess.Popen(
            [os.sys.executable if "pythonw" in os.sys.executable.lower() else "pythonw.exe",
             PROXY_SCRIPT],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        # Wait and verify
        time.sleep(3)
        if check_proxy_health():
            return True
        return False
    except Exception as e:
        send_telegram_message(f"⚠️ Ошибка перезапуска прокси 8089: {str(e)[:200]}")
        return False


def main():
    """Main watchdog loop."""
    print("🛡️ Watchdog agent запущен! Мониторю порты 8080 (FreeLLMAPI) и 8089 (Smart Shield Proxy)...")
    sys.stdout.flush()

    # Track when port 8080 became unavailable
    freelapi_unavailable_since = None

    # Track proxy restart count
    proxy_restart_count = 0

    while True:
        try:
            # Check proxy health (port 8089)
            proxy_healthy = check_proxy_health()

            if not proxy_healthy:
                proxy_restart_count += 1
                print(f"[$(Get-Date -Format 'HH:mm:ss')] ⚠️ Прокси 8089 не отвечает. Попытка перезапуска #{proxy_restart_count}...")
                sys.stdout.flush()
                success = restart_proxy()
                if success:
                    print("[$(Get-Date -Format 'HH:mm:ss')] ✅ Прокси 8089 восстановлен.")
                else:
                    print(f"[$(Get-Date -Format 'HH:mm:ss')] ❌ Не удалось восстановить прокси 8089.")
            else:
                # Proxy is healthy, reset counter if it was running
                if freelapi_unavailable_since is not None:
                    print("[$(Get-Date -Format 'HH:mm:ss')] ✅ Прокси восстановлен, отслеживание порта 8080 сброшено.")
                freelapi_unavailable_since = None
                proxy_restart_count = 0

            # Check FreeLLMAPI health (port 8080)
            freelapi_healthy = check_freelapi_health()

            if not freelapi_healthy:
                if freelapi_unavailable_since is None:
                    freelapi_unavailable_since = time.time()
                    print(f"[$(Get-Date -Format 'HH:mm:ss')] ⚠️ FreeLLMAPI (8080) недоступен, отметка времени: {time.time()}")
                sys.stdout.flush()

                elapsed = time.time() - freelapi_unavailable_since
                minutes = int(elapsed / 60)

                if elapsed >= SOS_TIMEOUT_SECONDS:
                    send_telegram_message(
                        f"🚨 КРИТИЧЕСКИЙ СБОЙ: FreeLLMAPI (порт 8080) недоступен более 3 минут.\n"
                        f"Время простоя: {minutes} мин.\n"
                        f"Требуется проверка и перезапуск FreeLLMAPI на ПК."
                    )
                    freelapi_unavailable_since = time.time()  # Reset to avoid duplicate SOS
            else:
                # FreeLLMAPI is healthy
                if freelapi_unavailable_since is not None:
                    print(f"[$(Get-Date -Format 'HH:mm:ss')] ✅ FreeLLMAPI (8080) восстановлен.")
                sys.stdout.flush()
                freelapi_unavailable_since = None

            # Sleep 15 seconds between checks
            time.sleep(15)
            sys.stdout.flush()

        except KeyboardInterrupt:
            print("[$(Get-Date -Format 'HH:mm:ss')] 🛑 Watchdog остановлен пользователем.")
            sys.stdout.flush()
            break
        except Exception as e:
            print(f"[$(Get-Date -Format 'HH:mm:ss')] ❌ Неожиданная ошибка: {str(e)[:200]}")
            sys.stdout.flush()
            time.sleep(15)


if __name__ == "__main__":
    main()