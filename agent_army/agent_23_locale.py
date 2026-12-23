"""Role 23. Редактор RU/AZ"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 23, "locale", "Редактор RU/AZ"


def local(d):
    """Проверь совпадение цен и переменных в переводе."""

    ru, az = d.get('ru', {}), d.get('az', {})
    def tokens(s):
        return sorted(re.findall(r'\d+(?:[.,]\d+)?|\{\{[^}]+\}\}', s))
    return dict(keys=len(ru.keys() | az.keys()), missing_ru=sorted(az.keys() - ru.keys()), missing_az=sorted(ru.keys() - az.keys()),
                mismatch=sorted(k for k in ru.keys() & az.keys() if tokens(ru[k]) != tokens(az[k]) or not ru[k] or not az[k]))


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 23, 'Редактор RU/AZ', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        mismatch = report['result'].get('mismatch', [])
        missing_ru = report['result'].get('missing_ru', [])
        missing_az = report['result'].get('missing_az', [])
        if mismatch:
            res.bump(C.WARN, f"Расхождения в ключах: {', '.join(mismatch[:4])}")
        if missing_ru:
            res.bump(C.WARN, f"Нет RU для: {', '.join(missing_ru[:4])}")
        if missing_az:
            res.bump(C.WARN, f"Нет AZ для: {', '.join(missing_az[:4])}")
        if not (mismatch or missing_ru or missing_az):
            res.details.append("Переводы синхронизированы")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
