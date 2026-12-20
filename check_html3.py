import re
import sys

with open('sites_workspace/detailing-baku/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Check fact plaques in hero
facts = re.findall(r'<li>([^<]+)</li>', html)

# Write to file to avoid encoding issues
with open('results2.txt', 'w', encoding='utf-8') as out:
    out.write('Current fact plaques:\n')
    for i, f in enumerate(facts):
        out.write(f'  {i+1}. {f}\n')

    out.write('\nRequired: "Запуск за 24 часа", "0 ₼/мес за хостинг", "Заказы в WhatsApp"\n')
    out.write('\n')

    # Check WhatsApp phone
    wh_phone = re.search(r'WHATSAPP_PHONE\s*=\s*["\']([^"\']+)["\']', html)
    if wh_phone:
        out.write(f'WhatsApp phone: {wh_phone.group(1)}\n')
        out.write(f'Phone format: {"+994" in wh_phone.group(1) and len(wh_phone.group(1)) == 13}\n')

    # Check pricing
    prices = re.findall(r'ot\s+(\d+)\s+AZN', html, re.IGNORECASE)
    out.write(f'\nPrices ot X AZN: {prices}\n')

    price_examples = re.findall(r'\d+\s+AZN', html)
    out.write(f'Price examples AZN: {price_examples}\n')

    # Check for the 3 specific fact plaque texts
    out.write('\n')
    for text in ['Запуск за 24 часа', '0 ₼/мес за хостинг', 'Заказы в WhatsApp']:
        found = text in html
        out.write(f'"{text}": {"FOUND" if found else "MISSING"}\n')

    # Check nav links
    nav_links = all(x in html for x in ['Услуги и цены', 'О студии', 'Записаться'])
    out.write(f'\nNav links OK: {nav_links}\n')

    # Check currency symbols
    currency = re.findall(r'[AZN$€₽]', html)
    out.write(f'Currency symbols: {currency}\n')

    # Check about section 3 advantages
    about_h3 = re.findall(r'<h3>([^<]+)</h3>', html)
    out.write(f'\nAbout h3 tags: {about_h3}\n')

    # Check footer phone
    footer_phone = re.search(r'<span id="phone">([^<]+)</span>', html)
    if footer_phone:
        out.write(f'\nFooter phone span: {footer_phone.group(1)}\n')

    # Check facts content for specific texts
    out.write('\nLooking for fact plaque content:\n')
    for text in ['Запуск за 24 часа', '0 ₼', 'Заказы в']:
        positions = [m.start() for m in re.finditer(re.escape(text), html)]
        out.write(f'  "{text}": found at {len(positions)} positions\n')

print('Results written to results2.txt')