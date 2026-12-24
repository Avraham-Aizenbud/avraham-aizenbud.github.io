# Builds the index of the site's own search (search/index.html):
# search/index.json, the text of every page, and search/pdf.json, the text of
# every PDF (by pdftotext, from poppler-utils). Run from the site's root after
# changing pages or PDFs:  python3 search/make_index.py
import html, json, os, re, subprocess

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

pdfs = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(d for d in dn if not d.startswith('.') and d != 'search')
    for f in sorted(fn):
        if not f.lower().endswith('.pdf'):
            continue
        path = os.path.join(dp, f)
        try:
            out = subprocess.run(['pdftotext', '-q', '-enc', 'UTF-8', path, '-'],
                                 capture_output=True, timeout=300).stdout
        except subprocess.TimeoutExpired:
            out = b''
        text = ' '.join(out.decode('utf-8', 'replace').split())
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        title = ' '.join(text.split()[:12]) or rel
        pdfs.append({'u': rel, 't': title, 'x': text})

for name, data in (('index.json', pages), ('pdf.json', pdfs)):
    out = os.path.join(ROOT, 'search', name)
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
    print(name, len(data), 'files,', os.path.getsize(out), 'bytes')
