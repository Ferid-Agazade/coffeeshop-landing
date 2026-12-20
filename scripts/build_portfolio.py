#!/usr/bin/env python3
"""
Build script for Coffeeshop Portfolio Landing Page.
Creates the portfolio-baku index.html with all 6 demo site cards,
copies asset images, and prepares for GitHub Pages deployment.
"""

import shutil
import os
from pathlib import Path

# Asset source mappings (1 picture from each niche)
ASSET_SOURCES = {
    "coffee": "sites_workspace/ember-bloom-original/cherry-espresso.jpg",
    "dental": "sites_workspace/dental-baku/assets/hero.jpg",
    "detailing": "sites_workspace/detailing-baku/assets/hero.jpg",
    "barber": "sites_workspace/barbershop-baku/assets/hero.jpg",
    "pilates": "sites_workspace/pilates-baku/assets/hero.jpg",
    "agency": "sites_workspace/agency-baku/assets/hero.jpg",
}

ASSET_DEST = "sites_workspace/portfolio-baku/assets/"

PORTFOLIO_INDEX = "sites_workspace/portfolio-baku/index.html"


def ensure_assets():
    """Copy 1 picture from each niche to portfolio-baku/assets/."""
    asset_dir = Path(ASSET_DEST)
    asset_dir.mkdir(parents=True, exist_ok=True)

    for name, src in ASSET_SOURCES.items():
        dst = asset_dir / f"{name}.jpg"
        if not dst.exists():
            shutil.copy2(src, dst)
            print(f"Copied {src} -> {dst}")
        else:
            print(f"Already exists: {dst}")


