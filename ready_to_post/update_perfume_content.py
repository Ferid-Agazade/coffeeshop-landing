#!/usr/bin/env python3
"""Write content_data.json and update SEO/OG tags of the niche-perfume-baku landing."""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

BRAND = "AURA NICHE BAKU"
LANGS = ("az", "ru", "en")

UI = {
    "az": {
        "h1": "Niş ətirlər Bakının mərkəzində",
        "subtitle": "5 ml-dən dekant, 50 və 100 ml tam flakon. Mərkəzə kuryer 60 dəqiqəyə, ödəniş təhvil alanda.",
        "cta": "WhatsApp-da ətir seç",
        "benefits": [
            {"title": "5 ml-dən başla", "text": "5 və ya 10 ml dekantı bir neçə gün dərinizdə yoxlayın, flakonu sonra alın."},
            {"title": "Kuryer 60 dəqiqəyə", "text": "Bu müddət mərkəz üçündür. Uzaq rayonlar və Sumqayıt üçün vaxtı sifarişdən əvvəl yazırıq."},
            {"title": "2 test blotteri hədiyyə", "text": "Sifarişin yanında başqa iki ətirdən nümunə gəlir. Ödəniş təhvil alanda."},
        ],
        "steps_title": "3 addımda sifariş",
        "steps": [
            "WhatsApp-a ətrin adını və ya sevdiyiniz qoxunu yazın.",
            "Həcmi (5 ml, 10 ml, flakon), ünvanı və vaxtı təsdiq edin.",
            "Kuryerdən təhvil alın, qablaşdırmanı yoxlayıb ödəyin.",
        ],
        "faq": [
            {"q": "Ətir originaldır? Batç kodunu görmək olar?", "a": "Dekantı original flakondan çəkirik. Sifarişdən əvvəl flakonun və batç kodunun fotosunu WhatsApp-da istəyin."},
            {"q": "Qoxu neçə saat qalır?", "a": "Kartlarda təxmini göstərici yazılıb: dəridə 5–10 saat, paltarda daha uzun. Dəri tipi və hava nəticəni dəyişir, ona görə əvvəl 5 ml götürün."},
            {"q": "Dekant necə hazırlanır?", "a": "Ətri sifarişdən sonra təmiz, yeni atomayzerə çəkirik və üzərinə adı, həcmi, tarixi yazırıq."},
            {"q": "Rayonlara və Sumqayıta çatdırırsınız?", "a": "Bəli. Bakının mərkəzinə 60 dəqiqəyə qədər. Digər rayonlar və Sumqayıt üçün qiymət və vaxtı əvvəlcədən razılaşdırırıq."},
        ],
    },
    "ru": {
        "h1": "Нишевая парфюмерия в центре Баку",
        "subtitle": "Распив от 5 мл, полные флаконы 50 и 100 мл. Курьер по центру за 60 минут, оплата при получении.",
        "cta": "Подобрать аромат в WhatsApp",
        "benefits": [
            {"title": "Начните с 5 мл", "text": "Поносите распив 5 или 10 мл несколько дней и только потом берите флакон."},
            {"title": "Курьер за 60 минут", "text": "Этот срок действует по центру. Для дальних районов и Сумгаита называем время до заказа."},
            {"title": "2 блоттера в подарок", "text": "К заказу кладём пробы двух других ароматов. Платите при получении."},
        ],
        "steps_title": "Как заказать в 3 шага",
        "steps": [
            "Напишите в WhatsApp название аромата или какой запах вам нравится.",
            "Подтвердите объём (5 мл, 10 мл, флакон), адрес и время.",
            "Примите у курьера, осмотрите упаковку и оплатите.",
        ],
        "faq": [
            {"q": "Это оригинал? Можно увидеть батч-код?", "a": "Распив делаем из оригинальных флаконов. До заказа попросите в WhatsApp фото флакона и батч-кода."},
            {"q": "Сколько часов держится?", "a": "В карточках указан ориентир: 5–10 часов на коже, на одежде дольше. Кожа и погода меняют результат, поэтому сначала берите 5 мл."},
            {"q": "Как вы делаете распив в атомайзеры?", "a": "Разливаем после заказа в чистый новый атомайзер и подписываем название, объём и дату."},
            {"q": "Доставляете в районы и Сумгаит?", "a": "Да. По центру Баку до 60 минут. Для других районов и Сумгаита цену и время согласуем заранее."},
        ],
    },
    "en": {
        "h1": "Niche perfume in central Baku",
        "subtitle": "Decants from 5 ml, full bottles in 50 and 100 ml. Central Baku courier in 60 minutes, pay on delivery.",
        "cta": "Choose a scent on WhatsApp",
        "benefits": [
            {"title": "Start with 5 ml", "text": "Wear a 5 or 10 ml decant for a few days before buying the bottle."},
            {"title": "60-minute courier", "text": "This applies to the city centre. We confirm timing for outer districts and Sumgayit before you order."},
            {"title": "2 free blotters", "text": "Your order comes with samples of two other scents. Pay on delivery."},
        ],
        "steps_title": "Order in 3 steps",
        "steps": [
            "Message us the scent name or describe what you like.",
            "Confirm the size (5 ml, 10 ml, bottle), address and time.",
            "Meet the courier, check the package and pay.",
        ],
        "faq": [
            {"q": "Is it original? Can I see the batch code?", "a": "We decant from original bottles. Ask for a photo of the bottle and batch code on WhatsApp before ordering."},
            {"q": "How long does it last?", "a": "Cards show an estimate: 5–10 hours on skin, longer on clothes. Skin and weather change it, so try 5 ml first."},
            {"q": "How are decants made?", "a": "We fill a clean new atomizer after you order and label it with the name, volume and date."},
            {"q": "Do you deliver to outer districts and Sumgayit?", "a": "Yes. Central Baku within 60 minutes. For other areas and Sumgayit we agree price and time in advance."},
        ],
    },
}

