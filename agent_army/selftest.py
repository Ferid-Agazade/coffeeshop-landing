"""Офлайн-проверка комплекта: python -m agent_army.selftest (без сети и без Telegram)."""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

os.environ["ARMY_NO_NOTIFY"] = "1"
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_army import antiai  # noqa: E402
from agent_army import common as C  # noqa: E402
from agent_army import orchestrator  # noqa: E402

fails: list = []


def check(cond: bool, label: str) -> None:
    print(("✅ " if cond else "❌ ") + label)
    if not cond:
        fails.append(label)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass
    check(len(orchestrator.AGENTS) == 12, "в реестре ровно 12 агентов")
    for n, mod in orchestrator.AGENTS.items():
        m = importlib.import_module(f"agent_army.{mod}")
        check(m.NUM == n and callable(getattr(m, "run", None)) and m.TITLE, f"агент {n:02d} {m.NAME}: интерфейс NUM/TITLE/run")
    check(antiai.scan("Кофе здесь — лучший в городе, честно.")["hard"] != [], "длинное тире ловится")
    check(antiai.scan("Это не просто кофейня, а целое пространство для встреч.")["hard"] != [], "«не просто X, а Y» ловится")
    check(antiai.scan("Мы варим вкусный, ароматный и насыщенный кофе каждый день.")["hard"] != [], "тройка прилагательных ловится")
    check(antiai.verdict(antiai.scan("Открыто с 8 до 22. Адрес: Низами, 10. Зерно обжариваем в Баку.")) == "OK", "чистый текст проходит")
    check(C.is_protected(C.SITES / C.config()["reference_site"] / "index.html"), "эталонный index.html защищён от записи")
    try:
        C.git("push", "--force")
        check(False, "force-push должен блокироваться")
    except ValueError:
        check(True, "force-push блокируется")
    bot = C.ROOT / "bot"
    if (bot / "army_commands.py").is_file():
        sys.path.insert(0, str(bot))
        os.environ.update(ARMY_CHAT_ID="1", TG_WEBHOOK_SECRET="s3cret", ARMY_SHARED_SECRET="pull")
        import army_commands as ac
        h = {"X-Telegram-Bot-Api-Secret-Token": "s3cret"}
        check(ac.army_try_handle("привет", 1, h) is None, "обычный текст не перехватывается")
        check(ac.army_try_handle("/run 3", 2, h) == "", "чужой chat_id игнорируется молча")
        check(ac.army_try_handle("/run 3", 1, {"X-Telegram-Bot-Api-Secret-Token": "bad"}) == "", "подделка без подписи игнорируется")
        check("Принято" in ac.army_try_handle("/run 3 act", 1, h), "/run 3 act принят")
        check("уже в очереди" in ac.army_try_handle("/run 3 act", 1, h), "дубль задания отклонён")
        check("Формат" in ac.army_try_handle("/run 99", 1, h), "/run 99 отклонён")
        check(ac.army_pull({"X-Army-Secret": "x"})[0] == 403, "pull с чужим секретом: 403")
        code, body = ac.army_pull({"X-Army-Secret": "pull"})
        check(code == 200 and '"agent": 3' in body, "pull с верным секретом отдаёт очередь")
        check('"jobs": []' in ac.army_pull({"X-Army-Secret": "pull"})[1], "очередь после pull пуста")
    print("\nИТОГ:", "всё в порядке" if not fails else f"провалено {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
