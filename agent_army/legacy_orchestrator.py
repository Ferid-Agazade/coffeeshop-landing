"""Единый диспетчер армии из 12 агентов.

  python -m agent_army.orchestrator list
  python -m agent_army.orchestrator run 3 [--act] [--notify]
  python -m agent_army.orchestrator all [--act] [--notify]
  python -m agent_army.orchestrator daemon     # мост Telegram -> ПК + самолечение + вахта бота

--act включает действия с изменениями (замена номеров, рендер, деплой, перезапуск упавших workflow).
Без --act агенты только проверяют (агенты 11 и 12 работают всегда: бэкап и лечение).
"""
from __future__ import annotations

import importlib
import json
import sys
import time
import traceback
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_army import common as C  # noqa: E402

AGENTS = {
    1: "agent_01_showcase", 2: "agent_02_whatsapp", 3: "agent_03_seo_lang", 4: "agent_04_perfume_visual",
    5: "agent_05_reels_factory", 6: "agent_06_crm_leads", 7: "agent_07_deploy_sync", 8: "agent_08_bot_watchdog",
    9: "agent_09_github_ci", 10: "agent_10_anti_ai", 11: "agent_11_backup", 12: "agent_12_self_heal",
    13: "agent_13_art", 14: "agent_14_offer", 15: "agent_15_social", 16: "agent_16_editor", 17: "agent_17_discipline",
    18: "agent_18_factory", 19: "agent_19_copy", 20: "agent_20_prompts", 21: "agent_21_market", 22: "agent_22_whatsapp",
    23: "agent_23_locale", 24: "agent_24_pricing", 25: "agent_25_reels", 26: "agent_26_leads", 27: "agent_27_brief",
    28: "agent_28_metrics", 29: "agent_29_release",
    30: "agent_30_social_grid", 31: "agent_31_morning_autopilot",
}
assert len(AGENTS) == 31


def _load(n: int):
    return importlib.import_module(f"agent_army.{AGENTS[n]}")


def run_one(n: int, ctx: C.Ctx) -> C.Result:
    t0 = time.time()
    name = AGENTS[n].split("_", 2)[2]
    try:
        res = _load(n).run(ctx)
    except Exception as e:  # агент не должен ронять остальных
        res = C.Result(n, name, C.FAIL, f"агент упал: {type(e).__name__}: {e}")
        res.details.append(traceback.format_exc(limit=4))
    res.secs = round(time.time() - t0, 1)
    C.log(f"agent {n:02d} {res.status} {res.summary}")
    return res


