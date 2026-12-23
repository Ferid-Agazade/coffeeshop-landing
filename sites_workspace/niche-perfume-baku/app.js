// RENANDO uses the recipient picker until the shop supplies its number.
const WA = '994775958501';
const LI = { az: 0, ru: 1, en: 2 };
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

const T = {
  ru: { sub: 'Начните с 5 мл. Попробуйте аромат на коже, прежде чем брать целый флакон.', cta: 'Распылить аромат', hint: 'Листайте вниз, чтобы раскрыть ноты', nt: 'Верхние ноты', tt: '0–15 мин', nm: 'Средние ноты', tm: '1–3 часа', nb: 'Базовые ноты', tb: 'шлейф 12+ часов', sh: 'Шесть ароматов', ss: 'Выберите аромат и объём. Цены указаны в манатах.', pyr: 'Пирамида нот', vol: 'Объём', full: 'Флакон', ml: 'мл', ord: 'Поделиться в WhatsApp', msg: 'Здравствуйте! Хочу заказать', ft: 'Выберите получателя в WhatsApp и проверьте текст заказа.' },
  az: { sub: 'Əvvəlcə 5 ml seçin. Flakonu almadan öncə ətri dərinizdə sınayın.', cta: 'Ətri çiləyin', hint: 'Notları açmaq üçün aşağı sürüşdürün', nt: 'Üst notlar', tt: '0–15 dəq', nm: 'Orta notlar', tm: '1–3 saat', nb: 'Baza notları', tb: '12+ saat davam edən iz', sh: 'Altı ətir', ss: 'Ətri və həcmi seçin. Qiymətlər manatladır.', pyr: 'Not piramidası', vol: 'Həcm', full: 'Flakon', ml: 'ml', ord: 'WhatsApp-da paylaş', msg: 'Salam! Sifariş vermək istəyirəm:', ft: 'WhatsApp-da alıcını seçin və sifarişi yoxlayın.' },
  en: { sub: 'Try 5 ml on your skin before choosing a full bottle.', cta: 'Spray the fragrance', hint: 'Scroll down to open the notes', nt: 'Top notes', tt: '0–15 min', nm: 'Heart notes', tm: '1–3 hours', nb: 'Base notes', tb: '12+ hour trail', sh: 'Six fragrances', ss: 'Choose a scent and size. Prices are in AZN.', pyr: 'Note pyramid', vol: 'Size', full: 'Full bottle', ml: 'ml', ord: 'Share on WhatsApp', msg: 'Hello! I would like to order', ft: 'Choose the recipient in WhatsApp and check your order.' }
};

// порядок языков в заметках: AZ | RU | EN
const N = {};
'saf:Zəfəran|Шафран|Saffron;alm:Acı badam|Горький миндаль|Bitter almond;ej:Misir yasəməni|Египетский жасмин|Egyptian jasmine;jas:Yasəmən|Жасмин|Jasmine;ced:Sidr|Кедр|Cedar;amb:Boz ənbər|Серая амбра|Grey ambergris;wm:Ağac müşkü|Древесный мускус|Woody musk;mus:Müşk|Мускус|Musk;ar:Kəhrəba|Янтарь|Amber;fir:Küknar qatranı|Пихтовая смола|Fir resin;ana:Ananas|Ананас|Pineapple;ber:Bergamot|Бергамот|Bergamot;bir:Tozağacı|Берёза|Birch;pat:Paçuli|Пачули|Patchouli;oak:Palıd yosunu|Дубовый мох|Oakmoss;che:Qara gilas|Чёрная вишня|Black cherry;ros:Gül|Роза|Rose;ton:Tonka|Тонка|Tonka bean;san:Sandal ağacı|Сандал|Sandalwood;ore:Oreqano|Орегано|Oregano;inc:Ladan|Ладан|Frankincense;lea:Dəri|Кожа|Leather;app:Alma|Яблоко|Apple;lav:Lavanda|Лаванда|Lavender;ger:Pelarqoniya|Герань|Geranium;vio:Bənövşə|Фиалка|Violet;van:Vanil|Ваниль|Vanilla;ald:Aldehidlər|Альдегиды|Aldehydes;pep:Çəhrayı bibər|Розовый перец|Pink pepper;peo:Pion|Пион|Peony'
  .split(';').forEach(s => { const [k, v] = s.split(':'); N[k] = v.split('|'); });

