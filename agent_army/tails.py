"""Проверка «хвостов» этапа 2.

  python -m agent_army.tails            # только проверка
  python -m agent_army.tails --apply    # + убрать .claude/settings.local.json (в agent_army/backups/edits, не удаляя навсегда)

Глобальный ~/.claude/settings.json (там freeland) не читается и не трогается.
"""
from __future__ import annotations

import datetime as dt
import shutil
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_army import agent_04_perfume_visual as a4  # noqa: E402
from agent_army import agent_05_reels_factory as a5  # noqa: E402
from agent_army import common as C  # noqa: E402


def main(argv: list) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass
    bad = 0
    f = C.ROOT / ".claude" / "settings.local.json"
    if f.exists():
        if "--apply" in argv and f.resolve() != (Path.home() / ".claude" / "settings.json").resolve():
            dst = C.BACKUPS / "edits" / f"settings.local.json.{dt.datetime.now():%Y%m%d_%H%M%S}.removed"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(dst))
            print(f"✅ .claude/settings.local.json убран (копия: {dst.relative_to(C.ROOT)})")
        else:
            bad += 1
            print("❌ .claude/settings.local.json существует и может блокировать права. Запусти с --apply.")
    else:
        print("✅ .claude/settings.local.json отсутствует")
    for mod in (a5, a4):
        r = mod.run(C.Ctx())
        print(f"{C.ICON[r.status]} {r.agent:02d} {r.name}: {r.summary}")
        for d in r.details:
            print(f"     {d}")
        bad += r.status == C.FAIL
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
