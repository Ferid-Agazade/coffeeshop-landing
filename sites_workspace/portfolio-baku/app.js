'use strict';
const $ = q => document.querySelector(q);
const all = q => [...document.querySelectorAll(q)];
const languages = ['ru','az','en'];
const params = new URLSearchParams(location.search);
let saved;
try { saved = localStorage.getItem('bakusites.locale'); } catch {}
let lang = [params.get('lang'),saved,navigator.language.slice(0,2)==='az'?'az':'ru'].find(l=>languages.includes(l));
const copy = {
  miniHome:'Главная|Ana səhifə|Home',miniServices:'Услуги|Xidmətlər|Services',miniAbout:'О нас|Haqqımızda|About',miniContact:'Контакты|Əlaqə|Contact',
  miniCoffee:'Вишнёвый<br>эспрессо|Albalılı<br>espresso|Cherry<br>Espresso',
  miniCity:'Баку|Bakı|Baku',miniBooking:'Записаться|Yazıl|Book now',
  miniQuote:'Рассчитать|Hesabla|Get a quote',miniClass:'Занятия|Dərslər|Classes',miniStudio:'Веб-студия|Veb-studiya|Web studio',
  title:'Сайты для бизнеса в Баку от 30 ₼|Bakıda biznes üçün saytlar 30 ₼-dən|Websites for Baku businesses from 30 ₼',
  navWork:'Работы|İşlərimiz|Work', calc:'Калькулятор|Kalkulyator|Calculator', plans:'Тарифы|Tariflər|Pricing', faq:'Вопросы|Suallar|FAQ',
  order:'Заказать сайт|Sayt sifariş et|Order a site', menu:'Меню|Menyu|Menu',
  studio:'Веб-студия|Veb-studiya|Web studio',from:'от 30 ₼|30 ₼-dən|From 30 ₼',
  line1:'Сайты для|Biznesiniz üçün|Websites for',line2:'бизнеса в|saytlar|businesses in',city:'Баку|Bakıda|Baku',
  lead:'Страница с ценами за 30 ₼, сайт на трёх языках за 40 ₼, меню или каталог с корзиной за 60 ₼.|Qiymət siyahısı olan səhifə 30 ₼, üçdilli sayt 40 ₼, səbətli menyu və ya kataloq 60 ₼.|A price list page for 30 ₼, a multilingual site for 40 ₼, or a menu or catalogue with a cart for 60 ₼.',
  see:'Смотреть работы|İşlərə bax|Explore work', works:'Наши работы|İşlərimiz|Our work',
  prev:'Предыдущий проект|Əvvəlki layihə|Previous project',next:'Следующий проект|Növbəti layihə|Next project',
  all:'Все|Hamısı|All',food:'Еда|Qida|Food',health:'Медицина|Tibb|Health',auto:'Авто|Avto|Auto',beauty:'Красота|Gözəllik|Beauty',sport:'Спорт|İdman|Fitness',business:'Бизнес|Biznes|Business',
  coffee:'Кофейня|Qəhvə evi|Coffee shop',dental:'Стоматология|Stomatologiya|Dentistry',detailing:'Автодетейлинг|Avtodeteylinq|Car detailing',
  barber:'Барбершоп|Bərbərxana|Barbershop',pilates:'Пилатес|Pilates|Pilates',agency:'Веб-студия|Veb-studiya|Web studio',
  coffeeDesc:'Меню и корзина|Menyu və səbət|Menu and basket',dentalDesc:'Расчёт цены приёма|Qəbulun qiyməti|Visit cost estimate',
  detailingDesc:'Подбор услуг и смета|Xidmət seçimi və qiymət|Service estimate',barberDesc:'Выбор мастера и запись|Usta seçimi və rezervasiya|Barber booking',
  pilatesDesc:'Расчёт абонемента|Abunə haqqı|Membership calculator',agencyDesc:'Сравнение тарифов|Tariflərin müqayisəsi|Plan comparison',
  coffeeMore:'Гость выбирает напиток из меню, добавляет его в корзину и видит сумму до оформления заказа.|Qonaq menyudan içki seçir, səbətə əlavə edir və sifarişdən əvvəl məbləği görür.|Guests choose a drink, add it to the basket and see the total before placing an order.',
  dentalMore:'Пациент отмечает нужные процедуры и видит примерную стоимость приёма. Окончательную цену уточняет врач после осмотра.|Pasiyent prosedurları seçir və ilkin məbləği görür. Müayinədən sonra həkim qiyməti dəqiqləşdirir.|Patients select procedures to estimate their visit cost. The dentist confirms the price after an exam.',
  detailingMore:'Водитель выбирает класс машины и услуги. Можно добавить химчистку и сразу увидеть, как изменится сумма.|Sürücü avtomobilin sinfini və xidmətləri seçir. Kimyəvi təmizləmə əlavə etdikdə məbləğ dərhal yenilənir.|Drivers pick their car class and services. Adding interior cleaning updates the estimate immediately.',
  barberMore:'Клиент видит цены на стрижку и уход за бородой, выбирает мастера и удобное время.|Müştəri saç və saqqal baxımının qiymətinə baxır, usta və vaxt seçir.|Clients check haircut and beard care prices before choosing a barber and time.',
  pilatesMore:'Клиент выбирает формат и число занятий в месяц. Стоимость абонемента меняется сразу.|Müştəri məşq formatını və aylıq məşq sayını seçir. Abunə haqqı dərhal yenilənir.|Clients compare membership costs by changing the class format and monthly visit count.',
  agencyMore:'Заказчик сравнивает три тарифа и открывает WhatsApp с готовым текстом заявки.|Sifarişçi üç tarifi müqayisə edir və hazır müraciət mətni ilə WhatsApp-ı açır.|Clients compare three plans and open WhatsApp with a ready-to-send request.',
  open:'Открыть сайт|Saytı aç|Open website',
  pick:'Хочу такой|Bunu seç|Use this style',
  lost:'Сколько заказов вы теряете?|Neçə sifariş itirirsiniz?|How many orders slip away?',
  scenario:'Предположим, 1 из 100 посетителей был готов заказать, но не нашёл цену в Instagram. Посчитаем за 30 дней.|Tutaq ki, hər 100 ziyarətçidən biri sifariş vermək istəyir, amma Instagram-da qiyməti tapmır. 30 gün üçün hesablayaq.|Suppose 1 in 100 visitors is ready to order but leaves because they can’t find the price on Instagram. Let’s look at 30 days.',
  visits:'Сколько человек в день заходят в ваш Instagram|Gündə neçə nəfər Instagram profilinizə baxır|Daily visitors to your Instagram profile',
  ticket:'Средний чек в ₼|Orta çek, ₼|Average order in ₼',
  revenue:'Возможная упущенная выручка за месяц|Bir ayda itirə biləcəyiniz gəlir|Potential missed revenue per month',
  caveat:'Считаем по выручке без вычета расходов. Доля 1% взята для примера. Фактический результат зависит от спроса и вашей маржи.|Hesablamada xərclər çıxılmayıb. 1% nümunədir. Nəticə tələbdən və mənfəət marjanızdan asılıdır.|This estimate uses sales before costs. The 1% rate is illustrative. Actual results depend on demand and profit margins.',
  compare:'Сравнить тарифы|Tarifləri müqayisə et|Compare plans',build:'Соберите свой сайт|Saytınızı seçin|Build your quote',
  choose:'Выберите тариф|Tarif seçin|Choose a plan',start:'Старт|Start|Start',biz:'Бизнес|Biznes|Business',premium:'Премиум · Кофейня или каталог|Premium · Menyu və ya kataloq|Premium · Café or catalogue',
  startInfo:'Одна страница с услугами, ценами и кнопкой WhatsApp.|Xidmətlər, qiymətlər və WhatsApp düyməsi olan bir səhifə.|One page with services, prices and a WhatsApp button.',
  bizInfo:'Всё из «Старта», выбор услуг и три языка (AZ, RU, EN).|Start tarifinə əlavə olaraq xidmət seçimi və üç dil (AZ, RU, EN).|Everything in Start, plus service selection and three languages (AZ, RU, EN).',
  premiumInfo:'Кофейня с интерактивным меню, выбором размера, молока и добавок, корзиной и заказом в WhatsApp.|Qəhvə evi üçün interaktiv menyu, ölçü, süd və əlavələr seçimi, səbət və WhatsApp vasitəsilə sifariş.|A café site with an interactive menu, size, milk and extra options, a basket and WhatsApp ordering.',
  extras:'Дополнительные опции|Əlavə seçimlər|Optional extras',maps:'Google Карты|Google Xəritələr|Google Maps',domain:'Настройка домена|Domenin sazlanması|Domain setup',
  example:'Пример для вашего сайта|Saytınız üçün nümunə|Design reference',custom:'Обсудим свой вариант|Öz variantımı müzakirə edək|Discuss a custom design',
  total:'Итого|Cəmi|Total',send:'Заявка в WhatsApp|WhatsApp-da sifariş et|Order on WhatsApp',
  recipient:'В WhatsApp выберите чат со студией и отправьте готовый текст.|WhatsApp-da studiya ilə söhbəti seçib hazır mətni göndərin.|Select the studio chat in WhatsApp and send the prepared message.',
  number:'Номер подключается за 5 минут|Nömrə 5 dəqiqəyə qoşulur|Phone connects in 5 min',
  hello:'Здравствуйте! Хочу заказать сайт в Баку.|Salam! Bakıda sayt sifariş etmək istəyirəm.|Hello! I’d like to order a website in Baku.',
  plan:'Тариф|Tarif|Plan',ref:'Пример|Nümunə|Reference',when:'Какие материалы нужны и когда можно запустить сайт?|Hansı materiallar lazımdır və saytı nə vaxt işə sala bilərik?|What materials do you need and when can we launch?',
  questions:'Частые вопросы|Tez-tez verilən suallar|Common questions',top:'Наверх|Yuxarı|Back to top',
  q1:'У нас уже есть Instagram. Зачем сайт?|Instagram profilimiz var. Sayt nəyə lazımdır?|We have Instagram. Why add a site?',
  a1:'Поставьте ссылку в шапку профиля. Гость кофейни увидит всё меню на одной странице. Если изменится цена латте, достаточно обновить её на сайте. Ссылка останется прежней.|Linki profilinizə əlavə edin. Qonaq bütün menyunu bir səhifədə görəcək. Lattenin qiyməti dəyişəndə saytdakı qiyməti yeniləmək kifayətdir. Link eyni qalacaq.|Put one link in your bio. A café guest can see the entire menu on a single page. When a latte price changes, update it on the site. The link stays the same.',
  q2:'Что прислать и сколько ждать?|Nə göndərim və nə qədər gözləyim?|What do you need and how long will it take?',
  a2:'Пришлите название, фото, список услуг с ценами, адрес и часы работы. Подойдёт и фото бумажного меню. После просмотра материалов согласуем дату запуска в чате.|Adı, fotoları, xidmətləri, qiymətləri, ünvanı və iş saatlarını göndərin. Kağız menyunun fotosu da uyğundur. Materiallara baxıb işə salınma tarixini yazışmada razılaşdıraq.|Send the name, photos, price list, address and opening hours. A photo of a printed menu works too. We’ll agree on a launch date in chat after reviewing the materials.',
  q3:'Придётся платить каждый месяц?|Hər ay ödəniş olacaq?|Will there be a monthly charge?',
  a3:'В заявке указана стоимость создания сайта. Если нужен свой адрес .az или .com, регистрация и продление оплачиваются отдельно у регистратора. 10 ₼ в конструкторе стоят работы по подключению домена.|Sifarişdə saytın hazırlanma qiyməti göstərilir. .az və ya .com domeninin qeydiyyatı və uzadılması üçün registratora ayrıca ödəniş edilir. 10 ₼ domeni sayta qoşmaq üçündür.|Your quote covers building the site. For a custom .az or .com address, you pay registration and renewal fees separately to the registrar. The 10 ₼ option covers setup.',
  q4:'Как придёт заказ в WhatsApp?|WhatsApp sifarişi necə gəlir?|How does a WhatsApp order arrive?',
  a4:'На вашем сайте кнопка откроет чат с вашим номером. В «Премиуме» клиент увидит в сообщении выбранные услуги и сумму. Он проверит текст и сам нажмёт «Отправить».|Saytınızdakı düymə sizin nömrənizlə söhbəti açacaq. Premium tarifində müştəri seçdiyi xidmətləri və məbləği mesajda görəcək. Mətni yoxlayıb özü göndərəcək.|On your site the button opens a chat with your number. With Premium, the draft includes the selected services and total. The customer checks it and taps Send.',
  q5:'Можно проверить с телефона до запуска?|Saytı əvvəlcədən telefonda yoxlaya bilərəm?|Can I check the site on my phone before launch?',
  a5:'Да. Откройте пример из каталога, затем выберите «Хочу такой». Перед запуском проверим вместе с вами цены, тексты, ссылки и номер WhatsApp.|Bəli. Kataloqdan nümunəni açın, sonra «Bunu seç» düyməsinə basın. Sayt işə düşməzdən əvvəl qiymətləri, mətnləri, linkləri və WhatsApp nömrəsini birlikdə yoxlayaq.|Yes. Open a demo and choose “Use this style”. Before launch we’ll check prices, copy, links and your WhatsApp number together.',
  q6:'Как менять цены после запуска?|Sonra qiymətləri necə dəyişmək olar?|How do I change prices later?',
  a6:'Пришлите новый прайс и дату, с которой он действует. До внесения правок согласуем стоимость и срок. Если хотите обновлять цены сами, укажите это в заявке.|Yeni qiymət siyahısını və qüvvəyə minəcəyi tarixi göndərin. Dəyişikliklərin vaxtını və qiymətini əvvəlcədən razılaşdıraq. Qiymətləri özünüz yeniləmək istəyirsinizsə, sifarişdə yazın.|Send the revised list and the date it takes effect. We’ll agree on the cost and timing before making changes. If you want to edit prices yourself, mention it in your request.'
};
const t = key => priceText(copy[key].split('|')[languages.indexOf(lang)]);
const cards = all('article');
const examples = $('#example');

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

