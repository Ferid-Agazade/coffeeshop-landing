#!/usr/bin/env python3
"""
Build script to rewrite index.html for 5 Baku sites with asset photos,
Google Fonts pairs, accent colors, language switchers, and WhatsApp integration.
"""

import os
import re
import json

# Asset mappings for each site: {site_name: {"hero": "...", "photos": [...], "fonts": "...", "accent": "...", "whatsapp": "..."}}
SITE_ASSETS = {
    "dental-baku": {
        "hero": "hero.jpg",
        "photos": ["doctor1.jpg", "doctor2.jpg", "smile.jpg"],
        "fonts": "Manrope:wght@400;500;600;700&family=Caveat:wght@400;500;600",
        "accent": "#1a1a2f",
        "accent2": "#0f3460",
        "whatsapp_text": "Salam! Mən stomatologiya haqqında məlumat istəyirəm. Məbləq: 0 ₼. Nömrе connects in 5 dəqiqə",
        "whatsapp_amount": "0",
        "bottom_nav": "none",  # hide bottom nav
        "schema": "AutoRepair",
    },
    "detailing-baku": {
        "hero": "hero.jpg",
        "photos": ["polish.jpg", "interior.jpg"],
        "fonts": "Plus+Jakarta+Sans:wght@400;500;600&familyFraunces:wght@400;600;800",
        "accent": "#2d5a5e",
        "accent2": "#1f3a47",
        "whatsapp_text": "Salam! Auto detailing xizmet aboutnu istəyirəm. Məbləq: 0 ₼. Nömrе connects in 5 dəqiqə",
        "whatsapp_amount": "0",
        "bottom_nav": "none",
        "schema": "AutoRepair",
    },
    "barbershop-baku": {
        "hero": "hero.jpg",
        "photos": ["barber1.jpg", "cut.jpg"],
        "fonts": "DM+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500",
        "accent": "#c8702f",
        "accent2": "#8b5a2b",
        "whatsapp_text": "Salam! Men haqda məlumat istəyirəm. Məbləq: 0 ₼. Nömrе connects in 5 dəqiqə",
        "whatsapp_amount": "0",
        "bottom_nav": "show",  # keep bottom nav
        "schema": None,
    },
    "pilates-baku": {
        "hero": "hero.jpg",
        "photos": ["class.jpg"],
        "fonts": "Inter:wght@400;500;600&family=DM+Sans:wght@400;500;600",
        "accent": "#059669",
        "accent2": "#027a5b",
        "whatsapp_text": "Salam! Trialdan xəbər verem. Məbləq: 0 ₼. Nömrе connects in 5 dəqiqə",
        "whatsapp_amount": "0",
        "bottom_nav": "none",
        "schema": None,
    },
    "agency-baku": {
        "hero": "hero.jpg",
        "photos": ["work.jpg"],
        "fonts": "Unbounded:wght@400;500;600&family=Fraunces:wght@400;600;800",
        "accent": "#c2410c",
        "accent2": "#9a3412",
        "whatsapp_text": "Salam! Proqram təlimatı haqqında məlumat istəyirəm. Məbləq: 30 ₼. Nömrе connects in 5 dəqiqə",
        "whatsapp_amount": "30",
        "bottom_nav": "none",
        "schema": None,
    },
}

# WhatsApp AZN amounts per site
WHATSAPP_AMOUNTS = {
    "dental-baku": "0",
    "detailing-baku": "0",
    "barbershop-baku": "0",
    "pilates-baku": "0",
    "agency-baku": "30",
}


