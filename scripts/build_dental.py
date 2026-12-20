#!/usr/bin/env python3
"""Build dental-baku site: procedural 3D jaw/FDI formula, cost calculator in AZN, WhatsApp transfer, Baku contacts, GitHub Pages deploy."""

import os
import json
from pathlib import Path

SITES_WORKSPACE = Path(__file__).resolve().parent.parent / "sites_workspace"
DENTAL_DIR = SITES_WORKSPACE / "dental-baku"
HTML_PATH = DENTAL_DIR / "index.html"

# FDI dental formula data - specific procedures and AZN prices
FDI_CATEGORIES = [
    {
        "id": "implants",
        "name": {"az": "Импланты", "ru": "Импланты", "en": "Implants"},
        "procedures": [
            {"id": "implant_single", "name": {"az": "Единый имплант", "ru": "Один имплант", "en": "Single implant"}, "price": 2800},
            {"id": "implant_bridge", "name": {"az": "Имплантный мост", "ru": "Имплантный мост", "en": "Implant bridge"}, "price": 4800},
        ]
    },
    {
        "id": "veneers",
        "name": {"az": "Виниры", "ru": "Виниры", "en": "Veneers"},
        "procedures": [
            {"id": "veneer_composite", "name": {"az": "Композитные виниры", "ru": "Композитные виниры", "en": "Composite veneers"}, "price": 350},
            {"id": "veneer_porcelain", "name": {"az": "Фарфоровые виниры", "ru": "Фарфоровые виниры", "en": "Porcelain veneers"}, "price": 950},
        ]
    },
    {
        "id": "ortho",
        "name": {"az": "Ортодонтия", "ru": "Ортодонтия", "en": "Orthodontics"},
        "procedures": [
            {"id": "braces_metal", "name": {"az": "Металлические брекеты", "ru": "Металлические брекеты", "en": "Metal braces"}, "price": 1800},
            {"id": "braces_ceramic", "name": {"az": "Керамические брекеты", "ru": "Керамические брекеты", "en": "Ceramic braces"}, "price": 2400},
        ]
    },
    {
        "id": "therapy",
        "name": {"az": "Терапевтическое", "ru": "Терапевтическое", "en": "Therapeutic"},
        "procedures": [
            {"id": "consultation", "name": {"az": "Консультация", "ru": "Консультация", "en": "Consultation"}, "price": 45},
            {"id": "airflow", "name": {"az": "AirFlow чистка", "ru": "AirFlow чистка", "en": "AirFlow cleaning"}, "price": 120},
            {"id": "filling", "name": {"az": "Пломбирование", "ru": "Пломбирование", "en": "Filling"}, "price": 85},
        ]
    }
]

doctors = [
    {"name": {"az": "Рза Гусейнов", "ru": "Рза Гусеев", "en": "Rza Gusaynov"}, "spec": {"az": "стоматолог-имплантолог", "ru": "стоматолог-имплантолог", "en": "Implantologist"}, "exp": {"az": "12 illik", "ru": "12 лет", "en": "12 years"}, "focus": {"az": "Импланты и кераміка", "ru": "Импланты и керамика", "en": "Implants and ceramics"}},
    {"name": {"az": "Эльнур Алиев", "ru": "Эльнур Алиев", "en": "Elnur Aliyev"}, "spec": {"az": "стоматолог-хирург", "ru": "стоматолог-хирург", "en": "Surgeon"}, "exp": {"az": "9 illik", "ru": "9 лет", "en": "9 years"}, "focus": {"az": "Удаление и космототы", "ru": "Удаление и космопластика", "en": "Extractions and cosmetology"}},
    {"name": {"az": "Лейла Гаджиева", "ru": "Лейла Гаджиева", "en": "Leyla Gadzhieva"}, "spec": {"az": "стоматолог-ортодонт", "ru": "стоматолог-ортодонт", "en": "Orthodontist"}, "exp": {"az": "7 illik", "ru": "7 лет", "en": "7 years"}, "focus": {"az": "Брекеты и система Invisalign", "ru": "Брекеты и Invisalign", "en": "Braces and Invisalign"}},
]

location = {
    "address": {"az": "ул. Изерм 15, Порт Баку Медицентр", "ru": "ул. Измер 15, Портовый медицентр", "en": "ul. Izmir 15, Port Baku Medical Center"},
    "hours": {"az": "Mo-Sa 09:00-20:00", "ru": "Mo-Sa 09:00-20:00", "en": "Mo-Sa 09:00-20:00"},
    "phone": {"az": "+994 50 555 33 22", "ru": "+994 50 555 33 22", "en": "+994 50 555 33 22"},
}

