with open('sites_workspace/detailing-baku/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

print('File size:', len(html), 'chars')

# Basic structure checks
checks = {
    'hero': 'class="hero"' in html,
    'services': 'id="services"' in html or 'Услуги и цены' in html,
    'about': 'id="about"' in html or 'О студии' in html,
    'booking': 'id="booking"' in html or 'Когда вам удобно' in html,
    'footer': '<footer>' in html,
    'nav': '<nav>' in html,
    'form': 'id="form"' in html,
    'whatsapp': 'WhatsApp' in html or 'wa.me' in html,
    'phone': 'id="phone"' in html,
    'copyright': '© 2026' in html,
    'cormorant': 'Cormorant Garamond' in html,
    'manrope': 'Manrope' in html,
    'AZN': 'AZN' in html,
    'pricing': 'от' in html,
    'facts': 'facts' in html or 'Работаем' in html,
    'split': 'class="split"' in html,
    'brand': 'Atelier Detail' in html,
    'nav_links': all(x in html for x in ['Услуги и цены', 'О студии', 'Записаться']),
}

print("\n=== REQUIRED SECTIONS ===")
for name, result in checks.items():
    status = "OK" if result else "MISSING"
    print(f"  [{status}] {name}")

# Anti-AI checks
import re

print("\n=== ANTI-AI FILTER ===")

# ne просто X, а Y
ne_pattern = re.search(r'не\s+просто\s+\w+\s+а\s+\w+', html)
print(f"  ['{'FOUND BAD' if ne_pattern else 'OK'}] ne просто X, а Y")

# Long dash
dash_pattern = '—' in html
print(f"  ['{'FOUND' if dash_pattern else 'OK'}] Long dash —")

# Emoji
emoji = re.findall(r'[\U0001F300-\U0001F5FF\U0001F600-\U0001F64F\U0001F680-\U0001F6FF\U00002600-\U000026FF\U00002700-\U000027BF]', html)
print(f"  ['{'FOUND emoji' if emoji else 'OK'}] Emoji")

# Gradients
grad = re.search(r'background.*gradient|linear-gradient|radial-gradient', html, re.IGNORECASE)
print(f"  ['{'FOUND' if grad else 'OK'}] Gradients: {grad.group() if grad else 'none'}")

# Neon
neon = re.search(r'neon|#FF00FF|#FF|glow', html, re.IGNORECASE)
print(f"  ['{'FOUND' if neon else 'OK'}] Neon: {neon.group() if neon else 'none'}")

# Prices
prices = re.findall(r'от\s+(\d+)\s+AZN', html)
print(f"  Prices 'от X AZN': {prices}")

# WhatsApp phone
wh_phone = re.search(r'WHATSAPP_PHONE\s*=\s*[\'"]([^\'"]+)[\'"]', html)
if wh_phone:
    p = wh_phone.group(1)
    print(f"  WhatsApp phone: {p} - has +994: {'+994' in p}")

# Languages
az_check = html.count('az') + html.count('AZ') > 0
ru_keywords = ['рус', 'RU', 'ру']
ru_check = any(k in html for k in ru_keywords)
en_check = html.count('en') + html.count('EN') > 0
print(f"\n  Languages: AZ={az_check}, RU concepts={ru_check}, EN={en_check}")

# Price examples
price_examples = re.findall(r'\d+\s+AZN', html)
print(f"  Price examples AZN: {price_examples[:8]}")

# Check for device mockups
laptop_refs = html.lower().count('laptop') + html.lower().count('ноут')
print(f"  Laptop/ноут references: {laptop_refs}")

# Summary
all_critical_ok = (
    not ne_pattern and
    not dash_pattern and
    not emoji and
    not grad and
    not neon
)
print(f"\n=== ALL CRITICAL ANTI-AI CHECKS PASSED: {all_critical_ok} ===")