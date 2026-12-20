"""Агент 10: проверка текстов фильтром 80/20 перед публикацией (только чтение, ничего не правит).

Сканирует sites_workspace/*/*.html и agent_army/reports/*.md. Что считается нарушением, см. antiai.py.
Азербайджанский текст не проверяется.
"""
from __future__ import annotations

from agent_army import antiai
from agent_army import common as C

NUM, NAME, TITLE = 10, "anti_ai", "Анти-ИИ фильтр 80/20"


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    targets = [(p, True) for s in C.site_dirs() for p in sorted(s.glob("*.html"))]
    targets += [(p, False) for p in sorted(C.REPORTS.glob("*.md"))] if C.REPORTS.is_dir() else []
    if not targets:
        res.bump(C.WARN, "нет файлов для проверки")
        res.summary = "проверять нечего"
        return res
    fails = warns = 0
    for path, is_html in targets:
        raw = C.read_text(path)
        rep = antiai.scan(antiai.visible_text(raw) if is_html else raw)
        v = antiai.verdict(rep)
        rel = path.relative_to(C.ROOT).as_posix()
        if v == "OK":
            continue
        sample = (rep["hard"] + rep["soft"])[:3]
        shown = "; ".join(f"[{k}] {antiai.snippet(s)}" for k, s in sample)
        if v == "FAIL":
            fails += 1
            kinds = sorted({k for k, _ in rep["hard"]})
            res.bump(C.FAIL, f"{rel}: {', '.join(kinds)} (чистых предложений {rep['clean_ratio']:.0%}). {shown}")
        else:
            warns += 1
            res.bump(C.WARN, f"{rel}: чистых предложений {rep['clean_ratio']:.0%} < 80%. {shown}")
    res.summary = f"файлов {len(targets)}: с жёсткими нарушениями {fails}, ниже порога 80% {warns}"
    return res