# (id, names, top, base, when, (skin_h, cloth_h), (p5, p10, full_ml, full_price))
RAW = [
    ("oud-saffron", ("Ud və Zəfəran", "Уд и шафран", "Oud & Saffron"),
     ("zəfəran, qızılgül", "шафран, роза", "saffron, rose"),
     ("ud, dəri", "уд, кожа", "oud, leather"),
     ("Qış, axşam", "Зима, вечер", "Winter, evening"), (10, 24), (28, 50, 50, 210)),
    ("tobacco-vanilla", ("Tütün və Vanil", "Табак и ваниль", "Tobacco & Vanilla"),
     ("tütün yarpağı, ədviyyat", "табачный лист, специи", "tobacco leaf, spices"),
     ("vanil, quru meyvə", "ваниль, сухофрукты", "vanilla, dried fruit"),
     ("Payız və qış, axşam", "Осень и зима, вечер", "Autumn and winter, evening"), (9, 24), (24, 44, 100, 310)),
    ("citrus-vetiver", ("Sitrus və Vetiver", "Цитрус и ветивер", "Citrus & Vetiver"),
     ("berqamot, qreypfrut", "бергамот, грейпфрут", "bergamot, grapefruit"),
     ("vetiver, sidr ağacı", "ветивер, кедр", "vetiver, cedar"),
     ("Yay, gündüz, ofis", "Лето, день, офис", "Summer, daytime, office"), (6, 12), (18, 32, 100, 230)),
    ("rose-raspberry", ("Qızılgül və Moruq", "Роза и малина", "Rose & Raspberry"),
     ("moruq, çəhrayı istiot", "малина, розовый перец", "raspberry, pink pepper"),
     ("qızılgül, paçuli", "роза, пачули", "rose, patchouli"),
     ("Yaz və payız, görüş", "Весна и осень, свидание", "Spring and autumn, date"), (8, 18), (22, 40, 50, 170)),
    ("musk-iris", ("Ağ Muskus və İris", "Белый мускус и ирис", "White Musk & Iris"),
     ("armud, iris", "груша, ирис", "pear, iris"),
     ("ağ muskus, ambroksan", "белый мускус, амброксан", "white musk, ambroxan"),
     ("Bütün il, gündüz", "Круглый год, день", "All year, daytime"), (7, 16), (20, 36, 50, 160)),
    ("sea-salt-sage", ("Dəniz Duzu və Adaçayı", "Морская соль и шалфей", "Sea Salt & Sage"),
     ("dəniz duzu, limon", "морская соль, лимон", "sea salt, lemon"),
     ("adaçayı, quru odun", "шалфей, сухое дерево", "sage, dry wood"),
     ("Yay, gündüz, sahil", "Лето, день, у моря", "Summer, daytime, seaside"), (5, 10), (16, 29, 100, 200)),
]

