import re
import sys

with open('sites_workspace/detailing-baku/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Check fact plaques in hero
facts = re.findall(r'<li>([^<]+)</li>', html)
print('Current fact plaques:')
for i, f in enumerate(facts):
    # Write each fact to stderr to avoid encoding issues with stdout
    sys.stderr.write(f'  {i+1}. {f}\n')

print()
print('Required: "Запуск за 24 часа", "0 ₼/мес за хостинг", "Заказы в WhatsApp"')
print()

# Check WhatsApp phone
wh_phone = re.search(r'WHATSAPP_PHONE\s*=\s*["\']([^"\']+)["\']', html)
if wh_phone:
    print(f'WhatsApp phone: {wh_phone.group(1)}')
    print(f'Phone format: {"+994" in wh_phone.group(1) and len(wh_phone.group(1)) == 13}')

# Check pricing
prices = re.findall(r'ot\s+(\d+)\s+AZN', html, re.IGNORECASE)
print(f'\nPrices ot X AZN: {prices}')

price_examples = re.findall(r'\d+\s+AZN', html)
print(f'Price examples AZN: {price_examples}')

# Check for the 3 specific fact plaque texts
print()
for text in ['Запуск за 24 часа', '0 ₼/мес за хостинг', 'Заказы в WhatsApp']:
    found = text in html
    print(f'"{text}": {"FOUND" if found else "MISSING"}')

# Check nav links
nav_links = all(x in html for x in ['Услуги и цены', 'О студии', 'Записаться'])
print(f'\nNav links OK: {nav_links}')

# Check currency symbols
currency = re.findall(r'[AZN$€₽]', html)
print(f'Currency symbols: {currency}')

# Check about section 3 advantages
about_h3 = re.findall(r'<h3>([^<]+)</h3>', html)
print(f'\nAbout h3 tags: {about_h3}')

# Check footer phone
footer_phone = re.search(r'<span id="phone">([^<]+)</span>', html)
if footer_phone:
    print(f'\nFooter phone span: {footer_phone.group(1)}')

# Check facts content for specific texts
print('\nLooking for fact plaque content:')
for text in ['Запуск за 24 часа', '0 ₼', 'Заказы в']:
    positions = [m.start() for m in re.finditer(re.escape(text), html)]
    print(f'  "{text}": found at {len(positions)} positions')