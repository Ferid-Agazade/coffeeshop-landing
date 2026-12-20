from playwright.sync_api import sync_playwright
from pathlib import Path
out=Path('../../.eb-check')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--allow-file-access-from-files'])
 p=b.new_page(viewport={'width':360,'height':800},reduced_motion='reduce')
 p.on('pageerror',lambda e:print(str(e)[:100]))
 p.goto(Path('index.html').resolve().as_uri()+'?lang=ru')
 print(p.evaluate('document.documentElement.scrollWidth'))
 p.locator('#eb-author-box').screenshot(path=str(out/'old.jpg'))
 p.set_viewport_size({'width':1120,'height':1000})
 p.evaluate("""()=>document.body.innerHTML=Array.from({length:39},(_,i)=>'<img width="160" style="vertical-align:top" src="assets/menu_items/item_'+String(i+1).padStart(2,'0')+'.jpg">').join('')""")
 p.wait_for_timeout(400)
 p.screenshot(path=str(out/'original.jpg'),full_page=True)