def generate_index_html(lang="az"):
    """Generate the portfolio index.html with multilingual support."""
    # Accent colors
    colors = {
        "az": {"primary": "#1a1a2e", "accent": "#e94560", "accent2": "#4ecdc4"},
        "ru": {"primary": "#1a1a2e", "accent": "#e94560", "accent2": "#4ecdc4"},
        "en": {"primary": "#1a1a2e", "accent": "#e94560", "accent2": "#4ecdc4"},
    }

    color = colors.get(lang, colors["az"])

    # Build HTML without f-strings to avoid brace conflicts
    html = """<!DOCTYPE html>
<html lang="az" data-lang="az">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Coffeeshop Portfolio — Baku</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary-color: #1a1a2e;
            --accent-color: #e94560;
            --accent-color2: #4ecdc4;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: "Plus Jakarta Sans", sans-serif;
            background: var(--primary-color);
            color: #f0f0f0;
            line-height: 1.6;
        }

        .space-grotesk {
            font-family: "Space Grotesk", sans-serif;
        }

        /* Header/Navigation */
        header {
            padding: 1.5rem 2rem;
            border-bottom: 1px solid #333;
            background: rgba(0, 0, 0, 0.8);
            position: fixed;
            width: 100%;
            top: 0;
            z-index: 100;
        }

        .nav-container {
            max-width: 1200px;
            margin: 0 auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .logo {
            font-family: "Space Grotesk", sans-serif;
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--accent-color2);
            text-decoration: none;
        }

        .nav-links a {
            margin-left: 1.5rem;
            color: #aaa;
            text-decoration: none;
            font-size: 0.875rem;
            transition: color 0.3s;
        }

        .nav-links a:hover {
            color: var(--accent-color2);
        }

        .lang-selector {
            display: flex;
            gap: 0.5rem;
        }

        .lang-selector button {
            padding: 0.5rem 1rem;
            background: transparent;
            border: 1px solid #444;
            color: #aaa;
            font-size: 0.875rem;
            cursor: pointer;
            border-radius: 4px;
            transition: all 0.3s;
        }

        .lang-selector button:hover {
            border-color: var(--accent-color2);
            color: var(--accent-color2);
        }

        .lang-selector button.active {
            background: var(--accent-color);
            color: white;
            border-color: var(--accent-color);
        }

        /* Hero Section */
        .hero {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 8rem 2rem 2rem;
        }

        .hero-content {
            max-width: 1200px;
            text-align: center;
        }

        .hero-title {
            font-family: "Space Grotesk", sans-serif;
            font-size: 3.5rem;
            font-weight: 700;
            margin-bottom: 1rem;
            background: linear-gradient(135deg, var(--accent-color2), var(--accent-color));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .hero-subtitle {
            font-size: 1.25rem;
            color: #888;
            margin-bottom: 2rem;
            max-width: 600px;
            margin-left: auto;
            margin-right: auto;
        }

        /* Portfolio Grid */
        .portfolio-grid {
            max-width: 1200px;
            padding: 4rem 2rem;
            margin: 0 auto;
        }

        .grid-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2rem;
        }

        .grid-header h2 {
            font-family: "Space Grotesk", sans-serif;
            font-size: 2rem;
            color: var(--accent-color2);
        }

        .view-all-btn {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            background: transparent;
            border: 1px solid #444;
            color: #aaa;
            padding: 0.75rem 1.25rem;
            font-size: 0.875rem;
            cursor: pointer;
            border-radius: 4px;
            transition: all 0.3s;
        }

        .view-all-btn:hover {
            border-color: var(--accent-color2);
            color: var(--accent-color2);
        }

        .grid-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 1.5rem;
        }

        .card {
            background: #2a2a40;
            border-radius: 8px;
            overflow: hidden;
            transition: transform 0.3s, box-shadow 0.3s;
            cursor: pointer;
        }

        .card:hover {
            transform: translateY(-4px);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4);
        }

        .card-image {
            width: 100%;
            height: 200px;
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }

        .card-content {
            padding: 1.5rem;
        }

        .card-title {
            font-family: "Space Grotesk", sans-serif;
            font-size: 1.25rem;
            margin-bottom: 0.5rem;
        }

        .card-desc {
            color: #666;
            font-size: 0.875rem;
            margin-bottom: 1rem;
        }

        .card-link {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            color: var(--accent-color2);
            text-decoration: none;
            font-size: 0.875rem;
            font-weight: 500;
        }

        /* Tariff Section */
        .tariffs {
            max-width: 1200px;
            padding: 4rem 2rem;
            margin: 0 auto;
        }

        .tariffs-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin-top: 2rem;
        }

        .tariff-card {
            background: #2a2a40;
            border: 1px solid #333;
            border-radius: 8px;
            padding: 2rem 1.5rem;
            text-align: center;
            transition: border-color 0.3s;
        }

        .tariff-card:hover {
            border-color: var(--accent-color2);
        }

        .tariff-price {
            font-family: "Space Grotesk", sans-serif;
            font-size: 3rem;
            font-weight: 700;
            color: var(--accent-color2);
            margin: 1rem 0;
        }

        .tariff-period {
            color: #666;
            font-size: 0.875rem;
        }

        /* Contact Section */
        .contact {
            max-width: 1200px;
            padding: 4rem 2rem;
            margin: 0 auto;
            text-align: center;
        }

        .contact p {
            color: #666;
            font-size: 0.875rem;
            margin-top: 1rem;
        }

        .contact a {
            color: var(--accent-color2);
            text-decoration: none;
            font-weight: 500;
        }

        /* Language toggle animations */
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .reveal {
            opacity: 0;
            animation: fadeInUp 0.6s ease-out forwards;
        }

        .reveal-delay-1 { animation-delay: 0.1s; }
        .reveal-delay-2 { animation-delay: 0.2s; }
        .reveal-delay-3 { animation-delay: 0.3s; }
        .reveal-delay-4 { animation-delay: 0.4s; }
        .reveal-delay-5 { animation-delay: 0.5s; }
        .reveal-delay-6 { animation-delay: 0.6s; }

        @media (max-width: 480px) {
            .hero-title { font-size: 2.5rem; }
            .nav-links { display: none; }
        }
    </style>
</head>
<body>
    <header>
        <div class="nav-container">
            <a href="#" class="logo">Coffeeshop Portfolio</a>
            <div class="nav-links">
                <a href="#portfolio">Портфолио</a>
                <a href="#tariffs">Тарифы</a>
                <a href="#contacts">Контакты</a>
            </div>
            <div class="lang-selector" id="langSelector">
                <button class="active" onclick="setLang('az')">AZ</button>
                <button onclick="setLang('ru')">RU</button>
                <button onclick="setLang('en')">EN</button>
            </div>
        </div>
    </header>

    <section class="hero">
        <div class="hero-content">
            <h1 class="hero-title reveal">Ваши демо-сайты Баку</h1>
            <p class="hero-subtitle reveal-delay-1">Представляем полный портфолио 6 готовых веб-сайтов для кофешопов и сервисов города</p>
        </div>
    </section>

    <section class="portfolio" id="portfolio">
        <div class="portfolio-grid">
            <div class="grid-header">
                <h2>Портфолио проектов</h2>
                <button class="view-all-btn" onclick="window.open('https://ferid-agazade.github.io/portfolio-baku/', '_blank')">Вsehenе all</button>
            </div>
            <div class="grid-cards">
                <!-- Card 1: Ember Bloom -->
                <article class="card reveal reveal-delay-1" data-site="ember">
                    <div class="card-image" style="background-image: url('./assets/coffee.jpg');"></div>
                    <div class="card-content">
                        <h3 class="card-title">Ember Bloom Coffee</h3>
                        <p class="card-desc">Кофейный бренд с эстетичным дизайном, modernen интерфейсом и возможностью заказа онлайн.</p>
                        <a href="https://ferid-agazade.github.io/ember-bloom-baku/" class="card-link" target="_blank">Открыть демо</a>
                    </div>
                </article>

                <!-- Card 2: Dental Baku -->
                <article class="card reveal reveal-delay-2" data-site="dental">
                    <div class="card-image" style="background-image: url('./assets/dental.jpg');"></div>
                    <div class="card-content">
                        <h3 class="card-title">Dental Baku</h3>
                        <p class="card-desc">Стоматологическая клиника с онлайн-записью, профилями врачей и контактной формой.</p>
                        <a href="https://ferid-agazade.github.io/dental-baku/" class="card-link" target="_blank">Открыть демо</a>
                    </div>
                </article>

                <!-- Card 3: Detailing Baku -->
                <article class="card reveal reveal-delay-3" data-site="detailing">
                    <div class="card-image" style="background-image: url('./assets/detailing.jpg');"></div>
                    <div class="card-content">
                        <h3 class="card-title">Detailing Baku</h3>
                        <p class="card-desc">Автомобильная полировка и красочные сервисы с галерейой работ и заявками.</p>
                        <a href="https://ferid-agazade.github.io/detailing-baku/" class="card-link" target="_blank">Открыть демо</a>
                    </div>
                </article>

                <!-- Card 4: Barbershop Baku -->
                <article class="card reveal reveal-delay-4" data-site="barber">
                    <div class="card-image" style="background-image: url('./assets/barber.jpg');"></div>
                    <div class="card-content">
                        <h3 class="card-title">Barbershop Baku</h3>
                        <p class="card-desc">Мужской салон с системой бронирования, портфолио стрижек и контактами.</p>
                        <a href="https://ferid-agazade.github.io/barbershop-baku/" class="card-link" target="_blank">Открыть демо</a>
                    </div>
                </article>

                <!-- Card 5: Pilates Baku -->
                <article class="card reveal reveal-delay-5" data-site="pilates">
                    <div class="card-image" style="background-image: url('./assets/pilates.jpg');"></div>
                    <div class="card-content">
                        <h3 class="card-title">Pilates Baku</h3>
                        <p class="card-desc">Фитнес-центр по pilates с расписанием занятий, инструкторам и онлайн-записью.</p>
                        <a href="https://ferid-agazade.github.io/pilates-baku/" class="card-link" target="_blank">Открыть демо</a>
                    </div>
                </article>

                <!-- Card 6: Agency Baku -->
                <article class="card reveal reveal-delay-6" data-site="agency">
                    <div class="card-image" style="background-image: url('./assets/agency.jpg');"></div>
                    <div class="card-content">
                        <h3 class="card-title">Agency Baku</h3>
                        <p class="card-desc">Веб-агентство с кейсами, команда и предложениями для клиентов малого и среднего бизнеса.</p>
                        <a href="https://ferid-agazade.github.io/agency-baku/" class="card-link" target="_blank">Открыть демо</a>
                    </div>
                </article>
            </div>
        </div>
    </section>

    <section class="tariffs" id="tariffs">
        <div class="portfolio-grid">
            <h2 style="text-align: center; margin-bottom: 2rem;">Пакеты услуг</h2>
            <div class="tariffs-grid">
                <div class="tariff-card reveal">
                    <div>Старт</div>
                    <div class="tariff-price">30 ₼</div>
                    <div class="tariff-period">запуск за 24 часа</div>
                    <ul style="text-align: left; margin: 1rem auto 0; max-width: 200px;">
                        <li>1 сайт</li>
                        <li>Базовая страница</li>
                        <li>Контакты</li>
                    </ul>
                </div>
                <div class="tariff-card reveal reveal-delay-1">
                    <div>Бизнес</div>
                    <div class="tariff-price">50 ₼</div>
                    <div class="tariff-period">запуск за 24 часа</div>
                    <ul style="text-align: left; margin: 1rem auto 0; max-width: 200px;">
                        <li>3 сайта</li>
                        <li>Кастомизация</li>
                        <li>CRM интеграция</li>
                    </ul>
                </div>
                <div class="tariff-card reveal reveal-delay-2">
                    <div>Премиум</div>
                    <div class="tariff-price">90 ₼</div>
                    <div class="tariff-period">запуск за 24 часа</div>
                    <ul style="text-align: left; margin: 1rem auto 0; max-width: 200px;">
                        <li>6 сайтов</li>
                        <li>Полная настройка</li>
                        <li>Поддержка 30 дней</li>
                    </ul>
                </div>
            </div>
        </div>
    </section>

    <section class="contact" id="contacts">
        <div class="portfolio-grid">
            <h2>Контакты</h2>
            <p>Email: ferid.aghazada.work@gmail.com</p>
            <div style="margin: 1.5rem 0;">
                <a href="https://wa.me/?text=Salam! Məlum olmam xoşbəraxşam." target="_blank">WhatsApp AZ</a>
                <span style="margin-left: 2rem; color: #666;">/ Nömrə 5 dəqiqəyə qoşulur AZ</span>
            </div>
            <div style="margin: 1.5rem 0;">
                <a href="https://wa.me/?text=Hello! I'd like to connect." target="_blank">WhatsApp RU</a>
                <span style="margin-left: 2rem; color: #666;">/ Номер подключается за 5 минут RU</span>
            </div>
            <div style="margin: 1.5rem 0;">
                <a href="https://wa.me/?text=Hello! I want to connect." target="_blank">WhatsApp EN</a>
                <span style="margin-left: 2rem; color: #666;">/ Number connects in 5 minutes EN</span>
            </div>
        </div>
    </section>

    <script>
        function setLang(lang) {
            document.documentElement.lang = lang;
            const buttons = document.querySelectorAll('#langSelector button');
            buttons.forEach(b => b.classList.toggle('active', b.dataset.lang === lang));

            // Translate text elements
            const translations = {
                az: {
                    nav: ['Портфолио', 'Тарифы', 'Контакты'],
                    hero: 'Ваши демо-сайты Баку',
                    subtitle: 'Представляем полный портфолио 6 готовых веб-сайтов для кофешопов и сервисов города',
                    title: 'Портфолио проектов',
                    view_all: 'Вsehene all',
                    tariffs: 'Пакеты услуг',
                    start: 'Старт',
                    business: 'Бизнес',
                    premium: 'Премиум',
                    per_hour: 'запуск за 24 часа',
                    contact: 'Контакты',
                    whatsapp: 'WhatsApp',
                },
                ru: {
                    nav: ['Портфолио', 'Тарифы', 'Контакты'],
                    hero: 'Ваши демо-сайты Баку',
                    subtitle: 'Представляем полный портфолио 6 готовых веб-сайтов для кофешопов и сервисов города',
                    title: 'Портфолио проектов',
                    view_all: 'Вsehene all',
                    tariffs: 'Пакеты услуг',
                    start: 'Старт',
                    business: 'Бизнес',
                    premium: 'Премиум',
                    per_hour: 'запуск за 24 часа',
                    contact: 'Контакты',
                    whatsapp: 'WhatsApp',
                },
                en: {
                    nav: ['Portfolio', 'Tariffs', 'Contacts'],
                    hero: 'Your Baku Demo Sites',
                    subtitle: 'Presenting a full portfolio of 6 ready web sites for coffee shops and city services',
                    title: 'Portfolio Projects',
                    view_all: 'View all',
                    tariffs: 'Tariff Packages',
                    start: 'Start',
                    business: 'Business',
                    premium: 'Premium',
                    per_hour: 'launch in 24 hours',
                    contact: 'Contacts',
                    whatsapp: 'WhatsApp',
                }
            };

            const t = translations[lang];
            document.querySelectorAll('[data-trans]').forEach(el => {
                const key = el.dataset.trans;
                if (t[key]) el.textContent = t[key];
            });

            // Update button active state
            buttons.forEach(b => b.classList.remove('active'));
            event.currentTarget.classList.add('active');
        }

        // Initialize language on load
        document.addEventListener('DOMContentLoaded', () => {
            const lang = localStorage.getItem('savedLang') || 'az';
            setLang(lang);
            localStorage.setItem('savedLang', lang);
        });

        // Reveal on scroll
        const revealElements = document.querySelectorAll('.reveal');
        const revealObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, { threshold: 0.1 });

        revealElements.forEach(el => revealObserver.observe(el));
    </script>
</body>
</html>"""

    with open(PORTFOLIO_INDEX, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Created {PORTFOLIO_INDEX}")


def copy_assets():
    """Copy asset images from source sites to portfolio-baku/assets/."""
    asset_dir = Path(ASSET_DEST)
    asset_dir.mkdir(parents=True, exist_ok=True)

    mappings = {
        "coffee": "sites_workspace/ember-bloom-original/cherry-espresso.jpg",
        "dental": "sites_workspace/dental-baku/assets/hero.jpg",
        "detailing": "sites_workspace/detailing-baku/assets/hero.jpg",
        "barber": "sites_workspace/barbershop-baku/assets/hero.jpg",
        "pilates": "sites_workspace/pilates-baku/assets/hero.jpg",
        "agency": "sites_workspace/agency-baku/assets/hero.jpg",
    }

    for name, src in mappings.items():
        dst = asset_dir / f"{name}.jpg"
        if dst.exists():
            print(f"Already exists: {dst} — skipping")
        else:
            shutil.copy2(src, dst)
            print(f"Copied {src} -> {dst}")


def main():
    print("=== Coffeeshop Portfolio Build Script ===\n")

    # Step 1: Copy assets
    print("Step 1: Copying asset images...")
    copy_assets()

    # Step 2: Generate index.html
    print("\nStep 2: Generating portfolio index.html...")
    generate_index_html("az")

    print("\n=== Build complete ===")
    print(f"Portfolio site: sites_workspace/portfolio-baku/index.html")
    print(f"Assets in: sites_workspace/portfolio-baku/assets/")

    # List copied assets
    asset_dir = Path("sites_workspace/portfolio-baku/assets/")
    if asset_dir.exists():
        print("\nAssets:")
        for f in sorted(asset_dir.glob("*.jpg")):
            print(f"  - {f.name}")


if __name__ == "__main__":
    main()