import pathlib
import re

# Enhanced brand script with all features
enhanced_script = """(function(){try{
var b=new URLSearchParams(location.search).get('brand');if(!b)return;
b=decodeURI(b).replace(/_/g,' ').trim();
var o=window.__BRAND_ORIG;if(!o)return;
// Preserve original brand in data attributes
document.querySelectorAll('[data-phone]').forEach(function(el){
  var lang=el.getAttribute('data-lang')||'az';
  var phoneBase=el.getAttribute('data-phone')||'994501234567';
  var phoneAz='994501234567';
  var phoneRu='79995000000';
  if(lang==='az'){el.setAttribute('data-az',phoneAz);el.setAttribute('data-ru',phoneRu);}
  else if(lang==='ru'){el.setAttribute('data-az',phoneRu);el.setAttribute('data-ru',phoneAz);}
  else {el.setAttribute('data-az',phoneAz);el.setAttribute('data-ru',phoneRu);el.setAttribute('data-phone',phoneBase);el.textContent=phoneBase;}
});
// Set WHATSAPP_PHONE constant for openChat function
window.WHATSAPP_PHONE='994501234567';
// Generate MESSAGE variable for WhatsApp draft text
window.MESSAGE='Sizə söhbət xeyirəm! '+b+' mərcinde hizmet təklif edirik. Zəng yollawha';
// Update meta og:title/description with brand
var ogTitle=document.querySelector('meta[property="og:title"]');if(ogTitle){ogTitle.setAttribute('content','BakuSites | '+b+' | Bakıda biznes üçün saytlar');}
var ogDesc=document.querySelector('meta[property="og:description"]');if(ogDesc){ogDesc.setAttribute('content','6 hazır nümunə. Saytların qiyməti 30 ₼-dən başlayır. AZ / RU / EN '+b+'.');}
// Update document title with brand
document.title='BakuSites | '+b+' · '+t(copy[0]);
// TreeWalker for safe DOM updates - replace original brand with personalised brand
var re=new RegExp(o.replace(/[.*+?^${}()|[\]\\]/g,'\\\\$\\$'),'gi');
var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;
while(n=w.nextNode()){if(re.test(n.nodeValue)){re.lastIndex=0;n.nodeValue=n.nodeValue.replace(re,b);}re.lastIndex=0;}
// Update all brand-related image alt attributes
document.querySelectorAll('[data-alt]').forEach(function(el){var idx=parseInt(el.dataset.alt)||0;var photos=config?config.photos:{};if(photos[idx]){el.alt=photos[idx][1];}});
// Update WhatsApp links with encoded brand name
document.querySelectorAll('a[href*="wa.me"],a[href*="api.whatsapp.com"]').forEach(function(a){
  var h=a.getAttribute('href');re.lastIndex=0;
  a.setAttribute('href',h.replace(/(text=)([^&]*)/,function(m,p,t){return p+encodeURIComponent(decodeURIComponent(t).replace(re,b));}));
});
document.querySelectorAll('a[data-site]').forEach(function(a){
  var dt=a.dataset.title;re.lastIndex=0;
  a.dataset.title=a.dataset.title.replace(re,b);
});
}})();
"""

