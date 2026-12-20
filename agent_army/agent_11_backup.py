"""Агент 11: резервная копия конфигураций и витрин в zip (с ротацией).

В архив не попадают: .env (секреты), .git, node_modules, видео, файлы крупнее backup_max_file_mb,
каталоги logs/state/backups. Целостность проверяется zipfile.testzip().
Всегда делает копию: резервирование и есть работа агента.
"""
from __future__ import annotations

import datetime as dt
import shutil
import zipfile
from pathlib import Path

from agent_army import common as C

NUM, NAME, TITLE = 11, "backup", "Резервная копия конфигов и витрин"
ROOT_DIRS = (".github", "scripts", "bot", "agent_army", "business_system", "sites_workspace", "content_factory", "src")
ROOT_GLOBS = ("*.md", "*.txt", "*.yaml", "*.yml", "*.json", "*.toml", "*.bat", "*.ps1", "*.py", ".env.example", ".gitignore")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "backups", "logs", "state", ".venv", "venv", "dist", "sessions"}
SKIP_EXT = {".mp4", ".mov", ".mkv", ".avi", ".pyc"}


def _files(max_bytes: int, skipped: list):
    seen = set()
    cands = [C.ROOT / d for d in ROOT_DIRS if (C.ROOT / d).is_dir()]
    for base in cands:
        for p in base.rglob("*"):
            if p.is_file():
                yield p
    for g in ROOT_GLOBS:
        for p in C.ROOT.glob(g):
            if p.is_file():
                yield p


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    cfg = C.config()
    max_bytes = int(cfg["backup_max_file_mb"]) * 1024 * 1024
    C.BACKUPS.mkdir(parents=True, exist_ok=True)
    out = C.BACKUPS / f"army_backup_{dt.datetime.now():%Y%m%d_%H%M%S}.zip"
    skipped, seen, n = [], set(), 0
    try:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for p in _files(max_bytes, skipped):
                rel = p.relative_to(C.ROOT)
                if p in seen or p.name == ".env" or SKIP_DIRS & set(rel.parts[:-1]) or p.suffix.lower() in SKIP_EXT:
                    continue
                seen.add(p)
                try:
                    if p.stat().st_size > max_bytes:
                        skipped.append(f"{rel.as_posix()} (> {cfg['backup_max_file_mb']} МБ)")
                        continue
                    z.write(p, rel.as_posix())
                    n += 1
                except OSError as e:
                    skipped.append(f"{rel.as_posix()} ({e.__class__.__name__})")
        with zipfile.ZipFile(out) as z:
            bad = z.testzip()
        if bad:
            res.bump(C.FAIL, f"архив повреждён, первый плохой файл: {bad}")
            return res
    except OSError as e:
        res.bump(C.FAIL, f"не удалось создать архив: {e}")
        res.summary = "бэкап не создан"
        return res
    res.changed.append(str(out.relative_to(C.ROOT)))
    extra = cfg.get("backup_extra_dir")
    if extra:
        try:
            Path(extra).mkdir(parents=True, exist_ok=True)
            shutil.copy2(out, Path(extra) / out.name)
            res.details.append(f"✅ копия в {extra}")
        except OSError as e:
            res.bump(C.WARN, f"копия в {extra} не удалась: {e}")
    else:
        res.bump(C.WARN, "архив лежит на том же диске, что и проект; задай config.json → backup_extra_dir "
                         "(другой диск или облачная папка), иначе при потере диска пропадёт всё")
    olds = sorted(C.BACKUPS.glob("army_backup_*.zip"))
    for old in olds[: max(0, len(olds) - int(cfg["backup_keep"]))]:
        try:
            old.unlink()
        except OSError as e:
            print(f"Warning: could not delete old backup {e.filename}: {e}")
    if skipped:
        res.bump(C.WARN, f"пропущено файлов: {len(skipped)}, например {skipped[0]}")
    res.summary = f"{n} файлов, {out.stat().st_size / 1024 / 1024:.1f} МБ → {out.name}"
    return res
