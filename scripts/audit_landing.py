#!/usr/bin/env python3
"""Audit all Baku landing pages for client base block, wa.me links, and meta tags."""

import re
import json
from pathlib import Path

ROOT = Path("sites_workspace")
NICHES = [
    "niche-perfume-baku",
    "ember-bloom-baku",
    "dental-baku",
    "detailling-baku",
    "barbershop-baku",
    "pilates-baku",
    "tuning-baku",
    "cosmetology-baku",
    "catering-baku",
    "agency-baku",  # основной
]

REQUIRED_BLOCK_KEYWORDS = ["База потенциальных клиентов", "клиенты", "потенциальных"]
REQUIRED_WAME_ATTRS = {"target": "_blank", "rel": "noopener noreferrer"}
MINIMUM_VIEWPORT = True
MINIMUM_TITLE = True

def audit_file(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    issues = []
    niche = path.parent.name

    # 1. Check "База потенциальных клиентов" block
    block_found = any(kw in text for kw in REQUIRED_BLOCK_KEYWORDS)
    if not block_found:
        issues.append("❌ Нет блока «База потенциальных клиентов»")
    else:
        issues.append("✅ Есть блок «База потенциальных клиентов»")

    # 2. Check wa.me links attributes
    wa_links = re.findall(r'wa\.me[^"\s]*', text)
    if not wa_links:
        issues.append("❌ Ссылок wa.me не найдено")
    else:
        for link in wa_links:
            has_target = 'target="_blank"' in link or "target='_blank'" in link
            has_rel = 'rel="noopener noreferrer"' in link or "rel='noopener noreferrer'" in link
            if not has_target or not has_rel:
                issues.append(f"⚠️ wa.me ссылка неполная: {link.strip()}")
            else:
                issues.append(f"✅ wa.me ссылка корректна")
        if not any("⚠️" in i for i in issues[-len(wa_links):]):
            issues.append(f"✅ Все {len(wa_links)} wa.me ссылок корректны")

    # 3. Check viewport meta
    has_viewport = bool(re.search(r'<meta[^>]*name=["\']viewport["\'][^>]*>', text, re.I))
    if not has_viewport:
        issues.append("❌ Нет мета-тега viewport")
    else:
        issues.append("✅ Есть мета-тег viewport")

    # 4. Check title
    title_match = re.search(r'<title>([^<]+)</title>', text, re.I)
    title_text = title_match.group(1) if title_match else None
    if not title_text or len(title_text) < 10:
        issues.append(f"❌ Плохой/нет title: '{title_text}'")
    else:
        issues.append(f"✅ Title OK: '{title_text}'")

    # 5. Check image paths - look for relative paths that might be broken
    img_srcs = re.findall(r'src="([^"]*\.jpg[^"]*)"|src="([^"]*\.png[^"]*)"|src="([^"]*\.mp4[^"]*)"', text)
    broken_imgs = []
    for groups in img_srcs:
        for g in groups:
            if g and not g.startswith("http") and not g.startswith("/"):
                # Relative path - check if reasonable
                if not g.startswith("./") and not g.startswith("../"):
                    broken_imgs.append(g)

    if broken_imgs:
        issues.append(f"⚠️ Возможные битые относительные пути к картинкам: {broken_imgs[:5]}")
    else:
        issues.append("✅ Картинки: нет явных битых путей")

    result = {
        "niche": niche,
        "file": str(path.relative_to(ROOT)),
        "issues": issues,
    }
    return result

print(f"=== Аудит {len(NICHES)} ниш Баку ===\n")
all_results = []
for niche in NICHES:
    # Find index.html in this niche
    index_files = list(ROOT.joinpath(niche).glob("**/index.html")) if (index_files := list(ROOT.joinpath(niche).glob("**/index.html"))) else []
    # Also check main agency-baku
    if niche == "agency-baku":
        index_files = [ROOT / "agency-baku" / "index.html"]
    for f in index_files:
        if f.exists():
            result = audit_file(f)
            all_results.append(result)
            issues_str = "; ".join(result["issues"])
            print(f"[{result['niche']:30s}] {issues_str}")

# Summary
print(f"\n=== Сводка ===")
missing_blocks = [r for r in all_results if "❌ Нет блока" in "; ".join(r["issues"])]
bad_wa_links = [r for r in all_results if any("⚠️ wa.me" in i for i in r["issues"])]
bad_titles = [r for r in all_results if any("❌ Плохой" in i for i in r["issues"])]
print(f"✅ Низ с блоком клиентов: {len(missing_blocks)} ниш")
print(f"⚠️ Проблемы с wa.me: {len(bad_wa_links)} ниш")
print(f"❌ Плохие title: {len(bad_titles)} ниш")

# Save detailed report
report_path = Path("audit_report.json")
report_path.write_text(json.dumps(all_results, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n✅ Подробный отчет сохранен: {report_path}")