// название, цвет жидкости, цвет света, цены [5 мл, 10 мл, флакон] в ₼, верх, сердце, база
// цены ориентировочные, поменяйте на свои
const P = [
  ['Baccarat Rouge 540 Extrait', '#e9b44c', '#d4513d', [58, 105, 780], 'saf,jas', 'ar,amb', 'fir,ced'],
  ['Creed Aventus', '#9fc7b0', '#e0d27a', [42, 78, 560], 'ana,ber', 'bir,pat', 'mus,oak'],
  ['Tom Ford Lost Cherry', '#b3173d', '#ff6f91', [64, 118, 890], 'che,alm', 'ros,jas', 'ton,san'],
  ['Amouage Interlude Man', '#8a5a2b', '#e3a24a', [46, 85, 610], 'ber,ore', 'inc,ar', 'lea,pat'],
  ['Parfums de Marly Layton', '#5b7cc9', '#e8c2f0', [38, 70, 470], 'app,lav', 'ger,vio', 'van,san'],
  ['Byredo Blanche', '#dfe8ec', '#bcd8e6', [36, 66, 430], 'ald,pep', 'peo,ros', 'mus,san']
];

const S = {};
let lang = 'ru', cur = -1;
try { lang = localStorage.lang || 'ru'; } catch (e) {}
if (!Object.hasOwn(T, lang)) lang = 'ru';
const vol = P.map(() => 0);
const nn = k => N[k][LI[lang]];
const volLabel = (i, v) => v < 2 ? [5, 10][v] + ' ' + T[lang].ml : T[lang].full;
const wa = i => `https://wa.me/${WA}?text=${encodeURIComponent(`${T[lang].msg} ${P[i][0]}, ${volLabel(i, vol[i])}, ${P[i][3][vol[i]]} ₼`)}`;

function render() {
  const t = T[lang];
  document.documentElement.lang = lang;
  $$('[data-i]').forEach(e => e.textContent = t[e.dataset.i]);
  $$('[data-n]').forEach(e => e.textContent = e.dataset.n.split(',').map(nn).join(', '));
  $$('.lg button').forEach(b => b.classList.toggle('on', b.dataset.l === lang));
  $('#grid').innerHTML = P.map((p, i) => `
    <article class="card${i === cur ? ' on' : ''}">
      <button class="head" data-k="${i}" aria-expanded="${i === cur}"><i class="dot" style="--c:${p[1]}"></i><span class="nm">${p[0]}</span></button>
      <div class="pen" ${i === cur ? "" : "inert"}><div class="in"><div class="bx">
        <img src="./assets/perfume-${i + 1}.png" alt="${p[0]}" loading="lazy">
        <h4>${t.pyr}</h4>
        ${[4, 5, 6].map((j, r) => `<p><b>${t[['nt', 'nm', 'nb'][r]]}</b>${p[j].split(',').map(nn).join(', ')}</p>`).join('')}
        <h4>${t.vol}</h4>
        <div class="vols">${[0, 1, 2].map(v => `<button class="v${vol[i] === v ? ' on' : ''}" data-k="${i}" data-v="${v}">${volLabel(i, v)}<b>${p[3][v]} ₼</b></button>`).join('')}</div>
        <a class="ord" target="_blank" href="${wa(i)}" rel="noopener noreferrer">${t.ord}</a>
      </div></div></div>
    </article>`).join('');
}

$('#grid').addEventListener('click', e => {
  const h = e.target.closest('.head'), v = e.target.closest('.v');
  if (h) {
    const k = +h.dataset.k, was = cur === k;
    cur = was ? -1 : k;
    $$('.card').forEach((c, j) => { c.querySelector(".pen").inert = j !== cur; c.classList.toggle('on', j === cur); c.querySelector('.head').setAttribute('aria-expanded', j === cur); });
    if (!was) { selectBottle(k); S.spray(); }
  }
  if (v) {
    const k = +v.dataset.k, c = v.closest('.card');
    vol[k] = +v.dataset.v;
    c.querySelectorAll('.v').forEach(b => b.classList.toggle('on', b === v));
    c.querySelector('.ord').href = wa(k);
  }
});
$('.lg').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  lang = b.dataset.l;
  try { localStorage.lang = lang; } catch (e) {}
  render();
});

// скролл управляет сценой: брызги, открытие, ноты, переезд флакона в угол
const stage = $('.stage'), notes = $$('.n');
let sprayed = false;
function onScroll() {
  const p = (scrollY - stage.offsetTop) / (stage.offsetHeight - innerHeight);
  S.dock = p > 1.02;
  $('#cv').classList.toggle('dock', S.dock);
  S.open = !S.dock && p > .22;
  $(".copy").inert = S.open;
  document.body.classList.toggle('opened', S.open);
  if (p > .06 && !S.dock && !sprayed) { sprayed = true; S.spray(); }
  if (p < .02) sprayed = false;
  const n = S.dock ? 0 : [.42, .58, .74].filter(x => p > x).length;
  notes.forEach((e, i) => e.classList.toggle('on', i < n));
}
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', onScroll);

$('#go').addEventListener('click', () => {
  S.spray();
  scrollTo({top:stage.offsetTop+(stage.offsetHeight-innerHeight)*.79, behavior:motion.matches?'instant':'smooth'});
});

