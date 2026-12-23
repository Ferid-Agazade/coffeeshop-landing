"""Role 21. Аналитик конкурентов Баку"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 21, "market", "Аналитик конкурентов Баку"


def local(d):
    """Сравни только указанные цены на одну услугу."""

    rows = [x for x in d.get('competitors', []) if x.get('service') == d.get('service') and x.get('source')]
    prices = [float(x['price']) for x in rows]
    if any(v < 0 or not math.isfinite(v) for v in prices):
        raise ValueError()
    if not rows:
        return dict(count=0, need='Добавьте цены в AZN и ссылки на источники для одной услуги.')
    median = statistics.median(prices)
    return dict(count=len(rows), median_azn=median, delta_azn=round(float(d['price']) - median, 2) if 'price' in d else None,
                sources=[x['source'] for x in rows])


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 21, 'Аналитик конкурентов Баку', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        res.details.append(f"Конкурентов: {report['result'].get('count', 0)}, медиана: {report['result'].get('median_azn', 0)} AZN")
        delta = report['result'].get('delta_azn')
        if delta is not None:
            res.details.append(f"Отклонение от медианы: {delta:+.2f} AZN")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
