#!/usr/bin/env python3
"""Content pack generator for reels - 15 reels for 8 projects (2 reels per 8 projects with 1 gap)"""
content = [
    "Tuning Baku: Car detailing services - 30-600 AZN. WhatsApp: +994501234567",
    "Cosmetology Baku: Beauty services - 20-150 AZN. WhatsApp: +994501234567",
    "Catering Baku: Gourmet food services - 10-200 AZN. WhatsApp: +994501234567",
    "Agency Baku: Business website services - 500-3000 AZN. WhatsApp: +994501234567",
    "Baku Agency: Website services with Azerbaijani language support",
    "Baku Beauty: Facial care and massage services - 20-150 AZN",
    "Baku Food: Gourmet catering with organic ingredients - 10-200 AZN",
    "Catering Baku: Event catering services for 5-10 people - 80 AZN",
    "Baku Beauty: Facial treatments and skincare - 20-150 AZN",
    "Catering Baku: Event catering services for 5-10 people - 80 AZN",
    "Tuning Baku: Premium ceramic coating package - 300 AZN",
    "Cosmetology Baku: Full facial treatment package - 100 AZN",
    "Baku Food: Premium catering package with delivery - 150 AZN",
    "Baku Agency: Full website package with Azerbaijani language - 1500 AZN",
    "Cosmetology Baku: Premium facial package with massage - 120 AZN",
    "Baku Agency: Full website with SEO and support - 2000 AZN",
    "Cosmetology Baku: Premium spa package with massage - 150 AZN"
]
with open("C:\Users\Fuad\Desktop\Coffeeshop landing\ready_to_post\reels_script_content.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(content))
print("Reel scripts saved to reels_script_content.txt")