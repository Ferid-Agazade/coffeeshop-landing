"""Role 20. Генератор промптов для фото и видео"""
import re, json, statistics, math
from datetime import date, timedelta
from urllib.parse import quote, urlsplit, parse_qs
if __package__:
    from .roles1329 import run_role, cli, clean
else:
    from roles1329 import run_role, cli, clean
from agent_army import common as C

NUM, NAME, TITLE = 20, "prompts", "Генератор промптов для фото и видео"


def local(d):
    """Уточни постановку света."""

    item = clean(d.get('subject', 'чашка эспрессо'))
    seconds = int(d.get('seconds', 6))
    if not 1 <= seconds <= 120:
        raise ValueError()
    light = clean(d.get('light', 'Мягкий свет из окна слева'))
    return dict(photo=f'Кадр 16:9. В правой половине кадра {item}. {light}. Слева свободное место. Без надписей.',
        video=f'Вертикальный кадр 9:16, {seconds} с. В центре {item}. {light}. Камера плавно приближается на 10%. Последнюю секунду держи кадр неподвижно.')


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    report = run_role(ctx, 20, 'Генератор промптов для фото и видео', local)
    if report.get('status') == 'ok':
        res.summary = f"OK: {report.get('source', 'local')}"
        res.details.append(f"Photo: {report['result'].get('photo', '')[:80]}")
        res.details.append(f"Video: {report['result'].get('video', '')[:80]}")
        if 'recommendation' in report:
            res.details.append(f"Рекомендация: {report['recommendation']}")
    else:
        res.bump(C.FAIL, f"агент упал: {report.get('error', 'unknown')}")
    return res

if __name__ == "__main__":
    raise SystemExit(cli(run))
