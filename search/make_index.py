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
        if rel == '8Other/1Math_Illustrations/3d_models/model.html':
            continue    # one entry per model is added below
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

# The 3D models: their pages here (3d_models/model.html?m=<name>) show each
# model's page of the 3D models site, so their text is read from there.
import urllib.request
from html.parser import HTMLParser

MODELS_SITE = 'https://rami5743.github.io/3d_pub/'
MODELS_PAGE = '8Other/1Math_Illustrations/3d_models/model.html'

class EnglishText(HTMLParser):
    """The text of a page's <main>, in English: the Hebrew parts are skipped."""
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.out, self.title, self.in_main, self.in_h1 = [], [], '', False, False
    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        a = dict(attrs)
        # the Hebrew text, and the viewer's buttons and messages
        chrome = set((a.get('class') or '').split()) & {'back', 'error', 'tools', 'hint', 'spinner'}
        skip = (self.stack and self.stack[-1][1]) or a.get('data-l') == 'he' or tag in ('script', 'style') or bool(chrome)
        self.stack.append((tag, skip))
        if tag == 'main':
            self.in_main = True
        if tag == 'h1':
            self.in_h1 = True
    def handle_endtag(self, tag):
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break
        if tag == 'main':
            self.in_main = False
        if tag == 'h1':
            self.in_h1 = False
    def handle_data(self, d):
        if self.in_main and not (self.stack and self.stack[-1][1]):
            self.out.append(d)
            if self.in_h1:
                self.title += d

def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode('utf-8')

models = []
try:
    gallery = fetch(MODELS_SITE)
    for name in sorted(set(re.findall(r'href="models/([a-z0-9-]+)/"', gallery))):
        t = EnglishText()
        t.feed(fetch(MODELS_SITE + 'models/' + name + '/'))
        models.append({'u': MODELS_PAGE, 'q': '?m=' + name, 't': ' '.join(t.title.split()),
                       'x': ' '.join(' '.join(t.out).split())})
except OSError as e:
    # offline: keep the models' entries of the previous index
    print('models site not reached (' + str(e) + '); keeping the previous entries')
    try:
        models = [p for p in json.load(open(os.path.join(ROOT, 'search', 'index.json'), encoding='utf-8')) if p.get('q')]
    except (OSError, ValueError):
        models = []
pages += models

for name, data in (('index.json', pages), ('pdf.json', pdfs)):
    out = os.path.join(ROOT, 'search', name)
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
    print(name, len(data), 'files,', os.path.getsize(out), 'bytes')
