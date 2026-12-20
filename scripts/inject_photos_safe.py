import os, re

WS = r"C:\Users\Fuad\Desktop\Coffeeshop landing\sites_workspace"

SITE_PHOTOS = {
    "dental-baku": [
        ("hero.jpg", "Клиника и 3D-диагностика"),
        ("doctor1.jpg", "Имплантология и хирургия"),
        ("doctor2.jpg", "Ортодонтия и эстетика"),
        ("smile.jpg", "Керамические виниры")
    ],
    "detailing-baku": [
        ("hero.jpg", "Керамика 9H и защита кузова"),
        ("polish.jpg", "Восстановительная полировка"),
        ("interior.jpg", "Глубокая химчистка салона")
    ],
    "barbershop-baku": [
        ("hero.jpg", "Атмосфера барбершопа"),
        ("barber1.jpg", "Топ-мастера Баку"),
        ("cut.jpg", "Skin Fade и оформление бороды")
    ],
    "pilates-baku": [
        ("hero.jpg", "Зал Reformer Pilates"),
        ("class.jpg", "Персональные и мини-группы")
    ],
    "agency-baku": [
        ("hero.jpg", "Современный веб-дизайн"),
        ("work.jpg", "Адаптив под телефон и WhatsApp")
    ]
}

GALLERY_BLOCK = """
<!-- LOCAL_ASSETS_GALLERY -->
<section style="max-width:1140px;margin:36px auto;padding:0 20px;">
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;">
    __ITEMS__
  </div>
</section>
"""

for slug, photos in SITE_PHOTOS.items():
    path = os.path.join(WS, slug, "index.html")
    if not os.path.exists(path):
        continue

    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Заменяем старые пути на локальные ./assets/..., если в тегах <img> были внешние ссылки или пустые src
    real_files = [fn for fn, _ in photos if os.path.exists(os.path.join(WS, slug, "assets", fn))]
    if real_files:
        idx_counter = [0]
        def repl_img(match):
            tag = match.group(0)
            fn = real_files[idx_counter[0] % len(real_files)]
            idx_counter[0] += 1
            if 'src="' in tag:
                tag = re.sub(r'src="[^"]*"', f'src="./assets/{fn}"', tag)
            return tag
        html = re.sub(r'<img\b[^>]*>', repl_img, html)

    # 2. Если на странице мало тегов <img или фото не встали в блоки, добавляем аккуратную витрину с нашими фото перед </body>
    if "<!-- LOCAL_ASSETS_GALLERY -->" not in html and real_files:
        items_html = ""
        for fn, title in photos:
            if os.path.exists(os.path.join(WS, slug, "assets", fn)):
                items_html += f'''
                <div style="border-radius:16px;overflow:hidden;border:1px solid rgba(128,128,128,0.22);background:rgba(128,128,128,0.06);">
                  <img src="./assets/{fn}" alt="{title}" style="width:100%;height:230px;object-fit:cover;display:block;">
                  <div style="padding:12px 14px;font-weight:600;font-size:15px;">{title}</div>
                </div>'''
        block = GALLERY_BLOCK.replace("__ITEMS__", items_html)
        if "</body>" in html:
            html = html.replace("</body>", block + "\n</body>")
        else:
            html += block

    # 3. Убираем нижнюю панель навигации по чужим нишам, если она есть
    html = re.sub(r'<div[^>]*class="[^"]*niche-switcher[^"]*"[^>]*>.*?</div>', '', html, flags=re.S)

    # 4. На последнем сайте (agency-baku) обновляем цены на 30/50/90 ₼ и вычищаем англицизмы
    if slug == "agency-baku":
        for old_p, new_p in [("255", "30"), ("150", "30"), ("425", "50"), ("250", "50"), ("300", "50"), ("680", "90"), ("400", "90")]:
            html = re.sub(rf'\b{old_p}\s*(₼|AZN|манат)', rf'{new_p} \1', html)
            html = re.sub(rf'>\s*{old_p}\s*<', f'>{new_p}<', html)
        html = html.replace("without token exposure", "с прямым подключением")
        html = re.sub(r'\$\d+', '50 ₼', html)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Обновлён: {slug} (фото: {real_files})")