ORDER = {
    "az": "Salam! {name} sifariş etmək istəyirəm. Həcm: 5 ml ({p5} ₼), 10 ml ({p10} ₼) və ya {ml} ml flakon ({full} ₼)? Ünvanım: ",
    "ru": "Здравствуйте! Хочу заказать «{name}». Объём: 5 мл ({p5} ₼), 10 мл ({p10} ₼) или флакон {ml} мл ({full} ₼)? Мой адрес: ",
    "en": "Hello! I want to order {name}. Size: 5 ml ({p5} ₼), 10 ml ({p10} ₼) or the {ml} ml bottle ({full} ₼)? My address: ",
}
GENERAL = {
    "az": "Salam! Ətir seçməyə kömək edin.",
    "ru": "Здравствуйте! Помогите подобрать аромат.",
    "en": "Hello! Please help me choose a scent.",
}

META = {
    "az": {
        "title": "Niş ətirlər Bakıda, 5 ml-dən | AURA NICHE BAKU",
        "description": "Niş ətir dekantı 5 və 10 ml, flakon 50 və 100 ml. Bakının mərkəzinə 60 dəqiqəyə kuryer, ödəniş təhvil alanda. WhatsApp-da yazın.",
        "og:title": "AURA NICHE BAKU: niş ətirlər 5 ml-dən",
        "og:description": "Flakondan əvvəl 5 ml yoxlayın. Mərkəzə kuryer 60 dəqiqəyə, 2 blotter hədiyyə.",
    },
    "ru": {
        "title": "Нишевая парфюмерия в Баку от 5 мл | AURA NICHE BAKU",
        "description": "Распив 5 и 10 мл, флаконы 50 и 100 мл. Курьер по центру Баку за 60 минут, оплата при получении. Подберём аромат в WhatsApp.",
        "og:title": "AURA NICHE BAKU: нишевые ароматы от 5 мл",
        "og:description": "Сначала 5 мл на коже, потом флакон. Курьер по центру за 60 минут, 2 блоттера в подарок.",
    },
}


def wa_link(number: str, text: str) -> str:
    return f"https://wa.me/{number}?text={quote(text, safe='')}"


def build_content(number: str) -> dict:
    catalog = []
    for i, (pid, names, top, base, when, hours, price) in enumerate(RAW, 1):
        p5, p10, ml, full = price
        card = {
            "id": pid,
            "image_slot": i,
            "longevity_hours": {"skin": hours[0], "clothes": hours[1], "estimate": True},
            "price_azn": {"5ml": p5, "10ml": p10, "full": {"ml": ml, "price": full}},
        }
        for j, lang in enumerate(LANGS):
            card[lang] = {
                "name": names[j],
                "top": top[j],
                "base": base[j],
                "when": when[j],
                "whatsapp_url": wa_link(number, ORDER[lang].format(name=names[j], p5=p5, p10=p10, ml=ml, full=full)),
            }
        catalog.append(card)
    ui = {lang: {**UI[lang], "cta_url": wa_link(number, GENERAL[lang])} for lang in LANGS}
    return {"brand": BRAND, "currency": "AZN", "demo_prices": True, "ui": ui, "catalog": catalog, "meta": META}


