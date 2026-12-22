"""Role 27. Редактор брифа"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Определи недостающие данные для запуска."""

    q={'brand':'Как называется компания?','service':'Что клиент может заказать?','price':'Сколько это стоит в AZN?',
       'district':'В каком районе вы работаете?','contact_ready':'Куда направлять заявки?'}
    missing=[v for k,v in q.items() if not d.get(k)]
    return dict(questions=missing,ready=not missing)


def run(ctx):
    return run_role(ctx,27,'Редактор брифа',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
