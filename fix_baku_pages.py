from pathlib import Path
import os, re, html
phone = os.environ.get("WA_PHONE", "").strip()
value = html.escape(phone, quote=True) if phone else "{{WA_PHONE}}"
anchor = re.compile(r"""<a\b(?:[^>"']|"[^"]*"|'[^']*')*>""", re.I)
href = re.compile(r"""\bhref\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
attrs = re.compile(r"""\s+(?:target|rel)(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?(?=\s|/?>)""", re.I)
def fix(m):
    tag = m.group(0)
    h = href.search(tag)
    if not h: return tag
    url = html.unescape(next(v for v in h.groups() if v is not None)).strip()
    if not re.match(r"^(?:https?://)?(?:www\.)?wa\.me(?:/|\?|$)", url, re.I): return tag
    closed = tag.endswith("/>")
    base = attrs.sub("", tag[:-2] if closed else tag[:-1]).rstrip()
    return base + ' target="_blank" rel="noopener noreferrer"' + (" />" if closed else ">")
for p in sorted(Path("sites_workspace").glob("*baku/index.html")):
    raw = p.read_bytes()
    if not raw.strip(): continue
    s = raw.decode("utf-8")
    t = s.replace("994501234567", value).replace("\u2014", "-")
    if phone: t = t.replace("{{WA_PHONE}}", value)
    t = anchor.sub(fix, t)
    if p.parent.name == "niche-perfume-baku" and not re.search(r"""<meta\b[^>]*\b(?:property|name)\s*=\s*["']og:title["']""", t, re.I):
        title = re.search(r"<title\b[^>]*>(.*?)</title\s*>", t, re.I | re.S)
        head = re.search(r"</head\s*>", t, re.I)
        if title and head:
            content = html.escape(html.unescape(re.sub(r"<[^>]*>", "", title.group(1))).strip(), quote=True)
            t = t[:head.start()] + f'<meta property="og:title" content="{content}">\n' + t[head.start():]
        else: print("BLOCKER: missing title/head:", p)
    if t != s:
        p.write_bytes(t.encode("utf-8"))
        print(p)
print("WA_PHONE unset: marker retained" if not phone else "WA_PHONE set")
