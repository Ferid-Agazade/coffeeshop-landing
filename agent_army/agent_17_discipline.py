"""Role 17. Ревизор дисциплины"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Определи ближайшую просроченную задачу."""

    now=date.fromisoformat(d.get('today',date.today().isoformat()))
    tasks=[dict(task=x['name'],days_late=(now-date.fromisoformat(x['due'])).days) for x in d.get('tasks',[]) if not x.get('done')]
    tasks.sort(key=lambda x:-x['days_late'])
    return dict(open=len(tasks),overdue=[x for x in tasks if x['days_late']>0],next_task=tasks[0] if tasks else None)


def run(ctx):
    return run_role(ctx,17,'Ревизор дисциплины',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
