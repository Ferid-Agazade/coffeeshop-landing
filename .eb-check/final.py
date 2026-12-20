from playwright.sync_api import sync_playwright
from pathlib import Path
out=Path('../../.eb-check')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':360,'height':800},reduced_motion='reduce')
 errors=[]
 p.on('pageerror',lambda e:errors.append(e.stack))
 p.goto(Path('index.html').resolve().as_uri()+'?lang=ru')
 print(errors)
 p.evaluate('Promise.all([...document.images].map(i=>{i.loading="eager";return i.decode()}))')
 print(p.evaluate('[document.images.length,Array.from(document.images).every(i=>i.naturalWidth===616),document.querySelectorAll(".kcal").length]'))
 for w in [320,340,360,375,390,430,560,700,768,1024,1440]:
  p.set_viewport_size({'width':w,'height':850})
  p.wait_for_timeout(100)
  print(w,p.evaluate("""()=>{const all=s=>Array.from(document.querySelectorAll(s)),box=e=>e.getBoundingClientRect(),cards=all('.studio article,.card'),over=cards.filter((c,i)=>cards.slice(i+1).some(d=>box(c).left<box(d).right&&box(c).right>box(d).left&&box(c).top<box(d).bottom&&box(c).bottom>box(d).top));return [over.length,all('.studio *,.card,.cb,.add,.kcal,.nav,.season-bar,.tools,.srch,.chips').filter(e=>e.scrollWidth>e.clientWidth+1||box(e).right>innerWidth+1).map(e=>e.className||e.tagName).slice(0,6),box(cards[0]).left,box(cards[2]).left]}"""))
  if w in (360,1440):p.locator('.studio').screenshot(path=str(out/f'studio{w}.jpg'))
 p.set_viewport_size({'width':375,'height':850})
 for i in range(1,4):p.select_option('#b'+str(i),index=2)
 print(p.inner_text('#b-sum'))
 p.click('[data-c=bakery]')
 p.evaluate('window.scrollTo(0,document.querySelector("#items").getBoundingClientRect().top+scrollY-128)')
 p.wait_for_timeout(200)
 p.screenshot(path=str(out/'bakery.jpg'))
 print(errors)
 for lang in ['az','en','ru']:
  p.select_option('#lang',lang)
  p.click('[data-c=all]')
  assert p.locator('.card').count()==43
  assert p.locator('.kcal').count()==43
  print(lang,p.inner_text('#builder h3'),p.inner_text('#b-sum'))
  assert not p.evaluate('[...document.querySelectorAll(".studio article,.card,.add,.cb,.cr")].some(e=>e.scrollWidth>e.clientWidth+1)')
 p.click('[data-season=sp]')
 p.click('[data-season=w]')
 assert not errors
 p.set_viewport_size({'width':390,'height':1060})
 p.evaluate('window.scrollTo(0,document.querySelector(".studio").getBoundingClientRect().top+scrollY-110)')
 p.wait_for_timeout(250)
 p.screenshot(path=str(out/'recipe.jpg'))
