"""Агент 12: самолечение локальных служб (протокол 95/5).

Трактовка 95/5: сначала автолечение (до 2 перезапусков службы за запуск, ожидание порта до 20 с),
и только оставшиеся нерешаемые случаи (~5%) уходят человеку алертом в Telegram.
Алерт шлётся при смене состояния (падение, восстановление), а не каждую минуту.
Защита от «петли»: больше 5 перезапусков одной службы за час, автоперезапуск останавливается.
Работает всегда в режиме лечения: перезапуск и есть задача агента.
Имеет возможность вызывать Claude Code для решения проблем с вёрсткой/конфигурацией.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from agent_army import common as C

NUM, NAME, TITLE = 12, "self_heal", "Самолечение 95/5: локальные службы"
MAX_PER_HOUR = 5

# Claude Code bridge path
CLAUDE_BRIDGE = C.ROOT / "scripts" / "claude_bridge.py"


def _find_exe(svc: dict):
    if svc.get("exe_path") and Path(svc["exe_path"]).is_file():
        return Path(svc["exe_path"])
    name = svc.get("exe_name", "")
    if not name:
        return None
    home = Path.home()
    roots = [C.ROOT, C.ROOT.parent, home / "Desktop", home / "Downloads", home / "Documents",
             Path(os.environ.get("LOCALAPPDATA", "")) / "Programs", Path(os.environ.get("ProgramFiles", ""))]
    for r in roots:
        if not str(r) or not r.is_dir():
            continue
        for pat in (name, f"*/{name}", f"*/*/{name}"):
            for hit in r.glob(pat):
                if hit.is_file():
                    return hit
    return None


def _command(svc: dict):
    if svc.get("script"):
        p = C.ROOT / svc["script"]
        return ([sys.executable, str(p)], C.ROOT) if p.is_file() else (None, None)
    exe = _find_exe(svc)
    return ([str(exe)], exe.parent) if exe else (None, None)


def _spawn(cmd: list, cwd, name: str) -> None:
    C.LOGS.mkdir(parents=True, exist_ok=True)
    out = open(C.LOGS / f"svc_{name}.log", "ab")
    kw: dict = {}
    if os.name == "nt":
        kw["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(cmd, cwd=str(cwd), stdout=out, stderr=out, stdin=subprocess.DEVNULL, **kw)


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    hist = C.load_state("self_heal")
    now = time.time()
    healed, dead = [], []
    for svc in C.config()["services"]:
        name, port = svc["name"], int(svc["port"])
        if C.port_open(port):
            res.details.append(f"✅ {name}: порт {port} открыт")
            C.alert_on_change(f"svc_{name}", True, "", f"✅ {name} снова работает на порту {port}")
            continue
        stamps = [t for t in hist.get(name, []) if now - t < 3600]
        if len(stamps) >= MAX_PER_HOUR:
            res.bump(C.FAIL, f"{name}: {len(stamps)} перезапусков за час, автолечение остановлено")
            dead.append(f"{name}: петля перезапусков")
            C.alert_on_change(f"svc_{name}", False, f"🚨 {name} (порт {port}) падает по кругу: {len(stamps)} перезапусков за час. Нужен человек.", "")
            continue
        cmd, cwd = _command(svc)
        if not cmd:
            res.bump(C.FAIL, f"{name}: не найден {svc.get('exe_name') or svc.get('script')}; "
                             f"задай путь в config.json → services")
            dead.append(f"{name}: не найден исполняемый файл")
            C.alert_on_change(f"svc_{name}", False, f"🚨 {name} не работает (порт {port}), и я не нашёл, чем его запускать.", "")
            continue
        up = False
        for attempt in (1, 2):
            try:
                _spawn(cmd, cwd, name)
            except OSError as e:
                res.bump(C.WARN, f"{name}: попытка {attempt} не стартовала: {e}")
                continue
            stamps.append(time.time())
            for _ in range(20):
                time.sleep(1)
                if C.port_open(port):
                    up = True
                    break
            if up:
                break
        hist[name] = stamps
        if up:
            healed.append(name)
            res.bump(C.WARN, f"{name}: был остановлен, перезапущен, порт {port} открыт")
            C.notify(f"♻️ {name} упал и был автоматически перезапущен (порт {port})")
            C.save_state("alerts", {**C.load_state("alerts"), f"svc_{name}": True})
        else:
            res.bump(C.FAIL, f"{name}: две попытки перезапуска не подняли порт {port}, см. agent_army/logs/svc_{name}.log")
            dead.append(f"{name}: не поднялся")
            C.alert_on_change(f"svc_{name}", False, f"🚨 {name} упал и не поднялся после 2 перезапусков (порт {port}). Смотри логи.", "")
    C.save_state("self_heal", hist)
    res.summary = f"вылечено: {len(healed)} {healed}; требуют человека: {len(dead)}" if (healed or dead) else "все службы работают"

    # Offer Claude Code assistance for unresolved issues (~5% cases)
    # Check if --no-claude-assist flag was passed via ctx.args
    no_claude = getattr(ctx, 'args', None) and any(str(a).startswith('--no-claude-assist') for a in ctx.args) if ctx.args else False
    if dead and not no_claude:
        # Summarize dead services
        dead_summary = "; ".join(dead[:3])
        claude_prompt = (
            f"Fix the following issue with the Coffeeshop landing project. "
            f"Services that failed self-heal: {dead_summary}. "
            f"Use scripts/claude_bridge.py to invoke Claude Code in headless mode. "
            f"Provide a fix attempt and any code changes needed."
        )
        # Queue Claude Code invocation via bridge (non-blocking, fire-and-forget)
        try:
            bridge_cmd = [sys.executable, str(CLAUDE_BRIDGE), "--prompt", claude_prompt]
            _ = subprocess.Popen(
                bridge_cmd,
                cwd=str(C.ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            _log(f"Queued Claude Code assist for: {dead_summary[:80]}")
        except Exception as e:
            _log(f"Could not queue Claude Code assist: {e}")

    return res
