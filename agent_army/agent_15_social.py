"""Role 15. Надзиратель соцсетей"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 15, "social", "Надзиратель соцсетей"


def local(d):
    """Найди публикации без ответа."""

    today = date.fromisoformat(d.get('today', date.today().isoformat()))
    rows = d.get('posts', [])
    queue = []
    for x in rows:
        age = (today - date.fromisoformat(x['date'])).days
        flags = []
        if age > 0 and not x.get('published'):
            flags.append('Просрочено')
        if x.get('unanswered', 0) > 0:
            flags.append('Есть вопросы')
        if not x.get('cta'):
            flags.append('Добавьте способ связи')
        if flags:
            queue.append(dict(id=x['id'], flags=flags))
    return dict(checked=len(rows), queue=queue, required='posts[].id + date')


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 15, 'Надзиратель соцсетей', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        checked = report['result'].get('checked', 0)
        queue = report['result'].get('queue', [])
        res.details.append(f"Проверено постов: {checked}, в очереди: {len(queue)}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
