"""Агент 01: проверка витрин в sites_workspace/ и их копий на GitHub Pages."""
from __future__ import annotations

import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agent_army import common as C

NUM, NAME, TITLE = 1, "showcase", "Витрины: sites_workspace/ и GitHub Pages"
SKIP_SCHEMES = ("http", "//", "mailto:", "tel:", "data:", "javascript:", "#", "whatsapp:")


def _norm(s: str) -> str:
    return hashlib.sha1(s.replace("\r\n", "\n").strip().encode("utf-8", "ignore")).hexdigest()


def _pages_candidates(slug: str, cfg: dict, base: str) -> list:
    if slug in cfg.get("pages_overrides", {}):
        return [cfg["pages_overrides"][slug]]
    owner = cfg["owner_repo"].split("/")[0].lower()
    return [f"https://{owner}.github.io/{slug}/", f"{base}{slug}/", f"{base}sites_workspace/{slug}/"]


def _pages_base(cfg: dict) -> str:
    rc, out = C.run(["gh", "api", f"repos/{cfg['owner_repo']}/pages", "--jq", ".html_url"], 25)
    if rc == 0 and out.strip().startswith("http"):
        return out.strip().rstrip("/") + "/"
    owner, name = cfg["owner_repo"].split("/")
    return f"https://{owner.lower()}.github.io/{name}/"


def _local(site: Path, res: C.Result) -> str:
    idx = site / "index.html"
    if not idx.is_file() or idx.stat().st_size == 0:
        res.bump(C.FAIL, f"{site.name}: нет index.html или он пустой")
        return ""
    html = C.read_text(idx)
    probs = []
    if not re.search(r"<title[^>]*>\s*\S", html, re.I):
        probs.append("нет <title>")
    if not re.search(r"name=[\"']viewport[\"']", html, re.I):
        probs.append("нет viewport")
    if re.search(r"lorem ipsum|\bTODO\b", html, re.I):
        probs.append("остался lorem ipsum/TODO")
    missing = []
    for ref in set(re.findall(r"(?:src|href)=[\"']([^\"'#?]+)[\"']", html)):
        if ref.lower().startswith(SKIP_SCHEMES) or ref.startswith("/"):
            continue
        if not (site / ref).exists():
            missing.append(ref)
    if missing:
        probs.append(f"битые локальные ссылки: {', '.join(sorted(missing)[:4])}")
    if probs:
        res.bump(C.WARN, f"{site.name}: " + "; ".join(probs))
    return html


def _remote(slug: str, local_html: str, cfg: dict, base: str):
    for url in _pages_candidates(slug, cfg, base):
        st, body, err = C.http(url, 15)
        if st == 200:
            if len(body) >= 1_990_000 or not local_html:
                return slug, url, "OK", ""
            same = _norm(body) == _norm(local_html)
            return slug, url, "OK" if same else "DIFF", ""
    return slug, "", "DOWN", err or "нет ответа 200"


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    cfg = C.config()
    sites = C.site_dirs()
    if not sites:
        res.bump(C.FAIL, f"папка {C.SITES} пуста или не найдена")
        res.summary = "sites_workspace/ не найден"
        return res
    exp = int(cfg["expected_sites"])
    if len(sites) != exp:
        res.bump(C.WARN, f"папок с сайтами {len(sites)}, ожидалось {exp}: {', '.join(s.name for s in sites)}")
    local = {s.name: _local(s, res) for s in sites}
    base = _pages_base(cfg)
    with ThreadPoolExecutor(max_workers=6) as ex:
        remote = list(ex.map(lambda s: _remote(s, local[s], cfg, base), local))
    urls = {}
    up = diff = 0
    for slug, url, st, err in remote:
        if st == "OK":
            up += 1; urls[slug] = url
        elif st == "DIFF":
            up += 1; diff += 1; urls[slug] = url
            res.bump(C.WARN, f"{slug}: на Pages другая версия, чем локально (не задеплоено?) {url}")
        else:
            res.bump(C.FAIL, f"{slug}: Pages не отвечает 200 ({err}); проверены 3 варианта URL, "
                             f"задай свой в config.json → pages_overrides")
    C.save_state("pages_urls", urls)
    res.summary = f"локально {len(sites)}/{exp}, Pages отвечает {up}/{len(sites)}, расхождений с локальными {diff}"
    return res