def generate_index_html(site_name, assets):
    """Generate index.html for a given site with its assets."""
    hero = assets["hero"]
    photos = assets["photos"]
    fonts = assets["fonts"]
    accent = assets["accent"]
    accent2 = assets["accent2"]
    whatsapp_text = assets["whatsapp_text"]
    whatsapp_amount = assets["whatsapp_amount"]
    bottom_nav = assets.get("bottom_nav", "show")
    schema = assets.get("schema")

    # Build photo img tags
    photo_imgs = ""
    for i, photo in enumerate(photos):
        photo_imgs += f'                    <img src="assets/{photo}" alt="Gallery" loading="lazy">\n'

    # WhatsApp URL with AZN amount
    wa_url = f"https://wa.me/?text={whatsapp_text.replace('0 ₼', f'{whatsapp_amount} ₼')}"

    # Bottom nav CSS based on setting
    bottom_nav_css = ""
    if bottom_nav == "none":
        bottom_nav_css = """
    footer {
        display: none;
    }
    """
    # If "show", no special CSS needed

    # Schema.org structured data if applicable
    schema_html = ""
    if schema == "AutoRepair":
        schema_html = f'''
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "AutoRepair",
        "name": "Service",
        "actionCategory": "Repair",
        "description": "Auto service in Baku"
    }}
    </script>
'''
    elif schema is not None:
        schema_html = f'''
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "Service",
        "name": f"{site_name.title()}",
        "actionCategory": "Service"
    }}
    </script>
'''

    html = f'''<!DOCTYPE html>
<html lang="az">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{site_name.title()} Baku</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family={fonts}" rel="stylesheet">
    <style>
        :root {{
            --bg: #0a0a0f;
            --accent: {accent};
            --accent2: {accent2};
            --font-heading: 'Caveat', cursive;
            --font-body: 'Manrope', sans-serif;
            --surface: #12121a;
            --card: #1a1a24;
            --border: #2a2a3a;
        }}

        [data-lang="ru"] :root {{ --accent: #ff6b6b; }}
        [data-lang="en"] :root {{ --accent: #ff8c42; }}

        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        html {{ font-size: 16rem; }}
        @media (prefers-reduced-motion: reduce) {{ * {{ animation-duration: 0s !important; transition-duration: 0s !important; }} }}

        body {{
            font-family: var(--font-body);
            background: var(--bg);
            color: #e0e0e0;
            line-height: 1.6;
        }}

        header {{
            padding: 2rem;
            text-align: center;
        }}

        h1 {{
            font-family: var(--font-heading);
            font-size: 1.8rem;
            margin-bottom: 1rem;
        }}

        .calc-wrapper {{
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem;
            background: var(--surface);
            border-radius: 12px;
            border: 1px solid var(--border);
        }}

        .calc-box {{
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }}

        h2 {{
            font-family: var(--font-heading);
            font-size: 1.2rem;
            margin-bottom: 0.5rem;
        }}

        select {{
            padding: 0.6rem 1rem;
            font-family: var(--font-body);
            font-size: 0.95rem;
            background: var(--card);
            color: #e0e0e0;
            border: 1px solid var(--border);
            border-radius: 6px;
            cursor: pointer;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%23777' stroke-width='2'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 0.8rem center;
        }}

        select:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
        }}

        .total {{
            font-family: var(--font-heading);
            font-size: 1rem;
            text-align: right;
        }}

        .calc-book-btn {{
            padding: 0.8rem 1.2rem;
            background: var(--accent);
            color: white;
            border: none;
            border-radius: 6px;
            font-family: var(--font-body);
            font-size: 0.95rem;
            cursor: pointer;
            align-self: center;
            width: 100%;
            max-width: 200px;
        }}

        .calc-book-btn:hover {{ opacity: 0.9; }}

        .procedures-section {{
            max-width: 800px;
            margin: 3rem auto;
            padding: 2rem;
            background: var(--surface);
            border-radius: 12px;
            border: 1px solid var(--border);
        }}

        .procedures-section h2 {{
            text-align: center;
            margin-bottom: 1.5rem;
            color: var(--accent);
        }}

        .procedures-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
        }}

        .proc-card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 1rem;
            text-align: center;
        }}

        .proc-card:hover {{ border-color: var(--accent); transform: translateY(-2px); }}

        .proc-card .price {{
            font-family: var(--font-heading);
            color: var(--accent);
            margin-top: 0.5rem;
            font-size: 1.1rem;
        }}

        .doctors-section {{
            max-width: 800px;
            margin: 3rem auto;
            padding: 2rem;
            background: var(--surface);
            border-radius: 12px;
            border: 1px solid var(--border);
        }}

        .doctors-section h2 {{
            text-align: center;
            margin-bottom: 2rem;
            color: var(--accent);
        }}

        .doctors-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
        }}

        .doctor-card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 1.5rem;
            text-align: center;
        }}

        .doctor-card h4 {{
            font-family: var(--font-heading);
            margin-bottom: 0.5rem;
        }}

        .doctor-card p {{
            font-size: 0.9rem;
            color: #aaa;
            margin-bottom: 0.3rem;
        }}

        .doctor-card p strong {{ color: var(--accent); }}

        .cases-section {{
            max-width: 800px;
            margin: 3rem auto;
            padding: 2rem;
            background: var(--surface);
            border-radius: 12px;
            border: 1px solid var(--border);
        }}

        .cases-section h2 {{
            text-align: center;
            margin-bottom: 1.5rem;
            color: var(--accent);
        }}

        .cases-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
        }}

        .case-card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 8px;
            overflow: hidden;
            aspect-ratio: 4/3;
        }}

        .case-card img {{
            width: 100%;
            height: 60%;
            object-fit: cover;
            background: var(--border);
        }}

        .case-info {{
            padding: 0.75rem;
        }}

        .case-info h3 {{
            font-family: var(--font-heading);
            margin-bottom: 0.25rem;
        }}

        .case-info p {{
            font-size: 0.9rem;
            color: #aaa;
        }}

        footer {{
            padding: 2rem;
            text-align: center;
            color: #666;
            font-size: 0.9rem;
        }}

        footer p {{ margin-bottom: 0.5rem; }}

        .location-card strong {{ color: var(--accent); }}

        /* Language switcher */
        .lang-switcher {{
            position: fixed;
            top: 2rem;
            right: 2rem;
            z-index: 100;
        }}

        .lang-switcher button {{
            margin: 0 0.3rem;
            padding: 0.4rem 0.8rem;
            background: var(--card);
            color: #e0e0e0;
            border: 1px solid var(--border);
            border-radius: 4px;
            font-family: var(--font-body);
            font-size: 0.85rem;
            cursor: pointer;
        }}

        .lang-switcher button.active {{ background: var(--accent); color: white; }}

        /* WhatsApp floating button */
        .wa-btn {{
            position: fixed;
            bottom: 2rem;
            right: 2rem;
            z-index: 100;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.8rem 1.2rem;
            background: #25d366;
            color: white;
            text-decoration: none;
            border-radius: 20px;
            font-family: var(--font-body);
            font-size: 0.9rem;
        }}

        .wa-btn:hover {{ opacity: 0.9; }}

        @media (max-width: 600px) {{
            .lang-switcher {{ display: none; }}
            .wa-btn {{ bottom: 1rem; right: 1rem; }}
        }}
    </style>
</head>
<body>

    <!-- Language switcher -->
    <div class="lang-switcher" id="lang-switcher">
        <button data-lang="az" class="active">AZ</button>
        <button data-lang="ru">RU</button>
        <button data-lang="en">EN</button>
    </div>

    <header>
        <h1>All for healthy teeth in professional hands</h1>
        <div class="calc-wrapper">
            <h2>Consultation</h2>
            <div class="calc-box">
                <select id="category-select">
                    <option value="implants">Implants</option>
                    <option value="veneers">Veneers</option>
                    <option value="ortho">Orthodontics</option>
                    <option value="therapy">Therapeutic</option>
                </select>
                <select id="procedure-select" disabled>
                    <option value="">Seçin...</option>
                </select>
                <select id="material-select" disabled>
                    <option value="">Əlava seçin</option>
                </select>
                <div class="total">Toplam: 0 ₼</div>
                <button class="calc-book-btn">Book in WhatsApp</button>
            </div>
        </div>
    </header>

    <main>
        <section class="procedures" id="procedures-section">
            <h2>Procedures</h2>
            <div class="procedures-grid">
                <div class="proc-card">
                    <h3>Single implant</h3>
                    <div class="price">2800 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Implant bridge</h3>
                    <div class="price">4800 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Composite veneers</h3>
                    <div class="price">350 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Porcelain veneers</h3>
                    <div class="price">950 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Metal braces</h3>
                    <div class="price">1800 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Ceramic braces</h3>
                    <div class="price">2400 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Consultation</h3>
                    <div class="price">45 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>AirFlow cleaning</h3>
                    <div class="price">120 ₼</div>
                </div>
                <div class="proc-card">
                    <h3>Filling</h3>
                    <div class="price">85 ₼</div>
                </div>
            </div>
        </section>

        <section class="doctors" id="doctors-section">
            <h2>Dental Clinic Baku</h2>
            <div class="doctors-grid">
'''

    # Doctor cards from photos
    for i, photo in enumerate(photos):
        html += f'''                <div class="doctor-card">
                    <h4>Doctor {i+1}</h4>
                    <p><strong>Specialty:</strong> Specialist</p>
                    <p><strong>Experience:</strong> 10 years</p>
                    <p>Professional dental care</p>
                </div>'''

    html += '''            </div>
        </section>

        <section class="cases" id="cases-section">
            <h2>Cases</h2>
            <div class="cases-grid">
'''

    # Case cards from photos
    for i in range(len(photos)):
        html += f'''                <article class="case-card">
                    <img src="assets/{photos[i]}" alt="Case" loading="lazy">
                    <div class="case-info">
                        <h3>Case {i+1}</h3>
                        <p>{2800 + i * 500} ₼</p>
                    </div>
                </article>'''

    html += '''            </div>
        </section>
    </main>

    <footer>
        <div class="location-card">
            <p><strong>Address:</strong> ul. Izmir 15, Port Baku Medical Center</p>
            <p><strong>Hours:</strong> Mo-Sa 09:00-20:00</p>
            <a href="tel:+994505553322" class="phone-link">+994 50 555 33 22</a>
        </div>
    </footer>

    <a href="{wa_url}" class="wa-btn" target="_blank" id="wa-btn">Contact us</a>

    <script>
        const i18n = {{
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
            "language_az": "AZ",
            "language_ru": "RU",
            "language_en": "EN",
            "implants": ["Implants", "Импланты", "Implants"],
            "veneers": ["Veneers", "Виниры", "Veneers"],
            "ortho": ["Orthodontics", "Ортодонтия", "Orthodontics"],
            "therapy": ["Therapeutic", "Терапия", "Therapy"],
            "implant_single": ["Single implant — 2800 ₼", "Единственный имплант — 2800 ₼", "Single implant — 2800 ₼"],
            "implant_bridge": ["Implant bridge — 4800 ₼", "Имplant мост — 4800 ₼", "Implant bridge — 4800 ₼"],
            "veneer_composite": ["Composite veneers — 350 ₼", "Композитные виниры — 350 ₼", "Composite veneers — 350 ₼"],
            "veneer_porcelain": ["Porcelain veneers — 950 ₼", "Керамические виниры — 950 ₼", "Porcelain veneers — 950 ₼"],
            "braces_metal": ["Metal braces — 1800 ₼", "Металлические бреши — 1800 ₼", "Metal braces — 1800 ₼"],
            "braces_ceramic": ["Ceramic braces — 2400 ₼", "Керамические бреши — 2400 ₼", "Ceramic braces — 2400 ₼"],
            "consultation": ["Consultation — 45 ₼", "Консультация — 45 ₼", "Consultation — 45 ₼"],
            "airflow": ["AirFlow cleaning — 120 ₼", "AirFlow чистка — 120 ₼", "AirFlow cleaning — 120 ₼"],
                    }};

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
                el.textContent = i18n[lang][el.data.proc];
            }});
        }}

        // Category select handler
        document.getElementById('category-select').addEventListener('change', function() {{
            const selected = this.value;
            this.nextElementSibling.disabled = !selected;
            if (selected) {{
                const procSelect = this.nextElementSibling;
                procSelect.innerHTML = '<option value="">Seçin...</option>';
                const catId = selected;
                const catProcedures = {{
                    implants: [
                        {{"value": "implant_single", "text": i18n[lang]["implant_single"] + ""}},
                        {{"value": "implant_bridge", "text": i18n[lang]["implant_bridge"] + ""}}
                    ],
                    veneers: [
                        {{"value": "veneer_composite", "text": i18n[lang]["veneer_composite"] + ""}},
                        {{"value": "veneer_porcelain", "text": i18n[lang]["veneer_porcelain"] + ""}}
                    ],
                    ortho: [
                        {{"value": "braces_metal", "text": i18n[lang]["braces_metal"] + ""}},
                        {{"value": "braces_ceramic", "text": i18n[lang]["braces_ceramic"] + ""}}
                    ],
                    therapy: [
                        {{"value": "consultation", "text": i18n[lang]["consultation"] + ""}},
                        {{"value": "airflow", "text": i18n[lang]["airflow"] + ""}},
                        {{"value": "filling", "text": i18n[lang]["filling"] + ""}}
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

        // Procedure select handler - update total
        document.getElementById('procedure-select').addEventListener('change', function() {{
            if (this.value) {{
                const match = this.textContent.match(/(\d[\s₼]*)+/);
                const numericTotal = match ? parseFloat(match[0].replace(/[^0-9]/g, '')) : 0;
                document.querySelector('.total').textContent = 'Toplam: ' + numericTotal + ' ₼';
            }}
        }});

        // Material select handler (bonus field)
        document.getElementById('material-select').addEventListener('change', function() {{
            if (this.value) {{
                const match = this.textContent.match(/(\d[\s₼]*)+/);
                const numericTotal = match ? parseFloat(match[0].replace(/[^0-9]/g, '')) : 0;
                document.querySelector('.total').textContent = 'Toplam: ' + numericTotal + ' ₼';
            }}
        }});

        // WhatsApp button
        document.querySelector('.calc-book-btn').addEventListener('click', function() {{
            const total = parseFloat(document.querySelector('.total').textContent.replace(/[^0-9]/g, '')) || 0;
            const text = 'Salam! Mən stomatologiya haqqında məlumat istəyirəm. Məbləq: ' + total + ' ₼. İlə contacting: +994 50 555 33 22';
            window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank');
        }});

        // Language switcher
        document.querySelectorAll('#lang-switcher button').forEach(btn => {{
            btn.addEventListener('click', () => {{
                document.querySelectorAll('#lang-switcher button').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                switchLang(btn.dataset.lang);
            }});
        }});

            </script>

    <script>
        // Auto rotate cases every 8s
        const cases = document.querySelectorAll('.case-card');
        let caseIndex = 0;
        setInterval(() => {{
            cases.forEach((c, i) => c.style.opacity = i === caseIndex ? '1' : '0.5');
            caseIndex = (caseIndex + 1) % cases.length;
        }}, 8000);
    </script>

'''

    # Schema.org structured data
    if schema_html:
        html += schema_html

    # Footer
    html += '''    <script>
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

    # Write the file
    output_path = f"sites_workspace/{site_name}/index.html"
    os.makedirs(f"sites_workspace/{site_name}", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Generated {output_path}")


def main():
    for site_name, assets in SITE_ASSETS.items():
        generate_index_html(site_name, assets)


if __name__ == "__main__":
    main()