from pathlib import Path
import subprocess as sp, re, os, shutil, tempfile, json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
import numpy as np
from playwright.sync_api import sync_playwright
root=Path.cwd()
base=root/'sites_workspace'
coffee=base/'ember-bloom-original'
studio=base/'agency-baku'
port=base/'portfolio-baku'
sites={p.name:p for p in base.glob('*-baku') if p.is_dir() and p.name in [x+'-baku' for x in 'agency portfolio dental pilates detailing barbershop'.split()]}
sites['ember-bloom-baku']=coffee
assert len(sites)==7
def read(p):return p.read_text(encoding='utf-8')
def write(p,s):
 p.write_text(s.replace('We can connect your number in 5 minutes','Phone connects in 5 min').replace(' — ','. ').replace('—','-'),encoding='utf-8')
def cafe():
 src=Image.open(coffee/'menu_collage.jpg').convert('RGB')
 folder=coffee/'assets/menu_items'
 folder.mkdir(exist_ok=True,parents=True)
 ys=[0,85,171,258,349,451]
 rows=[[0,67,134,201,267,333,399,466,532,600],[0,79,152,230,302,375,449,524,600],[0,87,170,257,337,426,512,600],[0,85,171,253,338,423,514,600],[0,76,151,227,301,375,449,524,600]]
 i=0
 for r,xs in enumerate(rows):
  for x,z in zip(xs,xs[1:]):
   i+=1
   src.crop((round(x*src.width/600)+5,round(ys[r]*src.height/451)+5,round(z*src.width/600)-5,round(ys[r+1]*src.height/451)-5)).save(folder/f'item_{i:02}.jpg',quality=94,optimize=True)
 p=coffee/'menu.js'
 s=read(p)
 assert all(f'item_{i:02}.jpg' in s for i in range(1,40))
 write(p,s.replace('Single shot, syrupy and bright','A single shot with a rich crema').replace('Espresso lengthened with hot water','Espresso with hot water').replace('Bir porsiya, qalın köpüklə','Qalın köpüklü bir porsiya espresso').replace('Espresso cut with warm milk','Espresso with a splash of warm milk').replace('Espresso marked with milk foam','Espresso with a spoonful of milk foam'))
 p=coffee/'index.html'
 write(p,read(p).replace('>Visit</a>','>Contact</a>').replace('Если любите кислинку, попробуйте двойной эспрессо с вишней. Если хочется чего-то помягче, попробуйте мокко с тёмным шоколадом. А в жаркий день выбирайте между холодным латте и матчей со льдом.','Вишня добавляет двойному эспрессо кислинку, а тёмный шоколад смягчает вкус мокко. В жару попробуйте латте или матчу со льдом.').replace('for a softer cup','for a smoother finish').replace('WhatsApp ilə sifariş et','WhatsApp vasitəsilə sifariş et'))
 p=coffee/'main.js'
 s=read(p)
 if 'function reveal(' in s:return
 s=s[:s.index('function curtain()')]+"""let pending;
function reveal(change){
 clearTimeout(pending);
 veil.getAnimations().forEach(a=>a.cancel());
 if(RM || !veil.animate){change();return}
 veil.animate([{transform:'translateY(-101%)'},{transform:'translateY(0)',offset:.43},{transform:'translateY(0)',offset:.55},{transform:'translateY(101%)'}],{duration:560,easing:'cubic-bezier(.65,0,.35,1)'});
 pending=setTimeout(change,265);
}
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',e=>{
 const target=document.getElementById(a.hash.slice(1));
 if(!target||e.metaKey||e.ctrlKey||e.shiftKey)return;
 e.preventDefault();
 reveal(()=>{history.pushState(null,'',a.hash);target.scrollIntoView({behavior:'instant'});target.setAttribute('tabindex','-1');target.focus({preventScroll:true})});
}));
"""+s[s.index('const languages='):]
 s=s.replace('lastGo=Date.now();curtain();','lastGo=Date.now();').replace('curtain();cat=', 'reveal(()=>{cat=').replace('String(x===b)));render()});','String(x===b)));render()})});').replace('onchange=e=>{curtain();lang','onchange=e=>reveal(()=>{lang').replace('catch{}applyAll()};','catch{}applyAll()});')
 write(p,s)
 p=coffee/'styles.css'
 write(p,read(p)+"""\n.veil{z-index:9999;background:linear-gradient(145deg,#190e0a,#582719);border-bottom:3px solid #c79563}
.veil:after{content:'Ember & Bloom';position:absolute;inset:0;display:grid;place-items:center;font:italic 2rem Georgia;color:#ffe4c8}
""")
picker='<select id="currency" aria-label="Valyuta / Валюта / Currency"><option value="AZN">AZN ₼</option><option value="USD">USD $</option><option value="EUR">EUR €</option></select>'
facts='<div class="facts">'+3*'<span></span>'+'</div>'
css="""
#currency{width:auto;display:inline-block;margin:0;padding:7px 4px;border:1px solid #8887;border-radius:9px;font:600 13px system-ui;background:transparent;color:inherit;cursor:pointer}
#currency option{background:white;color:#151519}
.facts{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin-top:22px;max-width:525px}
.facts span{display:grid;align-content:center;min-height:66px;padding:10px 8px;border-radius:12px;font:600 clamp(12px,1vw,14px)/1.35 system-ui;text-align:center;text-wrap:balance;background:#222326;color:white}
.facts span:nth-child(2){background:#ffe2cb;color:#32190e}
.agency .facts span{background:#31282f;color:#fff0eb;border:1px solid #634044}
.agency .facts span:nth-child(2){background:#ffaba1;color:#211616}
.agency .hero img{object-position:30% center}
.agency .eyebrow{letter-spacing:.03em;text-transform:none}
@media(max-width:1150px){.bar .header-order{display:none}}
@media(max-width:740px){
header.wrap,.bar{gap:6px!important}.langs{gap:4px!important}.langs button{font-size:12px!important;padding:6px 2px!important;min-width:22px!important}
#currency{font-size:11px;padding:6px 0;max-width:68px}
.bar .brand{font-size:18px}.bar .brand svg{width:23px}.bar #menu{width:26px}
.facts span{padding:9px 4px;font-size:11px}.agency .brand{font-size:15px}
}
@media(max-width:370px){.bar .brand svg{display:none}.agency .brand{letter-spacing:0}.facts{gap:4px}}
"""
market=r"""
const selector=document.getElementById('currency');
const rates={AZN:[30,40,60],USD:[29,49,79],EUR:[27,45,75]};
try{selector.value=new URLSearchParams(location.search).get('currency')||localStorage.getItem('web.currency')||'AZN'}catch{}
if(!selector.value)selector.value='AZN';
const tier=i=>rates[selector.value][i];
const symbol=()=>({AZN:'₼',USD:'$',EUR:'€'})[selector.value];
const money=n=>selector.value==='AZN'?n+' ₼':symbol()+n;
const priceText=s=>s.replace(/(30|40|60|10) ₼/g,(_,n)=>money(n==='10'?10:tier(['30','40','60'].indexOf(n)))).replaceAll('₼',symbol());
function marketUI(){
 const zero=money(0);
 const labels={az:['24 saata hazır',zero+'/ay hostinq','Sifarişlər birbaşa WhatsApp-a'],ru:['Запуск за 24 часа',zero+'/мес за хостинг','Заказы сразу в WhatsApp'],en:['Live in 24 hours','Hosting at '+zero+'/month','Orders via WhatsApp']}[lang];
 document.querySelectorAll('.facts span').forEach((el,i)=>el.textContent=labels[i]);
 document.querySelectorAll('input[name=plan],#maps,#domain').forEach(el=>el.closest('label').querySelector('strong').textContent=(el.name==='plan'?'':'+')+money(quotePrice(el)));
 document.querySelectorAll('#calculator .ends span').forEach(el=>{if(el.textContent.match(/[₼$€]/))el.textContent=money(el.textContent.match(/\d+/)[0])});
}
const quotePrice=el=>el.name==='plan'?tier(['30','40','60'].indexOf(el.value)):+el.value;
selector.onchange=()=>{
 try{localStorage.setItem('web.currency',selector.value);const u=new URL(location.href);u.searchParams.set('currency',selector.value);history.replaceState(null,'',u)}catch{}
 render();
};
"""
def pages():
 for name,d in sites.items():
  if d==coffee:continue
  p=d/'index.html'
  h=read(p)
  if d not in (studio,port):
   assert 'data-site=' not in h and './assets/' in h
   if 'detailing' in name:assert not re.search('новый|telegram|t[.]me/',h,re.I)
   write(p,h);continue
  if 'id="currency"' in h:continue
  h=h.replace('</head>','<style>'+css+'</style></head>').replace('data-lang="en">EN</button>','data-lang="en">EN</button>'+picker)
  if d==studio:
   h=h.replace('Tarifləri müqayisə et</a>','Tarifləri müqayisə et</a>'+facts)
   h=re.sub('const money=n=>.*',lambda _:market,h)
   h=h.replace('function render(){',"""function render(){
 marketUI();
 const low=money(tier(0)),mid=money(tier(1)),high=money(tier(2));
 copy[0]=low+'-dən • 24 saata hazır|от '+low+' • запуск за 24 часа|From '+low+' • live in 24 hours';
 copy[6]=`Bir səhifə ${low}, üçdilli sayt ${mid}, menyu və ya kataloq ${high}.|Одна страница за ${low}, сайт на трёх языках за ${mid}, меню или каталог за ${high}.|One page for ${low}, a multilingual site for ${mid}, or a menu or catalogue for ${high}.`;
""").replace('cost=base*factor','cost=tier(i)').replace('Premium|Премиум|Premium','Premium · Menyu və ya kataloq|Премиум · Кофейня или каталог|Premium · Café or catalogue')
   h=h.replace('Bakı · Saytların hazırlanması</p>','30 ₼-dən • 24 saata hazır</p>')
  else:
   h=re.sub(r'(<div class="actions">.*?</div>)',r'\1'+facts,h,flags=re.S)
   j=d/'app.js'
   s=read(j)
   s=re.sub('const money = .*',lambda _:market,s)
   s=s.replace("copy[key].split('|')[languages.indexOf(lang)]","priceText(copy[key].split('|')[languages.indexOf(lang)])").replace('function render(){','function render(){\n  marketUI();')
   s=re.sub("  lead:'.*","  lead:'Страница с ценами за 30 ₼, сайт на трёх языках за 40 ₼, меню или каталог с корзиной за 60 ₼.|Qiymət siyahısı olan səhifə 30 ₼, üçdilli sayt 40 ₼, səbətli menyu və ya kataloq 60 ₼.|A price list page for 30 ₼, a multilingual site for 40 ₼, or a menu or catalogue with a cart for 60 ₼.',",s)
   s=s.replace('Премиум|Premium|Premium','Премиум · Кофейня или каталог|Premium · Menyu və ya kataloq|Premium · Café or catalogue')
   a=s.index('  const start=Math.ceil')
   b=s.index('}[lang];',a)+8
   s=s[:a]+"""  const needed=[0,1,2].map(i=>[t('start'),t('biz'),t('premium')][i]+' ('+money(tier(i))+') '+Math.ceil(tier(i)/avg));
  $('#payback').textContent={ru:'Сколько заказов покроют цену сайта? ',az:'Saytın xərcini neçə sifariş ödəyər? ',en:'How many orders cover the site price? '}[lang]+needed.join(' · ');
"""+s[b:]
   write(j,s.replace('Number(input.value)','quotePrice(input)').replace('money(input.value)','money(quotePrice(input))'))
  write(p,h)
 p=root/'business_system/crm_tracker.html'
 s=read(p).replace('Премиум для кофейни','Премиум · Кофейня или каталог').replace("[30,50,90].includes(v.tariff))v.tariff=v.niche==='Кофейня'?60:v.tariff===30?30:40","[50,90].includes(v.tariff))v.tariff=v.tariff===90?60:40")
 p.write_text(s,encoding='utf-8')
