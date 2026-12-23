"""Агент 30: автогенерация постов-каруселей и сторис-прогревов для пустых соцсетей.

Читает ready_to_post/baku_autopilot_pack.json и ready_to_post/baku_sales_closer_pack.json.
Генерирует контент-план и готовые тексты для 9 ниш (AZ/RU).
Результаты сохраняет в agent_army/reports/social_grid_ГГГГММДД.md.
"""
from __future__ import annotations

import datetime as dt
import json
import random
from pathlib import Path

from agent_army import common as C

NUM, NAME, TITLE = 30, "social_grid", "Соцсети: карусели и сторис-прогревы"

NICHES = [
    "coffee", "perfume", "dental", "detailing",
    "barbershop", "pilates", "tuning", "cosmetology", "catering"
]

NICHE_LABELS = {
    "coffee": {"ru": "Кофейня", "az": "Kofe"},
    "perfume": {"ru": "Парфюмерия", "az": "Parfum"},
    "dental": {"ru": "Стоматология", "az": "Stomatologiya"},
    "detailing": {"ru": "Детейлинг", "az": "Detalinq"},
    "barbershop": {"ru": "Барбершоп", "az": "Barber"},
    "pilates": {"ru": "Пилатес", "az": "Pilates"},
    "tuning": {"ru": "Автотюнинг", "az": "Avtotyuning"},
    "cosmetology": {"ru": "Косметология", "az": "Kosmetologiya"},
    "catering": {"ru": "Кейтеринг", "az": "Keyterinq"},
}


def load_pack(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def generate_carousel(niche: str, pack: dict, lang: str) -> dict:
    """Генерирует пост-карусель для ниши."""
    scripts = pack.get("reels_scripts", [])
    script = next((s for s in scripts if s.get("niche") == niche), None)

    if not script:
        return {"error": f"нет сценария для {niche}"}

    hook = script.get("hook", {}).get(lang, script.get("hook", {}).get("ru", ""))
    voiceover = script.get(f"voiceover_{lang}", script.get("voiceover_ru", ""))
    cta = script.get("cta", {}).get(lang, script.get("cta", {}).get("ru", ""))

    slides = [
        f"Слайд 1 (хук): {hook}",
        f"Слайд 2 (проблема): {voiceover[:120]}...",
        f"Слайд 3 (решение): Сайт за 24 часа. Цены 30/60/90/150 AZN.",
        f"Слайд 4 (доказательства): Примеры работ в профиле.",
        f"Слайд 5 (CTA): {cta}",
    ]

    return {
        "niche": niche,
        "label": NICHE_LABELS.get(niche, {}).get(lang, niche),
        "lang": lang,
        "type": "carousel",
        "slides": slides,
        "hashtags": f"#baku #azerbaijan #{niche} #карусель #бизнес"
    }


def generate_stories_warmup(niche: str, pack: dict, lang: str) -> dict:
    """Генерирует серию сторис для прогрева."""
    whatsapp = pack.get("whatsapp_outreach", {}).get(niche, {})
    texts = whatsapp.get(lang, whatsapp.get("ru", []))

    if not texts:
        return {"error": f"нет текстов для сторис {niche} {lang}"}

    # Берём 3 варианта как последовательность сторис
    selected = random.sample(texts, min(3, len(texts))) if len(texts) >= 3 else texts

    stories = []
    for i, text in enumerate(selected, 1):
        stories.append({
            "frame": i,
            "text": text[:200],
            "cta": "Ответьте на сторис или пишите в Direct"
        })

    return {
        "niche": niche,
        "label": NICHE_LABELS.get(niche, {}).get(lang, niche),
        "lang": lang,
        "type": "stories_warmup",
        "frames": stories,
        "hashtags": f"#baku #azerbaijan #{niche} #сторис #прогрев"
    }


def run(ctx: C.Ctx) -> C.Result:
    res = C.Result(NUM, NAME)

    autopilot_pack = load_pack(C.ROOT / "ready_to_post" / "baku_autopilot_pack.json")
    sales_pack = load_pack(C.ROOT / "ready_to_post" / "baku_sales_closer_pack.json")

    if not autopilot_pack and not sales_pack:
        res.bump(C.FAIL, "не найдены паки контента")
        res.summary = "паки не загружены"
        return res

    combined_pack = {**autopilot_pack, **sales_pack}
    if "reels_scripts" in autopilot_pack and "reels_scripts" in sales_pack:
        combined_pack["reels_scripts"] = autopilot_pack["reels_scripts"] + sales_pack["reels_scripts"]
    elif "reels_scripts" in autopilot_pack:
        combined_pack["reels_scripts"] = autopilot_pack["reels_scripts"]
    elif "reels_scripts" in sales_pack:
        combined_pack["reels_scripts"] = sales_pack["reels_scripts"]

    if "whatsapp_outreach" in autopilot_pack and "whatsapp_outreach" in sales_pack:
        for niche in set(autopilot_pack["whatsapp_outreach"].keys()) | set(sales_pack["whatsapp_outreach"].keys()):
            combined_pack.setdefault("whatsapp_outreach", {})[niche] = {}
            for lang in ["ru", "az"]:
                combined_pack["whatsapp_outreach"][niche][lang] = (
                    autopilot_pack.get("whatsapp_outreach", {}).get(niche, {}).get(lang, []) +
                    sales_pack.get("whatsapp_outreach", {}).get(niche, {}).get(lang, [])
                )

    C.REPORTS.mkdir(parents=True, exist_ok=True)
    out_file = C.REPORTS / f"social_grid_{dt.date.today():%Y%m%d}.md"

    lines = [
        f"# Соцсетки-сетка: карусели и сторис-прогревы",
        f"Дата: {dt.date.today():%d.%m.%Y}",
        f"Ниш: {len(NICHES)} | Языков: 2 (RU, AZ)",
        "",
    ]

    total_carousels = 0
    total_stories = 0

    for niche in NICHES:
        for lang in ("ru", "az"):
            carousel = generate_carousel(niche, combined_pack, lang)
            if "error" not in carousel:
                total_carousels += 1
                lines += [
                    f"## 🎡 Карусель: {carousel['label']} ({lang.upper()})",
                    "",
                ]
                for slide in carousel["slides"]:
                    lines.append(f"- {slide}")
                lines += ["", f"Хештеги: {carousel['hashtags']}", ""]

            stories = generate_stories_warmup(niche, combined_pack, lang)
            if "error" not in stories:
                total_stories += 1
                lines += [
                    f"## 📱 Сторис-прогрев: {stories['label']} ({lang.upper()})",
                    "",
                ]
                for frame in stories["frames"]:
                    lines.append(f"**Кадр {frame['frame']}:** {frame['text']}")
                    lines.append(f"  → CTA: {frame['cta']}")
                    lines.append("")
                lines += [f"Хештеги: {stories['hashtags']}", ""]

    lines += [
        "---",
        f"Итого: {total_carousels} каруселей, {total_stories} сторис-прогревов",
        "Готово к публикации через Meta Business Suite / Telegram."
    ]

    if ctx.act:
        out_file.write_text("\n".join(lines), encoding="utf-8")
        res.changed.append(str(out_file.relative_to(C.ROOT)))
        res.summary = f"сгенерировано {total_carousels} каруселей, {total_stories} сторис-прогревов → {out_file.name}"
    else:
        res.summary = f"превью: {total_carousels} каруселей, {total_stories} сторис-прогревов (запусти с act для сохранения)"

    return res
