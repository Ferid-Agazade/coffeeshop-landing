"""Агент 02: аудит и автозамена номеров WhatsApp / wa.me во всех витринах.

Эталон: самый частый номер в sites_workspace/<reference_site>/index.html (файл только читается).
Замена выполняется только при ctx.act и никогда не пишет в защищённые файлы.
"""
from __future__ import annotations

import re
from collections import Counter

from agent_army import common as C

NUM, NAME, TITLE = 2, "whatsapp", "WhatsApp: аудит и автозамена номеров"

PLACEHOLDER = r"[^\"'\s?&#<>]*[xXхХ]{3,}[^\"'\s?&#<>]*"
RX_LINK = re.compile(r"(?P<pre>wa\.me/|whatsapp\.com/send\?phone=)(?P<num>\+?\d{6,15}|" + PLACEHOLDER + ")")
RX_VAR = re.compile(r"(?P<pre>(?i:whatsapp|wa_?number|wa_?phone)\w*[\"']?\s*[:=]\s*[\"'])"
                    r"(?P<num>\+?\d{6,15}|[^\"']*[xXхХ]{3,}[^\"']*)(?=[\"'])")


def _digits(s: str) -> str:
    return re.sub(r"\D", "", s)


def _numbers(html: str) -> list:
    return [m.group("num") for rx in (RX_LINK, RX_VAR) for m in rx.finditer(html)]


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)
    cfg = C.config()
    ref_file = C.SITES / cfg["reference_site"] / "index.html"
    ref_nums = [_digits(n) for n in _numbers(C.read_text(ref_file)) if _digits(n) and "x" not in n.lower()]
    if not ref_nums:
        res.bump(C.FAIL, f"в эталоне {ref_file} не найден ни один номер WhatsApp")
        res.summary = "эталонный номер не найден, аудит невозможен"
        return res
    ref = Counter(ref_nums).most_common(1)[0][0]
    res.details.append(f"эталон: …{ref[-4:]} (из {cfg['reference_site']}, {len(ref_nums)} вхождений)")

    bad_total = fixed = no_wa = 0
    for site in C.site_dirs():
        if site.name == cfg["reference_site"]:
            continue
        pages = sorted(site.glob("*.html"))
        site_has = False
        for page in pages:
            html = C.read_text(page)
            found = _numbers(html)
            site_has = site_has or bool(found)
            bad = [n for n in found if _digits(n) != ref or re.search(r"[xXхХ]", n)]
            if not bad:
                continue
            bad_total += len(bad)
            kinds = ", ".join(sorted({("плейсхолдер" if re.search(r"[xXхХ]", n) else f"…{_digits(n)[-4:]}") for n in bad}))
            if ctx.act:
                def sub(m):
                    return m.group("pre") + ref if (_digits(m.group("num")) != ref or re.search(r"[xXхХ]", m.group("num"))) else m.group(0)
                new = RX_VAR.sub(sub, RX_LINK.sub(sub, html))
                if new != html:
                    try:
                        C.safe_write_text(page, new)
                        fixed += len(bad)
                        res.changed.append(str(page.relative_to(C.ROOT)))
                        res.bump(C.OK, f"{site.name}/{page.name}: заменено {len(bad)} ({kinds})")
                    except PermissionError as e:
                        res.bump(C.FAIL, str(e))
            else:
                res.bump(C.WARN, f"{site.name}/{page.name}: {len(bad)} чужих/пустых номеров ({kinds}); "
                                 f"запусти с act для автозамены")
        if pages and not site_has:
            no_wa += 1
            res.bump(C.WARN, f"{site.name}: нет ни одной ссылки wa.me")
    if bad_total and not ctx.act:
        res.summary = f"неверных номеров: {bad_total}; сайтов без WhatsApp: {no_wa}"
    elif bad_total:
        res.summary = f"заменено {fixed}/{bad_total}; сайтов без WhatsApp: {no_wa}"
        if fixed < bad_total:
            res.bump(C.FAIL)
    else:
        res.summary = f"все номера совпадают с эталоном …{ref[-4:]}; сайтов без WhatsApp: {no_wa}"
    return res
