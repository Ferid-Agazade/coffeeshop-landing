#!/usr/bin/env python3
"""Phone CLI entry point: python bot/phone_cli.py daily"""

from __future__ import annotations

import sys

try:
    from bot.phone import daily
except ImportError:
    print("bot.phone не найден")
    sys.exit(1)


def main() -> int:
    if "daily" in sys.argv[1:]:
        return 0 if daily() else 1
    print("Использование: python bot/phone_cli.py daily")
    return 0


if __name__ == "__main__":
    sys.exit(main())