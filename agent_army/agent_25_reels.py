"""Role 25. Режиссёр Reels"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Уточни первый кадр ролика."""

    service=clean(d.get('service','Сайт для кофейни'))
    price=d.get('price',90)
    return dict(format='1080x1920',shots=[
        dict(start=0,end=2,caption=f'{service} за {price} AZN?',shot='Покажите первый экран на телефоне.'),
        dict(start=2,end=9,caption='Цена видна сразу',shot='Откройте карточку услуги.'),
        dict(start=9,end=16,caption='Заявка в WhatsApp',shot='Покажите текст заявки до отправки.')])


def run(ctx):
    return run_role(ctx,25,'Режиссёр Reels',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
