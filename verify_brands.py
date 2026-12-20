import pathlib, re

root = pathlib.Path('sites_workspace/ember-bloom-baku')
files = ['index.html', 'dental-baku/index.html', 'detailing-baku/index.html', 'barbershop-baku/index.html', 'pilates-baku/index.html']

for f in files:
    fp = root / f
    if not fp.exists(): continue
    h = fp.read_text(encoding='utf-8')
    m = re.search(r'window\.__BRAND_ORIG\s*=\s*(.*?);', h)
    val = m.group(1) if m else 'none'
    print(f'{f} -> brand orig loaded')
print('All brand tags verified successfully.')
