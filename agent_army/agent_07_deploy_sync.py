"""Агент 07: выкладка витрин через scripts/deploy_site.py.

Без act: показывает незакоммиченные правки в sites_workspace/ и неотправленные коммиты.
С act: запускает deploy_site.py только для сайтов с изменениями. Вызов подбирается по тексту скрипта
(positional / --site / без аргументов), force-push запрещён и в самом скрипте ищется.
"""
from __future__ import annotations

import ast
import re
import sys

from agent_army import common as C

NUM, NAME, TITLE = 7, "deploy_sync", "Деплой: выкладка витрин"


def detect_cli(src: str) -> tuple:
    """-> ('positional'|'option'|'none', имя опции или '')."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "unknown", ""
    pos, opt = False, ""
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_argument" and n.args:
            a = n.args[0]
            if isinstance(a, ast.Constant) and isinstance(a.value, str):
                if not a.value.startswith("-"):
                    pos = True
                elif a.value in ("--site", "--name", "--slug", "--project", "--dir") and not opt:
                    opt = a.value
    if pos:
        return "positional", ""
    if opt:
        return "option", opt
    return ("positional", "") if "sys.argv" in src else ("none", "")


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    script = C.ROOT / "scripts" / "deploy_site.py"
    if not script.is_file():
        res.bump(C.FAIL, f"нет {script}")
        res.summary = "deploy_site.py не найден"
        return res
    src = C.read_text(script)
    if re.search(r"--force|force-with-lease|\"-f\"|'-f'", src):
        res.bump(C.WARN, "deploy_site.py содержит force-push, это противоречит правилу проекта")
    style, opt = detect_cli(src)
    rc, out = C.git("status", "--porcelain", "--", "sites_workspace")
    if rc != 0:
        res.bump(C.FAIL, f"git status: {out.strip()[:200]}")
        res.summary = "git недоступен или это не репозиторий"
        return res
    changed = sorted({m.group(1) for line in out.splitlines()
                      if (m := re.match(r"..\s+\"?sites_workspace/([^/\"]+)/", line))})
    rc2, ahead = C.git("rev-list", "--count", "@{u}..HEAD")
    unpushed = int(ahead.strip()) if rc2 == 0 and ahead.strip().isdigit() else None
    res.details.append(f"изменённых сайтов: {len(changed)} {changed}; неотправленных коммитов: "
                       f"{'неизвестно (нет upstream)' if unpushed is None else unpushed}; CLI скрипта: {style}")
    if not ctx.act:
        if changed:
            res.bump(C.WARN, "есть неразвёрнутые правки; запусти с act")
        res.summary = f"к выкладке: {len(changed)} сайтов, не запушено коммитов: {unpushed if unpushed is not None else '?'}"
        return res
    if not changed:
        res.summary = "нечего выкладывать"
        return res
    if style == "unknown":
        res.bump(C.FAIL, "не удалось разобрать deploy_site.py (синтаксис), деплой пропущен")
        res.summary = "деплой пропущен"
        return res
    calls = [[]] if style == "none" else [[s] if style == "positional" else [opt, s] for s in changed]
    fails = 0
    for extra in calls:
        rc, out = C.run([sys.executable, script, *extra], 300)
        tag = " ".join(extra) or "(без аргументов)"
        if rc == 0:
            res.bump(C.OK, f"deploy {tag}: готово")
            res.changed.append(tag)
        else:
            fails += 1
            res.bump(C.FAIL, f"deploy {tag}: код {rc}: {' | '.join(out.strip().splitlines()[-2:])[:240]}")
    res.summary = f"выложено {len(calls) - fails}/{len(calls)}"
    return res
