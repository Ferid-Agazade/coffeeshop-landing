import os, re, urllib.request, urllib.parse
from PIL import Image

ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
WS = os.path.join(ROOT, "sites_workspace")

# 1. НАРЕЗКА КОЛЛАЖА МЕНЮ КОФЕЙНИ (5 рядов: 9 + 8 + 7 + 7 + 8 = 39 карточек)
coffee_dir = os.path.join(WS, "ember-bloom-original")
collage_path = os.path.join(coffee_dir, "menu_collage.jpg")
menu_out_dir = os.path.join(coffee_dir, "assets", "menu_items")
os.makedirs(menu_out_dir, exist_ok=True)

cut_files = []
if os.path.exists(collage_path):
    img = Image.open(collage_path).convert("RGB")
    W, H = img.size
    rows_layout = [9, 8, 7, 7, 8]
    row_h = H / len(rows_layout)
    idx = 1
    for r_idx, cols in enumerate(rows_layout):
        col_w = W / cols
        for c_idx in range(cols):
            crop = img.crop((int(c_idx * col_w + 3), int(r_idx * row_h + 3), int((c_idx + 1) * col_w - 3), int((r_idx + 1) * row_h - 3)))
            fn = f"item_{idx:02d}.jpg"
            crop.save(os.path.join(menu_out_dir, fn), quality=90)
            cut_files.append(f"./assets/menu_items/{fn}")
            idx += 1
    print(f"[OK] Коллаж нарезан: {len(cut_files)} фото в assets/menu_items/")
else:
    for fn in os.listdir(coffee_dir):
        if fn.lower().endswith((".jpg", ".jpeg", ".png")):
            cut_files.append(f"./{fn}")
    print(f"[INFO] menu_collage.jpg не найден в {coffee_dir}, использованы {len(cut_files)} текущих фото.")

# 2. ПРИВЯЗКА ФОТО В МЕНЮ КОФЕЙНИ
coffee_js = os.path.join(coffee_dir, "menu.js")
if os.path.exists(coffee_js) and cut_files:
    with open(coffee_js, "r", encoding="utf-8") as f:
        js_txt = f.read()
    counter = [0]
    def add_img_field(m):
        pic = cut_files[counter[0] % len(cut_files)]
        counter[0] += 1
        return m.group(0) + f'\n    image: "{pic}",'
    if 'image:' not in js_txt:
        js_txt = re.sub(r'\{\s*id:\s*["\'][^"\']+["\'],', add_img_field, js_txt)
        with open(coffee_js, "w", encoding="utf-8") as f:
            f.write(js_txt)
        print(f"[OK] Привязано {counter[0]} фото к позициям в menu.js")

# 3. ОЧИСТКА НИШЕВЫХ САЙТОВ И ОБНОВЛЕНИЕ ТАРИФОВ (30-40 AZN / 60 AZN КОФЕЙНЯ)
for slug in ["dental-baku", "detailing-baku", "barbershop-baku", "pilates-baku", "agency-baku", "portfolio-baku"]:
    p = os.path.join(WS, slug, "index.html")
    if not os.path.exists(p):
        continue
    with open(p, "r", encoding="utf-8") as f:
        html = f.read()
    html = re.sub(r'<div[^>]*class="[^"]*niche-switcher[^"]*"[^>]*>.*?</div>', '', html, flags=re.S)
    if slug == "detailing-baku":
        html = html.replace("НОВЫЙ", "Керамика 9H и детейлинг в Баку").replace("Telegram", "WhatsApp").replace("t.me/", "wa.me/")
    if slug in ("agency-baku", "portfolio-baku"):
        html = re.sub(r'\b50\s*₼', '40 ₼', html)
        html = re.sub(r'\b90\s*₼', '60 ₼', html)
    with open(p, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Обновлён сайт: {slug}")

# 4. ОБНОВЛЕНИЕ ТАРИФОВ В CRM (30 / 40 / 60 ₼)
crm_p = os.path.join(ROOT, "business_system", "crm_tracker.html")
if os.path.exists(crm_p):
    with open(crm_p, "r", encoding="utf-8") as f:
        crm = f.read()
    crm = crm.replace("50 ₼ (Бизнес)", "40 ₼ (Бизнес)").replace("90 ₼ (Премиум)", "60 ₼ (Кофейня / Премиум)")
    crm = crm.replace('value="50"', 'value="40"').replace('value="90"', 'value="60"')
    crm = crm.replace("30 / 50 / 90 ₼", "30 / 40 / 60 ₼").replace("30–50 ₼", "30–40 ₼ (кофейня 60 ₼)")
    with open(crm_p, "w", encoding="utf-8") as f:
        f.write(crm)
    print("[OK] CRM обновлена под тарифы 30 / 40 / 60 ₼")
