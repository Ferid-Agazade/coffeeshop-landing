"""Запуск локально: python3 inject_brand.py sites_workspace/ember-bloom-baku
Берёт исходное название бренда из <title> (часть до разделителя), вставляет сниппет перед </body>. Повторный запуск безопасен."""
import re,sys,pathlib
root=pathlib.Path(sys.argv[1])
snip=(pathlib.Path(__file__).parent/"brand_snippet.js").read_text(encoding="utf-8")
dirs=[root]+[root/d for d in ["dental-baku","detailing-baku","barbershop-baku","pilates-baku"]]
for d in dirs:
    f=d/"index.html"
    if not f.exists(): print("нет",f); continue
    h=f.read_text(encoding="utf-8")
    if "__BRAND_ORIG" in h: print("уже есть",f); continue
    m=re.search(r"<title>(.*?)</title>",h,re.S)
    orig=re.split(r"\s*[|·\u2013\u2014-]\s*",m.group(1).strip())[0].strip() if m else ""
    if not orig: print("нет title",f); continue
    tag='<script>window.__BRAND_ORIG='+repr(orig).replace("'",'"')+';</script><script>'+snip+'</script>'
    h=h.replace("</body>",tag+"</body>",1)
    f.write_text(h,encoding="utf-8"); print("ok",f,"->",orig)
