#!/usr/bin/env python3
"""Apply Azerbaijani (AZ) localization to flagship sites."""

import json
import re
from pathlib import Path


def load_localization_dict():
    dict_path = Path(__file__).parent.parent / "ready_to_post" / "az_localization_flagships.json"
    with open(dict_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_project_name(filepath):
    parent = filepath.parent.name
    if parent == "ember-bloom-baku":
        return "ember-bloom-baku"
    elif parent == "ember-bloom":
        return "ember-bloom"
    return None


def add_language_switcher(html_content, is_baku=False):
    if is_baku:
        if 'id="lang"' in html_content:
            old_selects = '<select class="cartbtn" id="lang" aria-label="Dil / Yazek / Language"><option value="az">AZ</option><option value="ru">RU</option><option value="en">EN</option></select><select class="cartbtn" id="currency" aria-label="Currency" data-ru-aria="Vaqluta" data-az-aria="Valyuta"><option value="AZN">\\u20bc</option><option value="USD">$</option><option value="RUB">\\u20bd</option></select>'
            new_selects = '<select class="cartbtn" id="lang" aria-label="Dil / Yazek / Language" data-ru-aria="Asas" data-az-aria="Asas"><option value="az">AZ</option><option value="ru">RU</option><option value="en">EN</option></select>'
            html_content = html_content.replace(old_selects, new_selects)
    else:
        old_lang_btn = '<button class="cartbtn" id="lang" type="button" aria-label="Switch language">RU</button>'
        new_lang_btn = '<button class="cartbtn" id="lang" type="button" aria-label="Switch language">RU | AZ</button>'
        html_content = html_content.replace(old_lang_btn, new_lang_btn)
    return html_content


def translate_data_attributes(html_content, project_key, localization):
    project_local = localization.get(project_key, {})
    if not project_local:
        return html_content
    ru_attrs = re.findall(r'data-ru="([^"]*)"', html_content)
    for ru_text in set(ru_attrs):  # Use set to unique
        if ru_text in project_local:
            az_text = project_local[ru_text]
            az_attr_pattern = 'data-az="' + az_text + '"'
            if az_attr_pattern not in html_content:
                # Replace all occurrences of data-ru="..." with data-ru="..." data-az="..."
                html_content = re.sub(
                    r'data-ru="' + re.escape(ru_text) + r'"',
                    'data-ru="' + ru_text + '" data-az="' + az_text + '"',
                    html_content
                )
    return html_content


def add_lang_switcher_script(html_content, is_baku=False):
    script = "<script>document.addEventListener('DOMContentLoaded', function() {\n"
    script += "    const langSelect = document.getElementById('lang');\n"
    script += "    if (!langSelect) return;\n"
    script += "    let currentLang = 'ru';\n"
    script += "    function applyLanguage(lang) {\n"
    script += "        currentLang = lang;\n"
    script += "        const isAZ = lang === 'az';\n"
    script += "        const elements = document.querySelectorAll('[data-ru][data-az]');\n"
    script += "        elements.forEach(el => {\n"
    script += "            const ruText = el.getAttribute('data-ru');\n"
    script += "            const azText = el.getAttribute('data-az');\n"
    script += "            if (isAZ) {\n"
    script += "                el.textContent = azText;\n"
    script += "            } else {\n"
    script += "                el.textContent = ruText;\n"
    script += "            }\n"
    script += "        });\n"
    script += "    }\n"
    script += "    applyLanguage('ru');\n"
    script += "    langSelect.addEventListener('change', function() {\n"
    script += "        const selectedValue = this.value;\n"
    script += "        const langMap = {'az': 'az', 'ru': 'ru', 'en': 'ru'};\n"
    script += "        applyLanguage(langMap[selectedValue]);\n"
    script += "    });\n"
    script += "});</script>"

    body_close = "</body>"
    if body_close in html_content:
        html_content = html_content.replace(body_close, script + body_close)
    return html_content


def process_site(project_dir, localization, is_baku=False):
    index_files = list(project_dir.glob("*.html"))
    if not index_files:
        print("No index.html found in " + project_dir.name)
        return False

    index_file = index_files[0]
    html_content = index_file.read_text(encoding="utf-8")
    original_content = html_content

    html_content = add_language_switcher(html_content, is_baku)
    project_key = project_dir.name
    html_content = translate_data_attributes(html_content, project_key, localization)
    html_content = add_lang_switcher_script(html_content, is_baku)

    if html_content != original_content:
        index_file.write_text(html_content, encoding="utf-8")
        print("Updated " + project_dir.name + "/index.html")
        return True
    else:
        print("No changes needed for " + project_dir.name)
        return False


def main():
    print("Applying Azerbaijani (AZ) Localization to Flagship Sites")
    print("-" * 50)

    localization = load_localization_dict()

    ember_bloom_dir = Path("sites_workspace/ember-bloom")
    if ember_bloom_dir.exists():
        print("Processing ember-bloom (original)...")
        process_site(ember_bloom_dir, localization, is_baku=False)
    else:
        print("ember-bloom directory not found")

    ember_baku_dir = Path("sites_workspace/ember-bloom-baku")
    if ember_baku_dir.exists():
        print("Processing ember-bloom-baku...")
        process_site(ember_baku_dir, localization, is_baku=True)
    else:
        print("ember-bloom-baku directory not found")

    print("-" * 50)
    print("Localization complete!")


if __name__ == "__main__":
    main()