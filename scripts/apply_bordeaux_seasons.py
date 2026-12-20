import os, re

COFFEE_DIR = r"C:\Users\Fuad\Desktop\Coffeeshop landing\sites_workspace\ember-bloom-original"
idx_path = os.path.join(COFFEE_DIR, "index.html")

for fn in ["index.html", "main.js", "menu.js"]:
    p = os.path.join(COFFEE_DIR, fn)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read()
        txt = txt.replace("Ади", "Обычное").replace("ади", "обычное")
        if fn == "menu.js":
            kcal_map = {"croissant": 280, "cinnabon": 420, "brownie": 360, "cheesecake": 340, "cookie": 240, "puff": 290, "tart": 310, "cake": 350}
            def add_kcal(m):
                b = m.group(0)
                if "kcal:" in b: return b
                for k, cal in kcal_map.items():
                    if k in b.lower() or any(w in b.lower() for w in ["круассан", "синнабон", "брауни", "чизкейк", "печенье", "слойка", "десерт", "tort", "kruassan"]):
                        return b.replace("{", f"{{\n    kcal: {cal},", 1)
                return b
            txt = re.sub(r'\{[^{}]*id:\s*["\'][^"\']+["\'][^{}]*\}', add_kcal, txt, flags=re.S)
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)

with open(idx_path, "r", encoding="utf-8") as f:
    html = f.read()