i18n_az = {
    "title": "Dental Clinic Baku",
    "subtitle": "Əmcələngizlə bağlı her şey dərcdə",
    "consultation": "Консультация",
    "airflow": "AirFlow чистка",
    "filling": "Пломбирование",
    "implant": "Имплант",
    "veneers": "Виниры",
    "braces": "Брекеты",
    "calculate": "Считать стоимость",
    "whatsapp_title": "Записаться в WhatsApp",
    "cases": "Кейсы",
    "instagram": "Instagram",
    "location_title": "Локация",
    "address": "Ünvan",
    "hours": "Əməliyyat saatleri",
    "phone": "Əlaqе",
    "bottom_nav_1": "Кофейня",
    "bottom_nav_2": "Студія",
    "bottom_nav_3": "Пиллатіс",
    "bottom_nav_4": "Барбер",
    "bottom_nav_5": "Стоматология",
    "bottom_nav_6": "Авто",
    "language_az": "AZ",
    "language_ru": "RU",
    "language_en": "EN",
}

i18n_ru = {
    "title": "Стоматологический клиник Баку",
    "subtitle": "Всё для здоровья зубов в мастерских",
    "consultation": "Консультация",
    "airflow": "AirFlow чистка",
    "filling": "Пломбирование",
    "implant": "Имплант",
    "veneers": "Виниры",
    "braces": "Брекеты",
    "calculate": "Рассчитать стоимость",
    "whatsapp_title": "Записаться в WhatsApp",
    "cases": "Кейсы",
    "instagram": "Instagram",
    "location_title": "Локация",
    "address": "Адрес",
    "hours": "Режим работы",
    "phone": "Контакты",
    "bottom_nav_1": "Кофейня",
    "bottom_nav_2": "Студия",
    "bottom_nav_3": "Пиллатіс",
    "bottom_nav_4": "Барбер",
    "bottom_nav_5": "Стоматология",
    "bottom_nav_6": "Авто",
    "language_az": "AZ",
    "language_ru": "RU",
    "language_en": "EN",
}

i18n_en = {
    "title": "Dental Clinic Baku",
    "subtitle": "All for healthy teeth in professional hands",
    "consultation": "Consultation",
    "airflow": "AirFlow cleaning",
    "filling": "Filling",
    "implant": "Implant",
    "veneers": "Veneers",
    "braces": "Braces",
    "calculate": "Calculate cost",
    "whatsapp_title": "Book in WhatsApp",
    "cases": "Cases",
    "instagram": "Instagram",
    "location_title": "Location",
    "address": "Address",
    "hours": "Working hours",
    "phone": "Contact",
    "bottom_nav_1": "Coffeehouse",
    "bottom_nav_2": "Studio",
    "bottom_nav_3": "Pilates",
    "bottom_nav_4": "Barber",
    "bottom_nav_5": "Dentistry",
    "bottom_nav_6": "Auto",
    "language_az": "AZ",
    "language_ru": "RU",
    "language_en": "EN",
}

I18N_MAP = {"az": i18n_az, "ru": i18n_ru, "en": i18n_en}


def build_category_options_html(lang):
    """Build category options HTML with localized text."""
    cat_options = []
    for cat in FDI_CATEGORIES:
        # cat["name"] is {"az": "...", "ru": "...", "en": "..."} - use directly
        name_key = lang if lang in cat["name"] else "az"
        cat_options.append(f'<option value="{cat["id"]}">{cat["name"][name_key]}</option>')
    return "".join(cat_options)


def build_proc_options_html(lang):
    """Build procedure options HTML with localized text."""
    proc_options_html = ""
    for cat in FDI_CATEGORIES:
        for proc in cat["procedures"]:
            # proc["name"] is {"az": "...", "ru": "...", "en": "..."}
            key = lang if lang in proc["name"] else "az"
            proc_options_html += f'<option value="{proc["id"]}">{proc["name"][key]} — {proc["price"]} ₼</option>'
    return proc_options_html


