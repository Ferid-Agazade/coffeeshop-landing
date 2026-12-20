const fs=require('fs'),read=f=>fs.readFileSync(f,'utf8'),write=(f,v)=>fs.writeFileSync(f,v.trimEnd()+'\n');
const h=read('index.html').split(/\r?\n/),lines=(i,j)=>h.slice(i-1,j).join('\n');
const options=lines(153,169).replace(/ onchange=.*?>/g,'>').replace(/ data-n="[^"]*"/g,'').replace('Классический эспрессо','Эспрессо').replace('Двойной эспрессо','Доппио').replace('Японская матча','Матча').replace('Обычное молоко','Молоко').replace('Овсяное молоко','Овсяное').replace('Кокосовое молоко','Кокосовое').replace('Солёная карамель','Солёная карамель').replace('Абшеронский инжир','Инжир').replace(/<select id="b(\d)">/g,(_,n)=>'<select id="b'+n+'" aria-label="'+['','Основа','Молоко','Сироп'][n]+'">');
write('index.html',lines(1,16)+`
</head>
<body>
<div class="season-bar" role="group" aria-label="Тема">
  <button class="season-btn on" aria-pressed="true" data-season="w">Зима</button>
  <button class="season-btn" aria-pressed="false" data-season="sp">Весна</button>
  <button class="season-btn" aria-pressed="false" data-season="su">Лето</button>
  <button class="season-btn" aria-pressed="false" data-season="au">Осень</button>
</div>
`+lines(40,70)+`
<section class="studio wrap" id="eb-author-box">
  <article>
    <div class="headline"><span class="kicker">Напиток дня</span><b>6.50 ₼</b></div>
    <h3>Бакинский инжирный раф</h3>
    <p>В дождливый вечер в Ичеришехере бариста добавил к двойному эспрессо сливки и сироп из абшеронского инжира. У рафа осталось лёгкое медовое послевкусие.</p>
    <p class="bits">Двойной эспрессо, сливки 10%, инжирный сироп и кардамон · 300 мл</p>
    <a class="go" id="dailyOrder" target="_blank" rel="noopener noreferrer">Заказать в WhatsApp</a>
  </article>
  <article id="builder">
    <span class="kicker">Авторский рецепт</span>
    <h3>Создай свой напиток</h3>
`+options+`
    <div class="sum">Итого <b id="b-sum" aria-live="polite"></b></div>
    <a class="go" id="b-wa" target="_blank" rel="noopener noreferrer">Заказать в WhatsApp</a>
  </article>
</section>
`+lines(94,120).replace('id="menu-anchor"','id="menu"')+'\n</body>\n</html>');
write('main.js',read('main.js').replace(' if(window.renderStudio) window.renderStudio(lang);','').replace('function applyAll(){',`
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
$('#dailyOrder').href=draft('Бакинский инжирный раф · 300 мл · 6.50 ₼');
function updateRecipe(){
 const choices=$$('#builder select');
 const total=money(choices.reduce((sum,field)=>sum+Number(field.value),0));
 $('#b-sum').textContent=total;
 $('#b-wa').href=draft('Авторский напиток: '+choices.map(field=>field.selectedOptions[0].text).join(', ')+' = '+total);
}
$('#builder').addEventListener('change',updateRecipe);
updateRecipe();

function applyAll(){`));
write('menu.js',read('menu.js').replace(/ • \d+ (?:kcal|ккал)/g,'').replace(/"(mocha|matcha|cherry-espresso|iced-latte)\.jpg", \d+/g,'"assets/menu_items/$1.jpg"'));
