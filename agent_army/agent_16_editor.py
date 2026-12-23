"""Role 16. Анти-ИИ фильтр 80/20"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 16, "editor", "Анти-ИИ фильтр 80/20"


def local(d):
    """Сократи рекламные штампы. Сохрани факты."""

    s = d.get('text', '')
    t = clean(s)
    t, n = re.subn(r'(?i)\b(?:уникальный|инновационный|непревзойдённый|идеальный)\s+', '', t)
    pieces = [x.strip() for x in re.split(r'(?<=[.!?])\s+', t) if x.strip()]
    sales = [x for x in pieces if re.search(r'(?i)закажите|напишите|купите|запишитесь|sifariş edin|yazın', x)]
    ratio = len(sales) / max(1, len(pieces))
    return dict(edited=t, removed=n, cta_percent=round(100*ratio, 1), over_20=ratio > .2,
                review=[x for x in pieces if re.search(r',\s*[^,]+(?:\sи\s|,\s*)[^,]+', x)])


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 16, 'Анти-ИИ фильтр 80/20', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        res.details.append(f"Удалено штампов: {report['result'].get('removed', 0)}, CTA: {report['result'].get('cta_percent', 0)}%")
        if report['result'].get('over_20'):
            res.bump(C.WARN, "CTA более 20% текста")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
