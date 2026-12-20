"""Агент 09: диагностика и перезапуск упавших GitHub Actions через gh CLI.

Для каждого workflow берётся последний запуск. Упавшие: хвост лога + классификация.
Перезапуск (act) только если причина похожа на временную (сеть, 5xx, rate limit). Ошибки кода,
путей и отсутствующих секретов перезапуском не лечатся, агент называет причину и не жжёт минуты Actions.
Локальный лист: пути к .py в workflow существуют, секреты из secrets.X заведены в репозитории.
"""
from __future__ import annotations

import json
import re

from agent_army import common as C

NUM, NAME, TITLE = 9, "github_ci", "GitHub Actions: диагностика и перезапуск"
TRANSIENT = re.compile(r"ECONNRESET|ETIMEDOUT|timed out|Temporary failure|503|502|504|rate limit|"
                       r"Could not resolve host|connection reset|TLS handshake|runner.*lost", re.I)
KEY = re.compile(r"telegram cloud assistant|morning|утр", re.I)


def lint_workflows(res: C.Result, repo: str) -> None:
    wf_dir = C.ROOT / ".github" / "workflows"
    files = sorted(list(wf_dir.glob("*.yml")) + list(wf_dir.glob("*.yaml"))) if wf_dir.is_dir() else []
    if not files:
        res.bump(C.WARN, "в .github/workflows/ нет файлов")
        return
    rc, out = C.run(["gh", "secret", "list", "-R", repo], 25)
    have = {l.split()[0] for l in out.splitlines() if l.strip()} if rc == 0 else None
    for f in files:
        txt = C.read_text(f)
        for p in sorted(set(re.findall(r"(?:python3?|py)\s+(?:-\w+\s+)?([\w./\\-]+\.py)", txt))):
            if not (C.ROOT / p.replace("\\", "/")).is_file():
                res.bump(C.FAIL, f"{f.name}: путь {p} не существует в репозитории")
        if have is not None:
            miss = sorted({s for s in re.findall(r"secrets\.([A-Za-z0-9_]+)", txt)} - have - {"GITHUB_TOKEN"})
            if miss:
                res.bump(C.FAIL, f"{f.name}: в репозитории нет секретов {', '.join(miss)}")


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    repo = C.config()["owner_repo"]
    rc, out = C.run(["gh", "auth", "status"], 20)
    if rc == 127:
        res.bump(C.FAIL, "gh CLI не установлен (https://cli.github.com)")
        res.summary = "gh не найден"
        return res
    if rc != 0:
        res.bump(C.FAIL, "gh не авторизован: выполни gh auth login")
        res.summary = "gh без авторизации"
        return res
    lint_workflows(res, repo)
    rc, out = C.run(["gh", "run", "list", "-R", repo, "--limit", "40", "--json",
                     "databaseId,workflowName,status,conclusion,createdAt,url"], 40)
    if rc != 0:
        res.bump(C.FAIL, f"gh run list: {out.strip()[:200]}")
        res.summary = "не удалось получить запуски"
        return res
    runs = json.loads(out or "[]")
    latest: dict = {}
    for r in runs:
        latest.setdefault(r["workflowName"], r)
    failed = [r for r in latest.values() if r.get("conclusion") == "failure"]
    reran = 0
    for r in failed:
        rc, log = C.run(["gh", "run", "view", str(r["databaseId"]), "-R", repo, "--log-failed"], 60)
        tail = " | ".join(l.split("\t")[-1].strip() for l in log.strip().splitlines()[-4:])[:400]
        transient = bool(TRANSIENT.search(log))
        mark = " [ключевой]" if KEY.search(r["workflowName"]) else ""
        res.bump(C.FAIL, f"{r['workflowName']}{mark}: упал {r['createdAt']}. {'Похоже на временный сбой. ' if transient else 'Не временный сбой, перезапуск не поможет. '}"
                         f"Хвост: {tail} {r['url']}")
        if ctx.act and transient:
            rc2, o2 = C.run(["gh", "run", "rerun", str(r["databaseId"]), "-R", repo, "--failed"], 40)
            if rc2 == 0:
                reran += 1
                res.changed.append(f"rerun {r['databaseId']}")
            else:
                res.bump(C.WARN, f"rerun {r['databaseId']} не принят: {o2.strip()[:160]}")
    running = sum(1 for r in latest.values() if r.get("status") in ("in_progress", "queued"))
    res.summary = (f"workflow: {len(latest)}, последний запуск упал у {len(failed)}, в работе {running}, "
                   f"перезапущено {reran}")
    return res
