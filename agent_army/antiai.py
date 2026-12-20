"""Фильтр ИИ-штампов (интерпретация правила 80/20 + WP:AISIGNS).

Жёсткие нарушения (сразу FAIL): длинное тире, «не просто X, а Y», тройка прилагательных.
Мягкие: штампы и канцелярит. Правило 80/20: не больше 20% предложений могут содержать мягкий штамп.
Покрытие: русский и английский. Азербайджанский текст этот фильтр не проверяет.
"""
from __future__ import annotations

import html as _html
import re

DASH_RX = re.compile(r"—|&mdash;|&#8212;|&#x2014;|(?<=\s)–(?=\s)")
NOT_JUST_RX = re.compile(
    r"\bне\s+просто\b[^.!?\n]{0,90}?[,;]?\s+а\b|\bnot\s+just\b[^.!?\n]{0,70}?,\s*but\b", re.I)
_ADJ = r"[а-яё]{3,}(?:ый|ий|ой|ая|яя|ое|ее|ые|ие)"
TRIPLE_RX = re.compile(rf"\b{_ADJ}\b\s*,\s*\b{_ADJ}\b\s*(?:,|\s+и)\s+\b{_ADJ}\b", re.I)

STAMPS = [
    "в современном мире", "играет ключевую роль", "играет важную роль", "бесшовн", "погрузитесь",
    "откройте для себя", "идеальное решение", "комплексный подход", "индивидуальный подход",
    "широкий спектр", "на высшем уровне", "не имеет аналогов", "инновационн", "передов", "безупречн",
    "непревзойд", "команда профессионалов", "высококвалифицированн", "уникальн",
    "осуществляется", "в целях", "является", "данный", "в рамках", "посредством", "в соответствии с",
    "testament to", "rich tapestry", "vibrant", "pivotal", "delve", "seamless", "elevate your",
    "unlock", "game-changer", "game changer", "in today's fast-paced", "nestled", "landscape of",
    "cutting-edge", "state-of-the-art", "tailored solutions",
]


def visible_text(html: str) -> str:
    """Видимый текст страницы + title/description/alt + строки-переводы из <script>."""
    extra: list = []
    for rx in (r"<title[^>]*>(.*?)</title>",
               r"<meta[^>]+name=[\"']description[\"'][^>]*content=[\"'](.*?)[\"']",
               r"\balt=[\"']([^\"']{3,})[\"']"):
        extra += re.findall(rx, html, re.I | re.S)
    for block in re.findall(r"<script[^>]*>(.*?)</script>", html, re.I | re.S):
        for m in re.finditer(r"(?P<q>[\"'`])(?P<s>(?:(?!(?P=q))[^\n\\]){25,400})(?P=q)", block):
            s = m.group("s")
            if s.count(" ") >= 3 and not re.search(r"[{};]|=>|://|function|querySelector|getElementById", s):
                extra.append(s)
    body = re.sub(r"<(script|style|svg|canvas|noscript)\b.*?</\1>", " ", html, flags=re.I | re.S)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    body = re.sub(r"</?(p|div|li|h[1-6]|br|section|article|tr|td|button|a)\b[^>]*>", "\n", body, flags=re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    text = "\n".join([_html.unescape(body)] + [_html.unescape(x) for x in extra])
    return re.sub(r"[ \t\r\f\v]+", " ", text)


def scan(text: str) -> dict:
    sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", text) if len(s.split()) >= 3]
    hard: list = []
    soft: list = []
    flagged = 0
    for s in sents:
        low = s.lower()
        hit = False
        if DASH_RX.search(s):
            hard.append(("тире", s)); hit = True
        if NOT_JUST_RX.search(s):
            hard.append(("не просто X, а Y", s)); hit = True
        if TRIPLE_RX.search(s):
            hard.append(("тройка прилагательных", s)); hit = True
        st = [w for w in STAMPS if w in low]
        if st:
            soft.append((st[0], s)); hit = True
        flagged += hit
    n = len(sents)
    ratio = 1.0 if n == 0 else 1 - flagged / n
    return {"sentences": n, "flagged": flagged, "clean_ratio": round(ratio, 3), "hard": hard, "soft": soft}


def verdict(rep: dict) -> str:
    if rep["hard"]:
        return "FAIL"
    return "WARN" if rep["clean_ratio"] < 0.8 else "OK"


def snippet(s: str, n: int = 90) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"
