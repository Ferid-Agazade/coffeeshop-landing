import re, html, os

os.chdir('c:/Users/Fuad/Desktop/Coffeeshop landing')

files = {
    'barbershop': 'barbershop_out.html',
    'dental': 'dental_out.html',
    'pilates': 'pilates_out.html'
}

for name, f in files.items():
    with open(f, 'rb') as fh:
        data = fh.read().decode('utf-8', errors='replace')
    if data.startswith('\ufeff'):
        data = data[1:]
    with open(f'{name}.html', 'w', encoding='utf-8') as out:
        out.write(data)

    with open(f'{name}.html', 'r', encoding='utf-8') as fh2:
        content = fh2.read()

    # Extract title
    m = re.search(r'<title>(.*?)</title>', content)
    if m:
        title = html.unescape(m.group(1)).strip()
        print(f"{name} title: {title}")

    # Extract description
    m = re.search(r'<meta name="description" content="(.*?)"', content)
    if m:
        desc = html.unescape(m.group(1))
        print(f"{name} desc: {desc[:90]}...")

    print()