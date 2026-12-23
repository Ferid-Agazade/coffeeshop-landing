"""Role 28. Аналитик конверсии"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 28, "metrics", "Аналитик конверсии"


def local(d):
    """Найди потерю заявок."""

    visits, clicks, orders = [int(d.get(k, 0)) for k in ('visits', 'clicks', 'orders')]
    if not visits >= clicks >= orders >= 0:
        raise ValueError()
    def pct(a, b):
        return round(100 * a / b, 2) if b else None
    return dict(click_pct=pct(clicks, visits), order_per_click_pct=pct(orders, clicks), conversion_pct=pct(orders, visits),
                lost_before_click=visits - clicks, lost_after_click=clicks - orders)


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 28, 'Аналитик конверсии', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        r = report['result']
        res.details.append(f"Визиты→Клики: {r.get('click_pct')}%, Клики→Заявки: {r.get('order_per_click_pct')}%, Общая: {r.get('conversion_pct')}%")
        res.details.append(f"Потеряно до клика: {r.get('lost_before_click', 0)}, после клика: {r.get('lost_after_click', 0)}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
