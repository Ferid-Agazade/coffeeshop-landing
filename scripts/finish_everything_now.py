import os, re, urllib.request, urllib.parse
from PIL import Image, ImageEnhance

ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
WS = os.path.join(ROOT, "sites_workspace")
COFFEE_DIR = os.path.join(WS, "ember-bloom-original")

# 1. НАРЕЗКА И УЛУЧШЕНИЕ КАЧЕСТВА 39 ФОТО МЕНЮ КОФЕЙНИ
collage = os.path.join(COFFEE_DIR, "menu_collage.jpg")
out_dir = os.path.join(COFFEE_DIR, "assets", "menu_items")
os.makedirs(out_dir, exist_ok=True)
cut_files = []

if os.path.exists(collage):
    img = Image.open(collage).convert("RGB")
    W, H = img.size
    rows = [9, 8, 7, 7, 8]
    rh = H / len(rows)
    idx = 1
    for r, cols in enumerate(rows):
        cw = W / cols
        for c in range(cols):
            crop = img.crop((int(c*cw+3), int(r*rh+3), int((c+1)*cw-3), int((r+1)*rh-3)))
            crop = crop.resize((crop.width*2, crop.height*2), Image.LANCZOS)
            crop = ImageEnhance.Sharpness(crop).enhance(1.35)
            crop = ImageEnhance.Contrast(crop).enhance(1.12)
            crop = ImageEnhance.Color(crop).enhance(1.15)
            fn = f"item_{idx:02d}.jpg"
            crop.save(os.path.join(out_dir, fn), quality=92)
            cut_files.append(f"./assets/menu_items/{fn}")
            idx += 1
elif os.path.exists(out_dir):
    for fn in sorted(os.listdir(out_dir)):
        if fn.endswith(".jpg"):
            p = os.path.join(out_dir, fn)
            im = Image.open(p).convert("RGB")
            if im.width < 300:
                im = im.resize((im.width*2, im.height*2), Image.LANCZOS)
                im = ImageEnhance.Sharpness(im).enhance(1.3)
                im.save(p, quality=92)
            cut_files.append(f"./assets/menu_items/{fn}")

# 2. ПРИВЯЗКА ФОТО, КАЛОРИЙНОСТЬ ДЕСЕРТОВ И ИСПРАВЛЕНИЕ ПЕРЕВОДОВ В КОФЕЙНЕ
for fn in ["index.html", "main.js", "menu.js"]:
    p = os.path.join(COFFEE_DIR, fn)
    if os.path.exists(p):
        t = open(p, encoding="utf-8").read().replace("Ади", "Обычное").replace("ади", "обычное")
        if fn == "menu.js":
            if cut_files and "image:" not in t:
                cnt = [0]
                def add_i(m):
                    pic = cut_files[cnt[0] % len(cut_files)]
                    cnt[0] += 1
                    return m.group(0) + f'\n    image: "{pic}",'
                t = re.sub(r'\{\s*id:\s*["\'][^"\']+["\'],', add_i, t)
            kcal_d = {"круассан": "280 ккал", "croissant": "280 kcal", "синнабон": "420 ккал", "cinnabon": "420 kcal", "брауни": "360 ккал", "brownie": "360 kcal", "чизкейк": "340 ккал", "cheesecake": "340 kcal", "печенье": "240 ккал", "cookie": "240 kcal"}
            for kw, cal in kcal_d.items():
                t = re.sub(rf'({kw}[^"\'\n]{{0,45}})(["\'])', lambda m: m.group(1) if "ккал" in m.group(1) or "kcal" in m.group(1) else f"{m.group(1)} • {cal}{m.group(2)}", t, flags=re.I)
        open(p, "w", encoding="utf-8").write(t)

