import re, sys, html, json, os
SITE='https://avraham-aizenbud.github.io'
HOME='https://www.wisdom.weizmann.ac.il/~aizenr/'
tex=open(sys.argv[1],encoding='utf-8').read()
idx=open(sys.argv[2],encoding='utf-8').read()
out=sys.argv[3]
TITLE_HE='אברהם איזנבוד - קורות חיים'
TITLE_EN='Avraham Aizenbud - CV'
body=tex[tex.index('\\begin{document}')+len('\\begin{document}'):tex.index('\\end{document}')]
notes=[]
def arg(s,i):
    # s[i]=='{' ; return (content, index after closing brace)
    assert s[i]=='{',s[i:i+40]
    d=0
    for j in range(i,len(s)):
        if s[j]=='{': d+=1
        elif s[j]=='}':
            d-=1
            if d==0: return s[i+1:j], j+1
    raise ValueError(s[i:i+80])
MATH={'$p$':'<i>p</i>','$F$':'<i>F</i>','$(GL(n+1,F),GL(n,F))$':'(<i>GL</i>(<i>n</i>+1,<i>F</i>),&nbsp;<i>GL</i>(<i>n</i>,<i>F</i>))'}
def tgt(u):
    return '' if (u.startswith(SITE) or u.startswith(HOME) or u.startswith('mailto:')) else ' target="_blank"'
def url(u):
    u=u.replace('\\site',SITE).replace('\\home',HOME).replace('\\%','%').replace('\\#','#')
    return html.escape(u,quote=True)
def conv(s):
    r=[];i=0
    while i<len(s):
        c=s[i]
        if c=='$':
            j=s.index('$',i+1); m=s[i:j+1]; r.append(MATH[m]); i=j+1; continue
        if s.startswith('``',i): r.append('&ldquo;'); i+=2; continue
        if s.startswith("''",i): r.append('&rdquo;'); i+=2; continue
        if s.startswith('---',i): r.append('&mdash;'); i+=3; continue
        if s.startswith('--',i): r.append('&ndash;'); i+=2; continue
        if c=='~': r.append('&nbsp;'); i+=1; continue
        if c=='{':
            a,i=arg(s,i); r.append(conv(a)); continue
        if c=='\\':
            m=re.match(r'\\([a-zA-Z]+)\s*',s[i:])
            if not m:
                nx=s[i+1]
                if nx in '&%#_$': r.append(html.escape(nx)); i+=2; continue
                if nx=="'": a,i=arg(s,i+2) if s[i+2]=='{' else (s[i+2],i+3); r.append({'e':'é','a':'á'}[a]); continue
                if nx=='\\':
                    r.append('<br>'); i+=2
                    if i<len(s) and s[i]=='[': i=s.index(']',i)+1
                    continue
                if nx==' ': r.append(' '); i+=2; continue
                raise ValueError(s[i:i+30])
            cmd=m.group(1); j=i+m.end()
            if cmd=='href':
                u,j=arg(s,j); t,j=arg(s,j); U=url(u); r.append('<a href="%s"%s>%s</a>'%(U,tgt(html.unescape(U)),conv(t))); i=j; continue
            if cmd=='talk':
                f,j=arg(s,j); t,j=arg(s,j); r.append('<a href="%s">%s</a>'%(url(SITE+'/5Talks/'+f),conv(t))); i=j; continue
            if cmd=='url':
                u,j=arg(s,j); U=url(u); r.append('<a href="%s"%s>%s</a>'%(U,tgt(html.unescape(U)),U)); i=j; continue
            if cmd=='footnote':
                t,j=arg(s,j); notes.append(conv(t)); n=len(notes); r.append('<sup><a href="#fn%d" id="fr%d">%d</a></sup>'%(n,n,n)); i=j; continue
            if cmd=='H':
                a,j=arg(s,j); r.append({'o':'ő'}[a]); i=j; continue
            if cmd=='textasciitilde': r.append('~'); i=j; continue
            if cmd in ('newline',): r.append('<br>'); i=j; continue
            if cmd=='mbox': a,j=arg(s,j); r.append(conv(a)); i=j; continue
            if cmd=='parbox':
                if s[j]=='[': j=s.index(']',j)+1
                w,j=arg(s,j); a,j=arg(s,j); r.append(conv(a)); i=j; continue
            if cmd in ('small','LARGE','bfseries','normalfont','par','medskip','nopagebreak'): i=j; continue
            raise ValueError(cmd)
        r.append(html.escape(c,quote=False)); i+=1
    return ''.join(r)
# header block
hb=body[body.index('\\begin{center}')+len('\\begin{center}'):body.index('\\end{center}')]
hb=hb.replace('{\\LARGE\\bfseries Avraham Aizenbud -- CV}\\\\[3pt]','')
head_html=conv(hb.strip()).replace('\n',' ')
# sections
secs=[]
for m in re.finditer(r'\\cvsection\{',body):
    title,k=arg(body,m.end()-1)
    b=body.index('\\begin{cvlist}',k)+len('\\begin{cvlist}'); e=body.index('\\end{cvlist}',b)
    items=[]
    for it in re.split(r'\n?\\item',body[b:e])[1:]:
        it=it.strip()
        if it.startswith('['):
            # label in brackets, may contain {...}
            d=0
            for q,ch in enumerate(it):
                if ch=='{': d+=1
                elif ch=='}': d-=1
                elif ch==']' and d==0: break
            lab=it[1:q]; txt=it[q+1:].strip()
        else: lab='';txt=it
        if lab.startswith('{') and lab.endswith('}'): lab=lab[1:-1]
        items.append((conv(lab).replace('<br>',' '),conv(txt)))
    secs.append((conv(title),items))