let slide = 0;
let filter = 'all';
const mini = {
  coffee:['Cherry<br>Espresso','menu','#b5232b'],
  dental:['Smile<br>& Soul','miniBooking','#256563'],
  detailing:['Detailing<br>Baku','miniQuote','#af4417'],
  barber:['Baku<br>Barber Shop','miniBooking','#864420'],
  pilates:['Pilates &<br>Reformer','miniClass','#635039'],
  agency:['Web<br>Studio','plans','#773849']
};
function showProject(index) {
  slide = (index+cards.length)%cards.length;
  const card=cards[slide], id=card.dataset.id;
  const [title,cta,tone]=mini[id], name=card.querySelector('h3').textContent;
  const target=$('#feature');
  target.href=card.querySelector('.photo').href;
  target.setAttribute('aria-label',name+' · '+t(id));
  target.style.setProperty('--tone',tone);
  for(const screen of all('.screen')){
    const photo = new Image();
    photo.alt='';
    photo.src = id==='coffee'?'assets/coffee.jpg':'assets/screen/'+id+'.jpg';
    const ui=document.createElement('div');
    ui.innerHTML='<div class="mini-nav"><b>'+name+'</b><small>'+t('miniHome')+' &nbsp; '+t(slide?'miniServices':'menu')+' &nbsp; '+t('miniAbout')+'</small><i>'+t('miniContact')+'</i></div>'+
      '<div class="mini-copy"><small>'+t(id)+' &nbsp; / &nbsp; '+t('miniCity')+'</small><strong>'+(id==='coffee'?t('miniCoffee'):id==='agency'?t('miniStudio'):title)+'</strong><span>'+t(cta)+' &nbsp; ↗</span></div><div class="pager"><i></i><i></i><i></i><i></i></div>';
    screen.replaceChildren(photo, ui);
  }
  $('#current').textContent=String(slide+1).padStart(2,'0');
  $('.caption strong').textContent=name;
}
$('#prev').onclick=()=>showProject(slide-1);
$('#next').onclick=()=>showProject(slide+1);
let origin;
$('#feature').addEventListener('touchstart',e=>{origin=e.touches[0].clientX},{passive:true});
$('#feature').addEventListener('touchend',e=>{
  const dx=e.changedTouches[0].clientX-origin;
  if(Math.abs(dx)>60)showProject(slide+(dx<0?1:-1));
},{passive:true});
function setFilter(id) {
  filter=id;
  $('.grid').classList.toggle('filtered',id!=='all');
  for(const button of all('[data-filter]')) button.setAttribute('aria-pressed',button.dataset.filter===filter);
  for(const card of cards) card.hidden=filter!=='all' && card.dataset.id!==filter;
  $('#count').textContent=String(cards.filter(card=>!card.hidden).length).padStart(2,'0');
}
for(const button of all('[data-filter]'))button.onclick=()=>setFilter(button.dataset.filter);
for(const card of cards){
  const id=card.dataset.id;
  const detail=document.createElement('div');
  detail.className='detail';
  detail.innerHTML='<p data-t="'+id+'More"></p><a target="_blank" rel="noopener noreferrer"><span data-t="open"></span> <svg><use href="#out"/></svg></a>';
  detail.querySelector('a').href=card.querySelector('.photo').href;
  card.querySelector('.card-info').insertBefore(detail,card.querySelector('.pick'));
  examples.add(new Option('',id));
  card.querySelector('.pick').onclick=()=>{examples.value=id;chooseExample()};
}

