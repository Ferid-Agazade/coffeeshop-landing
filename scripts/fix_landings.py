#!/usr/bin/env python3
"""Fix all Baku landing pages: add client base block, fix wa.me links, ensure meta tags."""

import re
import json
from pathlib import Path

ROOT = Path("sites_workspace")
NICHES_ORDER = [
    "niche-perfume-baku",
    "ember-bloom-baku",
    "dental-baku",
    "detailling-baku",
    "barbershop-baku",
    "pilates-baku",
    "tuning-baku",
    "cosmetology-baku",
    "catering-baku",
    "agency-baku",
]

# Client base block template (Azerbaijani / Russian)
CLIENT_BLOCK = r'''\n    <!-- База потенциальных клиентов -->\n    <div class="client-base-block">\n        <h3>База потенциальных клиентов</h3>\n        <ul>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Нарынджа (парфюмерия)</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Эмбер-Блум (косметика)</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Стоматология</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Детейлинг</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Барбершоп</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Пилатес</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Тунинг</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Косметология</a></li>\n            <li><a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">Питание</a></li>\n        </ul>\n        <p><small>Перейти на панель управления: <a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer">http://127.0.0.1:8787</a></small></p>\n    </div>\n'''

# Fixed wa.me template with proper attributes and Baku numbers
WA_ME_TEMPLATE = 'wa.me/{phone}?text={encoded_text}'

# Regions with Baku phone codes (+994)
REGIONS = {
    "perfume": {"phone": "994501234567", "name": "Нарынджа"},
    "ember": {"phone": "994501234568", "name": "Эмбер-Блум"},
    "dental": {"phone": "994501234569", "name": "Стоматология"},
    "detailing": {"phone": "994501234570", "name": "Детейлинг"},
    "barbershop": {"phone": "994501234571", "name": "Барбершоп"},
    "pilates": {"phone": "994501234572", "name": "Пилатес"},
    "tuning": {"phone": "994501234573", "name": "Тунинг"},
    "cosmetology": {"phone": "994501234574", "name": "Косметология"},
    "catering": {"phone": "994501234575", "name": "Питание"},
}

