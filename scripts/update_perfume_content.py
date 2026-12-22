#!/usr/bin/env python3
"""Синхронизация контента для sites_workspace/niche-perfume-baku.

Создаёт/обновляет content_data.json (AZ/RU/EN, каталог 6 позиций, 18 wa.me-ссылок,
demo_prices: true), обновляет <title>, description, og:title, og:description в
index.html (с одноразовым index.html.bak), убирает длинные тире '—' и проставляет
target="_blank" rel="noopener noreferrer" на wa.me. Номер телефона подставляется из
окружения WA_PHONE или флага --phone вместо плейсхолдеров без хардкода.
"""

import json, os, re, sys, shutil
from pathlib import Path
from html import escape

SITE = Path(__file__).resolve().parent.parent / "sites_workspace" / "niche-perfume-baku"
INDEX = SITE / "index.html"
CONTENT = SITE / "content_data.json"
BAK = SITE / "index.html.bak"

# Каталог из 6 позиций (цена в AZN — демо, до подтверждения прайса)
CATALOG = [
    {"id": 1, "name": {"az": "ÉMERAUDE PRIVÉ 01", "ru": "ЭМЕРОД ПРИВЕ 01", "en": "ÉMERAUDE PRIVÉ 01"},
     "notes": {"az": "saf,jas", "ru": "шафран, жасмин", "en": "saffron, jasmine"},
     "price": {"5ml": 58, "10ml": 105, "flakon": 780}},
    {"id": 2, "name": {"az": "Creed Aventus", "ru": "Крид Авентус", "en": "Creed Aventus"},
     "notes": {"az": "ana,ber", "ru": "ананас, бергамот", "en": "pineapple, bergamot"},
     "price": {"5ml": 42, "10ml": 78, "flakon": 560}},
    {"id": 3, "name": {"az": "Tom Ford Lost Cherry", "ru": "Том Форд Лост Черри", "en": "Tom Ford Lost Cherry"},
     "notes": {"az": "che,alm", "ru": "вишня, миндаль", "en": "cherry, almond"},
     "price": {"5ml": 64, "10ml": 118, "flakon": 890}},
    {"id": 4, "name": {"az": "Amouage Interlude Man", "ru": "Амуаж Интерльюд Мэн", "en": "Amouage Interlude Man"},
     "notes": {"az": "ber,ore", "ru": "бергамот, орегано", "en": "bergamot, oregano"},
     "price": {"5ml": 46, "10ml": 85, "flakon": 610}},
    {"id": 5, "name": {"az": "Parfums de Marly Layton", "ru": "Парфюмс де Марли Лейтон", "en": "Parfums de Marly Layton"},
     "notes": {"az": "app,lav", "ru": "яблоко, лаванда", "en": "apple, lavender"},
     "price": {"5ml": 38, "10ml": 70, "flakon": 470}},
    {"id": 6, "name": {"az": "Byredo Blanche", "ru": "Байредо Бланш", "en": "Byredo Blanche"},
     "notes": {"az": "ald,pep", "ru": "альдегиды, розовый перец", "en": "aldehydes, pink pepper"},
     "price": {"5ml": 36, "10ml": 66, "flakon": 430}},
]

LANG_TITLES = {
    "az": "ÉMERAUDE PRIVÉ BAKU",
    "ru": "ЭМЕРОД ПРИВЕ БАКУ",
    "en": "ÉMERAUDE PRIVÉ BAKU",
}
LANG_DESC = {
    "az": "ÉMERAUDE PRIVÉ BAKU. Rəsmi səhifə. 5 ml rəspivdən başlayın. Qiymətlər AZN. WhatsApp-dəBuyurun.",
    "ru": "ЭМЕРОД ПРИВЕ БАКУ. Распыв от 5 мл. Цены в AZN. Закажите в WhatsApp.",
    "en": "ÉMERAUDE PRIVÉ BAKU. Try 5 ml samples. Prices in AZN. Order via WhatsApp.",
}