const motion = matchMedia('(prefers-reduced-motion: reduce)');
const pictures = P.map((p,i)=>{
  const img = new Image();
  img.alt = p[0];
  img.decoding = 'async';
  img.fetchPriority = i ? 'low' : 'high';
  img.src = './assets/perfume-'+(i+1)+'.png';
  $('#bottles').append(img);
  return img;
});
function selectBottle(k) {
  pictures.forEach((img,i)=>{
    img.classList.toggle('active', i===k);
    img.setAttribute('aria-hidden',i!==k);
  });
  $$('.n [data-n]').forEach((e,i)=>{
    e.dataset.n=P[k][4+i];
    e.textContent=e.dataset.n.split(',').map(nn).join(', ');
  });
}
const canvas=$('#c'), ctx=canvas.getContext('2d');
let w,h,frame,last=0;
const drops=[];
const useFrames=(!motion.matches) && document.fonts.status !== 'loading' && window.Image && (() => { try { return new Image().src.indexOf('frames/frame_0001.webp') !== -1; } catch(e){ return true; } })();

// Покадровый скролл: 60 кадров frames/frame_XXXX.webp (1280x720)
const TOTAL_FRAMES=60;
const frames=[];
const frameReady=new Array(TOTAL_FRAMES).fill(false);
(function loadFrames(){
  for(let i=1;i<=TOTAL_FRAMES;i++){
    const im=new Image();
    im.decoding='async';
    im.src='./frames/frame_'+String(i).padStart(4,'0')+'.webp';
    im.onload=()=>{frameReady[i-1]=true;};
    frames.push(im);
  }
})();

function frameIndex(){
  const stageEl=$('.stage');
  const st=stageEl.offsetTop, sh=stageEl.offsetHeight;
  let p=(scrollY-st)/(sh-innerHeight);
  p=Math.max(0,Math.min(1,p));
  return Math.round(p*(TOTAL_FRAMES-1));
}

let lastFrameIdx=-1;
function drawScrollFrame(){
  const idx=frameIndex();
  if(idx===lastFrameIdx) return;
  lastFrameIdx=idx;
  const im=frames[idx];
  if(im && im.complete && im.naturalWidth){
    ctx.clearRect(0,0,w,h);
    ctx.drawImage(im,0,0,w,h);
  }
}

function drop(burst=false){
  const a=Math.random()*Math.PI*2, v=30+Math.random()*145;
  return {x:burst?w*.5:Math.random()*w,y:burst?h*.35:Math.random()*h,
    dx:burst?Math.cos(a)*v:Math.random()*8-4,dy:burst?Math.sin(a)*v-30:-7-Math.random()*20,
    age:0, life:burst?1.45:4+Math.random()*6,r:.45+Math.random()**3*1.9,burst};
}
function draw(now){
  const dt=Math.min(.05,(now-last)/1000);
  last=now;
  ctx.clearRect(0,0,w,h);
  if(useFrames && frames[lastFrameIdx] && frames[lastFrameIdx].complete && frames[lastFrameIdx].naturalWidth){
    drawScrollFrame();
  } else {
    for(let i=drops.length-1;i>=0;i--){
      const d=drops[i];
      d.age+=dt;
      if(d.age>d.life){
        if(d.burst)drops.splice(i,1);else drops[i]=drop();
        continue;
      }
      d.x+=d.dx*dt; d.y+=d.dy*dt;
      if(d.burst)d.dy+=95*dt;
      ctx.globalAlpha=.85*Math.sin(Math.PI*d.age/d.life);
      ctx.beginPath();ctx.arc(d.x,d.y,d.r,0,Math.PI*2);ctx.fill();
    }
  }
  frame=requestAnimationFrame(draw);
}
function resize(){
  cancelAnimationFrame(frame);
  if(!ctx)return;
  const scale=Math.min(devicePixelRatio,2);
  w=canvas.clientWidth; h=canvas.clientHeight;
  canvas.width=w*scale;canvas.height=h*scale;
  drops.length=0;
  if(motion.matches||document.hidden)return;
  ctx.scale(scale,scale);ctx.fillStyle='#ffe09d';ctx.shadowColor='#f7af37';ctx.shadowBlur=5;
  for(let i=0;i<65;i++){const d=drop();d.age=Math.random()*d.life;drops.push(d)}
  lastFrameIdx=-1;
  frame=requestAnimationFrame(draw);
}
S.spray=()=>{if(!motion.matches&&drops.length<175)for(let i=0;i<85;i++)drops.push(drop(true))};
new ResizeObserver(resize).observe(canvas);
motion.addEventListener('change',resize);
document.addEventListener('visibilitychange',resize);
selectBottle(0);
render();
onScroll();
