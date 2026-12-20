const fs=require('fs');
let h=fs.readFileSync('index.html','utf8').replace('>Итого <b','><span>Итого</span> <b');
const strings=[
['Winter','Qış'],['Spring','Yaz'],['Summer','Yay'],['Autumn','Payız'],
['Drink of the day','Günün içkisi'],['Baku fig raf','Bakı əncirli rafı'],
['One rainy evening in Icherisheher, a barista stirred cream and Absheron fig syrup into a double espresso. The raf has a delicate honey finish.','İçərişəhərdə yağışlı bir axşam barista ikiqat espressoya qaymaq və Abşeron ənciri şərbəti əlavə etdi. Bu rafın dadında yüngül bal çaları qalır.'],
['Double espresso, cream, fig syrup and cardamom · 300 ml','İkiqat espresso, qaymaq, əncir şərbəti və hil · 300 ml'],
['Order via WhatsApp','WhatsApp ilə sifariş et'],['Custom recipe','Xüsusi resept'],['Create your drink','İçkini özün hazırla'],
['Espresso','Espresso'],['Double espresso','İkiqat espresso'],['Matcha','Matça'],['Milk','Süd'],['Lactose-free','Laktozasız'],['Oat milk','Yulaf südü'],['Coconut milk','Kokos südü'],['No syrup','Şərbətsiz'],['Salted caramel','Duzlu karamel'],['Pistachio','Püstə'],['Fig','Əncir'],['Total','Cəmi'],['Order via WhatsApp','WhatsApp ilə sifariş et']];
let i=0;
h=h.replace(/(<button class="season-btn[^>]*|<(?:span|h3|p|option|a)\b[^>]*?)>([^<>]*[а-яА-Я][^<>]*)<\//g,(whole,tag,ru,offset)=>{
 if(offset>h.indexOf('<section id="menu"'))return whole;
 console.log(i,ru.slice(0,20));const [en,az]=strings[i++],suffix=ru.match(/ \(.*₼\)$/)?.[0]||'';
 return tag+' data-ru="'+ru+'" data-az="'+az+suffix+'">'+en+suffix+'</';
});
if(i!==strings.length)throw Error(i);
for(const [ru,en,az] of [['Тема','Theme','Mövzu'],['Основа','Base','Əsas'],['Молоко','Milk','Süd'],['Сироп','Syrup','Şərbət']])
 h=h.replace('aria-label="'+ru+'"','aria-label="'+en+'" data-ru-aria="'+ru+'" data-az-aria="'+az+'"');
fs.writeFileSync('index.html',h);
let js=fs.readFileSync('main.js','utf8');
js=js.replace(/<div class="cr">(<h3>.*?<\/h3>)(<span class="pr">.*?<\/span>)<\/div>(<p>.*?<\/p>)(<span class="kcal">.*?<\/span>)/,'$1$3<div class="cr">$2$4</div>')
.replace(/.*dailyOrder.*\r?\n/,'').replace("draft('Авторский напиток: '+","draft(t('order')+' '+")
.replace('updateRecipe();\n\nfunction applyAll','\nfunction applyAll')
.replace(" $('#lang').value=lang;", " $('#dailyOrder').href=draft($('.studio h3').textContent+' · 300 ml · 6.50 ₼');\n updateRecipe();\n $('#lang').value=lang;");
fs.writeFileSync('main.js',js);


