"""Phone CLI: безопасная обёртка для дневного/утреннего запуска бота.

Добавляет корень проекта в sys.path и оборачивает импорт
scripts.bot_commands_upgrade.reply в try/except ImportError,
чтобы бот не падал с ModuleNotFoundError в GitHub Actions и на Render.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Корень проекта (каталог выше от bot/)
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Безопасный импорт: если скрипт недоступен, бот продолжает работать
try:
    from scripts.bot_commands_upgrade import reply as bot_commands_reply
except ImportError:
    bot_commands_reply = None


def daily() -> bool:
    """Утренний прогон: печать статуса и возвращает успех."""
    print("Phone CLI daily: ok")
    return True


if __name__ == "__main__":
    sys.exit(0 if daily() else 1)