"""Агент 06: база заведений Баку из business_system/ и персонализированные офферы.

Источники по порядку: массив в <script> файла crm_tracker.html, business_system/leads.json, *.csv.
Если CRM хранит данные только в localStorage браузера, агент их не увидит: экспортируйте в leads.json.
Офферы пишутся в agent_army/reports/offers_ГГГГММДД.md, ничего никуда не отправляется.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import sys
import urllib.parse

from agent_army import antiai
from agent_army import common as C

NUM, NAME, TITLE = 6, "crm_leads", "CRM: заведения Баку и офферы"
LIMIT = 30
K_NAME = ("name", "title", "business", "company", "название", "заведение")
K_CAT = ("category", "type", "niche", "segment", "категория", "тип", "ниша")
K_DIST = ("district", "area", "район")
K_PHONE = ("whatsapp", "phone", "tel", "телефон")
K_STATUS = ("status", "stage", "статус", "стадия")
DONE = ("won", "lost", "sent", "contacted", "closed", "отправлен", "закрыт", "отказ", "клиент", "связались")

ITEMS = [
    (("кофе", "coffee", "cafe", "кафе"), "меню с ценами"),
    (("ресторан", "restaurant", "бар", "lounge"), "меню и бронь стола через WhatsApp"),
    (("салон", "барбер", "beauty", "barber", "nail", "маникюр"), "прайс и запись через WhatsApp"),
    (("детейлинг", "автомойк", "автосервис", "detailing", "car"), "услуги с ценами и запись через WhatsApp"),
    (("парфюм", "perfume"), "каталог с фото и заказ через WhatsApp"),
    (("стомат", "клиник", "dental", "clinic"), "услуги, врачи и запись через WhatsApp"),
]


def _pick(d: dict, keys) -> str:
    low = {str(k).lower(): v for k, v in d.items()}
    for k in keys:
        if low.get(k) not in (None, ""):
            return str(low[k]).strip()
    return ""


def _array_literals(html: str):
    for m in re.finditer(r"(?:const|let|var)\s+(\w+)\s*=\s*\[", html):
        i, depth, quote = m.end() - 1, 0, None
        start = i
        while i < len(html):
            ch = html[i]
            if quote:
                if ch == "\\":
                    i += 2
                    continue
                if ch == quote:
                    quote = None
            elif ch in "\"'`":
                quote = ch
            elif ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    yield m.group(1), html[start:i + 1]
                    break
            i += 1


def _js_to_json(js: str):
    for cand in (js, re.sub(r",\s*([}\]])", r"\1",
                            re.sub(r"'", '"', re.sub(r"([{,]\s*)([A-Za-z_]\w*)\s*:", r'\1"\2":', js)))):
        try:
            return json.loads(cand)
        except ValueError:
            continue
    return None


def load_leads():
    bs = C.ROOT / "business_system"
    best = None
    crm = bs / "crm_tracker.html"
    if crm.is_file():
        for _, lit in _array_literals(C.read_text(crm, 8_000_000)):
            data = _js_to_json(lit)
            if isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
                score = sum(1 for x in data if _pick(x, K_NAME))
                if score and (best is None or score > best[0]):
                    best = (score, data, "crm_tracker.html")
    if best:
        return best[1], best[2]
    j = bs / "leads.json"
    if j.is_file():
        try:
            data = json.loads(j.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data, "leads.json"
        except ValueError as e:
            print(f"Warning: invalid JSON in leads.json: {e}")
    for f in sorted(bs.glob("*.csv")):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        if rows:
            return rows, f.name
    return [], ""


def _phone(raw: str) -> str:
    d = re.sub(r"\D", "", raw)
    if len(d) == 10 and d.startswith("0"):
        return "994" + d[1:]
    if len(d) == 9:
        return "994" + d
    return d if len(d) == 12 and d.startswith("994") else ""


def _offer(name: str, cat: str, cfg: dict, urls: dict) -> str:
    hay = f"{name} {cat}".lower()
    item = next((v for keys, v in ITEMS if any(k in hay for k in keys)), "услуги и контакты")
    slug = next((s for k, s in cfg["demo_by_keyword"].items() if k in hay), cfg["reference_site"])
    demo = urls.get(slug) or urls.get(cfg["reference_site"], "")
    hello = f"Здравствуйте! Это {cfg['sender_name']}." if cfg.get("sender_name") else "Здравствуйте!"
    parts = [hello,
             f"Делаю сайты-витрины для заведений Баку: одна страница на AZ/RU/EN, {item}"
             + ("." if "WhatsApp" in item else ", кнопка WhatsApp.")]
    if demo:
        parts.append(f"Пример для вашей ниши: {demo}")
    parts.append(f"Если интересно, пришлю черновик для «{name}».")
    return " ".join(parts)


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)

    if ctx.act:
        # Генерируем свежий пак офферов через автопилот
        autopilot = C.ROOT / "scripts" / "content_autopilot.py"
        if autopilot.is_file():
            C.run([sys.executable, autopilot, "whatsapp_pack", "--niche", "кофейня"], timeout=60)

    cfg = C.config()
    leads, src = load_leads()
    if not leads:
        res.bump(C.WARN, "данные заведений не найдены: ждал массив const X = [{...}] в crm_tracker.html, "
                         "business_system/leads.json или *.csv. Если CRM хранит всё в localStorage, "
                         "экспортируй в business_system/leads.json")
        res.summary = "база заведений не найдена"
        return res
    urls = C.load_state("pages_urls")
    todo = [x for x in leads if isinstance(x, dict) and _pick(x, K_NAME)
            and not any(d in _pick(x, K_STATUS).lower() for d in DONE)]
    out, dropped = [], 0
    for x in todo[:LIMIT]:
        name, cat, dist, ph = _pick(x, K_NAME), _pick(x, K_CAT), _pick(x, K_DIST), _phone(_pick(x, K_PHONE))
        text = _offer(name, cat, cfg, urls)
        rep = antiai.scan(text)
        if rep["hard"]:
            dropped += 1
            res.bump(C.WARN, f"оффер для «{name}» отброшен фильтром: {antiai.snippet(rep['hard'][0][1])}")
            continue
        link = f"https://wa.me/{ph}?text={urllib.parse.quote(text)}" if ph else ""
        out.append((name, cat, dist, ph, text, link))
    C.REPORTS.mkdir(parents=True, exist_ok=True)
    f = C.REPORTS / f"offers_{dt.date.today():%Y%m%d}.md"
    lines = [f"# Офферы {dt.date.today():%d.%m.%Y}", f"Источник: {src}, к контакту: {len(todo)}, в файле: {len(out)}", ""]
    for name, cat, dist, ph, text, link in out:
        meta = " · ".join(x for x in (cat, dist, ("+" + ph) if ph else "телефон не указан") if x)
        lines += [f"## {name}", meta,
                  "", text, "", f"Отправить: {link}" if link else "Отправить: нужен телефон", ""]
    with open(f, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    res.changed.append(str(f.relative_to(C.ROOT)))
    no_phone = sum(1 for o in out if not o[3])
    if no_phone:
        res.bump(C.WARN, f"{no_phone} заведений без пригодного телефона")
    res.summary = f"{len(leads)} в базе ({src}), к контакту {len(todo)}, офферов {len(out)} → {f.name}"
    return res
