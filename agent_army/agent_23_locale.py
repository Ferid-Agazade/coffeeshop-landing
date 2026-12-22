"""Role 23. Редактор RU/AZ"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Проверь совпадение цен и переменных в переводе."""

    ru,az=d.get('ru',{}),d.get('az',{})
    def tokens(s):
        return sorted(re.findall(r'\d+(?:[.,]\d+)?|\{\{[^}]+\}\}',s))
    return dict(keys=len(ru.keys()|az.keys()),missing_ru=sorted(az.keys()-ru.keys()),missing_az=sorted(ru.keys()-az.keys()),
                mismatch=sorted(k for k in ru.keys()&az.keys() if tokens(ru[k])!=tokens(az[k]) or not ru[k] or not az[k]))


def run(ctx):
    return run_role(ctx,23,'Редактор RU/AZ',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