function calculate(){
  const traffic=+$('#traffic').value, avg=+$('#ticket').value;
  for(const slider of all('input[type=range]')){
    const fraction=(slider.value-slider.min)/(slider.max-slider.min);
    slider.style.setProperty('--progress',fraction*100+'%');
  }
  $('#visits').textContent=traffic;
  $('#check').textContent=money(avg);
  // The example assumes one missed order per 100 visits over 30 days.
  const estimate=traffic*30/100;
  const orders=new Intl.NumberFormat(lang).format(estimate);
  $('#lostMoney').textContent=money(estimate*avg);
  $('#lostOrders').textContent={
    ru:'Заказов за 30 дней ≈ '+orders,
    az:'30 gündə təxminən '+orders+' sifariş',
    en:'About '+orders+' orders in 30 days'
  }[lang];
  const needed=[0,1,2].map(i=>[t('start'),t('biz'),t('premium')][i]+' ('+money(tier(i))+') '+Math.ceil(tier(i)/avg));
  $('#payback').textContent={ru:'Сколько заказов покроют цену сайта? ',az:'Saytın xərcini neçə sifariş ödəyər? ',en:'How many orders cover the site price? '}[lang]+needed.join(' · ');

}
function updateQuote(){
  const selected=all('#builder input:checked');
  const total=selected.reduce((sum,input)=>sum+quotePrice(input),0);
  const card=cards.find(c=>c.dataset.id===examples.value);
  const ref=card?t(card.dataset.id)+' · '+card.querySelector('h3').textContent+' '+card.querySelector('.photo').href:t('custom');
  const lines=[t('hello'), t('ref')+' · '+ref];
  $('#lines').replaceChildren();
  for(const input of selected){
    const name=input.closest('label').querySelector('b').textContent;
    const row=document.createElement('p'),amount=document.createElement('b');
    amount.textContent=money(quotePrice(input));
    row.append(name,amount);
    $('#lines').append(row);
    lines.push((input.name==='plan'?t('plan')+' · ':'')+name+' · '+amount.textContent);
  }
  $('#total').textContent=money(total);
  lines.push(t('total')+' · '+money(total),t('when'));
  $('#whatsapp').href='https://wa.me/?text='+encodeURIComponent(lines.join('\n'));
}
for(const el of all('input[type=range]'))el.oninput=calculate;
function chooseExample(){
  const premium=$('input[name=plan][value="60"]');
  if(examples.value==='coffee') premium.checked=true;
  else if(examples.value && premium.checked) $('input[name=plan][value="40"]').checked=true;
  updateQuote();
}
examples.onchange=chooseExample;
$('#builder').oninput=e=>{
  if(e.target.name==='plan'){
    if(e.target.value==='60') examples.value='coffee';
    else if(examples.value==='coffee') examples.value='';
  }
  updateQuote();
};
$('#builder').onsubmit=e=>e.preventDefault();

