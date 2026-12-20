with open('sites_workspace/detailing-baku/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re

print('File size:', len(html), 'chars')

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

print('\n=== REQUIRED SECTIONS ===')
for name, result in checks.items():
    status = 'OK' if result else 'MISSING'
    print('  [' + status + '] ' + name)

print('\n=== ANTI-AI FILTER ===')

# ne просто X, а Y
ne_matches = re.findall(r'ne\s+prosto\s+\w+\s+а\s+\w+', html)
ne_bad = len(ne_matches) > 0
print('  ne prosto X a Y: ' + ('FOUND BAD' if ne_bad else 'OK'))

# Long dash
dash_found = '—' in html
print('  Long dash: ' + ('FOUND' if dash_found else 'OK'))

# Emoji
emoji = re.findall(r'[\U0001F300-\U0001F5FF\U0001F600-\U0001F64F\U0001F680-\U0001F6FF\U00002600-\U000026FF\U00002700-\U000027BF]', html)
emoji_found = len(emoji) > 0
print('  Emoji: ' + ('FOUND' if emoji_found else 'OK') + (' - ' + str(emoji) if emoji_found else ''))

# Gradients
grad = re.search(r'background.*gradient|linear-gradient|radial-gradient', html, re.IGNORECASE)
grad_found = grad is not None
print('  Gradients: ' + ('FOUND' if grad_found else 'OK') + (' - ' + grad.group() if grad_found else ''))

# Neon - check for #FF00FF specifically and glow/neon words
neon_check = re.search(r'neon|#FF00-FF|glow', html, re.IGNORECASE)
# Also check if #FF appears as a standalone hex color pattern not part of longer codes
neon_str = 'FOUND' if neon_check else 'OK'
print('  Neon: ' + neon_str + (' - ' + neon_check.group() if neon_check else ''))

# Let's see where #FF appears
ff_matches = re.findall(r'#FF', html)
print('  #FF occurrences: ' + str(len(ff_matches)))

# Prices
prices = re.findall(r'ot\s+(\d+)\s+AZN', html, re.IGNORECASE)
print('  Prices "ot X AZN": ' + str(prices))

# WhatsApp phone
wh_phone = re.search(r'WHATSAPP_PHONE\s*=\s*["\']([^"\']+)["\']', html)
if wh_phone:
    p = wh_phone.group(1)
    has_994 = '+994' in p
    print('  WhatsApp phone: ' + p + ' +994: ' + ('yes' if has_994 else 'no'))

# Languages
az_check = html.count('az') + html.count('AZ') > 0
ru_keywords = ['рус', 'RU', 'ру']
ru_check = any(k in html for k in ru_keywords)
en_check = html.count('en') + html.count('EN') > 0
print('  Languages: AZ=' + str(az_check) + ', RU concepts=' + str(ru_check) + ', EN=' + str(en_check))

# Price examples
price_examples = re.findall(r'\d+\s+AZN', html)
print('  Price examples AZN: ' + str(price_examples[:8]))

# Check for actual color usage - look at CSS-related #FF patterns
color_ff = re.findall(r'#[A-Fa-f]{2}FF[^A-Za-z0-9]', html)
print('  Hex colors ending in FF: ' + str(color_ff))

# Laptop refs - avoid Unicode
laptop_count = html.lower().count('laptop')
print('  Laptop refs (plain): ' + str(laptop_count))

all_critical = not ne_bad and not dash_found and not emoji_found and not grad_found and not (neon_check and 'glow' in neon_check.group().lower())
print('\n=== ALL CRITICAL ANTI-AI CHECKS PASSED: ' + str(all_critical) + ' ===')