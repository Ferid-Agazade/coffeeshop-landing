import os, re

d = r"C:\Users\Fuad\Desktop\Coffeeshop landing\sites_workspace\ember-bloom-original"

# 1. Добавляем калорийность (ккал) прямо в текст описания десертов в menu.js + чистим перевод
mp = os.path.join(d, "menu.js")
if os.path.exists(mp):
    mt = open(mp, encoding="utf-8").read().replace("Ади", "Обычное").replace("ади", "обычное")
    kcal_dict = {
        "круассан": "280 ккал", "croissant": "280 kcal", "kruassan": "280 kkal",
        "синнабон": "420 ккал", "cinnabon": "420 kcal",
        "брауни": "360 ккал", "brownie": "360 kcal",
        "чизкейк": "340 ккал", "cheesecake": "340 kcal",
        "печенье": "240 ккал", "cookie": "240 kcal",
        "слойка": "290 ккал", "puff": "290 kcal",
        "тарт": "310 ккал", "tart": "310 kcal",
        "торт": "350 ккал", "cake": "350 kcal", "tort": "350 kkal"
    }
    for kw, cal in kcal_dict.items():
        mt = re.sub(rf'({kw}[^"\'\n]{{0,45}})(["\'])', lambda m: m.group(1) if "ккал" in m.group(1) or "kcal" in m.group(1) or "kkal" in m.group(1) else f"{m.group(1)} • {cal}{m.group(2)}", mt, flags=re.I)
    open(mp, "w", encoding="utf-8").write(mt)

# 2. Перекрашиваем все секции в бордовый бархат + добавляем сезоны, Напиток дня и Конструктор кофе перед меню
idx = os.path.join(d, "index.html")
h = open(idx, encoding="utf-8").read()

css = """
<style id="eb-bordeaux-theme">
  :root { --bg:#1e0b10; --sf:#2b1017; --tx:#f8efea; --mt:#d7beb7; --ac:#e5b582; --bd:rgba(229,181,130,0.28); }
  html, body, main, section, .menu-section, .flavours-section, .contact-section {
    background-color: var(--bg) !important;
    color: var(--tx) !important;
    transition: background-color 0.45s ease, color 0.4s ease !important;
  }
  .menu-card, .card, article, .flavour-card, .modal-box, .drawer {
    background: var(--sf) !important;
    color: var(--tx) !important;
    border: 1px solid var(--bd) !important;
  }
  h1, h2, h3, h4, p, span, label, button { color: inherit; }
  .filter-btn, .pill-btn { border-color: var(--bd) !important; color: var(--tx) !important; }
  .filter-btn.active, .pill-btn.active { background: var(--ac) !important; color: #1e0b10 !important; }
  input, select { background: #14060a !important; color: var(--tx) !important; border: 1px solid var(--bd) !important; }
  .sbar { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; padding:10px; background:#14060a; border-bottom:1px solid var(--bd); }
  .sbtn { background:transparent; border:1px solid var(--bd); color:var(--tx); padding:5px 14px; border-radius:20px; cursor:pointer; font-size:12px; font-weight:600; }
  .sbtn.on { background:var(--ac); color:#1e0b10; border-color:var(--ac); }
</style>
"""

bar = '<div class="sbar"><button class="sbtn on" onclick="st(\'w\',this)">❄️ Зима • Бордовый бархат</button><button class="sbtn" onclick="st(\'sp\',this)">🌸 Весна • Инжир</button><button class="sbtn" onclick="st(\'su\',this)">☀️ Лето • Айс-крем</button><button class="sbtn" onclick="st(\'au\',this)">🍂 Осень • Корица</button></div>'

