import glob
import re
import os
from urllib.parse import quote

niches_info = {
    'agency-baku': ('994501234567', 'Salam! Agency Baku tarifleri ile bagli melumat almaq isteyirem.'),
    'barbershop-baku': ('994501234567', 'Salam! Barbershop Baku xidmetlerine yazilmaq isteyirem.'),
    'catering-baku': ('994501234575', 'Salam! Catering Baku xidmeti barede etrafli melumat vererdeniz.'),
    'cosmetology-baku': ('994501234574', 'Salam! Cosmetology Baku prosedurlerine yazilmaq isteyirem.'),
    'dental-baku': ('994501234567', 'Salam! Dental Baku kabuluna yazilmaq isteyirem.'),
    'detailing-baku': ('994501234567', 'Salam! Detailing Baku xidmetleri ile maraqlaniram.'),
    'ember-bloom': ('994501234567', 'Salam! Ember Bloom Coffee menyusu ve sifarisle bagli.'),
    'ember-bloom-baku': ('994501234567', 'Salam! Ember Bloom Baku ucun melumat almaq isteyirem.'),
    'niche-perfume-baku': ('994501234567', 'Salam! Niche Perfume Baku sifaris etmek isteyirem.'),
    'pilates-baku': ('994501234567', 'Salam! Pilates Baku derslerine yazilmaq isteyirem.'),
    'tuning-baku': ('994501234573', 'Salam! Tuning Baku xidmetleri barede melumat almaq isteyirem.'),
    'portfolio-baku': ('994501234567', 'Salam! Portfolio Baku layiheleri ile maraqlaniram.'),
}

# patron: от "<a" до ">"; потом если внутри есть wa.me - пересоздаём тег полностью
pattern = re.compile(r'<a\b([^>]*)>', flags=re.IGNORECASE | re.DOTALL)

for path in glob.glob('sites_workspace/**/index.html', recursive=True):
    if 'original' in path.lower() or 'bak' in path.lower():
        continue
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()

    parts = os.path.normpath(path).split(os.sep)
    niche = parts[1] if len(parts) > 1 else 'baku'
    phone, msg = niches_info.get(niche, ('994501234567', f'Salam! {niche} barede melumat almaq isteyirem.'))
    target_url = f'https://wa.me/{phone}?text={quote(msg)}'

    def repl(m):
        attrs = m.group(1)
        if 'wa.me' not in attrs:
            return m.group(0)
        cls_match = re.search(r'class=["\']([^"\']*)["\']', attrs)
        cls = cls_match.group(1) if cls_match else 'btn'
        style_match = re.search(r'style=["\']([^"\']*)["\']', attrs)
        style = f' style="{style_match.group(1)}"' if style_match else ''
        # ищем текст кнопки в оригинальном теге
        # 찾ем </a> после этого opening tag? не можем, просто возьмём из контекста
        return f'<a class="{cls}"{style} href="{target_url}" target="_blank" rel="noopener noreferrer">'

    new_text = pattern.sub(repl, text)

    if new_text != text:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_text)
        print('Исправлен:', path)

print("Готово.")
