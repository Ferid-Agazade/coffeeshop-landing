"""Role 22. Редактор заявок WhatsApp"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 22, "whatsapp", "Редактор заявок WhatsApp"


def local(d):
    """Проверь текст заявки."""

    number = re.sub(r'[\s()+-]', '', d.get('phone', ''))
    if number and not re.fullmatch('994[0-9]{9}', number):
        raise ValueError()
    text = clean(d.get('message', 'Здравствуйте. Подскажите ближайшую дату для записи.'))
    if not text:
        raise ValueError()
    return dict(url='https://wa.me/' + number + '?text=' + quote(text, safe=''), choose_recipient=not number,
                target='_blank', rel='noopener noreferrer')


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 22, 'Редактор заявок WhatsApp', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        res.details.append(f"URL: {report['result'].get('url', '')[:80]}")
        res.details.append(f"Выбор получателя: {report['result'].get('choose_recipient', False)}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
