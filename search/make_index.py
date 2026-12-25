# Builds the index of the site's own search (search/index.html):
# search/index.json, the text of every page, and search/pdf.json, the text of
# every PDF (by pdftotext, from poppler-utils). Run from the site's root after
# changing pages or PDFs:  python3 search/make_index.py
import html, json, os, re, subprocess
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class LangText(HTMLParser):
    """A page's text in one language: the other language's elements
    (data-l), scripts, styles, forms, and the header and button row of the
    site (#AutoNumber4, #AutoNumber8), or everything outside <main> when
    main_only, are skipped. The page's <h1> is kept apart as its title."""
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'param'}
    SKIP_CLASS = {'back', 'error', 'tools', 'hint', 'spinner'}

    def __init__(self, lang, main_only=False):
        super().__init__(convert_charrefs=True)
        self.lang, self.main_only = lang, main_only
        self.stack, self.out, self.h1 = [], [], []
        self.depth_main = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        a = dict(attrs)
        other = a.get('data-l') and a.get('data-l') != self.lang
        skip = ((self.stack and self.stack[-1][1]) or other
                or tag in ('script', 'style', 'head', 'select', 'form', 'title')
                or a.get('id') in ('AutoNumber4', 'AutoNumber8')
                or bool(set((a.get('class') or '').split()) & self.SKIP_CLASS))
        self.stack.append((tag, skip))
        if tag == 'main':
            self.depth_main += 1

    def handle_endtag(self, tag):
        if tag in self.VOID or not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            t, _ = self.stack.pop()
            if t == 'main':
                self.depth_main -= 1
            if t == tag:
                break

    def handle_data(self, d):
        if self.stack and self.stack[-1][1]:
            return
        if self.main_only and not self.depth_main:
            return
        self.out.append(d)
        if any(t == 'h1' for t, _ in self.stack):
            self.h1.append(d)

    def text(self):
        return ' '.join(' '.join(self.out).split())


def both(source, main_only=False):
    r = {}
    for lang in ('he', 'en'):
        p = LangText(lang, main_only)
        p.feed(source)
        p.close()
        r[lang] = (p.text(), ' '.join(' '.join(p.h1).split()))
    return r


def attr_title(s, lang):
    m = re.search(r'<html\b[^>]*\sdata-title-%s="([^"]*)"' % lang, s, re.I)
    return ' '.join(html.unescape(m.group(1)).split()) if m else None


pages = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(d for d in dn if not d.startswith('.') and d != 'search')
    for f in sorted(fn):
        if not f.lower().endswith(('.htm', '.html')):
            continue
        path = os.path.join(dp, f)
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        if rel == '8Other/1Math_Illustrations/3d_models/model.html':
            continue    # one entry per model is added below
        raw = open(path, 'rb').read()
        enc = 'utf-8' if re.search(rb'charset\s*=\s*["\']?utf-8', raw[:3000], re.I) else 'windows-1252'
        s = raw.decode(enc, 'replace')
        if re.search(r'http-equiv\s*=\s*["\']?refresh', s, re.I) or 'AutoNumber4' not in s:
            continue
        title = re.search(r'(?is)<title[^>]*>(.*?)</title>', s)
        title = ' '.join(html.unescape(title.group(1)).split()) if title else rel
        t = both(s)
        pages.append({'u': rel, 't': attr_title(s, 'he') or title, 'te': attr_title(s, 'en') or title,
                      'x': t['he'][0], 'xe': t['en'][0]})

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

MODELS_SITE = 'https://rami5743.github.io/3d_pub/'
MODELS_PAGE = '8Other/1Math_Illustrations/3d_models/model.html'


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode('utf-8')


models = []
try:
    gallery = fetch(MODELS_SITE)
    for name in sorted(set(re.findall(r'href="models/([a-z0-9-]+)/"', gallery))):
        t = both(fetch(MODELS_SITE + 'models/' + name + '/'), main_only=True)
        models.append({'u': MODELS_PAGE, 'q': '?m=' + name, 't': t['he'][1], 'te': t['en'][1],
                       'x': t['he'][0], 'xe': t['en'][0]})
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
