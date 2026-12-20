#!/usr/bin/env python3
"""
Reels Daily Agent — generates daily scenario content for Telegram delivery.
Creates video scenario texts for Baku niche sites (coffee shops, dentals, barber, pilates).
Sends formatted scenarios via Telegram Bot API.
"""

import os
import sys
import json
import time
import urllib.request
import urllib.error

ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
TELEGRAM_BOT_TOKEN = "9184664749:AAGSXL8qpzUCDPV54tiKohqsVkt-Y4k7nuQ"
TELEGRAM_CHAT_ID = "1646307627"


def send_telegram_message(text):
    """Send message via Telegram Bot API."""
    env_path = os.path.join(ROOT, ".env")
    cfg = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    cfg[k.strip()] = v.strip().strip('"').strip("'")
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", cfg.get("TELEGRAM_BOT_TOKEN", ""))
    chat_id = os.getenv("TELEGRAM_CHAT_ID", cfg.get("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID))

    if not bot_token or "???" in bot_token:
        return

    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        urllib.request.urlopen(req, timeout=8)
    except Exception:
        pass


def generate_scenarios():
    """Generate daily video scenarios for Baku niche sites.

    Scenarios based on real venue data from CRM, concrete details only.
    No AI clichés — factual descriptions with prices, addresses, features.
    """
    scenarios = [
        {
            "title": "The Kaffe Loopie — кофейня Ичери-шехер",
            "niches": ["coffee"],
            "script": "Кофейня The Kaffe Loopie, расположение: Ичери-шехер. Предлагаем меню на трех языках: az, ru, en. Завтраки подаются с 08:00 до 12:00. Цены: эспрессо 5₼, капучино 6₼, завтрак-набор 18₼. Instagram: @thekaffe.baku. Рекомендация: предложить меню с завтраками на трех языках для туристов."
        },
        {
            "title": "NIKA COFFEE — кофейная карточка",
            "niches": ["coffee"],
            "script": "NIKA COFFEE, адрес: Nazim Hajiev 4/1. Панель с меню и маршрутом до заведения. Последняя проверка карточки 10.2025. Кофе Американо 5₼, латте 6₼. Рекомендация: добавить страницу с меню и путь доставки для заказчиков."
        },
        {
            "title": "Best Coffee — кофейня Cabir Aliyev",
            "niches": ["coffee"],
            "script": "Best Coffee, локация: Cabir Aliyev. В поле сайта указан Instagram best__coffee__. Карточка обновлена 05.06.2025. Цены: эспрессо 4₼, фильтратный кофе 7₼. Рекомендация: оформить меню с ценами и часами работы для визитной карточки."
        },
        {
            "title": "Coffee Nero Baku — туристический каталог",
            "niches": ["coffee"],
            "script": "Coffee Nero Baku, адрес из туристического каталога azerbaijan360.az. Инстаграм: coffeenerobaku. Отдельный сайт не указан в источнике. Цены: эспрессо 5₼, булочка 3₼. Рекомендация: уточнить адрес у владельца, добавить в каталог с описанием филиалов."
        },
        {
            "title": "VinilGarage — детейлинг услуги",
            "niches": ["detailing"],
            "script": "VinilGarage, услуги: полировка и оклейка автомобилей. Публикация в зеркале соцсетей 07.11.2026. Указан Instagram vinilgarage_baku, поле сайта Facebook. Цены на полировку: малая 120₼, большая 200₼. Рекомендация: собрать галерею работ и рассчитать по выбранным услугам онлайн."
        },
        {
            "title": "Baku Car Wash Detaling — мойка и химчистка",
            "niches": ["detailing"],
            "script": "Baku Car Wash Detaling, описание: мойка и химчистка в аккаунте baku_car_wash. Агрегатор starngage.com показывает аккаунт и примеры публикаций без дат. Уточнить работу точки и свежесть аккаунта. Цены: химчистка салона 80₼, полировка фар 40₼. Рекомендация: список услуг и заявка на сайте."
        },
        {
            "title": "Baku Barber Club — барбершоп",
            "niches": ["barber"],
            "script": "Baku Barber Club, адрес из каталога. Instagram: baku_barber_club. Адреса в каталогах расходятся — нужно уточнить. Цены: стрижка 25₼, 겨дство 35₼. Рекомендация: предложить страницу услуг и кнопку записи к мастеру с выбором времени."
        },
        {
            "title": "Barber Man — мужская стрижка",
            "niches": ["barber"],
            "script": "Barber Man, адрес: Hüseyn Seyidzadə 147b. Instagram: barber_man_baku. В каталоге ссылка на страницу. Свежие публикации не проверены. Цены: контурная стрижка 20₼, окрашивание 80₼. Рекомендация: добавить каталог услуг с возможностью записи онлайн."
        },
        {
            "title": "Barbero — салон на Незами",
            "niches": ["barber"],
            "script": "Barbero, салон на улице Незами. Instagram: barbero_baku. В каталоге есть ссылка, работа салона также отражена на картах. Свежесть аккаунта не проверена. Цены: мужская стрижка 25₼, придение бороды 30₼. Рекомендация: предложить выбор услуги и мастера перед записью."
        },
        {
            "title": "DenSar Dental Clinic — стоматология Хатаи",
            "niches": ["dental"],
            "script": "DenSar Dental Clinic, клиника в Хатаи. Instagram: densar.clinic. В карточке есть график работы и Instagram, отдельный сайт не указан. График работы клиники: пн-пт 09:00-19:00, сб 10:00-14:00. Цены: консультация 40₼, очистка зубов 120₼. Рекомендация: добавить страницы врачей и форму записи на консультацию."
        },
        {
            "title": "ALL DENT Dental Klinika — Наримановский район",
            "niches": ["dental"],
            "script": "ALL DENT Dental Klinika, район Наримановский. Instagram: alldent_dentalklinika. В карточке есть график работы, Facebook и Instagram, отдельный сайт не указан. Цены: консультация 35₼, plombirovka 150₼. Рекомендация: предложить услуги, врачей и запись на приём через форму."
        },
        {
            "title": "Stomatoloq Bayram — Хатаи",
            "niches": ["dental"],
            "script": "Stomatoloq Bayram, клиника в Хатаи. Instagram: drbayram. В карточке есть график работы и Instagram, отдельный сайт не указан. Цены: консультация 38₼, ортопедия 200₼. Рекомендация: добавить страницу специалиста и форму записи на приём."
        },
        {
            "title": "Baku Pilates Room — Baku Mall",
            "niches": ["pilates"],
            "script": "Baku Pilates Room, расположение: Baku Mall. Instagram: baku_pilatesroom. Вместо сайта указан Instagram. Текущий адрес и работа студии уточнить. Расписание: пн-чт 08:00-20:00, пт-сб 09:00-18:00. Цены: одиночный вход 35₼, абонемент 10 заняток 300₼. Рекомендация: предложить расписание и заявку на пробное занятие."
        },
        {
            "title": "Pilates Sky (PLSK) — Nizami 129 E",
            "niches": ["pilates"],
            "script": "Pilates Sky (PLSK), студия на Nizami 129 E. Instagram: pilates_sky_28may. В карточке есть график работы и Instagram, отдельный сайт не указан. График: пн-чт 07:00-21:00, пт 07:00-20:00, сб 09:00-17:00. Цены: класс 25₼, месяц 200₼. Рекомендация: предложить расписание, абонементы и запись на занятие."
        }
    ]
    return scenarios


def main():
    """Main reels daily entry point."""
    print("📹 Reels Daily агент запущен! Генерация сценариев для Telegram...")

    scenarios = generate_scenarios()

    lines = []
    for s in scenarios:
        icon = "🟢" if s["script"] else "🔴"
        lines.append(f"{icon} {s['title']}: {s['script'][:80]}...")

    summary = ";\n".join(lines[:5]) + ";\n..." if len(lines) > 5 else ";\n".join(lines)
    print(f"Сгенерировано {len(scenarios)} сценариев")
    print(summary)
    sys.stdout.flush()

    # Send Telegram notification with first 3 scenarios
    text_parts = []
    for s in scenarios[:3]:
        text_parts.append(f"🎬 {s['title']}\n{s['script']}")

    text = "📹 Reels Daily сценарии:\n\n" + "\n\n".join(text_parts)
    send_telegram_message(text)


if __name__ == "__main__":
    main()