class HeadScanner(HTMLParser):
    """Collect exact source spans of target tags inside <head>; comments are ignored."""

    def __init__(self, source: str) -> None:
        super().__init__(convert_charrefs=True)
        self.line_starts = [0] + [m.end() for m in re.finditer("\n", source)]
        self.source = source
        self.spans: dict[str, list[tuple[int, int]]] = {}
        self.in_head = False
        self.head_end: int | None = None
        self.title_start: int | None = None
        self.feed(source)
        self.close()

    def _offset(self) -> int:
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
            return
        if not self.in_head:
            return
        start = self._offset()
        if tag == "title":
            self.title_start = start
        elif tag == "meta":
            a = dict(attrs)
            key = (a.get("property") or a.get("name") or "").lower()
            if key in ("description", "og:title", "og:description"):
                self.spans.setdefault(key, []).append((start, start + len(self.get_starttag_text())))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == "title" and self.title_start is not None:
            end = self.source.index(">", self._offset()) + 1
            self.spans.setdefault("title", []).append((self.title_start, end))
            self.title_start = None
        elif tag == "head" and self.in_head:
            self.head_end = self._offset()
            self.in_head = False


def render_tag(key: str, value: str) -> str:
    safe = html.escape(value, quote=True)
    if key == "title":
        return f"<title>{safe}</title>"
    attr = "property" if key.startswith("og:") else "name"
    return f'<meta {attr}="{key}" content="{safe}">'


def update_meta(source: str, lang: str) -> str:
    scan = HeadScanner(source)
    if scan.head_end is None:
        raise ValueError("index.html: не найдена пара <head>...</head>")
    edits, missing = [], []
    for key, value in META[lang].items():
        found = scan.spans.get(key, [])
        if len(found) > 1:
            raise ValueError(f"index.html: тег {key} встречается {len(found)} раза, удалите дубликат")
        if found:
            edits.append((*found[0], render_tag(key, value)))
        else:
            missing.append(render_tag(key, value))
    if missing:
        nl = "\r\n" if "\r\n" in source else "\n"
        edits.append((scan.head_end, scan.head_end, "".join(f"  {t}{nl}" for t in missing)))
    for start, end, new in sorted(edits, reverse=True):
        source = source[:start] + new + source[end:]
    return source


def atomic_write(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="sites_workspace", help="путь к sites_workspace")
    parser.add_argument("--lang", choices=("az", "ru"), default="az", help="язык мета-тегов")
    parser.add_argument("--number", default="WHATSAPP_NUMBER", help="номер: только цифры с кодом страны")
    args = parser.parse_args()

    if args.number != "WHATSAPP_NUMBER" and not re.fullmatch(r"\d{10,15}", args.number):
        parser.error("--number: 10-15 цифр без +, пробелов и скобок")

    project = Path(args.root) / "niche-perfume-baku"
    index = project / "index.html"
    try:
        if not index.is_file():
            raise FileNotFoundError(f"нет файла {index.resolve()}")
        with index.open(encoding="utf-8", newline="") as fh:
            original = fh.read()
        updated = update_meta(original, args.lang)  # validate before any write
        atomic_write(project / "content_data.json",
                     json.dumps(build_content(args.number), ensure_ascii=False, indent=2) + "\n")
        if updated != original:
            backup = index.with_suffix(".html.bak")
            if not backup.exists():
                shutil.copy2(index, backup)
            atomic_write(index, updated)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ОШИБКА: {exc}", file=sys.stderr)
        return 1
    print(f"OK: content_data.json записан, мета-теги ({args.lang}) актуальны")
    return 0


if __name__ == "__main__":
    sys.exit(main())
