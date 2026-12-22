"""Role 14. Юрист по оферте"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Выяви пробелы в проекте оферты."""

    fields={'seller':'Исполнитель','service':'Объём работ','price':'Цена в AZN','deadline':'Срок сдачи',
            'payment':'Порядок оплаты','acceptance':'Приёмка','revisions':'Правки','refund':'Возврат','rights':'Права на материалы'}
    missing=[k for k in fields if not str(d.get(k,'')).strip() or d.get(k) is None]
    return dict(draft='\n'.join(label+' • '+('[уточнить]' if k in missing else clean(str(d[k]))) for k,label in fields.items()),
                missing=missing,review='Перед публикацией передайте проект юристу в Азербайджане.')


def run(ctx):
    return run_role(ctx,14,'Юрист по оферте',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