def laptop(page,tmp):
 shot=tmp/'shot.png'
 page.screenshot(path=shot)
 screen=Image.open(shot).convert('RGB')
 bg=Image.open(studio/'assets/hero.jpg').convert('RGB')
 w,h=bg.size
 coords=[(85,15),(424,35),(442,244),(99,257)]
 quad=[(x*w/600,y*h/338) for x,y in coords]
 # Solve the inverse mapping for the four display corners.
 mat=[]
 vals=[]
 for (x,y),(u,v) in zip(quad,[(0,0),(screen.width,0),screen.size,(0,screen.height)]):
  mat.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]])
  vals.extend([u,v])
 trans=np.linalg.solve(mat,vals)
 screen=screen.convert('RGBA').transform(bg.size,Image.Transform.PERSPECTIVE,trans,Image.Resampling.BICUBIC)
 bg.paste(screen,mask=screen.getchannel('A'))
 bg.thumbnail((2880,1620),Image.Resampling.LANCZOS)
 for size,sub in [(2880,''),(1920,'screen')]:
  bg.thumbnail((size,size),Image.Resampling.LANCZOS)
  dest=studio/'assets'/sub/'hero.jpg'
  bg.save(dest,quality=92,optimize=True)
  shutil.copyfile(dest,port/'assets'/sub/'agency.jpg')
