"""Role 25. Режиссёр Reels"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 25, "reels", "Режиссёр Reels"


def local(d):
    """Уточни первый кадр ролика."""

    service = clean(d.get('service', 'Сайт для кофейни'))
    price = d.get('price', 90)
    return dict(format='1080x1920', shots=[
        dict(start=0, end=2, caption=f'{service} за {price} AZN?', shot='Покажите первый экран на телефоне.'),
        dict(start=2, end=9, caption='Цена видна сразу', shot='Откройте карточку услуги.'),
        dict(start=9, end=16, caption='Заявка в WhatsApp', shot='Покажите текст заявки до отправки.')])


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 25, 'Режиссёр Reels', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        shots = report['result'].get('shots', [])
        res.details.append(f"Формат: {report['result'].get('format')}, кадров: {len(shots)}")
        for s in shots:
            res.details.append(f"  {s['start']}-{s['end']}с: {s['caption']}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
