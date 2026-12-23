"""Role 13. Арт-директор"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 13, "art", "Арт-директор"


def local(d):
    """Проверь читаемость первого экрана."""

    def lum(h):
        rgb = bytes.fromhex(h.lstrip('#'))
        if len(rgb) != 3:
            raise ValueError()
        def linear(v):
            return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
        return sum(linear(v/255)*k for v,k in zip(rgb,(.2126,.7152,.0722)))
    a,b = sorted(map(lum,[d.get('fg','#111111'),d.get('bg','#FFFFFF')]))
    ratio = (b+.05)/(a+.05)
    return dict(contrast=round(ratio,2),normal_text_ok=ratio>=4.5,
        suggested_fg='#000000' if lum(d.get('bg','#FFFFFF'))>.179 else '#FFFFFF',
        layout='Фото справа. Слева оставьте 40% под заголовок.' if d.get('width',1280)>=768 else 'Поставьте кнопку под ценой. Фото перенесите ниже.')


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 13, 'Арт-директор', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        res.details.append(f"Контраст: {report['result'].get('contrast')}, текст OK: {report['result'].get('normal_text_ok')}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
