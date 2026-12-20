import pathlib, re

root = pathlib.Path('sites_workspace/ember-bloom-baku')
dirs = [root] + [root/d for d in ['dental-baku', 'detailing-baku', 'barbershop-baku', 'pilates-baku']]

# Read inject_brand.py snippet
snip_path = pathlib.Path('social_pack/instagram/brand_snippet.js')
snip = snip_path.read_text(encoding='utf-8')

with open('C:\\Users\\Fuad\\AppData\\Local\\Temp\\inject_results.txt', 'w', encoding='utf-8') as out:
    for d in dirs:
        f = d / 'index.html'
        if not f.exists():
            out.write('No: ' + str(f) + '\n')
            continue
        h = f.read_text(encoding='utf-8')
        if '__BRAND_ORIG' in h:
            out.write('Already: ' + str(f) + '\n')
            continue
        m = re.search(r'<title>(.*?)</title>', h, re.S)
        orig = re.split(r'\s*[|·–—-]\s*', m.group(1).strip())[0].strip() if m else ''
        if not orig:
            out.write('No title: ' + str(f) + '\n')
            continue
        tag = '<script>window.__BRAND_ORIG=' + repr(orig).replace("'", '"') + ';<\\/script><script>' + snip + '<\\/script>'
        h = h.replace('</body>', tag + '</body>', 1)
        f.write_text(h, encoding='utf-8')
        out.write('OK: ' + str(f) + ' -> ' + orig + '\n')
print('Done writing results')