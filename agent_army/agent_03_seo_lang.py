"""Агент 03: мета-теги, переключатели AZ/RU/EN и валюты AZN/USD/EUR (эвристики по HTML)."""
from __future__ import annotations

import html as _html
import re

from agent_army import common as C

NUM, NAME, TITLE = 3, "seo_lang", "SEO: языки AZ/RU/EN, валюты, мета-теги"


def _first(rx: str, html: str) -> str:
    m = re.search(rx, html, re.I | re.S)
    return _html.unescape(m.group(1)).strip() if m else ""


def _langs(html: str) -> set:
    found = set()
    for code in ("az", "ru", "en"):
        pats = [rf"data-lang=[\"']?{code}\b", rf"setLang\(\s*[\"']{code}[\"']", rf"lang=[\"']{code}[\"']",
                rf">\s*{code.upper()}\s*<", rf"[\"']{code}[\"']\s*:\s*\{{"]
        if any(re.search(p, html, re.I) for p in pats):
            found.add(code)
    return found


def _currencies(html: str) -> set:
    found = set()
    if re.search(r"\bAZN\b|₼|\bman\.", html):
        found.add("AZN")
    if re.search(r"\bUSD\b|\$\s?\d|\d\s?\$", html):
        found.add("USD")
    if re.search(r"\bEUR\b|€", html):
        found.add("EUR")
    return found


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    sites = C.site_dirs()
    if not sites:
        res.bump(C.FAIL, "sites_workspace/ не найден")
        res.summary = "нет сайтов"
        return res
    clean = 0
    for site in sites:
        html = C.read_text(site / "index.html")
        if not html:
            res.bump(C.FAIL, f"{site.name}: нет index.html")
            continue
        p = []
        if not re.search(r"<html[^>]+\blang=", html, re.I):
            p.append("нет <html lang>")
        title = _first(r"<title[^>]*>(.*?)</title>", html)
        if not 10 <= len(title) <= 70:
            p.append(f"title {len(title)} симв. (норма 10-70)")
        desc = _first(r"<meta[^>]+name=[\"']description[\"'][^>]*content=[\"'](.*?)[\"']", html)
        if not 50 <= len(desc) <= 170:
            p.append(f"description {len(desc)} симв. (норма 50-170)")
        if not re.search(r"property=[\"']og:title[\"']", html, re.I):
            p.append("нет og:title")
        langs = _langs(html)
        if langs != {"az", "ru", "en"}:
            p.append("языки: нет " + "/".join(sorted({"az", "ru", "en"} - langs)).upper())
        cur = _currencies(html)
        has_prices = bool(re.search(r"\d\s?(₼|€|\$|AZN|USD|EUR)|(₼|€|\$)\s?\d", html))
        if has_prices and cur != {"AZN", "USD", "EUR"}:
            p.append("валюты: нет " + "/".join(sorted({"AZN", "USD", "EUR"} - cur)))
        if p:
            res.bump(C.WARN, f"{site.name}: " + "; ".join(p))
        else:
            clean += 1
    res.summary = f"без замечаний {clean}/{len(sites)} (проверка эвристическая: ищет разметку и токены, не поведение)"
    return res