def run_agents(numbers: list, ctx: C.Ctx) -> list:
    C.ensure_gitignore(["agent_army/logs/", "agent_army/state/", "agent_army/backups/",
                        "agent_army/reports/", "agent_army/_pre_kit/", "__pycache__/"])
    out = [run_one(n, ctx) for n in numbers]
    try:
        C.REPORTS.mkdir(parents=True, exist_ok=True)
        (C.REPORTS / "last_run.json").write_text(
            json.dumps([r.__dict__ for r in out], ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass
    return out


def format_report(results: list, limit: int = 3800, detail_lines: int = 3) -> str:
    worst = max((C.RANK[r.status] for r in results), default=0)
    head = {0: "✅ Армия агентов: всё в порядке", 1: "⚠️ Армия агентов: есть замечания", 2: "❌ Армия агентов: есть сбои"}[worst]
    lines = [head, ""]
    for r in results:
        lines.append(f"{C.ICON[r.status]} {r.agent:02d} {r.name}: {r.summary or r.status} ({r.secs}с)")
        if r.status in (C.WARN, C.FAIL):
            lines += [f"    {d}" for d in r.details if d.startswith((C.ICON[C.WARN], C.ICON[C.FAIL]))][:detail_lines]
    text = "\n".join(lines)
    return text if len(text) <= limit else text[: limit - 20] + "\n… (обрезано)"


def parse_numbers(arg: str) -> list:
    if arg == "all" or arg == "0":
        return list(AGENTS)
    n = int(arg)
    if n not in AGENTS:
        raise ValueError(f"агента {n} нет, доступны 1-31 и 0 (все)")
    return [n]


def listing() -> str:
    rows = [f"  {n:>2}  {_load(n).TITLE}" for n in AGENTS]
    return "====== AGENT ARMY: 31 агент ======\n" + "\n".join(rows)


# ---------- мост Telegram -> ПК ----------
def pull_jobs(relay: str, secret: str) -> tuple:
    st, body, err = C.http(relay.rstrip("/") + "/army/pull", 20, headers={"X-Army-Secret": secret})
    if st == 200:
        try:
            return json.loads(body).get("jobs", []), ""
        except ValueError:
            return [], "ответ /army/pull не JSON"
    hints = {403: "секрет не совпал с ARMY_SHARED_SECRET на Render", 404: "эндпоинт /army/pull не подключён в webhook_server.py",
             503: "на Render не задан ARMY_SHARED_SECRET"}
    return [], hints.get(st, err or f"HTTP {st}")


def execute_job(job: dict) -> None:
    try:
        n, act = int(job["agent"]), bool(job.get("act"))
        nums = parse_numbers(str(n))
    except (KeyError, ValueError, TypeError) as e:
        C.notify(f"❌ Неверная команда из очереди: {e}")
        return
    C.notify(f"▶️ Запускаю {'всех агентов' if n == 0 else f'агента {n}'}{' (act)' if act else ''}")
    results = run_agents(nums, C.Ctx(act=act, notify=True))
    C.notify(format_report(results))


def daemon() -> None:
    relay, secret = C.env("ARMY_RELAY_URL"), C.env("ARMY_SHARED_SECRET")
    print("Демон запущен. Ctrl+C для выхода.")
    print("Мост Telegram:", "включён" if relay and secret else "выключен (нет ARMY_RELAY_URL / ARMY_SHARED_SECRET, см. setup_relay.py)")
    last = {"heal": 0.0, "watch": 0.0}
    last_err = ""
    while True:
        now = time.time()
        if relay and secret:
            jobs, err = pull_jobs(relay, secret)
            if err and err != last_err:
                print(f"[мост] {err}")
                C.log(f"relay: {err}")
            last_err = err
            for job in jobs:
                execute_job(job)
        if now - last["heal"] >= 60:
            run_one(12, C.Ctx(notify=True))
            last["heal"] = time.time()
        if now - last["watch"] >= 300:
            run_one(8, C.Ctx(notify=True))
            last["watch"] = time.time()
        time.sleep(30)


def main(argv: list) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass
    flags = {a for a in argv if a.startswith("--")}
    pos = [a for a in argv if not a.startswith("--")]
    if not pos or pos[0] in ("-h", "help"):
        print(__doc__)
        return 0
    cmd = pos[0]
    ctx = C.Ctx(act="--act" in flags, notify="--notify" in flags, args=[])
    if cmd == "list":
        print(listing())
        return 0
    if cmd == "daemon":
        try:
            daemon()
        except KeyboardInterrupt:
            return 0
    if cmd in ("run", "all"):
        try:
            nums = parse_numbers(pos[1] if cmd == "run" and len(pos) > 1 else "all")
        except (ValueError, IndexError) as e:
            print(f"Ошибка: {e}")
            return 2
        results = run_agents(nums, ctx)
        text = format_report(results)
        print(text)
        for r in results:
            if len(nums) == 1 or r.status != C.OK:
                for d in r.details:
                    print(f"    {r.agent:02d} {d}")
        if ctx.notify:
            ok, how = C.notify(text)
            print(f"Telegram: {'отправлено (' + how + ')' if ok else 'НЕ отправлено: ' + how}")
        return 1 if any(r.status == C.FAIL for r in results) else 0
    print(f"Неизвестная команда: {cmd}\n{__doc__}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
