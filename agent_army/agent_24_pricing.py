"""Role 24. Калькулятор тарифов"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Объясни выбор тарифа."""

    rate=150 if d.get('premium') else 90 if d.get('cart') or d.get('calculator') else 60 if d.get('catalog') else 30
    months=int(d.get('months',0))
    if months<0:
        raise ValueError()
    return dict(site_azn=rate,support_azn=30*months,total_azn=rate+30*months)


def run(ctx):
    return run_role(ctx,24,'Калькулятор тарифов',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