def write_content(phone):
    """Синхронизация content_data.json."""
    data = {
        "site": "niche-perfume-baku",
        "title": LANG_TITLES,
        "description": LANG_DESC,
        "demo_prices": True,
        "currency": "AZN",
        "whatsapp_number": phone or "",
        "catalog": CATALOG,
        "wa_links": [],
    }
    # 18 wa.me-ссылок: 6 позиций × 3 объёма
    for item in CATALOG:
        for vol in ("5ml", "10ml", "flakon"):
            num = (phone or "").replace("+", "")
            data["wa_links"].append({
                "item": item["id"],
                "volume": vol,
                "url": f"https://wa.me/{num}?text={escape('Salam! Niche Perfume Baku order item ' + str(item['id']) + ' ' + vol)}",
            })
    CONTENT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"content_data.json written: {len(data['wa_links'])} wa.me links, demo_prices={data['demo_prices']}")


def update_index(phone):
    """Обновление index.html: теги, тире, wa.me атрибуты, 전화 подстановка."""
    raw = INDEX.read_bytes()
    if raw.strip():
        # одноразовый бэкап
        if not BAK.exists():
            shutil.copy2(INDEX, BAK)
            print(f"создан {BAK.name}")
    s = raw.decode("utf-8")

    # Убираем длинные тире в видимом тексте (кроме тегов)
    s = s.replace("—", "-").replace("–", "-")

    # Подстановка телефона вместо плейсхолдеров (любой wa.me номер → переданный)
    value = phone if phone else "{{WA_PHONE}}"
    s = s.replace("{{WA_PHONE}}", value)
    s = re.sub(r"wa\.me/\+?\d[\dXx]{6,14}", f"wa.me/{value}", s)

    # title/description/og meta в head
    head_m = re.search(r"<head[^>]*>(.*?)</head\s*>", s, re.I | re.S)
    if head_m:
        head = head_m.group(0)
        title_m = re.search(r"<title[^>]*>(.*?)</title\s*>", head, re.I | re.S)
        new_title = f"<title>{LANG_TITLES['ru']}</title>"
        head = re.sub(r"<title[^>]*>.*?</title\s*>", new_title, head, count=1, flags=re.I | re.S) if title_m else head + new_title

        # description
        desc_tag = f'<meta name="description" content="{LANG_DESC["ru"]}">'
        if re.search(r'<meta[^>]+name=["\']description["\']', head, re.I):
            head = re.sub(r'<meta[^>]+name=["\']description["\'][^>]*>', desc_tag, head, count=1, flags=re.I)
        else:
            head = head.rstrip() + "\n" + desc_tag

        # og:title
        og_title = f'<meta property="og:title" content="{LANG_TITLES["ru"]}">'
        if re.search(r'<meta[^>]+property=["\']og:title["\']', head, re.I):
            head = re.sub(r'<meta[^>]+property=["\']og:title["\'][^>]*>', og_title, head, count=1, flags=re.I)
        else:
            head = head.rstrip() + "\n" + og_title

        # og:description
        og_desc = f'<meta property="og:description" content="{LANG_DESC["ru"]}">'
        if re.search(r'<meta[^>]+property=["\']og:description["\']', head, re.I):
            head = re.sub(r'<meta[^>]+property=["\']og:description["\'][^>]*>', og_desc, head, count=1, flags=re.I)
        else:
            head = head.rstrip() + "\n" + og_desc

        s = s[:head_m.start()] + f"<head>{head}</head>" + s[head_m.end():]

    # target="_blank" rel="noopener noreferrer" на wa.me ссылки
    def wa(m):
        tag = m.group(0)
        if 'rel="' in tag:
            tag = re.sub(r'\srel="[^"]*"', '', tag)
        if 'target="_blank"' not in tag:
            tag = tag.rstrip().rstrip(">")
            tag += ' target="_blank" rel="noopener noreferrer">'
        return tag
    s = re.sub(r'<a\b[^>]*wa\.me[^>]*>', wa, s, flags=re.I)

    INDEX.write_text(s, encoding="utf-8", newline="\n")
    print("index.html updated")


def main():
    phone = os.environ.get("WA_PHONE", "").strip()
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--phone" and i + 1 < len(args):
            phone = args[i + 1].strip()
            i += 2
        else:
            i += 1
    if not phone:
        print("WA_PHONE unset: placeholder retained")
    write_content(phone)
    update_index(phone)


if __name__ == "__main__":
    main()