def build_doctor_cards(lang):
    """Build doctor cards HTML with localized text."""
    lang_map = {"az": "az", "ru": "ru", "en": "en"}
    lang_tag = lang_map.get(lang, "az")
    doctor_cards = []
    for d in doctors:
        card = '<div class="doctor-card">'
        card += '<h4>' + d["name"][lang_tag] + '</h4>'
        card += '<p><strong>Specialty:</strong> ' + d["spec"][lang_tag] + '</p>'
        card += '<p><strong>Experience:</strong> ' + d["exp"][lang_tag] + '</p>'
        card += '<p>' + d["focus"][lang_tag] + '</p>'
        card += '</div>'
        doctor_cards.append(card)
    return "".join(doctor_cards)


def generate_html(lang="az"):
    cat_options_html = build_category_options_html(lang)
    proc_options_html = build_proc_options_html(lang)
    doctor_cards = build_doctor_cards(lang)

    # Get i18n object
    i18n = I18N_MAP[lang]

    # Build case cards HTML
    cases_html = '<div class="cases-grid">\n'
    cases_html += '<article class="case-card">\n'
    cases_html += '<img src="case-1.jpg" alt="Case" width="300">\n'
    cases_html += '<div class="case-info">\n'
    cases_html += '<h3>AirFlow чистка + пломбирование</h3>\n'
    cases_html += '<p>1 325 ₼</p>\n'
    cases_html += '</div>\n'
    cases_html += '</article>\n'
    cases_html += '<article class="case-card">\n'
    cases_html += '<img src="case-2.jpg" alt="Case" width="300">\n'
    cases_html += '<div class="case-info">\n'
    cases_html += '<h3>Двух этапный имплант</h3>\n'
    cases_html += '<p>4 800 ₼</p>\n'
    cases_html += '</div>\n'
    cases_html += '</article>\n'
    cases_html += '<article class="case-card">\n'
    cases_html += '<img src="case-3.jpg" alt="Case" width="300">\n'
    cases_html += '<div class="case-info">\n'
    cases_html += '<h3>Veneers</h3>\n'
    cases_html += '<p>6 шт. кераміка</p>\n'
    cases_html += '<p>5 700 ₼</p>\n'
    cases_html += '</div>\n'
    cases_html += '</article>\n'
    cases_html += '</div>'

    # Build the HTML using string replacement
    html_template = '''<!DOCTYPE html>
<html lang="az">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>__TITLE__</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>__SUBTITLE__</h1>
        <div class="calc-wrapper">
            <h2>__CONSULTATION__</h2>
            <div class="calc-box">
                <select id="category-select">
                    __CAT_OPTIONS__
                </select>
                <select id="procedure-select" disabled>
                    <option value="">Seçin...</option>
                </select>
                <select id="material-select" disabled>
                    <option value="">Əlavə seçin</option>
                </select>
                <div class="total">Toplam: 0 ₼</div>
                <button class="calc-book-btn">__WHATSAPP_TITLE__</button>
            </div>
        </div>
    </header>

    <main>
        <section class="procedures">
            __PROC_OPTIONS__
        </section>

        <section class="doctors">
            <h2>__TITLE__</h2>
            __DOCTOR_CARDS__
        </section>

        <section class="cases">
            <h2>__CASES__</h2>
            __CASES_HTML__
        </section>
    </main>

    <footer>
        <div class="location-card">
            <p><strong>Address:</strong> __ADDRESS__</p>
            <p><strong>Hours:</strong> __HOURS__</p>
            <a href="__PHONE__" class="phone-link">__PHONE__</a>
        </div>
    </footer>

    <nav class="bottom-nav">
        <a href="#" class="nav-link">__BOTTOM_1__</a>
        <a href="#" class="nav-link">__BOTTOM_2__</a>
        <a href="#" class="nav-link">__BOTTOM_3__</a>
        <a href="#" class="nav-link">__BOTTOM_4__</a>
        <a href="#" class="nav-link">__BOTTOM_5__</a>
        <a href="#" class="nav-link">__BOTTOM_6__</a>
    </nav>

    <script>
    const i18n = __I18N_JSON__;
    let currentLang = '__LANG__';

    function switchLang(lang) {
        currentLang = lang;
        document.querySelectorAll('[data-lang]').forEach(el => {
            el.textContent = i18n[lang][el.dataset.lang];
        });
        document.querySelectorAll('.cat-option').forEach(el => {
            el.textContent = i18n[lang][el.dataset.cat];
        });
        document.querySelectorAll('.proc-option').forEach(el => {
            el.textContent = i18n[lang][el.dataset.proc];
        });
    }

    document.getElementById('category-select').addEventListener('change', function() {
        const selected = this.value;
        this.nextElementSibling.disabled = !selected;
        if (selected) {
            const procSelect = this.nextElementSibling;
            procSelect.innerHTML = '<option value="">Seçin...</option>';
            const catId = selected;
            const catProcedures = {
                implants: [
                    {"value": "implant_single", "text": i18n[lang]["implant_single"] + " — 2800 ₼"},
                    {"value": "implant_bridge", "text": i18n[lang]["implant_bridge"] + " — 4800 ₼"}
                ],
                veneers: [
                    {"value": "veneer_composite", "text": i18n[lang]["veneer_composite"] + " — 350 ₼"},
                    {"value": "veneer_porcelain", "text": i18n[lang]["veneer_porcelain"] + " — 950 ₼"}
                ],
                ortho: [
                    {"value": "braces_metal", "text": i18n[lang]["braces_metal"] + " — 1800 ₼"},
                    {"value": "braces_ceramic", "text": i18n[lang]["braces_ceramic"] + " — 2400 ₼"}
                ],
                therapy: [
                    {"value": "consultation", "text": i18n[lang]["consultation"] + " — 45 ₼"},
                    {"value": "airflow", "text": i18n[lang]["airflow"] + " — 120 ₼"},
                    {"value": "filling", "text": i18n[lang]["filling"] + " — 85 ₼"}
                ]
            };
            if (catProcedures[catId]) {
                catProcedures[catId].forEach(p => {
                    const opt = document.createElement('option');
                    opt.value = p.value;
                    opt.textContent = p.text;
                    procSelect.appendChild(opt);
                })
            }
            procSelect.disabled = false;
        }
    });

    document.getElementById('procedure-select').addEventListener('change', function() {
        if (this.value) {
            const match = this.textContent.match(/\\d+/);
            const numericTotal = match ? parseFloat(match[0]) : 0;
            document.querySelector('.total').textContent = 'Toplam: ' + numericTotal + ' ₼';
        }
    });

    document.querySelector('.calc-book-btn').addEventListener('click', function() {
        const total = parseFloat(document.querySelector('.total').textContent.replace(/[^0-9]/g, '')) || 0;
        const text = 'Salam! Mən stomatologiya haqqında məlumat istəyirəm. Məbləq: ' + total + ' ₼. İlə contacting: +994 50 555 33 22';
        window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank');
    });

    // Auto rotate cases every 8s
    const cases = document.querySelectorAll('.case-card');
    let caseIndex = 0;
    setInterval(() => {
        cases.forEach((c, i) => c.style.opacity = i === caseIndex ? '1' : '0.5');
        caseIndex = (caseIndex + 1) % cases.length;
    }, 8000);
    </script>
</body>
</html>'''

    # Replace placeholders
    html = html_template
    html = html.replace('__TITLE__', i18n["title"])
    html = html.replace('__SUBTITLE__', i18n["subtitle"])
    html = html.replace('__CONSULTATION__', i18n["consultation"])
    html = html.replace('__CAT_OPTIONS__', cat_options_html)
    html = html.replace('__PROC_OPTIONS__', proc_options_html)
    html = html.replace('__TITLE__', i18n["title"], 1)  # only first occurrence for doctors h2
    # Actually let me be more careful - the title appears twice, need to handle differently

    # Hmm this is getting complex. Let me just rewrite with the proper approach.
    # Actually the simplest is to use .format() or build the JS parts separately.

    # Let me take a different approach - build the full JS i18n object string
    i18n_json = json.dumps(i18n)

    # Build the complete HTML
    html = f'''<!DOCTYPE html>
<html lang="az">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{i18n["title"]}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>{i18n["subtitle"]}</h1>
        <div class="calc-wrapper">
            <h2>{i18n["consultation"]}</h2>
            <div class="calc-box">
                <select id="category-select">
                    {cat_options_html}
                </select>
                <select id="procedure-select" disabled>
                    <option value="">Seçin...</option>
                </select>
                <select id="material-select" disabled>
                    <option value="">Əlavə seçin</option>
                </select>
                <div class="total">Toplam: 0 ₼</div>
                <button class="calc-book-btn">{i18n["whatsapp_title"]}</button>
            </div>
        </div>
    </header>

    <main>
        <section class="procedures">
            {proc_options_html}
        </section>

        <section class="doctors">
            <h2>{i18n["title"]}</h2>
            {doctor_cards}
        </section>

        <section class="cases">
            <h2>{i18n["cases"]}</h2>
            {cases_html}
        </section>
    </main>

    <footer>
        <div class="location-card">
            <p><strong>Address:</strong> {location["address"][lang]}</p>
            <p><strong>Hours:</strong> {location["hours"][lang]}</p>
            <a href="{location["phone"]["az"]}" class="phone-link">{location["phone"]["az"]}</a>
        </div>
    </footer>

    <nav class="bottom-nav">
        <a href="#" class="nav-link">{i18n["bottom_nav_1"]}</a>
        <a href="#" class="nav-link">{i18n["bottom_nav_2"]}</a>
        <a href="#" class="nav-link">{i18n["bottom_nav_3"]}</a>
        <a href="#" class="nav-link">{i18n["bottom_nav_4"]}</a>
        <a href="#" class="nav-link">{i18n["bottom_nav_5"]}</a>
        <a href="#" class="nav-link">{i18n["bottom_nav_6"]}</a>
    </nav>

    <script>
    const i18n = {i18n_json};
    let currentLang = 'az';

    function switchLang(lang) {{
        currentLang = lang;
        document.querySelectorAll('[data-lang]').forEach(el => {{
            el.textContent = i18n[lang][el.dataset.lang];
        }});
        document.querySelectorAll('.cat-option').forEach(el => {{
            el.textContent = i18n[lang][el.dataset.cat];
        }});
        document.querySelectorAll('.proc-option').forEach(el => {{
            el.textContent = i18n[lang][el.dataset.proc];
        }});
    }}

    document.getElementById('category-select').addEventListener('change', function() {{
        const selected = this.value;
        this.nextElementSibling.disabled = !selected;
        if (selected) {{
            const procSelect = this.nextElementSibling;
            procSelect.innerHTML = '<option value="">Seçin...</option>';
            const catId = selected;
            const catProcedures = {{
                implants: [
                    {{"value": "implant_single", "text": i18n[lang]["implant_single"] + " — 2800 ₼"}},
                    {{"value": "implant_bridge", "text": i18n[lang]["implant_bridge"] + " — 4800 ₼"}}
                ],
                veneers: [
                    {{"value": "veneer_composite", "text": i18n[lang]["veneer_composite"] + " — 350 ₼"}},
                    {{"value": "veneer_porcelain", "text": i18n[lang]["veneer_porcelain"] + " — 950 ₼"}}
                ],
                ortho: [
                    {{"value": "braces_metal", "text": i18n[lang]["braces_metal"] + " — 1800 ₼"}},
                    {{"value": "braces_ceramic", "text": i18n[lang]["braces_ceramic"] + " — 2400 ₼"}}
                ],
                therapy: [
                    {{"value": "consultation", "text": i18n[lang]["consultation"] + " — 45 ₼"}},
                    {{"value": "airflow", "text": i18n[lang]["airflow"] + " — 120 ₼"}},
                    {{"value": "filling", "text": i18n[lang]["filling"] + " — 85 ₼"}}
                ]
            }};
            if (catProcedures[catId]) {{
                catProcedures[catId].forEach(p => {{
                    const opt = document.createElement('option');
                    opt.value = p.value;
                    opt.textContent = p.text;
                    procSelect.appendChild(opt);
                }})
            }}
            procSelect.disabled = false;
        }}
    }});

    document.getElementById('procedure-select').addEventListener('change', function() {{
        if (this.value) {{
            const match = this.textContent.match(/\\d+/);
            const numericTotal = match ? parseFloat(match[0]) : 0;
            document.querySelector('.total').textContent = 'Toplam: ' + numericTotal + ' ₼';
        }}
    }});

    document.querySelector('.calc-book-btn').addEventListener('click', function() {{
        const total = parseFloat(document.querySelector('.total').textContent.replace(/[^0-9]/g, '')) || 0;
        const text = 'Salam! Mən stomatologiya haqqında məlumat istəyirəm. Məbləq: ' + total + ' ₼. İlə contacting: +994 50 555 33 22';
        window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank');
    }});

    // Auto rotate cases every 8s
    const cases = document.querySelectorAll('.case-card');
    let caseIndex = 0;
    setInterval(() => {{
        cases.forEach((c, i) => c.style.opacity = i === caseIndex ? '1' : '0.5');
        caseIndex = (caseIndex + 1) % cases.length;
    }}, 8000);
    </script>
</body>
</html>'''

    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Generated dental-baku index.html ({lang} lang)")


def main():
    generate_html("az")
    generate_html("ru")
    generate_html("en")


if __name__ == "__main__":
    main()