"""Агент 04: контроль витрины niche-perfume-baku (рендеры, Canvas-капли, цвет #061812, WhatsApp)."""
from __future__ import annotations

import re
import struct

from agent_army import common as C

NUM, NAME, TITLE = 4, "perfume_visual", "Парфюм: рендеры, Canvas-капли, #061812"
SLUG = "niche-perfume-baku"
COLOR = "#061812"


def _png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    site = C.SITES / SLUG
    page = site / "index.html"
    if not page.is_file():
        res.bump(C.FAIL, f"нет {page}")
        res.summary = "витрина не найдена"
        return res
    html = C.read_text(page)
    low = html.lower()

    ok_img = 0
    for i in range(1, 7):
        f = site / "assets" / f"perfume-{i}.png"
        if not f.is_file() or f.stat().st_size < 1024:
            res.bump(C.FAIL, f"assets/perfume-{i}.png: нет файла или он меньше 1 КБ")
            continue
        size = _png_size(f)
        if not size:
            res.bump(C.FAIL, f"assets/perfume-{i}.png: не PNG (битая сигнатура)")
            continue
        if f"perfume-{i}.png" not in html:
            res.bump(C.FAIL, f"perfume-{i}.png лежит в assets/, но не подключён в index.html")
            continue
        ok_img += 1
    res.details.append(f"рендеры подключены и валидны: {ok_img}/6")

    if "<canvas" not in low:
        res.bump(C.FAIL, "нет элемента <canvas>")
    elif "getcontext(" not in low:
        res.bump(C.FAIL, "есть <canvas>, но нет getContext (капли не рисуются)")
    elif not re.search(r"drop|капл", low):
        res.bump(C.WARN, "Canvas есть, но в коде нет слов drop/капл: проверь, что это золотые капли")
    elif not re.search(r"gold|золот|#d4af37|#c9a|#e6c|#f0c|rgba\(\s*2[0-5]\d", low):
        res.bump(C.WARN, "капли найдены, золотой цвет в коде не распознан")

    if COLOR not in low:
        res.bump(C.FAIL, f"цвет {COLOR} нигде не используется")
    elif not re.search(rf"scrollbar-color\s*:[^;}}]*{COLOR}|::-webkit-scrollbar[^{{]*\{{[^}}]*{COLOR}", low):
        res.bump(C.WARN, f"{COLOR} есть, но не в правилах scrollbar-color / ::-webkit-scrollbar")

    if re.search(r"wa\.me/[^\"'\s?]*x{3,}", low) or "xxxx" in low:
        res.bump(C.FAIL, "в WhatsApp остался плейсхолдер xxx (запусти агент 02 с act)")
    elif "wa.me/" not in low:
        res.bump(C.WARN, "нет ссылки wa.me")

    res.summary = f"рендеры {ok_img}/6, " + ("замечаний нет" if res.status == C.OK else f"статус {res.status}")
    return res