# Process agency-baku
agency_path = pathlib.Path('sites_workspace/agency-baku/index.html')
if agency_path.exists():
    raw = agency_path.read_bytes()
    text = raw.decode('utf-8', errors='replace')

    # Check if already enhanced
    if 'window.MESSAGE=' in text and 'window.WHATSAPP_PHONE=' in text and 'decodeURI' in text:
        print('agency-baku: Already enhanced')
    else:
        # Find the first script tag and store its content as __BRAND_ORIG
        # Insert __BRAND_ORIG storage right after <body> or at the beginning before other scripts
        scriptPattern = re.compile(r'(<script>)(.*?)(<\/script>)', re.DOTALL)
        match = scriptPattern.search(text)
        if match:
            original_script = match.group(2)
            # Insert __BRAND_ORIG tag before the enhanced script
            # First, let's find </body> and insert both __BRAND_ORIG and the enhanced script
            bodyEnd = text.find('</body>')
            if bodyEnd > 0:
                # Create the __BRAND_ORIG script tag with original content
                origTag = '<script>window.__BRAND_ORIG=' + repr(original_script).replace("'", '"') + ';<\\/script>'
                # Create enhanced script tag
                esc_script = enhanced_script.replace("<", "&lt;").replace(">", "&gt;")  # escape for insertion
                # Actually, let's just insert the raw script - we need to be careful
                # Let's find a good insertion point - after the first opening script or before </body>
                # Strategy: insert __BRAND_ORIG before </body>, then the enhanced script
                tag = '<script>window.__BRAND_ORIG=' + repr(original_script).replace("'", '"') + ';<\\/script>'
                enhancedFull = tag + '\n' + enhanced_script
                text = text[:bodyEnd] + enhancedFull + text[bodyEnd:]
                # Write back
                new_raw = text.encode('utf-8')
                agency_path.write_bytes(new_raw)
                print('agency-baku: Enhanced with brand script')
        else:
            # No script tag found, append before </body>
            bodyEnd = text.find('</body>')
            if bodyEnd > 0:
                tag = '<script>window.__BRAND_ORIG=' + repr(text[:100]).replace("'", '"') + ';<\\/script>'
                enhancedFull = tag + '\n' + enhanced_script
                text = text[:bodyEnd] + enhancedFull + text[bodyEnd:]
                new_raw = text.encode('utf-8')
                agency_path.write_bytes(new_raw)
                print('agency-baku: Enhanced with brand script (append)')

# Process portfolio-baku
portfolio_path = pathlib.Path('sites_workspace/portfolio-baku/index.html')
if portfolio_path.exists():
    raw = portfolio_path.read_bytes()
    text = raw.decode('utf-8', errors='replace')

    # Check if already enhanced
    if 'window.MESSAGE=' in text and 'window.WHATSAPP_PHONE=' in text and 'decodeURI' in text:
        print('portfolio-baku: Already enhanced')
    else:
        # Find </body> and insert both __BRAND_ORIG and the enhanced script
        bodyEnd = text.find('</body>')
        if bodyEnd > 0:
            # Get all script tags to preserve them
            scriptPattern = re.compile(r'(<script[^>]*>)(.*?)(<\\/script>)', re.DOTALL)
            scripts = list(scriptPattern.finditer(text))

            if scripts:
                # Get the last script content (or first, depending on structure)
                # Let's just capture what's before </body> as __BRAND_ORIG
                beforeBody = text[:bodyEnd]
                # Try to find script tags in the body
                lastScriptMatch = re.search(r'<script>(.*?)<\/script>', beforeBody, re.DOTALL)
                origContent = ''
                if lastScriptMatch:
                    origContent = lastScriptMatch.group(1)
                else:
                    # Use first 200 chars of body
                    origContent = beforeBody[:200]

                tag = '<script>window.__BRAND_ORIG=' + repr(origContent).replace("'", '"') + ';<\\/script>'
                enhancedFull = tag + '\n' + enhanced_script
                text = text[:bodyEnd] + enhancedFull + text[bodyEnd:]
                new_raw = text.encode('utf-8')
                portfolio_path.write_bytes(new_raw)
                print('portfolio-baku: Enhanced with brand script')
            else:
                tag = '<script>window.__BRAND_ORIG=' + repr(text[:100]).replace("'", '"') + ';<\\/script>'
                enhancedFull = tag + '\n' + enhanced_script
                text = text[:bodyEnd] + enhancedFull + text[bodyEnd:]
                new_raw = text.encode('utf-8')
                portfolio_path.write_bytes(new_raw)
                print('portfolio-baku: Enhanced with brand script (append)')

print('\nBrand script enhancement complete.')