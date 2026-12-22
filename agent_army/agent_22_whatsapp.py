"""Role 22. Редактор заявок WhatsApp"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Проверь текст заявки."""

    number=re.sub(r'[\s()+-]','',d.get('phone',''))
    if number and not re.fullmatch('994[0-9]{9}',number):
        raise ValueError()
    text=clean(d.get('message','Здравствуйте. Подскажите ближайшую дату для записи.'))
    if not text:
        raise ValueError()
    return dict(url='https://wa.me/'+number+'?text='+quote(text,safe=''),choose_recipient=not number,
                target='_blank',rel='noopener noreferrer')


def run(ctx):
    return run_role(ctx,22,'Редактор заявок WhatsApp',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
