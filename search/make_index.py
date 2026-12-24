# Builds search/index.json, the text of every page of the site, for the
# site's own search (search/index.html). Run from the site's root after
# changing pages:  python3 search/make_index.py
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pages = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(d for d in dn if not d.startswith('.') and d != 'search')
    for f in sorted(fn):
        if not f.lower().endswith(('.htm', '.html')):
            continue
        path = os.path.join(dp, f)
        raw = open(path, 'rb').read()
        enc = 'utf-8' if re.search(rb'charset\s*=\s*["\']?utf-8', raw[:3000], re.I) else 'windows-1252'
        s = raw.decode(enc, 'replace')
        if re.search(r'http-equiv\s*=\s*["\']?refresh', s, re.I):
            continue
        title = re.search(r'(?is)<title[^>]*>(.*?)</title>', s)
        title = ' '.join(html.unescape(title.group(1)).split()) if title else ''
        body = re.sub(r'(?is)<(script|style|head)\b.*?</\1>|<!--.*?-->', ' ', s)
        body = re.sub(r'(?is)<(select|form)\b.*?</\1>', ' ', body)
        text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', body)).split())
        # the header and the row of buttons repeat on every page
        text = re.sub(r'^.*?Home Research My Group CV Publications Talks Teaching Service Other Links\s*', '', text)
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        pages.append({'u': rel, 't': title or rel, 'x': text})
out = os.path.join(ROOT, 'search', 'index.json')
with open(out, 'w', encoding='utf-8') as fh:
    json.dump(pages, fh, ensure_ascii=False, separators=(',', ':'))
print(len(pages), 'pages,', os.path.getsize(out), 'bytes')
