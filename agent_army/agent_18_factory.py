"""Role 18. Фабрика новых агентов"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Уточни поля входного контроля."""

    fields=d.get('required',['brand','service'])
    if not isinstance(fields,list) or not fields or not all(isinstance(k,str) and k.isidentifier() for k in fields):
        raise ValueError()
    name=d.get('new_role','Проверка брифа')
    if not isinstance(name,str):
        raise TypeError()
    src=('from agent_army.roles1329 import run_role\n'
         'def validate(data):\n    \"Проверь полноту данных.\"\n'
         f'    missing=[k for k in {fields!r} if not str(data.get(k) or "").strip()]\n'
         '    return dict(missing=missing,ready=not missing)\n'
         f'def run(ctx):\n    return run_role(ctx,0,{name!r},validate)\n')
    compile(src,'agent_custom.py','exec')
    return dict(filename='agent_custom.py',source=src,kind='Проверка обязательных полей')


def run(ctx):
    return run_role(ctx,18,'Фабрика новых агентов',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
