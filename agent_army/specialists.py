"""Checks for the Baku perfume showcase. run is read-only, fix is explicit."""
import time
import io
import json
import re
import subprocess
import sys
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'sites_workspace/niche-perfume-baku'
HTML, JS = SITE / 'index.html', SITE / 'app.js'
LIVE = 'https://ferid-agazade.github.io/niche-perfume-baku/'
REPO = 'Ferid-Agazade/Ember-bloom-cooffee'
CRM = ROOT / 'business_system/crm_tracker.html'
LINK = '<p id="perfume-showcase"><a href="' + LIVE + '" target="_blank" rel="noopener noreferrer">Émeraude Privé Baku · WhatsApp</a></p>'


def read(p):
    return p.read_text(encoding='utf-8-sig')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def command(*args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, timeout=180,
                          check=True, text=True, encoding='utf8', errors='replace').stdout.strip()


def router(fix):
    import requests
    env = json.loads((Path.home()/'.claude/settings.json').read_bytes().decode('utf8'))['env']
    token = env['ANTHROPIC_AUTH_TOKEN']
    require(re.fullmatch(r'freellmapi-[!-~]+', token), 'invalid ASCII key')
    require(env['ANTHROPIC_BASE_URL'] == 'http://127.0.0.1:8089', 'wrong proxy')
    model = env['ANTHROPIC_MODEL']
    headers = {'Authorization': 'Bearer '+token, 'anthropic-version': '2023-06-01'}
    with requests.Session() as session:
        session.trust_env = False
        r = session.post('http://127.0.0.1:8089/v1/messages', headers=headers,
                         json=dict(model=model, max_tokens=256, messages=[dict(role='user', content='Reply OK')]),
                         timeout=40, allow_redirects=False)
    require(r.status_code == 200 and r.json().get('content'), 'HTTP '+str(r.status_code))
    return model+' HTTP 200'


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def html5(fix):
    s = read(HTML)
    tags = Tags(s).tags
    ids = [a['id'] for _, a in tags if 'id' in a]
    require(len(ids) == len(set(ids)), 'duplicate id')
    require(re.match(r'\s*<!doctype html>', s, re.I), 'doctype')
    for tag in ['html','head','title','body','h1']:
        require(sum(t == tag for t, _ in tags) == 1, tag)
    require(any(a.get('charset','').lower() == 'utf-8' for _,a in tags), 'charset')
    require(all('alt' in a for t,a in tags if t=='img'), 'missing alt')
    return f'{len(tags)} tags'


def assets(fix):
    from PIL import Image
    files = sorted((SITE/'assets').glob('perfume-*.png'))
    require(len(files) >= 6, 'missing renders')
    saved = 0
    for file in files:
        with Image.open(file) as img:
            img.load()
            if fix and not img.is_animated:
                out = io.BytesIO()
                img.save(out, format='PNG', optimize=True, icc_profile=img.info.get('icc_profile'))
                if len(out.getvalue()) < file.stat().st_size and Image.open(out).convert('RGBA').tobytes() == img.convert('RGBA').tobytes():
                    saved += file.stat().st_size - len(out.getvalue())
                    file.write_bytes(out.getvalue())
    return f'{len(files)} PNG, saved {saved} bytes'


def whatsapp(fix):
    s, j = read(HTML), read(JS)
    if fix:
        s = re.sub(r'https?://wa\.me/?(?:994500000000)?(?=["?])', 'https://wa.me/', s)
        s = s.replace('https://wa.me/"', 'https://wa.me/?text=Salam"')
        j = j.replace("const WA = '994500000000';", "const WA = '';")
        def secure(m):
            a = re.sub(r'\srel="[^"]*"', '', m[0])
            return a[:-1]+' rel="noopener noreferrer">'
        s, j = [re.sub(r'<a\b[^>]*(?:wa\.me|wa\(i\))[^>]*>', secure, x) for x in (s,j)]
    links = [a for t,a in Tags(s).tags if t=='a' and 'wa.me' in a.get('href','')]
    require(links and '994500000000' not in s+j, 'missing link or placeholder')
    for a in links:
        require(re.fullmatch(r'https://wa\.me/(?:[1-9]\d{7,14})?(?:\?text=.+)?',a['href'])
                and a['href'] != 'https://wa.me/', 'invalid destination')
        require({'noopener','noreferrer'} <= set(a.get('rel','').split()), 'unsafe rel')
    require('https://wa.me/' in j and 'noopener noreferrer' in j and 'encodeURIComponent' in j, 'product orders')
    if fix:
        for p,x in [(HTML,s),(JS,j)]:
            if read(p)!=x:
                p.write_text(x, encoding='utf8')
    return 'recipient picker' if "const WA = ''" in j else 'number configured'


