"""Role 26. Приоритет заявок"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 26, "leads", "Приоритет заявок"


def local(d):
    """Выбери заявку для ручного ответа."""

    queue = []
    for x in d.get('leads', []):
        if x.get('closed') or x.get('opt_out'):
            continue
        score = sum(w for k, w in [('inbound', 5), ('no_site', 2), ('active', 1)] if x.get(k))
        queue.append(dict(id=x['id'], score=score))
    return dict(queue=sorted(queue, key=lambda x: -x['score']))


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 26, 'Приоритет заявок', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        queue = report['result'].get('queue', [])
        res.details.append(f"В очереди: {len(queue)}")
        if queue:
            res.details.append(f"Топ: {queue[0]['id']} (score {queue[0]['score']})")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
