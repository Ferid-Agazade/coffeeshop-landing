"""Role 17. Ревизор дисциплины"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 17, "discipline", "Ревизор дисциплины"


def local(d):
    """Определи ближайшую просроченную задачу."""

    now = date.fromisoformat(d.get('today', date.today().isoformat()))
    tasks = [dict(task=x['name'], days_late=(now - date.fromisoformat(x['due'])).days) for x in d.get('tasks', []) if not x.get('done')]
    tasks.sort(key=lambda x: -x['days_late'])
    return dict(open=len(tasks), overdue=[x for x in tasks if x['days_late'] > 0], next_task=tasks[0] if tasks else None)


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 17, 'Ревизор дисциплины', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        open_tasks = report['result'].get('open', 0)
        overdue = report['result'].get('overdue', [])
        res.details.append(f"Открытых задач: {open_tasks}, просрочено: {len(overdue)}")
        next_task = report['result'].get('next_task')
        if next_task:
            res.details.append(f"Следующая: {next_task['task']} (просрочено {next_task['days_late']} дн.)")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