box = """
<section id="eb-author-box" style="max-width:1120px;margin:28px auto;padding:0 20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px;">
  <div style="background:var(--sf);padding:26px;border-radius:20px;border:1px solid var(--bd);">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
      <span style="background:var(--ac);color:#1e0b10;padding:4px 12px;border-radius:12px;font-size:12px;font-weight:700;">НАПИТОК ДНЯ</span>
      <b style="color:var(--ac);font-size:20px;">6.50 ₼</b>
    </div>
    <h3 style="margin:0 0 10px;font-size:24px;">Бакинский инжирный раф</h3>
    <p style="color:var(--mt);font-size:14px;line-height:1.6;margin:0 0 14px;">Этот рецепт родился дождливым вечером на старой улочке Ичеришехер, когда бариста соединил аромат абшеронского инжира со сливками и двойным эспрессо. Согревает с первого глотка и оставляет лёгкое медовое послевкусие.</p>
    <div style="font-size:13px;color:var(--mt);background:rgba(0,0,0,0.25);padding:10px;border-radius:10px;margin-bottom:16px;">Состав: двойной эспрессо, сливки 10%, инжирный сироп, кардамон (300 мл).</div>
    <a target="_blank" href="https://wa.me" style="display:block;text-align:center;background:var(--ac);color:#1e0b10;padding:12px;border-radius:12px;font-weight:700;text-decoration:none;">Заказать напиток дня в WhatsApp</a>
  </div>
  <div style="background:var(--sf);padding:26px;border-radius:20px;border:1px solid var(--bd);">
    <span style="display:inline-block;background:var(--ac);color:#1e0b10;padding:4px 12px;border-radius:12px;font-size:12px;font-weight:700;margin-bottom:12px;">АВТОРСКИЙ РЕЦЕПТ</span>
    <h3 style="margin:0 0 14px;font-size:24px;">Собери свой кофе</h3>
    <select id="c1" onchange="cb()" style="width:100%;padding:10px;margin-bottom:10px;border-radius:10px;"><option value="4">Классический эспрессо (4.00 ₼)</option><option value="5">Двойной эспрессо (5.00 ₼)</option><option value="6">Японская матча (6.00 ₼)</option></select>
    <select id="c2" onchange="cb()" style="width:100%;padding:10px;margin-bottom:10px;border-radius:10px;"><option value="0">Обычное молоко (+0 ₼)</option><option value="1">Без лактозы (+1.00 ₼)</option><option value="1.5">Овсяное молоко (+1.50 ₼)</option></select>
    <select id="c3" onchange="cb()" style="width:100%;padding:10px;margin-bottom:14px;border-radius:10px;"><option value="0">Без сиропа (+0 ₼)</option><option value="0.8">Солёная карамель (+0.80 ₼)</option><option value="0.8">Абшеронский инжир (+0.80 ₼)</option></select>
    <div style="display:flex;justify-content:space-between;margin-bottom:14px;"><span>Итого:</span><b id="cs" style="color:var(--ac);font-size:22px;">4.00 ₼</b></div>
    <a id="cw" target="_blank" href="https://wa.me" style="display:block;text-align:center;background:var(--ac);color:#1e0b10;padding:12px;border-radius:12px;font-weight:700;text-decoration:none;">Заказать свой рецепт в WhatsApp</a>
  </div>
</section>
"""

js = """
<script>
const S={w:['#1e0b10','#2b1017','#e5b582'],sp:['#18241d','#223329','#e0a96d'],su:['#261812','#36231a','#f2b872'],au:['#24120c','#341b12','#e69a5c']};
function st(k,b){const r=document.documentElement.style;r.setProperty('--bg',S[k][0]);r.setProperty('--sf',S[k][1]);r.setProperty('--ac',S[k][2]);document.querySelectorAll('.sbtn').forEach(x=>x.classList.remove('on'));b.classList.add('on')}
function cb(){const a=document.getElementById('c1'),b=document.getElementById('c2'),c=document.getElementById('c3'),s=(+a.value+(+b.value)+(+c.value)).toFixed(2);document.getElementById('cs').textContent=s+' ₼';document.getElementById('cw').href='https://wa.me('Авторский кофе: '+a.options[a.selectedIndex].text+', '+b.options[b.selectedIndex].text+', '+c.options[c.selectedIndex].text+' = '+s+' ₼')}
</script>
"""

if "eb-bordeaux-theme" not in h:
    h = h.replace("</head>", css + "</head>")
    h = re.sub(r'(<body[^>]*>)', r'\1' + bar, h, count=1)
    if 'id="menu"' in h:
        h = h.replace('id="menu"', 'id="menu-anchor"')
        h = re.sub(r'(<section[^>]*id="menu-anchor")', box + r'\n\1', h, count=1)
    else:
        h = h.replace("</body>", box + "</body>")
    h = h.replace("</body>", js + "</body>")
    open(idx, "w", encoding="utf-8").write(h)
print("ALL_APPLIED_OK")
