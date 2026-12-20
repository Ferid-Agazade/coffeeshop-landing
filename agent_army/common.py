"""Общие утилиты армии агентов. Только stdlib, Python 3.9+."""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(os.environ.get("ARMY_ROOT") or Path(__file__).resolve().parents[1]).resolve()
ARMY = ROOT / "agent_army"
SITES = ROOT / "sites_workspace"
LOGS = ARMY / "logs"
STATE = ARMY / "state"
REPORTS = ARMY / "reports"
BACKUPS = ARMY / "backups"

OK, WARN, FAIL, SKIP = "OK", "WARN", "FAIL", "SKIP"
RANK = {OK: 0, SKIP: 0, WARN: 1, FAIL: 2}
ICON = {OK: "✅", WARN: "⚠️", FAIL: "❌", SKIP: "⏭"}

DEFAULT_CONFIG = {
    "owner_repo": "Ferid-Agazade/Ember-bloom-cooffee",
    "chat_id": "1646307627",
    "reference_site": "agency-baku",
    "expected_sites": 8,
    "bot_username": "ferid_claude_helper_bot",
    "render_url": "",
    "pages_overrides": {},
    "sender_name": "",
    "demo_by_keyword": {
        "кофе": "ember-bloom", "парфюм": "niche-perfume-baku",
        "детейлинг": "detailing-baku", "автомойк": "detailing-baku",
    },
    "services": [
        {"name": "FreeLLMAPI", "port": 4789, "exe_name": "FreeLLMAPI.exe", "exe_path": ""},
        {"name": "smart_shield_proxy", "port": 8089, "script": "scripts/smart_shield_proxy.py"},
    ],
    "backup_keep": 7,
    "backup_extra_dir": "",
    "backup_max_file_mb": 25,
}

_ENV_CACHE: dict | None = None
_TOKEN_RX = re.compile(r"bot\d{6,}:[A-Za-z0-9_-]{20,}")


@dataclass
class Ctx:
    act: bool = False
    notify: bool = False
    args: list = field(default_factory=list)


@dataclass
class Result:
    agent: int
    name: str
    status: str = OK
    summary: str = ""
    details: list = field(default_factory=list)
    changed: list = field(default_factory=list)
    secs: float = 0.0

    def bump(self, status: str, line: str | None = None) -> None:
        if RANK[status] > RANK[self.status]:
            self.status = status
        if line:
            self.details.append(f"{ICON[status]} {line}")


def redact(s: str) -> str:
    return _TOKEN_RX.sub("bot***", str(s))


def log(msg: str) -> None:
    try:
        LOGS.mkdir(parents=True, exist_ok=True)
        with open(LOGS / f"army_{dt.date.today():%Y%m%d}.log", "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {redact(msg)}\n")
    except OSError:
        pass


# ---------- config / env / state ----------
def dotenv() -> dict:
    global _ENV_CACHE
    if _ENV_CACHE is None:
        d: dict = {}
        f = ROOT / ".env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                if k.startswith("export "):
                    k = k[7:].strip()
                d[k] = v.strip().strip('"').strip("'")
        _ENV_CACHE = d
    return _ENV_CACHE


def reset_env_cache() -> None:
    global _ENV_CACHE
    _ENV_CACHE = None


def env(*names: str, default: str = "") -> str:
    for n in names:
        v = os.environ.get(n) or dotenv().get(n)
        if v:
            return v
    return default


def config() -> dict:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    f = ARMY / "config.json"
    if f.is_file():
        try:
            cfg.update(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, ValueError) as e:
            log(f"config.json не читается: {e}")
    else:
        try:
            ARMY.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass
    return cfg


def load_state(name: str) -> dict:
    f = STATE / f"{name}.json"
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(name: str, obj: dict) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------- files ----------
def is_protected(p) -> bool:
    p = Path(p).resolve()
    ref = (SITES / config()["reference_site"] / "index.html").resolve()
    glob_settings = (Path.home() / ".claude" / "settings.json").resolve()
    return p in (ref, glob_settings)


def read_text(path, limit: int = 4_000_000) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read(limit)
    except OSError:
        return ""


