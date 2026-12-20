with open('sites_workspace/detailing-baku/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re

print('=== COMPREHENSIVE VERIFICATION ===')
print('File size:', len(html), 'chars')

# ===== REQUIRED SECTIONS =====
sections = {
    'hero': ('class="hero"', 'Hero section', True),
    'services': ('id="services"', 'Services/pricing section', True),
    'about': ('id="about"', 'About studio section', True),
    'booking': ('id="booking"', 'Booking form section', True),
    'footer': ('<footer>', 'Footer', True),
    'nav': ('<nav>', 'Navigation', True),
    'form': ('id="form"', 'Contact form', True),
    'whatsapp': (html.count('WhatsApp') > 0 and html.count('wa.me') > 0, 'WhatsApp integration', False),
    'phone': ('id="phone"', 'Phone field', True),
    'copyright': ('© 2026', 'Copyright', True),
    'cormorant': ('Cormorant Garamond', 'Display font', True),
    'manrope': ('Manrope', 'Body font', True),
    'AZN': ('AZN', 'Currency', True),
    'pricing': ('от' in html, 'Price prefixes', False),
    'facts': ('facts' in html.lower() or 'Работаем' in html, 'Fact plaques', False),
    'split': ('class="split"' in html, 'Split layout', True),
    'brand': ('Atelier Detail', 'Brand', True),
}

print('\n=== REQUIRED SECTIONS ===')
for key, (check, desc, is_bool) in sections.items():
    if is_bool:
        result = check if isinstance(check, bool) else check in html
    else:
        result = check
    status = 'OK' if result else 'MISSING'
    print('  [{}] {}'.format(status, desc))

# nav_links check manually
nav_links = all(x in html for x in ['Услуги и цены', 'О студии', 'Записаться'])
print('  [{}] Nav links'.format('OK' if nav_links else 'MISSING'))

# ===== PRICE SPECIFICS =====
prices = re.findall(r'ot\s+(\d+)\s+AZN', html, re.IGNORECASE)

with open('prices_result.txt', 'w', encoding='utf-8') as f:
    f.write('Prices found (ot X AZN): ' + str(prices) + '\n')
    expected = ['40', '150', '200', '300', '600', '60']
    for e in expected:
        found = e in prices
        status = 'OK' if found else 'MISSING'
        f.write('    [{}] {} AZN\n'.format(status, e))

with open('prices_result.txt', 'a', encoding='utf-8') as f:
    f.write('\n=== PRICING ===\n')
    f.write('Prices found (ot X AZN): ' + str(prices) + '\n')
    expected = ['40', '150', '200', '300', '600', '60']
    for e in expected:
        found = e in prices
        status = 'OK' if found else 'MISSING'
        f.write('    [{}] {} AZN\n'.format(status, e))

# ===== WHATSAPP LOGIC =====
wh_phone = re.search(r'WHATSAPP_PHONE\s*=\s*["\']([^"\']+)["\']', html)
with open('whatsapp_result.txt', 'w', encoding='utf-8') as f:
    if wh_phone:
        p = wh_phone.group(1)
        f.write('=== WHATSAPP ===\n')
        f.write('Phone constant: ' + p + '\n')
        f.write('Has +994: ' + ('yes' if '+994' in p else 'no') + '\n')
    else:
        f.write('=== WHATSAPP ===\n')
        f.write('Phone constant: NOT FOUND\n')

# ===== LANGUAGE SUPPORT =====
az_count = html.count('az') + html.count('AZ')
ru_keywords = ['рус', 'RU', 'ру']
ru_found = any(k in html for k in ru_keywords)
en_count = html.count('en') + html.count('EN')
with open('languages_result.txt', 'w', encoding='utf-8') as f:
    f.write('=== LANGUAGES ===\n')
    f.write('AZ occurrences: ' + str(az_count) + '\n')
    f.write('RU keywords: ' + ('found' if ru_found else 'not found') + '\n')
    f.write('EN occurrences: ' + str(en_count) + '\n')

# ===== ANTI-AI FILTER =====
ne_matches = re.findall(r'ne\s+prosto\s+\w+\s+а\s+\w+', html)
dash_found = '—' in html
emoji = re.findall(r'[\U0001F300-\U0001F5FF\U0001F600-\U0001F64F\U0001F680-\U0001F6FF\U00002600-\U000026FF\U00002700-\U000027BF]', html)
grad = re.search(r'background.*gradient|linear-gradient|radial-gradient', html, re.IGNORECASE)
neon = re.search(r'neon|#FF00-FF|glow', html, re.IGNORECASE)

with open('anti_ai_result.txt', 'w', encoding='utf-8') as f:
    f.write('=== ANTI-AI FILTER ===\n')
    f.write('ne prosto X a Y: ' + ('OK' if len(ne_matches) == 0 else 'FOUND BAD - ' + str(ne_matches[:3])) + '\n')
    f.write('Long dash (—): ' + ('OK' if not dash_found else 'FOUND BAD') + '\n')
    f.write('Emoji: ' + ('OK' if len(emoji) == 0 else 'FOUND - ' + str(len(emoji)) + ' found') + '\n')
    f.write('Gradients: ' + ('OK' if grad is None else 'FOUND - ' + grad.group()) + '\n')
    f.write('Neon: ' + ('OK' if neon is None else 'FOUND - ' + neon.group()) + '\n')

# ===== KEY CONTENT ELEMENTS =====
with open('keycontent_result.txt', 'w', encoding='utf-8') as f:
    f.write('=== KEY CONTENT ===\n')
    # Fact plaques under CTA
    fact_plaques = re.findall(r'(Запуск за|0 ₼|Заказы в)', html)
    f.write('Fact plaques: ' + str(fact_plaques) + '\n')

    # Services list
    services = re.findall(r'(?:комплексная|глубокая|polish|ceramic|film|headlight)\s+ wash|от\s+\d+\s+AZN', html, re.IGNORECASE)
    f.write('Service price patterns: ' + str(len(services)) + ' found\n')

    # Currency switcher
    currency = re.findall(r'₽|AZN|\$|EUR', html)
    f.write('Currency symbols: ' + str(currency) + '\n')

    # Laptop/device mockups
    laptop_refs = html.lower().count('laptop')
    f.write('Laptop refs: ' + str(laptop_refs) + '\n')

    # Footer phone
    footer_phone = re.search(r'[\+\d]{10,}', html)
    if footer_phone:
        f.write('Footer phone: ' + footer_phone.group() + '\n')

with open('ALL_RESULT.txt', 'w', encoding='utf-8') as f:
    f.write('=== ALL CHECKS COMPLETE ===\n')

print('Verification complete. Results written to ./ files.')