# Hebrew: cv_he.json, beside cv.tex, maps each English unit (normalized by key())
# to its Hebrew. In the Hebrew, <aN>...</aN> is the N-th link of the English
# unit with the Hebrew text, and <aN/> is that link as it is; attributes written
# on the placeholder (translate="no", dir="ltr") are added to the link.
HE_PATH=os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'cv_he.json')
HE=json.load(open(HE_PATH,encoding='utf-8'))
used=set()
FN=re.compile(r'<sup><a href="#fn\d+" id="fr\d+">\d+</a></sup>')
LINK=re.compile(r'<a\s[^>]*>.*?</a>',re.S)
def key(en):
    k=re.sub(r'<a\s[^>]*>','<a>',FN.sub('',en))
    return re.sub(r'\s+',' ',html.unescape(k).replace('\xa0',' ')).strip()
def expand(he,links,k):
    def opening(n,attrs):
        if not 1<=n<=len(links): raise ValueError('link %d out of range in Hebrew of %r'%(n,k))
        return re.match(r'<a\s[^>]*?(?=>)',links[n-1]).group(0)+(attrs or '')+'>'
    def whole(m):
        n=int(m.group(1)); a=links[n-1] if 1<=n<=len(links) else ''
        return opening(n,m.group(2))+a[a.index('>')+1:]
    out=re.sub(r'<a(\d+)((?:\s+[a-z-]+="[^"]*")*)\s*/>',whole,he)
    out=re.sub(r'<a(\d+)((?:\s+[a-z-]+="[^"]*")*)>',lambda m:opening(int(m.group(1)),m.group(2)),out)
    out=re.sub(r'</a\d+>','</a>',out)
    for n in range(1,len(links)+1):
        if not re.search(r'<a%d[\s/>]'%n,he): print('warning: the Hebrew of %r leaves out link %d'%(k,n),file=sys.stderr)
    return out
def twin(en):
    """The unit in both languages; text with no Latin letters is written once."""
    marks=''.join(FN.findall(en)); body=FN.sub('',en)
    # a footnote mark stays outside the two versions, so it must end the unit
    if marks and not en.endswith(marks): raise ValueError('footnote inside a sentence: %s'%en)
    if not re.search('[A-Za-z]',re.sub(r'<[^>]*>|&[a-z]+;','',body)): return en
    k=key(body)
    if k not in HE:
        print('warning: no Hebrew in cv_he.json for: %s'%k,file=sys.stderr)
        return body+marks
    used.add(k)
    he=expand(HE[k],LINK.findall(body),k)
    return '<span data-l="he">%s</span><span data-l="en" lang="en-US">%s</span>%s'%(he,body,marks)
rows=[]
for t,items in secs:
    rows.append('<h2>%s</h2>\n<div class="cvlist">'%twin(t))
    for l,x in items:
        rows.append('<div class="lab">%s</div><div class="txt">%s</div>'%(twin(l),twin(x)))
    rows.append('</div>')
fn=''.join('<p id="fn%d"><sup><a href="#fr%d">%d</a></sup> %s</p>'%(n+1,n+1,n+1,twin(t)) for n,t in enumerate(notes))
h1=twin('Avraham Aizenbud &ndash; CV')
addr=twin(head_html)
for k in HE:
    if k not in used: print('warning: cv_he.json has an entry the CV does not use: %s'%k,file=sys.stderr)
# site header: everything from <body> to the yellow content table
start=idx.index('<body>')+len('<body>'); end=idx.index('<table bgcolor = #fffaaa')
nav=idx[start:end]
# the language machinery of the site's pages, as 3CV/index.html links it
htag=re.search(r'<html\b[^>]*>',idx).group(0)
htag=re.sub(r'\s+data-title-[a-z]+="[^"]*"','',htag)[:-1]+' data-title-he="%s" data-title-en="%s">'%(TITLE_HE,TITLE_EN)
langlinks=''.join(re.findall(r'<link rel="stylesheet" href="[^"]*lang\.css">|<script src="[^"]*lang\.js"></script>',idx))
CSS='''
.cv{max-width:850px;margin:0 auto;padding:24px 28px 40px;font-family:"Times New Roman",Times,serif;font-size:16px;line-height:1.35;color:#000}
.cv h1{text-align:center;font-size:30px;margin:6px 0 4px}
.cv .addr{text-align:center;font-size:14.5px;margin-bottom:6px}
.cv h2{font-size:17px;font-weight:bold;margin:20px 0 6px}
.cv .cvlist{display:grid;grid-template-columns:7.4em 1fr;column-gap:.6em;row-gap:2px}
.cv a{color:#1a3d99;text-decoration:none}
.cv a:hover{text-decoration:underline}
.cv .notes{border-top:1px solid #999;margin-top:28px;padding-top:6px;font-size:14px}
.cv .notes p{margin:2px 0}
.cv a[href^="http"][dir="ltr"]{overflow-wrap:anywhere}
.cv .tel{white-space:nowrap}
@media (max-width:600px){.cv .cvlist{grid-template-columns:1fr}.cv .lab{font-weight:bold;margin-top:6px}.cv{padding:16px 10px 30px}}
'''
page='''<!DOCTYPE html>
%s<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="icon" href="../WIZ.JPG"><title>%s</title>%s<style>%s</style></head><body>%s
<table bgcolor="#fffaaa" width="100%%" frame="below"><tr><td>
<div class="cv">
<h1>%s</h1>
<div class="addr">%s</div>
%s
<div class="notes">%s</div>
</div>
</td></tr></table>
</body></html>
'''%(htag,TITLE_EN,langlinks,CSS,nav,h1,addr,'\n'.join(rows),fn)
open(out,'w',encoding='utf-8').write(page)
print('sections',len(secs),'items',sum(len(i) for _,i in secs),'notes',len(notes))