def copy_edit(fix):
    pattern = r'(?i)\b(as you can see, |it is important to note that |как известно, |стоит отметить, что )| — '
    def clean(m):
        return ', ' if m[0]==' — ' else ''
    s = read(HTML)
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)', s, flags=re.S|re.I)
    for i in range(0,len(parts),2):
        parts[i] = re.sub(pattern,clean,parts[i])
    edited = ''.join(parts)
    if fix and edited != s:
        HTML.write_text(edited,encoding='utf8')
    require(fix or edited==s,'review HTML copy')
    require(not re.search(pattern,read(JS)), 'review translated copy')
    return 'HTML and translations'


def security(fix):
    text = read(HTML)+read(JS)
    require(not re.search(r'(?i)javascript:|document\.write\(|\beval\(|freellmapi-[a-z0-9]{12,}|ghp_\w{20,}',text),'review unsafe code or credentials')
    for t,a in Tags(text).tags:
        if t=='a' and a.get('target')=='_blank':
            require('noopener' in a.get('rel','').split(),'unprotected window')
    return 'static checks only'


def seo(fix):
    s = read(HTML)
    require(re.search(r'<title>[^<]+</title>',s,re.I) and '<html lang=' in s,'title or language')
    desc = next((a.get('content','') for t,a in Tags(s).tags if a.get('name')=='description'),'')
    require(re.search('Baku|Баку|Bakı',desc,re.I) and 'AZN' in desc,'local description')
    return 'Baku / AZN'


def visual(fix):
    from playwright.sync_api import sync_playwright
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread
    from functools import partial
    from PIL import Image, ImageChops, ImageStat
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*args):
            pass
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(SITE))) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        try:
            try:
                browser = pw.chromium.launch()
            except Exception:
                browser = pw.chromium.launch(channel='msedge')
            results = []
            for width in (375,430,1440):
                page = browser.new_page(viewport=dict(width=width,height=850))
                page.route('**/*',lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1:') else r.abort())
                errors = []
                page.on('pageerror',lambda e: errors.append(e))
                page.goto(f'http://127.0.0.1:{server.server_port}/')
                page.wait_for_selector('a.ord',state='attached',timeout=5000)
                require(not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'layout or JS at {width}')
                require(page.locator('a.ord').evaluate_all("""as => as.length >= 6 && as.every(a=>a.hostname==='wa.me' && a.relList.contains('noreferrer') && a.relList.contains('noopener'))"""),'order links')
                page.add_style_tag(content='canvas{visibility:hidden!important}')
                def frame():
                    return Image.open(io.BytesIO(page.screenshot(animations='disabled'))).convert('RGB')
                diff = ImageChops.difference(frame(),frame())
                rms = max(ImageStat.Stat(diff).rms)
                require(rms < 10, 'unstable frame')
                results.append(f'{width}px RMS {rms:.1f}')
                page.close()
            browser.close()
            return ', '.join(results)
        finally:
            server.shutdown()


def deploy(fix):
    import requests
    script = ROOT/'scripts/deploy_site.py'
    if fix:
        args = ['--links-only'] if '--links-only' in read(script) else []
        command(sys.executable,str(script),SITE.name,*args)
    r = requests.get(LIVE,headers={'Cache-Control':'no-cache'},params={'v': time.time_ns()},timeout=25)
    require(r.status_code==200 and 'wa.me/' in r.text and '994500000000' not in r.text,'check live Pages')
    script_response = requests.get(LIVE+'app.js',params={'v':time.time_ns()},timeout=25)
    require(script_response.ok and '994500000000' not in script_response.text and 'noopener noreferrer' in script_response.text,'check live orders')
    return LIVE


def git_sync(fix):
    origin = command('git','remote','get-url','origin').removesuffix('.git')
    require(origin in ('https://github.com/'+REPO,'git@github.com:'+REPO),'origin mismatch')
    require(command('git','branch','--show-current')=='main','expected main')
    if fix:
        command('git','fetch','origin','main')
        command('git','merge','--ff-only','FETCH_HEAD')
        command('git','push','origin','main')
    head = command('git','rev-parse','HEAD')
    try:
        remote = command('git','ls-remote','origin','refs/heads/main').split()[0]
    except subprocess.CalledProcessError:
        raise ValueError('origin inaccessible via Git CLI')
    require(remote==head,'main differs')
    return head[:10]


def telegram(fix):
    import ast
    for p in [ROOT/'bot/webhook_server.py', ROOT/'scripts/notify_telegram.py']:
        ast.parse(read(p))
    if fix:
        command(sys.executable,'scripts/notify_telegram.py','--text','Baku showcase '+LIVE)
    return 'webhook and notification adapter parsed'


def crm(fix):
    s = read(CRM)
    if fix and LIVE not in s:
        require(s.count('</body>')==1,'invalid CRM')
        s = s.replace('</body>',LINK+'\n</body>')
        CRM.write_text(s,encoding='utf8')
    require(LIVE in s,'missing showcase link')
    return 'showcase linked'


AGENTS = (router, html5, assets, whatsapp, copy_edit, security, seo, visual, deploy, git_sync, telegram, crm)
