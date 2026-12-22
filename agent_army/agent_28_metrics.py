"""Role 28. Аналитик конверсии"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Найди потерю заявок."""

    visits,clicks,orders=[int(d.get(k,0)) for k in ('visits','clicks','orders')]
    if not visits>=clicks>=orders>=0:
        raise ValueError()
    def pct(a,b):
        return round(100*a/b,2) if b else None
    return dict(click_pct=pct(clicks,visits),order_per_click_pct=pct(orders,clicks),conversion_pct=pct(orders,visits),
                lost_before_click=visits-clicks,lost_after_click=clicks-orders)


def run(ctx):
    return run_role(ctx,28,'Аналитик конверсии',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