def check(tmp):
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome',args=['--allow-file-access-from-files'])
  page=b.new_page(viewport={'width':1440,'height':930},reduced_motion='reduce')
  page.route('https://**/*',lambda route:route.abort())
  errors=[]
  page.on('pageerror',lambda err:errors.append(str(err)))
  for d in [coffee,studio,port]+[p for p in sites.values() if p not in (coffee,studio,port)]:
   page.set_viewport_size({'width':1440,'height':930})
   page.goto((d/'index.html').as_uri()+'?lang=az')
   page.wait_for_timeout(350)
   assert not errors,(d,errors)
   assert page.evaluate("Array.from(document.images).every(i=>!i.src||i.src.startsWith('file:'))"),d
   page.evaluate("Promise.all([...document.images].filter(i=>i.src).map(i=>{i.loading='eager';return i.decode()}))")
   if d==coffee:
    assert page.locator('.items img').count()==43,page.locator('.items img').count()
    laptop(page,tmp)
    page.select_option('#lang','ru')
    page.click('nav a[href="#menu"]')
    assert page.locator('html').get_attribute('lang')=='ru'
   if d in (studio,port):
    for lang,curr,prices in [('ru','AZN',['30 ₼','40 ₼','60 ₼']),('en','USD',['$29','$49','$79']),('az','EUR',['€27','€45','€75'])]:
     page.locator('[data-lang='+lang+']').click()
     page.select_option('#currency',curr)
     radios=page.locator('input[name=plan]' if d==port else 'input[name=service]')
     for i,price in enumerate(prices):
      radios.nth(i).evaluate('el=>el.click()')
      total=page.locator('#total' if d==port else '#amount').inner_text()
      assert total==price,(d,total,price,errors)
      assert page.locator('#whatsapp').evaluate('(a,p)=>decodeURIComponent(a.href).includes(p)',price)
     if curr!='AZN':
      print('AZN remnants',d.name,page.evaluate("document.body.innerText.split('\\n').filter(l=>l.includes('₼')&&!l.includes('AZN'))"))
   page.set_viewport_size({'width':375,'height':812})
   page.wait_for_timeout(180)
   print('Checked',d.name,page.evaluate('document.documentElement.scrollWidth'),errors,flush=True)
   assert not errors
  b.close()
