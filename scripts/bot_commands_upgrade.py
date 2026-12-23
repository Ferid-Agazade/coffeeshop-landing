"""
Bot Commands Upgrade - Telegram bot command handlers for /sites, /lead, /morning, /health, /fix_with_claude.

This module provides the `reply` function that the Render webhook server calls
when handling special bot commands. It replaces the need for `phone_cli.py`.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Claude Code bridge
CLAUDE_BRIDGE = ROOT / "scripts" / "claude_bridge.py"


def reply(command: str, args: str = "") -> str:
    """
    Handle bot commands and return response text.

    Args:
        command: The command name (e.g., 'sites', 'lead', 'morning', 'health')
        args: Optional arguments passed with the command

    Returns:
        Response text to send back to Telegram
    """
    try:
        if command == "sites":
            # List all sites in sites_workspace
            sites_dir = ROOT / "sites_workspace"
            if not sites_dir.exists():
                return "❌ Папка sites_workspace не найдена"

            sites = [d.name for d in sites_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
            if not sites:
                return "📭 Нет сайтов в sites_workspace"

            lines = ["🌐 *Сайты в sites_workspace:*", ""]
            for site in sorted(sites):
                index_file = sites_dir / site / "index.html"
                status = "✅" if index_file.exists() else "❌"
                lines.append(f"{status} `{site}`")

            return "\n".join(lines)

        elif command == "lead":
            # Show leads from CRM
            crm_file = ROOT / "business_system" / "crm_tracker.html"
            if not crm_file.exists():
                return "❌ CRM файл не найден"

            # Run agent_06_crm_leads to get leads
            try:
                result = subprocess.run([
                    sys.executable, "-X", "utf8", "-m", "agent_army.orchestrator",
                    "run", "6", "--act"
                ], cwd=str(ROOT), capture_output=True, text=True, timeout=60)

                if result.returncode == 0:
                    # Read the generated offers file
                    import datetime
                    offers_file = ROOT / "agent_army" / "reports" / f"offers_{datetime.date.today():%Y%m%d}.md"
                    if offers_file.exists():
                        content = offers_file.read_text(encoding="utf-8")
                        return f"📋 *Свежие офферы:*\n\n{content[:3500]}"

                return f"⚠️ Ошибка генерации офферов: {result.stderr[:500]}"
            except Exception as e:
                return f"❌ Ошибка: {e}"

        elif command == "morning":
            # Trigger morning briefing
            try:
                result = subprocess.run([
                    sys.executable, "-X", "utf8", "scripts/daily_video_autopilot.py", "кофейня", "ru"
                ], cwd=str(ROOT), capture_output=True, text=True, timeout=180)

                if result.returncode == 0:
                    return "✅ Утренний брифинг запущен и отправлен в Telegram"
                else:
                    return f"❌ Ошибка: {result.stderr[:500]}"
            except Exception as e:
                return f"❌ Ошибка запуска: {e}"

        elif command == "health":
            # Health check for Render
            services = {
                "bot": "OK",
                "python": f"Python {sys.version.split()[0]}",
                "scripts": "OK" if (ROOT / "scripts").exists() else "MISSING",
                "agent_army": "OK" if (ROOT / "agent_army").exists() else "MISSING",
                "sites_workspace": "OK" if (ROOT / "sites_workspace").exists() else "MISSING",
            }

            lines = ["🏥 *Health Check:*", ""]
            for name, status in services.items():
                emoji = "✅" if status == "OK" else "❌"
                lines.append(f"{emoji} {name}: {status}")

            return "\n".join(lines)

        else:
            return f"🤷 Неизвестная команда: {command}. Доступные: sites, lead, morning, health"


        elif command == "fix_with_claude":
            # Only allow for the main chat ID
            if args.strip():
                chat_id = args.strip()
            else:
                chat_id = os.environ.get("TELEGRAM_CHAT_ID", "1646307627")

            if chat_id != "1646307627":
                return "❌ Команда /fix_with_claude доступна только для Chat ID 1646307627 (главный чат)"

            # Queue Claude Code assist for typical layout/HTML issues
            try:
                # Summarize common issues - ask user or use generic prompt
                claude_prompt = (
                    "Fix HTML and layout issues in the Coffeeshop landing project at C:/Users/Fuad/Desktop/Coffeeshop landing. "
                    "Check for: missing viewport meta tag, forbidden phrases 'не просто X, а Y', three consecutive adjectives, "
                    "bold **Term:** text format, forbidden marker words (ключевой, погрузиться, уникальный опыт, бесшовный, crafted with intent, elevate), "
                    "and missing AZN pricing mentions. Provide code fixes for any issues found. "
                    "Use claude -p mode. Keep response concise, no AI cliches."
                )
                bridge_cmd = [sys.executable, str(CLAUDE_BRIDGE), "--prompt", claude_prompt]
                result = subprocess.run(
                    bridge_cmd,
                    capture_output=True, text=True, timeout=120, cwd=str(ROOT)
                )
                output = result.stdout + result.stderr
                # Return summary to user
                if result.returncode == 0 and output:
                    return f"🤖 Claude Code assist launched. Output: {output[:1000]}"
                else:
                    return f"🤖 Claude Code assist launched (exit code {result.returncode}). Output: {output[:1000]}"
            except subprocess.TimeoutExpired:
                return "⏰ Claude Code assist timed out after 120s"
            except Exception as e:
                return f"❌ Ошибка при запуске Claude Code assist: {e}"

    except Exception as e:
        return f"❌ Внутренняя ошибка: {type(e).__name__}: {e}"


if __name__ == "__main__":
    # Allow testing from command line
    import sys
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        arg = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""
        print(reply(cmd, arg))
    else:
        print("Usage: python -m scripts.bot_commands_upgrade <command> [args...]")
        print("Commands: sites, lead, morning, health")