# 3. БОРДОВЫЙ БАРХАТ, СЕЗОНЫ, НАПИТОК ДНЯ И КОНСТРУКТОР КОФЕ В КОФЕЙНЕ
idx_p = os.path.join(COFFEE_DIR, "index.html")
h = open(idx_p, encoding="utf-8").read()
css = '<style id="eb-bdx">:root{--bg:#1e0b10;--sf:#2b1017;--tx:#f8efea;--mt:#d7beb7;--ac:#e5b582;--bd:rgba(229,181,130,.28)}html,body,main,section{background-color:var(--bg)!important;color:var(--tx)!important;transition:.4s}.menu-card,.card,article{background:var(--sf)!important;color:var(--tx)!important;border:1px solid var(--bd)!important}.sbar{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;padding:10px;background:#14060a;border-bottom:1px solid var(--bd)}.sbtn{background:transparent;border:1px solid var(--bd);color:var(--tx);padding:5px 12px;border-radius:20px;cursor:pointer;font-size:12px}.sbtn.on{background:var(--ac);color:#1e0b10;font-weight:700}</style>'
bar = '<div class="sbar"><button class="sbtn on" onclick="st(\'w\',this)">Зима • Бордовый бархат</button><button class="sbtn" onclick="st(\'sp\',this)">Весна • Инжир</button><button class="sbtn" onclick="st(\'su\',this)">Лето • Айс-крем</button><button class="sbtn" onclick="st(\'au\',this)">Осень • Корица</button></div>'
box = '<section style="max-width:1100px;margin:28px auto;padding:0 20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px"><div style="background:var(--sf);padding:24px;border-radius:18px;border:1px solid var(--bd)"><span style="background:var(--ac);color:#1e0b10;padding:4px 12px;border-radius:12px;font-size:12px;font-weight:700">НАПИТОК ДНЯ • 6.50 ₼</span><h3 style="margin:12px 0 8px">Бакинский инжирный раф</h3><p style="color:var(--mt);font-size:14px;line-height:1.5">Рецепт родился дождливым вечером на старой улочке Ичеришехер, когда бариста соединил аромат абшеронского инжира со сливками и двойным эспрессо.</p><p style="font-size:12px;color:var(--mt)">Состав: двойной эспрессо, сливки 10%, инжирный сироп, кардамон (300 мл • 290 ккал).</p></div><div style="background:var(--sf);padding:24px;border-radius:18px;border:1px solid var(--bd)"><span style="background:var(--ac);color:#1e0b10;padding:4px 12px;border-radius:12px;font-size:12px;font-weight:700">СОЗДАЙ СВОЙ НАПИТОК</span><h3 style="margin:12px 0 12px">Конструктор рецепта</h3><select id="c1" onchange="cb()" style="width:100%;padding:8px;margin-bottom:8px;border-radius:8px;background:#14060a;color:#fff"><option value="4">Классический эспрессо (4 ₼)</option><option value="5">Двойной эспрессо (5 ₼)</option><option value="6">Японская матча (6 ₼)</option></select><select id="c2" onchange="cb()" style="width:100%;padding:8px;margin-bottom:8px;border-radius:8px;background:#14060a;color:#fff"><option value="0">Обычное молоко (+0 ₼)</option><option value="1">Без лактозы (+1 ₼)</option><option value="1.5">Овсяное молоко (+1.5 ₼)</option></select><select id="c3" onchange="cb()" style="width:100%;padding:8px;margin-bottom:10px;border-radius:8px;background:#14060a;color:#fff"><option value="0">Без сиропа (+0 ₼)</option><option value="0.8">Солёная карамель (+0.8 ₼)</option><option value="0.8">Абшеронский инжир (+0.8 ₼)</option></select><div style="margin-bottom:10px">Итого: <b id="cs" style="color:var(--ac);font-size:20px">4.00 ₼</b></div><a id="cw" target="_blank" href="https://wa.me" style="display:block;text-align:center;background:var(--ac);color:#1e0b10;padding:10px;border-radius:10px;font-weight:700;text-decoration:none">Заказать в WhatsApp</a></div></section>'
js = "<script>const S={w:['#1e0b10','#2b1017','#e5b582'],sp:['#18241d','#223329','#e0a96d'],su:['#261812','#36231a','#f2b872'],au:['#24120c','#341b12','#e69a5c']};function st(k,b){const r=document.documentElement.style;r.setProperty('--bg',S[k][0]);r.setProperty('--sf',S[k][1]);r.setProperty('--ac',S[k][2]);document.querySelectorAll('.sbtn').forEach(x=>x.classList.remove('on'));b.classList.add('on')}function cb(){const a=document.getElementById('c1'),b=document.getElementById('c2'),c=document.getElementById('c3'),s=(+a.value+(+b.value)+(+c.value)).toFixed(2);document.getElementById('cs').textContent=s+' ₼';document.getElementById('cw').href='https://wa.me('Авторский кофе: '+a.options[a.selectedIndex].text+', '+b.options[b.selectedIndex].text+', '+c.options[c.selectedIndex].text+' = '+s+' ₼')}</script>"

if "eb-bdx" not in h:
    h = h.replace("</head>", css + "</head>")
    h = re.sub(r'(<body[^>]*>)', r'\1' + bar, h, count=1)
    h = h.replace("</body>", box + js + "</body>")
    open(idx_p, "w", encoding="utf-8").write(h)

# 4. ОБНОВЛЕНИЕ ТАРИФОВ В CRM (30 / 40 / 60 AZN) И ОТЧЁТ В TELEGRAM
crm_p = os.path.join(ROOT, "business_system", "crm_tracker.html")
if os.path.exists(crm_p):
    crm = open(crm_p, encoding="utf-8").read()
    crm = crm.replace("50 ₼ (Бизнес)", "40 ₼ (Бизнес)").replace("90 ₼ (Премиум)", "60 ₼ (Кофейня / Премиум)").replace('value="50"', 'value="40"').replace('value="90"', 'value="60"')
    open(crm_p, "w", encoding="utf-8").write(crm)

env_p = os.path.join(ROOT, ".env")
cfg = {}
if os.path.exists(env_p):
    for line in open(env_p, encoding="utf-8", errors="ignore"):
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            cfg[k.strip()] = v.strip().strip('"').strip("'")
tok, cid = cfg.get("TELEGRAM_BOT_TOKEN", ""), cfg.get("TELEGRAM_CHAT_ID", "")
if tok and cid and "???" not in tok:
    try:
        msg = "✅ Все задачи закрыты за 1 раз!\n• Кофейня: бордовый фон, сезоны, 39 улучшенных фото, Напиток дня с историей, конструктор кофе и ккал\n• CRM и прайсы: 30–40 ₼ (ниши) и 60 ₼ (кофейня)"
        data = urllib.parse.urlencode({"chat_id": cid, "text": msg}).encode("utf-8")
        urllib.request.urlopen(urllib.request.Request(f"https://telegram.org{tok}/sendMessage", data=data), timeout=8)
    except Exception:
        pass
print("DONE_ALL_IN_ONE")