def safe_write_text(path, text: str) -> None:
    """Запись с запретом на защищённые файлы и копией оригинала в agent_army/backups/edits."""
    path = Path(path)
    if is_protected(path):
        raise PermissionError(f"защищённый файл, запись запрещена: {path}")
    if path.exists():
        try:
            rel = path.resolve().relative_to(ROOT)
        except ValueError:
            rel = Path(path.name)
        dst = BACKUPS / "edits" / f"{rel.as_posix().replace('/', '__')}.{dt.datetime.now():%Y%m%d_%H%M%S}.bak"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def site_dirs() -> list:
    if not SITES.is_dir():
        return []
    return sorted(p for p in SITES.iterdir() if p.is_dir() and not p.name.startswith((".", "_")))


def ensure_gitignore(lines: list) -> list:
    f = ROOT / ".gitignore"
    cur = f.read_text(encoding="utf-8", errors="ignore") if f.is_file() else ""
    have = {x.strip() for x in cur.splitlines()}
    add = [x for x in lines if x not in have]
    if add:
        with open(f, "a", encoding="utf-8", newline="\n") as fh:
            if cur and not cur.endswith("\n"):
                fh.write("\n")
            fh.write("\n".join(add) + "\n")
    return add


# ---------- network / processes ----------
def http(url: str, timeout: float = 12, method: str = "GET", data: bytes | None = None, headers: dict | None = None):
    """-> (status|None, body, error). Токены в тексте ошибок вычищаются."""
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": "agent-army/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(2_000_000).decode("utf-8", "ignore"), ""
    except urllib.error.HTTPError as e:
        try:
            body = e.read(20000).decode("utf-8", "ignore")
        except Exception:
            body = ""
        return e.code, body, f"HTTP {e.code}"
    except Exception as e:  # сеть, DNS, таймаут, SSL
        return None, "", redact(f"{type(e).__name__}: {e}")


def run(args: list, timeout: int = 60, cwd=None):
    """-> (returncode, stdout+stderr). 127 = нет программы, 124 = таймаут."""
    try:
        p = subprocess.run([str(a) for a in args], cwd=str(cwd or ROOT), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, f"не найдено: {args[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"таймаут {timeout}с: {' '.join(map(str, args))}"


def git(*args: str, timeout: int = 60):
    if "push" in args and any(a in ("--force", "-f", "--force-with-lease", "--force-if-includes") or a.startswith("+")
                              for a in args):
        raise ValueError("force-push запрещён правилами проекта")
    return run(["git", *args], timeout=timeout)


def port_open(port: int, host: str = "127.0.0.1", timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def bot_token() -> str:
    return env("TELEGRAM_BOT_TOKEN", "BOT_TOKEN", "TELEGRAM_TOKEN")


# ---------- Telegram ----------
def notify(text: str, chat_id: str | None = None):
    """-> (ok, канал/причина). ARMY_NO_NOTIFY=1 глушит отправку (тесты)."""
    if os.environ.get("ARMY_NO_NOTIFY") == "1":
        return False, "отключено ARMY_NO_NOTIFY"
    text = text[:4000]
    chat = chat_id or env("TELEGRAM_CHAT_ID", "ARMY_CHAT_ID") or config()["chat_id"]
    token = bot_token()
    reason = "токен не найден в окружении и .env"
    if token:
        body = urllib.parse.urlencode({"chat_id": chat, "text": text}).encode()
        st, _, err = http(f"https://api.telegram.org/bot{token}/sendMessage", 15, "POST", body,
                          {"Content-Type": "application/x-www-form-urlencoded"})
        if st == 200:
            return True, "api"
        reason = f"api: {err or st}"
    script = ROOT / "scripts" / "notify_telegram.py"
    if script.is_file():
        rc, out = run([sys.executable, script, text], 40)
        if rc == 0:
            return True, "scripts/notify_telegram.py"
        reason += f"; notify_telegram.py rc={rc}: {redact(out.strip()[-120:])}"
    log(f"notify не отправлен: {reason}")
    return False, reason


def alert_on_change(key: str, healthy: bool, text_down: str, text_up: str) -> bool:
    """Шлёт алерт только при смене состояния (без спама каждую минуту). -> True если отправлено."""
    st = load_state("alerts")
    prev = st.get(key, True)
    st[key] = healthy
    save_state("alerts", st)
    if healthy == prev:
        return False
    ok, _ = notify(text_up if healthy else text_down)
    return ok
