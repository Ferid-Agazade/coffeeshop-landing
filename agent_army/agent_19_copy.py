"""Role 19. Контент-копирайтер Баку"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Улучши текст для клиента в Баку."""

    brand=clean(d.get('brand','Bakı'))
    place=clean(d.get('district','Bakı'))
    price=d.get('price',30)
    return dict(ru=f"{brand} · {place}\n{clean(d.get('service','Сайт для бизнеса'))} за {price} AZN. Напишите в WhatsApp, чтобы обсудить сроки.",
                az=f"{brand} · {place}\n{clean(d.get('service_az','Biznes üçün sayt'))} {price} AZN. Vaxtı dəqiqləşdirmək üçün WhatsApp-da yazın.")


def run(ctx):
    return run_role(ctx,19,'Контент-копирайтер Баку',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