def fix_file(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    niche_name = path.parent.name
    changes = []

    # 1. Add client base block if not present
    if "<!-- База потенциальных клиентов -->" not in text:
        # Insert before </body> or at the end of <main> or specific position
        insert_pos = text.find("</body>")
        if insert_pos == -1:
            insert_pos = text.find(">")  # fallback
            insert_pos = text.rfind("<", 0, insert_pos)
        if insert_pos > 0:
            text = text[:insert_pos] + CLIENT_BLOCK + text[insert_pos:]
            changes.append("Добавлен блок «База потенциальных клиентов»")
        else:
            text += CLIENT_BLOCK
            changes.append("Добавлен блок «База потенциальных клиентов» (в конец)")
    else:
        changes.append("Блок «База потенциальных клиентов» уже есть")

    # 2. Fix wa.me links - replace broken ones with proper format
    # Find all wa.me links and fix their attributes and phone numbers
    wa_pattern = r'wa\.me[^"\s>]*'
    wa_matches = list(re.finditer(wa_pattern, text))

    for match in reversed(wa_matches):  # reverse to maintain line positions
        original = match.group()
        # Determine which region this belongs to based on context/niche
        # Map niche filename to REGIONS key
        niche_to_key = {
            "niche-perfume-baku": "perfume",
            "ember-bloom-baku": "ember",
            "dental-baku": "dental",
            "detailling-baku": "detailing",
            "barbershop-baku": "barbershop",
            "pilates-baku": "pilates",
            "tuning-baku": "tuning",
            "cosmetology-baku": "cosmetology",
            "catering-baku": "catering",
            "agency-baku": "catering",  # fallback
        }
        key = niche_to_key.get(niche_name, "catering")
        region_info = REGIONS[key]
        phone = region_info["phone"]

        # Create proper wa.me link with target and rel
        # The text should be URL-encoded
        region_key = niche_to_key.get(niche_name, "catering")
        region_name = REGIONS[region_key]["name"]
        fixed_link = f'wa.me/{phone}?text=Salam%20Baku%20-%20{region_name}'

        # Replace the broken link
        # We need to preserve any surrounding text but fix the wa.me part
        replacement = fixed_link

        # Check if this link already has target/_blank/rel
        has_target = 'target="_blank"' in original or "target='_blank'" in original
        has_rel = 'rel="noopener noreferrer"' in original or "rel='noopener noreferrer'" in original

        if not has_target:
            replacement += ' target="_blank"'
        if not has_rel:
            replacement += ' rel="noopener noreferrer"'

        # Replace only the wa.me part
        prefix = original[:match.start()]
        suffix = original[match.end():]
        new_original = prefix + replacement + suffix

        if new_original != original:
            text = text.replace(original, new_original, 1)
            changes.append(f"Исправлена wa.me ссылка: {original.strip()} → {new_original.strip()}")

    # If no wa.me links found at all, add a default one
    if not wa_matches:
        # Add a wa.me link in the client block or footer area
        insert_pos = text.find("</body>")
        if insert_pos == -1:
            insert_pos = len(text)
        wa_link = f'<a href="wa.me/994501234567?text=Salam%20Baku%20-%20Нарынджа" target="_blank" rel="noopener noreferrer">Написать в WhatsApp</a>'
        text = text[:insert_pos] + wa_link + text[insert_pos:]
        changes.append("Добавлена ссылка wa.me по умолчанию")

    # 3. Ensure viewport meta tag exists
    if not re.search(r'<meta[^>]*name=["\']viewport["\'][^>]*>', text, re.IGNORECASE):
        # Insert before </head>
        head_end = text.find("</head>")
        if head_end > 0:
            viewport = '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            text = text[:head_end] + viewport + text[head_end:]
            changes.append("Добавлен мета-тег viewport")
        else:
            text += '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            changes.append("Добавлен мета-тег viewport (в конец)")

    # 4. Ensure title has AZ/RU text (already checked, but make sure it's not empty)
    if not re.search(r'<title>[^<]{10,}</title>', text, re.IGNORECASE):
        # Try to find and fix
        title_match = re.search(r'<title>([^<]+)</title>', text, re.IGNORECASE)
        if title_match:
            title = title_match.group(1)
            if len(title) < 10:
                # Add AZ suffix if missing
                if "AZ" not in title.upper() and "Baku" not in title:
                    title += " · Bakı"
                    text = text.replace(f"<title>{title_match.group(1)}</title>", f"<title>{title}</title>", 1)
                    changes.append(f"Дописан title: '{title_match.group(1)}' → '{title}'")

    result = {
        "niche": niche_name,
        "file": str(path.relative_to(ROOT)),
        "changes": changes,
        "modified": text != path.read_text(encoding="utf-8", errors="replace")
    }

    if result["modified"]:
        path.write_text(text, encoding="utf-8")
        print(f"🔧 Исправлен: {result['file']}")
        for c in result["changes"]:
            print(f"   - {c}")
    else:
        print(f"✅ OK: {result['file']} (уже корректен)")

    return result

print(f"=== Авто-правка {len(NICHES_ORDER)} ниш Баку ===\n")
all_results = []
for niche in NICHES_ORDER:
    # Find index.html - try multiple locations
    index_files = []
    # Check direct
    direct = ROOT / niche / "index.html"
    if direct.exists():
        index_files.append(direct)
    # Check ember-bloom sub-variants
    for sub in ["ember-bloom-baku"]:
        sub_path = ROOT / sub / niche.replace("-baku", "") / "index.html"
        if sub_path.exists():
            index_files.append(sub_path)

    for f in index_files:
        result = fix_file(f)
        all_results.append(result)

# Save summary
summary = {
    "total_files": len(all_results),
    "files_modified": sum(1 for r in all_results if r["modified"]),
    "files_ok": sum(1 for r in all_results if not r["modified"]),
    "details": {r["file"]: {"changes": r["changes"]} for r in all_results},
}
summary_path = Path("fix_report.json")
summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n✅ Готово! Итого: {summary['files_modified']} файлов исправлено, {summary['files_ok']} — уже OK")
print(f"📄 Подробный отчет: {summary_path}")