function render(){
  marketUI();
  document.documentElement.lang=lang;
  document.title='BakuSites | '+t('title');
  $('meta[name=description]').content=t('lead');
  for(const node of all('[data-t]')) node.textContent=t(node.dataset.t);
  for(const b of all('[data-lang]')) b.setAttribute('aria-pressed',b.dataset.lang===lang);
  for(const id of ['prev','next','menu']) $('#'+id).setAttribute('aria-label',t(id));
  $('.filters').setAttribute('aria-label',t('works'));
  cards.forEach((card,i)=>{
    const id=card.dataset.id, name=card.querySelector('h3').textContent;
    for(const a of card.querySelectorAll('a[target="_blank"]')){
      const url=new URL(a.href);url.searchParams.set('lang',lang);a.href=url;
    }
    examples.options[i+1].textContent=t(id)+' · '+name;
    card.querySelector('.pick').setAttribute('aria-label',t('pick')+' · '+name);
  });
  showProject(slide);
  setFilter(filter);
  calculate();
  updateQuote();
}
for(const btn of all('[data-lang]'))btn.onclick=()=>{
  lang=btn.dataset.lang;
  try{localStorage.setItem('bakusites.locale',lang)}catch{}
  try{
    const url=new URL(location.href);
    url.searchParams.set('lang',lang);
    history.replaceState(null,'',url);
  }catch{}
  render();
};
function toggleMenu(open){
  $('#nav').classList.toggle('open',open);
  $('#menu').setAttribute('aria-expanded',open);
}
$('#menu').onclick=()=>toggleMenu(!$('#nav').classList.contains('open'));
document.addEventListener('click',e=>{if(!e.target.closest('#menu'))toggleMenu(false)});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && $('#nav').classList.contains('open')){toggleMenu(false);$('#menu').focus()}
});
render();
