"""Агент 05: проверка и запуск scripts/reels_factory.py (Playwright + edge-tts).

Без act: статический аудит (синтаксис, slug'и сайтов, путь к шрифту, зависимости).
С act: запуск скрипта и список новых .mp4.
"""
from __future__ import annotations

import ast
import difflib
import importlib.util
import os
import re
import shutil
import sys

from agent_army import common as C

PYTHON_ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

NUM, NAME, TITLE = 5, "reels_factory", "Reels: проверка и генерация видео"
FONT = "C:/Windows/Fonts/arial.ttf"
VIDEO_DIRS = ("reels", "output", "videos", "scripts")


def _mp4s() -> dict:
    out = {}
    for d in VIDEO_DIRS:
        base = C.ROOT / d
        if base.is_dir():
            for p in base.rglob("*.mp4"):
                try:
                    out[str(p)] = p.stat().st_mtime
                except OSError as e:
                    print(f"Warning: could not stat {p}: {e}")
    return out


def audit(res: C.Result, script) -> None:
    src = C.read_text(script)
    try:
        tree = ast.parse(src, filename=str(script))
    except SyntaxError as e:
        res.bump(C.FAIL, f"синтаксис: строка {e.lineno}: {e.msg} (проверь запятые в словаре URL)")
        return
    res.details.append("✅ синтаксис чист")
    slugs = {s.name for s in C.site_dirs()}
    consts = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    bad = []
    for s in consts:
        m = re.search(r"github\.io/(?:[^/\s]+/)*?([a-z0-9]+(?:-[a-z0-9]+)+)/?(?:index\.html)?$", s)
        cand = m.group(1) if m else (s if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", s) else "")
        if cand and slugs and cand not in slugs:
            near = difflib.get_close_matches(cand, slugs, 1, 0.75)
            if near:
                bad.append(f"'{cand}' → похоже на '{near[0]}'")
    if bad:
        res.bump(C.FAIL, "возможные опечатки в slug: " + "; ".join(sorted(set(bad))))
    if "detailing-baku" in src and "detailing-baku" not in slugs:
        res.bump(C.WARN, "в скрипте есть detailing-baku, но такой папки в sites_workspace/ нет")
    font_refs = [s for s in consts if s.lower().endswith((".ttf", ".otf"))]
    if font_refs:
        if FONT not in font_refs:
            res.bump(C.WARN, f"путь к шрифту не {FONT}: {font_refs[0]}")
        if os.name == "nt" and not os.path.exists(font_refs[0]):
            res.bump(C.FAIL, f"шрифт не найден: {font_refs[0]}")
    for mod, pip in (("playwright", "playwright"), ("edge_tts", "edge-tts")):
        if importlib.util.find_spec(mod) is None:
            res.bump(C.FAIL, f"не установлен модуль {mod}: pip install {pip}")
    if "ffmpeg" in src.lower() and not shutil.which("ffmpeg"):
        res.bump(C.FAIL, "скрипт использует ffmpeg, а его нет в PATH")


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    script = C.ROOT / "scripts" / "reels_factory.py"
    if not script.is_file():
        res.bump(C.FAIL, f"нет {script}")
        res.summary = "reels_factory.py не найден"
        return res
    audit(res, script)
    if res.status == C.FAIL:
        res.summary = "аудит не пройден, запуск пропущен"
        return res
    if not ctx.act:
        res.summary = "аудит пройден; для рендера и генерации запусти с act"
        return res

    # Автопилот контента перед рендером
    autopilot = C.ROOT / "scripts" / "content_autopilot.py"
    if autopilot.is_file():
        C.run([sys.executable, autopilot, "reels_pack", "--niche", "кофейня"], timeout=60)

    before = _mp4s()
    rc, out = C.run([sys.executable, script, *ctx.args], 1800)
    new = [p for p, t in _mp4s().items() if p not in before or t > before[p]]
    res.changed = [os.path.relpath(p, C.ROOT) for p in new]
    if rc != 0:
        tail = " | ".join(out.strip().splitlines()[-3:])
        res.bump(C.FAIL, f"скрипт завершился с кодом {rc}: {tail[:300]}")
        res.summary = f"рендер упал (код {rc})"
    else:
        res.summary = f"рендер завершён, новых/обновлённых видео: {len(new)}"
        if not new:
            res.bump(C.WARN, f"код 0, но новых .mp4 не найдено в {', '.join(VIDEO_DIRS)}")
    return res