def run(*args,cwd=None):
 return sp.check_output(args,cwd=cwd,encoding='utf-8',env={**os.environ,'GIT_TERMINAL_PROMPT':'0'},timeout=120).strip()
def publish(pair):
 name,d=pair
 repo='Ferid-Agazade/'+name
 api='repos/'+repo+'/pages'
 meta=json.loads(run('gh','api',api))
 branch=meta['source']['branch']
 assert meta['source']['path']=='/'
 with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
  def git(*args):return run('git','-c','credential.helper=','-c','credential.helper=!gh auth git-credential',*args,cwd=tmp)
  git('clone','--quiet','--depth=1','--branch',branch,'https://github.com/'+repo+'.git','.')
  for f in d.rglob('*'):
   if not f.is_file() or f.name=='menu_collage.jpg' or f.suffix.lower() not in ('.html','.css','.js','.mp4','.jpg','.webp','.png'):continue
   rel=f.relative_to(d)
   if len(rel.parts)>1 and rel.parts[0]!='assets':continue
   dest=Path(tmp)/rel
   dest.parent.mkdir(parents=True,exist_ok=True)
   shutil.copyfile(f,dest)
  git('add','.')
  if git('diff','--cached','--name-only'):
   git('-c','user.name=ferid-aghazada','-c','user.email=ferid.aghazada.work@gmail.com','commit','-qm','Refresh localized storefront and WhatsApp experience','-m','Co-Authored-By: Codex <noreply@anthropic.com>')
   git('push','--quiet','origin','HEAD:'+branch)
  sha=git('rev-parse','HEAD')
  print('Pushed',name,sha,flush=True)
  return name,sha,meta['html_url'],api
def verify(info):
 name,sha,url,api=info
 for delay in [0,12,22,35,50]:
  time.sleep(delay)
  build=json.loads(run('gh','api',api+'/builds/latest'))
  if build['commit']==sha and build['status']=='built':break
  if build['commit']==sha and build['status']=='errored':raise RuntimeError(build['error'])
 else:raise RuntimeError((name,build['status']))
 with urllib.request.urlopen(url+'?v='+sha[:9],timeout=30) as res:
  html=res.read().decode()
  assert ('id="currency"' in html if name in ('agency-baku','portfolio-baku') else 'Phone connects in 5 min' in html),name
 print('LIVE',url,flush=True)
if __name__=='__main__':
 import sys
 if 'deploy' not in sys.argv:
  cafe()
  pages()
  with tempfile.TemporaryDirectory() as tmp:check(Path(tmp))
 if 'local' not in sys.argv:
  with ThreadPoolExecutor(4) as pool:
   jobs=[pool.submit(publish,x) for x in sites.items()]
   builds=[pool.submit(verify,j.result()) for j in jobs if not j.exception()]
   for j in jobs+builds:
    if j.exception():print('ERROR',j.exception())
   assert len(builds)==7 and not any(j.exception() for j in builds)
