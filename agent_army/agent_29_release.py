"""Role 29. Контроль запуска"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 29, "release", "Контроль запуска"


def local(d):
    """Укажи причину задержки публикации."""

    required = ['mobile_ok', 'links_ok', 'prices_ok', 'translation_ok', 'owner_approved']
    blockers = [k for k in required if d.get(k) is not True]
    for link in d.get('links', []):
        parsed = urlsplit(link)
        if parsed.scheme != 'https' or not parsed.hostname or '{{' in link or (parsed.hostname == 'wa.me' and not parse_qs(parsed.query).get('text')):
            blockers.append('link_' + str(d['links'].index(link)))
    if not d.get('links'):
        blockers.append('links')
    return dict(ready=not blockers, blockers=blockers)


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 29, 'Контроль запуска', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        ready = report['result'].get('ready', False)
        blockers = report['result'].get('blockers', [])
        res.details.append(f"Готов к запуску: {ready}")
        if blockers:
            res.details.append("Блокеры: " + ", ".join(blockers))
            res.bump(C.WARN, f"Блокеров: {len(blockers)}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
