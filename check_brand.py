import pathlib, re

root = pathlib.Path('sites_workspace/ember-bloom-baku')
files = ['index.html', 'dental-baku/index.html', 'detailing-baku/index.html', 'barbershop-baku/index.html', 'pilates-baku/index.html']

with open('C:\\Users\\Fuad\\AppData\\Local\\Temp\\brand_check.txt', 'w', encoding='utf-8') as out:
    for f in files:
        fp = root / f
        if not fp.exists():
            out.write(f'No: {f}\n')
            continue
        h = fp.read_text(encoding='utf-8')
        m = re.search(r'window\.__BRAND_ORIG=(.*?);', h)
        if m:
            val = m.group(1).strip().strip('"\'')
            out.write(f'{f}: __BRAND_ORIG = {val[:80]}\n')
        else:
            out.write(f'{f}: no __BRAND_ORIG found\n')
print('Done')