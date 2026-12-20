(function(){try{
var b=new URLSearchParams(location.search).get('brand');if(!b)return;b=b.replace(/_/g,' ').trim();
var o=window.__BRAND_ORIG;if(!o)return;
var re=new RegExp(o.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi');
var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;
while(n=w.nextNode()){if(re.test(n.nodeValue)){re.lastIndex=0;n.nodeValue=n.nodeValue.replace(re,b);}re.lastIndex=0;}
document.title=document.title.replace(re,b);
document.querySelectorAll('a[href*="wa.me"],a[href*="whatsapp"]').forEach(function(a){
var h=a.getAttribute('href');re.lastIndex=0;
a.setAttribute('href',h.replace(/(text=)([^&]*)/,function(m,p,t){return p+encodeURIComponent(decodeURIComponent(t).replace(re,b));}));});
}catch(e){}})();
