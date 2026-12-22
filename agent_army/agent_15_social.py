"""Role 15. Надзиратель соцсетей"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean

def local(d):
    """Найди публикации без ответа."""

    today=date.fromisoformat(d.get('today',date.today().isoformat()))
    rows=d.get('posts',[])
    queue=[]
    for x in rows:
        age=(today-date.fromisoformat(x['date'])).days
        flags=[]
        if age>0 and not x.get('published'):
            flags.append('Просрочено')
        if x.get('unanswered',0)>0:
            flags.append('Есть вопросы')
        if not x.get('cta'):
            flags.append('Добавьте способ связи')
        if flags:
            queue.append(dict(id=x['id'],flags=flags))
    return dict(checked=len(rows),queue=queue,required='posts[].id + date')


def run(ctx):
    return run_role(ctx,15,'Надзиратель соцсетей',local)

if __name__ == "__main__":
    raise SystemExit(cli(run))
