import re
import sys

with open('sites_workspace/detailing-baku/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Check for the 3 specific fact plaque texts
with open('results3.txt', 'w', encoding='utf-8') as out:
    for text in ['Запуск за 24 часа', '0 ₼/мес за хостинг', 'Заказы в WhatsApp']:
        found = text in html
        out.write(f'"{text}": {"FOUND" if found else "MISSING"}\n')

    # Also check full HTML for presence of plaque container
    plaque_check = 'fact-plaque' in html
    out.write(f'Fact plaque class found: {plaque_check}\n')

print('Results written to results3.txt')