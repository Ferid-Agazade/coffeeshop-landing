"""Role 19. Контент-копирайтер Баку"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 19, "copy", "Контент-копирайтер Баку"


def local(d):
    """Улучши текст для клиента в Баку."""

    brand = clean(d.get('brand', 'Bakı'))
    place = clean(d.get('district', 'Bakı'))
    price = d.get('price', 30)
    return dict(ru=f"{brand} · {place}\n{clean(d.get('service','Сайт для бизнеса'))} за {price} AZN. Напишите в WhatsApp, чтобы обсудить сроки.",
                az=f"{brand} · {place}\n{clean(d.get('service_az','Biznes üçün sayt'))} {price} AZN. Vaxtı dəqiqləşdirmək üçün WhatsApp-da yazın.")


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 19, 'Контент-копирайтер Баку', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        res.details.append(f"RU: {report['result'].get('ru', '')[:80]}")
        res.details.append(f"AZ: {report['result'].get('az', '')[:80]}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
