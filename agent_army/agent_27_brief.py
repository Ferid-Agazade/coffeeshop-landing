"""Role 27. Редактор брифа"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 27, "brief", "Редактор брифа"


def local(d):
    """Определи недостающие данные для запуска."""

    q = {'brand': 'Как называется компания?', 'service': 'Что клиент может заказать?', 'price': 'Сколько это стоит в AZN?',
         'district': 'В каком районе вы работаете?', 'contact_ready': 'Куда направлять заявки?'}
    missing = [v for k, v in q.items() if not d.get(k)]
    return dict(questions=missing, ready=not missing)


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 27, 'Редактор брифа', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        missing = report['result'].get('questions', [])
        res.details.append(f"Готов: {report['result'].get('ready', False)}, не хватает: {len(missing)}")
        if missing:
            res.details.append("Вопросы: " + "; ".join(missing[:3]))
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