WIDGET = """
<!-- EMBER_SEASON_AND_SPECIAL -->
<style>
  :root { --eb-bg:#1e0b10; --eb-surface:#2b1017; --eb-text:#f8efea; --eb-muted:#d7beb7; --eb-accent:#e5b582; --eb-border:rgba(229,181,130,0.25); }
  body { background:var(--eb-bg)!important; color:var(--eb-text)!important; transition:0.45s ease!important; }
  .menu-card, .card { background:var(--eb-surface)!important; border:1px solid var(--eb-border)!important; color:var(--eb-text)!important; }
  select, input { background:#15060a!important; color:var(--eb-text)!important; border:1px solid var(--eb-border)!important; }
  .season-bar { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; padding:10px; background:rgba(0,0,0,0.3); border-bottom:1px solid var(--eb-border); }
  .season-btn { background:transparent; border:1px solid var(--eb-border); color:var(--eb-text); padding:5px 12px; border-radius:999px; font-size:12px; font-weight:600; cursor:pointer; }
  .season-btn.active { background:var(--eb-accent); color:#1e0b10; border-color:var(--eb-accent); }
</style>
<div class="season-bar">
  <button class="season-btn active" onclick="setSeason('winter',this)">Зима • Бордовый бархат</button>
  <button class="season-btn" onclick="setSeason('spring',this)">Весна • Тёплый инжир</button>
  <button class="season-btn" onclick="setSeason('summer',this)">Лето • Айс-крем</button>
  <button class="season-btn" onclick="setSeason('autumn',this)">Осень • Пряный каштан</button>
</div>
<section id="ember-special-section" style="max-width:1120px;margin:34px auto;padding:0 20px;">
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:22px;">
    <div style="background:var(--eb-surface);border:1px solid var(--eb-border);border-radius:20px;padding:26px;">
      <div style="display:flex;justify-content:space-between;margin-bottom:12px;">
        <span style="background:var(--eb-accent);color:#1e0b10;padding:4px 12px;border-radius:999px;font-size:12px;font-weight:700;">НАПИТОК ДНЯ</span>
        <b style="color:var(--eb-accent);font-size:20px;">6.50 ₼</b>
      </div>
      <h3 style="font-size:24px;margin:0 0 10px;">Бакинский инжирный раф</h3>
      <p style="color:var(--eb-muted);font-size:14px;line-height:1.6;margin:0 0 14px;">Этот рецепт родился в дождливый вечер на старой улочке Ичеришехер, когда бариста соединил аромат абшеронского инжира с бархатными сливками и двойным эспрессо.</p>
      <div style="font-size:13px;color:var(--eb-muted);background:rgba(0,0,0,0.22);padding:10px;border-radius:10px;margin-bottom:16px;">Состав: двойной эспрессо, сливки 10%, инжирный сироп, щепотка кардамона (300 мл).</div>
      <a target="_blank" href="https://wa.me" style="display:block;text-align:center;background:var(--eb-accent);color:#1e0b10;padding:12px;border-radius:12px;font-weight:700;text-decoration:none;">Заказать в WhatsApp</a>
    </div>
    <div style="background:var(--eb-surface);border:1px solid var(--eb-border);border-radius:20px;padding:26px;">
      <span style="display:inline-block;background:var(--eb-accent);color:#1e0b10;padding:4px 12px;border-radius:999px;font-size:12px;font-weight:700;margin-bottom:10px;">АВТОРСКИЙ РЕЦЕПТ</span>
      <h3 style="font-size:24px;margin:0 0 14px;">Собери свой кофе</h3>
      <select id="b1" onchange="upBld()" style="width:100%;padding:10px;border-radius:10px;margin-bottom:10px;">
        <option value="4.0" data-n="Классический эспрессо">Классический эспрессо (4.00 ₼)</option>
        <option value="5.0" data-n="Двойной эспрессо">Двойной эспрессо (5.00 ₼)</option>
        <option value="6.0" data-n="Японская матча">Японская матча (6.00 ₼)</option>
      </select>
      <select id="b2" onchange="upBld()" style="width:100%;padding:10px;border-radius:10px;margin-bottom:10px;">
        <option value="0" data-n="Обычное молоко">Обычное молоко (+0 ₼)</option>
        <option value="1.0" data-n="Без лактозы">Без лактозы (+1.00 ₼)</option>
        <option value="1.5" data-n="Овсяное молоко">Овсяное молоко (+1.50 ₼)</option>
        <option value="1.5" data-n="Кокосовое молоко">Кокосовое молоко (+1.50 ₼)</option>
      </select>
      <select id="b3" onchange="upBld()" style="width:100%;padding:10px;border-radius:10px;margin-bottom:14px;">
        <option value="0" data-n="Без сиропа">Без сиропа (+0 ₼)</option>
        <option value="0.8" data-n="Солёная карамель">Солёная карамель (+0.80 ₼)</option>
        <option value="0.8" data-n="Фисташка">Фисташка (+0.80 ₼)</option>
        <option value="0.8" data-n="Абшеронский инжир">Абшеронский инжир (+0.80 ₼)</option>
      </select>
      <div style="display:flex;justify-content:space-between;margin-bottom:12px;"><span>Итого:</span><b id="b-sum" style="color:var(--eb-accent);font-size:22px;">4.00 ₼</b></div>
      <a id="b-wa" target="_blank" href="https://wa.me" style="display:block;text-align:center;background:var(--eb-accent);color:#1e0b10;padding:12px;border-radius:12px;font-weight:700;text-decoration:none;">Заказать свой рецепт в WhatsApp</a>
    </div>
  </div>
</section>
<script>
const SEAS={winter:{bg:'#1e0b10',s:'#2b1017',t:'#f8efea',m:'#d7beb7',a:'#e5b582'},spring:{bg:'#18241d',s:'#223329',t:'#f3f7f4',m:'#bfd1c5',a:'#e0a96d'},summer:{bg:'#261812',s:'#36231a',t:'#fbf4ee',m:'#dec8b8',a:'#f2b872'},autumn:{bg:'#24120c',s:'#341b12',t:'#f9efe9',m:'#d9bfb2',a:'#e69a5c'}};
function setSeason(k,btn){const x=SEAS[k],r=document.documentElement.style;r.setProperty('--eb-bg',x.bg);r.setProperty('--eb-surface',x.s);r.setProperty('--eb-text',x.t);r.setProperty('--eb-muted',x.m);r.setProperty('--eb-accent',x.a);document.querySelectorAll('.season-btn').forEach(b=>b.classList.remove('active'));btn.classList.add('active');}
function upBld(){const s1=document.getElementById('b1'),s2=document.getElementById('b2'),s3=document.getElementById('b3'),sum=(+s1.value+(+s2.value)+(+s3.value)).toFixed(2);document.getElementById('b-sum').textContent=sum+' ₼';const txt=`Авторский кофе: ${s1.options[s1.selectedIndex].dataset.n}, ${s2.options[s2.selectedIndex].dataset.n}, ${s3.options[s3.selectedIndex].dataset.n} — ${sum} ₼`;document.getElementById('b-wa').href='https://wa.me;}
</script>
"""

if "EMBER_SEASON_AND_SPECIAL" not in html:
    html = html.replace("</body>", WIDGET + "\n</body>") if "</body>" in html else html + WIDGET
    with open(idx_path, "w", encoding="utf-8") as f:
        f.write(html)
print("[OK] Бордовый бархат, сезоны, Напиток дня и Конструктор кофе установлены!")
