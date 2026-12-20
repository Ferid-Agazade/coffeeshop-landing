(()=>{
'use strict';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const SAVE=!!(navigator.connection&&navigator.connection.saveData),PLAY=!RM&&!SAVE;
const money=n=>n.toFixed(2)+' ₼';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const stage=$('#home'),copy=$('#copy'),MENU=window.MENU||[],local=window.LOCAL_MENU;
let sp=0,cur=0,inView=true,lang='en';

// Keep the page interactive and respect reduced motion preferences.
const veil=document.body.appendChild(document.createElement('div'));
veil.className='veil';
veil.setAttribute('aria-hidden','true');
let pending;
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
const languages=['az','ru','en'];
const langKey='ember-bloom.lang.v3';
lang=new URLSearchParams(location.search).get('lang');
if(!languages.includes(lang))try{lang=localStorage.getItem(langKey)}catch{}
if(!languages.includes(lang))lang='az';
function pick(az,ru,en){return {az,ru,en}[lang]}
const labels={
 add:['Səbətə əlavə et','В корзину','Add to basket'], addBtn:['Əlavə et','Добавить','Add'],
 open:['Menyunu aç','Открыть меню','Open menu'],close:['Menyunu bağla','Закрыть меню','Close menu'],
 empty:['Səbət boşdur','Корзина пуста','Your basket is empty'],none:['Heç nə tapılmadı','Ничего не найдено','No results'],
 shown:['nəticə','позиций','items'],less:['Birini çıxar','Убрать одну','Remove one'],more:['Birini artır','Добавить одну','Add one'],
 addTo:['Əlavə et','Добавить','Add'],flag:['Xüsusi','Фирменный','Signature'],show:['Göstər','Показать','Show'],
 title:['Bakıda qəhvə evi','Кофейня в Баку','Coffee in Baku'],order:['Salam! Sifariş vermək istəyirəm.','Здравствуйте! Хочу сделать заказ.','Hello! I would like to order.'],total:['Cəmi','Итого','Total']
};
const t=k=>pick(...labels[k]);
const info=m=>{const [rn,rd,an,ad]=local[MENU.indexOf(m)];return pick([an,ad],[rn,rd],[m[1],m[2]])};


const D=[
 {m:'Cherry Espresso',c1:'#6a0f1c',c2:'#13060a',acc:'#ff9ba5',notes:['Albalı və espresso','Вишня и эспрессо','Cherry and espresso']},
 {m:'Mocha',c1:'#5a3320',c2:'#110805',acc:'#ffc393',notes:['Tünd şokolad','Тёмный шоколад','Dark chocolate']},
 {m:'Iced Latte',c1:'#355868',c2:'#0a1218',acc:'#b9ebff',notes:['Soyuq süd və buz','Молоко и лёд','Cold milk and ice']},
 {m:'Classic Matcha Latte',c1:'#35591f',c2:'#08110a',acc:'#c8fc86',notes:['Zərif köpük','Нежная пенка','Light foam']}
];
const dish=c=>MENU.find(m=>m[1]===c.m);

/* ---------- video scenes: crossfade between clips ---------- */
const vids=$$('#vids video');
vids.forEach(v=>{v.muted=true;
 v.addEventListener('error',()=>{v.style.background='center / cover url("'+v.poster+'")';v.removeAttribute('src');v.load()},{once:true});if(!PLAY){v.removeAttribute('autoplay');v.pause()}});
function show(i){
 vids.forEach((v,k)=>{
  if(k===i){v.classList.add('on');if(PLAY&&inView){if(v.readyState)v.currentTime=0;v.play().catch(()=>{})}}
  else{v.classList.remove('on');setTimeout(()=>{if(k!==cur)v.pause()},1100)}})}
addEventListener('load',()=>setTimeout(()=>vids.forEach(v=>{v.preload='auto'}),600));
new IntersectionObserver(e=>{inView=e[0].isIntersecting;const v=vids[cur];if(PLAY&&v){if(inView)v.play().catch(()=>{});else v.pause()}}).observe(stage);

/* ---------- flagship UI ---------- */
const tabs=$('#tabs');
function drawTabs(){tabs.innerHTML=D.map((c,i)=>`<button type="button" data-i="${i}" aria-label="${t('show')} ${info(dish(c))[0]}">${info(dish(c))[0]}</button>`).join('')}
function theme(){const c=D[cur];stage.style.setProperty('--c1',c.c1);stage.style.setProperty('--c2',c.c2);stage.style.setProperty('--acc',c.acc)}

function fill(){
 const c=D[cur],m=dish(c),[name,desc]=info(m);
 $('#dName').textContent=name;$('#dNotes').textContent=pick(...c.notes)+' · '+money(m[3]);$('#dDesc').textContent=desc;
 $$('#tabs button').forEach((b,i)=>{b.setAttribute('aria-current',String(i===cur));if(i===cur)$('#tabs').scrollLeft=b.offsetLeft-$('#tabs').offsetLeft});
 copy.classList.remove('swap')
}

let lastGo=0;
function go(i){
 i=(i+D.length)%D.length;if(i===cur)return;lastGo=Date.now();
 cur=i;copy.classList.add('swap');setTimeout(fill,RM?0:280);theme();show(cur)}
tabs.addEventListener('click',e=>{const b=e.target.closest('button');if(b)go(+b.dataset.i)});
$('#prev').onclick=()=>go(cur-1);$('#next').onclick=()=>go(cur+1);
let sx=null;
stage.addEventListener('pointerdown',e=>{sx=e.target.closest('button,a')?null:e.clientX});
addEventListener('pointerup',e=>{if(sx==null)return;const dx=e.clientX-sx;sx=null;if(Math.abs(dx)>50)go(cur+(dx<0?1:-1))});
stage.addEventListener('wheel',e=>{if(Math.abs(e.deltaX)>Math.abs(e.deltaY)&&Math.abs(e.deltaX)>40&&Date.now()-lastGo>700)go(cur+(e.deltaX>0?1:-1))},{passive:true});

$('#dAdd').onclick=()=>configure(D[cur].m);
const CATS=[['all','Hamısı','Все','All'],['classic','Klassik','Классика','Classic'],['signature','Xüsusi','Авторские','Signature'],['iced','Soyuq','Холодные','Iced'],['matcha','Matça və başqa içkilər','Матча и другое','Matcha & more'],['bakery','Şirniyyat','Выпечка','Bakery']];

let cat='all',q='';
function drawChips(){$('#chips').innerHTML=CATS.map(c=>`<button type="button" data-c="${c[0]}" aria-pressed="${c[0]===cat}">${esc(pick(...c.slice(1)))}</button>`).join('')}
function kcalLabel(m){
 const n=(window.MENU_KCAL||[])[MENU.indexOf(m)];
 if(!n) return '';
 return pick(n+' kkal', n+' ккал', n+' kcal');
}
function card(m,i){
 const n=m[1],[title,desc]=info(m),img=m[5];
 const vis=`<img src="${esc(img)}" alt="${esc(title)}" loading="lazy" style="object-position:${m[6]||50}% center">`;
 return `<li class="card${m[4]?' feat':''}" style="--i:${i}"><div class="ph ${m[0]}">${vis}${m[4]?`<span class="tag">${t('flag')}</span>`:''}</div><div class="cb"><h3>${esc(title)}</h3><p>${esc(desc)}</p><div class="cr"><span class="pr">${money(m[3])}</span><span class="kcal">${esc(kcalLabel(m))}</span></div><button class="add" type="button" data-n="${esc(n)}" aria-label="${t('addTo')} ${esc(title)}">${t('addBtn')}</button></div></li>`}
const fold=s=>s.toLowerCase().replace(/\u0307/g,'').replace(/ı/g,'i').replace(/ё/g,'е');
function render(){
 const list=MENU.filter(m=>(cat==='all'||m[0]===cat)&&fold([m[1],m[2],...local[MENU.indexOf(m)]].join(' ')).includes(q));
 $('#items').innerHTML=list.map(card).join('')||`<li class="none">${t('none')}</li>`;
 $('#found').textContent=pick('Nəticə sayı','Найдено','Results')+' · '+list.length}
$('#chips').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;reveal(()=>{cat=b.dataset.c;$$('#chips button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));render()})});
$('#q').addEventListener('input',e=>{q=fold(e.target.value.trim());render()});
$('#items').addEventListener('click',e=>{const b=e.target.closest('.add');if(b)configure(b.dataset.n)});

const cart=new Map(),cartEl=$('#cart'),scrim=$('#scrim'),modal=$('#custModal');
const groups=[
 ['optSize',['Ölçü','Размер','Size'],[0,'S','S','S'],[100,'M','M','M'],[200,'L','L','L']],
 ['optMilk',['Süd','Молоко','Milk'],[0,'Adi','Обычное','Regular'],[120,'Yulaf','Овсяное','Oat'],[150,'Badam','Миндальное','Almond'],[100,'Laktozasız','Без лактозы','Lactose-free']],
 ['optExtra',['Əlavə','Добавка','Extra'],[0,'Əlavəsiz','Без добавок','None'],[150,'Əlavə espresso','Ещё эспрессо','Extra espresso'],[100,'Vanil siropu','Ванильный сироп','Vanilla syrup'],[100,'Karamel','Карамель','Caramel']]
];
let selected,opts;
function price(){return Math.round(selected[3]*100)+opts.reduce((a,x,i)=>a+groups[i][2+x][0],0)}
function updatePrice(){$('#custConfirm').textContent=t('add')+' · '+money(price()/100)}
function configure(name){
 selected=MENU.find(m=>m[1]===name);opts=[0,0,0];
 if(!modal || selected[0]==='bakery')return addItem();
 $('#custTitle').textContent=info(selected)[0];
 $('#choice').innerHTML=groups.map(([id,title,...choices],g)=>`<div class="cust-grp"><label id="lab${g}">${pick(...title)}</label>
 <div class="cust-opts" id="${id}" role="group" aria-labelledby="lab${g}">${choices.map(([amount,...label],i)=>`<button data-g="${g}" data-i="${i}" aria-pressed="${!i}" class="${i?'':'act'}">${pick(...label)}${amount?' +'+money(amount/100):''}</button>`).join('')}</div></div>`).join('');
 updatePrice();modal.showModal();document.body.classList.add('lock')
}
if(modal){
$('#choice').onclick=e=>{
 const btn=e.target.closest('button');if(!btn)return;
 opts[+btn.dataset.g]=+btn.dataset.i;
 for(const el of btn.parentElement.children){el.classList.toggle('act',el===btn);el.setAttribute('aria-pressed',String(el===btn))}
 updatePrice()
};
$('#custClose').onclick=()=>modal.close();
modal.onclick=e=>{if(e.target===modal)modal.close()};
modal.onclose=()=>document.body.classList.remove('lock');
$('#custConfirm').onclick=()=>{modal.close();addItem()};
}
function addItem(){
 const key=[MENU.indexOf(selected),...opts].join('-');
 const c=cart.get(key)||{item:selected,opts,p:price(),q:0};c.q++;cart.set(key,c);drawCart();
 const b=$('#cartOpen');b.classList.remove('pulse');void b.offsetWidth;b.classList.add('pulse')
}
function drawCart(){
 let n=0,s=0;const msg=[t('order')];
 $('#cartList').innerHTML=[...cart].map(([key,c])=>{
   const options=c.item[0]==='bakery'?[]:c.opts.map((x,i)=>x||!i?pick(...groups[i][x+2].slice(1)):'').filter(Boolean);
   const name=info(c.item)[0]+(options.length?' ('+options.join(', ')+')':'');
   n+=c.q;s+=c.p*c.q;const line=money(c.p*c.q/100);
   msg.push(c.q+' × '+name+' · '+line);
   return `<li><span>${esc(name)}</span><span class="q"><button data-a="-1" data-n="${key}" aria-label="${t('less')} ${esc(name)}">−</button><span>${c.q}</span><button data-a="1" data-n="${key}" aria-label="${t('more')} ${esc(name)}">+</button></span><span>${line}</span></li>`
 }).join('')||`<li class="empty">${t('empty')}</li>`;
 $('#sub').textContent=money(s/100);$('#cartCount').textContent=n;
 msg.push(t('total')+' '+money(s/100));
 const wa=$('#waOrderBtn');wa?.setAttribute('aria-disabled',String(!n));$('#clear').disabled=!n;
 if(!wa)return; if(n)wa.href='https://wa.me/?text='+encodeURIComponent(msg.join('\n'));else wa.removeAttribute('href')
}

$('#cartList').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const c=cart.get(b.dataset.n);if(!c)return;c.q+=+b.dataset.a;if(c.q<1)cart.delete(b.dataset.n);drawCart()});
$('#clear').onclick=()=>{cart.clear();drawCart()};
function setCart(o){
 if(isOpen())setNav(false);cartEl.classList.toggle('open',o);cartEl.inert=!o;scrim.hidden=!o;document.body.classList.toggle('lock',o);
 ['main','header','footer'].forEach(s=>{$(s).inert=o});
 (o?$('#cartClose'):$('#cartOpen')).focus()}
$('#cartOpen').onclick=()=>setCart(true);$('#cartClose').onclick=scrim.onclick=()=>setCart(false);

/* ---------- navigation ---------- */
const burger=$('#burger'),nav=$('#nav'),isOpen=()=>document.body.classList.contains('navopen');
function setNav(o){
 document.body.classList.toggle('navopen',o);document.body.classList.toggle('lock',o);
 burger.setAttribute('aria-expanded',String(o));burger.setAttribute('aria-label',o?t('close'):t('open'));
 if(o)nav.querySelector('a').focus()}
burger.onclick=()=>setNav(!isOpen());
nav.addEventListener('click',e=>{if(e.target.closest('a'))setNav(false)});
matchMedia('(min-width:821px)').addEventListener('change',e=>{if(e.matches&&isOpen())setNav(false)});
document.addEventListener('keydown',e=>{
 if(modal?.open)return;
 const typing=/INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
 if(e.key==='Escape'){if(cartEl.classList.contains('open'))setCart(false);else if(isOpen()){setNav(false);burger.focus()}}
 else if(e.key==='Tab'&&isOpen()){const f=[...nav.querySelectorAll('a'),$('#lang'),$('#cartOpen'),burger],a=f.indexOf(document.activeElement);if(e.shiftKey&&a<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&a===f.length-1){e.preventDefault();f[0].focus()}}
 else if((e.key==='ArrowLeft'||e.key==='ArrowRight')&&inView&&!typing&&!cartEl.classList.contains('open'))go(cur+(e.key==='ArrowRight'?1:-1))});



const seasons={w:['#1e0b10','#2b1017','#e5b582'],sp:['#18241d','#223329','#e0a96d'],su:['#261812','#36231a','#f2b872'],au:['#24120c','#341b12','#e69a5c']};
for(const button of $$('.season-btn')){
 button.onclick=()=>{
  const colors=seasons[button.dataset.season];
  ['--ink','--char','--caramel'].forEach((key,i)=>document.documentElement.style.setProperty(key,colors[i]));
  for(const item of $$('.season-btn')){
   item.classList.toggle('on',item===button);
   item.setAttribute('aria-pressed',String(item===button));
  }
 };
}
const draft=text=>'https://wa.me/?text='+encodeURIComponent(text);
function updateRecipe(){
 const choices=$$('#builder select');
 const total=money(choices.reduce((sum,field)=>sum+Number(field.value),0));
 if(!$('#b-sum') || !$('#b-wa'))return;
 if(!$('#b-sum') || !$('#b-wa'))return;
 $('#b-sum').textContent=total;
 $('#b-wa').href=draft(t('order')+' '+choices.map(field=>field.selectedOptions[0].text).join(', ')+' = '+total);
}
$('#builder')?.addEventListener('change',updateRecipe);

function applyAll(){
 document.documentElement.lang=lang;document.title='Ember & Bloom | '+t('title');
 for(const [suffix,attr] of [['',''],['-aria','aria-label'],['-ph','placeholder']]){
  $$('[data-ru'+suffix+']').forEach(el=>{
   if(!el.hasAttribute('data-en'+suffix))el.setAttribute('data-en'+suffix,attr?el.getAttribute(attr):el.textContent);
   const value=el.getAttribute('data-'+lang+suffix);
   if(attr)el.setAttribute(attr,value);else el.textContent=value
  })
 }
 if($('#dailyOrder') && $('.studio h3')) if($('#dailyOrder') && $('.studio h3')) $('#dailyOrder').href=draft($('.studio h3').textContent+' · 300 ml · 6.50 ₼');
 updateRecipe();
 $('#lang').value=lang;drawTabs();fill();drawChips();render();drawCart();

 $('#dAdd').textContent=t('add');burger.setAttribute('aria-label',isOpen()?t('close'):t('open'))
}
$('#lang').onchange=e=>reveal(()=>{lang=e.target.value;
 const url=new URL(location.href);url.searchParams.set('lang',lang);history.replaceState(null,'',url);try{localStorage.setItem(langKey,lang)}catch{}applyAll()});
theme();applyAll();
/* ---------- reveal + parallax ---------- */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.15});
$$('.rv').forEach(e=>io.observe(e));
let tick=false;
function onScroll(){
 tick=false;const y=scrollY;sp=Math.min(y/innerHeight,1);if(!RM)stage.style.setProperty('--sp',sp.toFixed(3));$('#top').classList.toggle('solid',y>40);
 if(!RM)$$('[data-par]').forEach(e=>{const b=e.parentElement.getBoundingClientRect();e.style.transform=`translateY(${(b.top-innerHeight/2)*e.dataset.par}px)`})}
addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});
onScroll();
})();
