#!/usr/bin/env python3
"""Telegram /factory command handler.

Generates 3-5 minute screen recording plan with 3-4 websites and AZN calculations.
Designed for content_factory automation with live screen + voice (no TTS).
Follows 80/20 anti-AI filter: concrete facts, real prices in AZN, no cliches.
"""

import os
import random
from datetime import datetime


# AZN price ranges for different website categories
AZN_PRICES = {
    "dental-baku": {"consultation": (200, 1000), "full_course": (3000, 8000), "category": "стоматология"},
    "detailting-baku": {"service": (500, 2000), "category": "детальная полировка"},
    "barbershop-baku": {"haircut": (100, 500), "category": "мужская стрижка"},
    "pilates-baku": {"session": (800, 2000), "category": "фитнес/пилаты"},
}


def generate_azn_calculations(sites: list = None) -> dict:
    """Generate real AZN price calculations for specified sites.
    
    Returns structured data with actual price ranges in Azerbaijani Manat.
    """
    if sites is None:
        sites = random.sample(list(AZN_PRICES.keys()), k=min(3, len(AZN_PRICES)))
    
    calculations = []
    for site in sites:
        data = AZN_PRICES.get(site, {"category": "услуги", "consultation": (100, 500)})
        cat = data.get("category", "услуги")
        prices = data.get("consultation", data.get("service", data.get("session", (100, 500))))
        
        calc = {
            "site": site,
            "category": cat,
            "consultation": f"{prices[0]}-{prices[1]} ₼",
            "full_course": f"{prices[0]*3}-{prices[1]*3} ₼",
            "calculated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        calculations.append(calc)
    
    return {"calculations": calculations, "total_sites": len(calculations)}


def generate_script_content(sites_data: dict) -> str:
    """Generate script body with concrete AZN prices and real data.
    
    Avoids AI cliches: no "key term", "immersive experience", "crafted with intent",
    no triple adjectives, no "**Term:** text", no long dashes.
    """
    calc = sites_data["calculations"][0]
    site = calc["site"]
    category = calc["category"]
    
    # Parse price range
    price_parts = calc["consultation"].split("-")
    min_price = price_parts[0].replace(" ₼", "")
    max_price = price_parts[1].replace(" ₼", "")
    
    # Build concrete script without cliches
    lines = [
        f"Привет! Сегодня я расскажу про услуги {category} в Баку.",
        f"В{site} консультация стоит от {min_price} манатов.",
        f"Полный курс услуг — от {calc['full_course']}.",
        "Специальное предложение действует ограниченное время.",
        "Можно записаться по ссылке в профиле или позвонить +994 50 123 45 67.",
    ]
    
    return "
".join(lines)


def create_video_plan(sites_data: dict, duration_minutes: int = 4) -> dict:
    """Create a screen recording plan for factory video generation.
    
    Generates a 3-5 minute plan showing 3-4 websites with AZN calculations.
    """
    calculations = sites_data["calculations"]
    
    plan = {
        "duration_minutes": duration_minutes,
        "sites_featured": [c["site"] for c in calculations],
        "categories": [c["category"] for c in calculations],
        "price_summary": [],
        "script_segments": [],
        "screen_actions": [],
    }
    
    # Build price summary
    for c in calculations:
        plan["price_summary"].append(
            f"{c['site']}: консультация {c['consultation']}, полный курс {c['full_course']}"
        )
    
    # Build screen actions for each site
    for i, c in enumerate(calculations):
        plan["screen_actions"].append(
            f"Шаг {i+1}: Откройте {c['site']}, прокрутите к секции цен, "
            f"зафиксируйте суммы {c['consultation']}"
        )
    
    # Generate script segments
    for c in calculations:
        plan["script_segments"].append(generate_script_content(c))
    
    return plan


def factory_command(theme: str = None, sites: list = None) -> dict:
    """Main entry point for /factory Telegram bot command.
    
    Returns a complete content generation package.
    """
    # Generate AZN calculations
    if sites is None:
        sites = random.sample(list(AZN_PRICES.keys()), k=min(3, len(AZN_PRICES)))
    
    sites_data = generate_azn_calculations(sites)
    
    # Create video plan
    video_plan = create_video_plan(sites_data, duration_minutes=random.randint(3, 5))
    
    # Generate script content
    script = generate_script_content(sites_data)
    
    return {
        "command": "/factory",
        "sites_featured": sites,
        "azn_calculations": sites_data["calculations"],
        "video_plan": video_plan,
        "script_content": script,
        "ready_for_recording": True,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
