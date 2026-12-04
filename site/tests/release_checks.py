"""Check actual Hugo output, including reciprocal SEO and synthetic work coverage."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1]).resolve(); mode=sys.argv[2]; host='amiralifatehizadeh.github.io'
class Doc(HTMLParser):
    def __init__(self,p):
        super().__init__(); self.tags=[]; self.feed(p.read_text(encoding='utf-8'))
    def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
    def handle_startendtag(self,t,a):self.handle_starttag(t,a)
    def select(self,t,**attrs):return [a for k,a in self.tags if k==t and all(a.get(x)==v for x,v in attrs.items())]

def resolve(url,frompath=None):
    u=urlsplit(url); assert not u.netloc or (u.scheme=='https' and u.netloc==host),url
    p=root/unquote(u.path).lstrip('/') if u.path.startswith('/') else ((frompath or root/'index.html').parent/unquote(u.path))
    if p.is_dir():p=p/'index.html'
    assert p.resolve().is_relative_to(root),url
    return p

docs={p:Doc(p) for p in root.rglob('*.html')}; canonical={}
assert not (root/'vendor'/'mathjax').exists() and not (root/'vendor'/'mathjax-newcm-font').exists()
assert not (root/'js'/'math-config.js').exists()
for p,d in docs.items():
    assert not any('mathjax' in a.get('src','').lower() for a in d.select('script')),p
    assert not d.select('merror'),p
# Google Search Console serves a plain-text verification resource with an HTML suffix.
# Validate the exact known file separately; only it is exempt from page SEO checks.
verification = root / 'google3962aecb3fd028b8.html'
verification_source = Path(__file__).resolve().parents[1] / 'static' / verification.name
verification_expected = b'google-site-verification: google3962aecb3fd028b8.html'
if verification_source.exists() or verification.exists():
    assert verification.is_file(), ('missing Google verification output', verification)
    assert verification.read_bytes() == verification_expected, ('invalid Google verification content', verification)
    if verification_source.exists():
        assert verification_source.read_bytes() == verification_expected, ('invalid Google verification source', verification_source)
for p,d in docs.items():
    if p == verification:
        continue
    if p.name=='404.html' or d.select('meta',name='robots') and 'noindex' in d.select('meta',name='robots')[0].get('content',''):continue
    if d.select('meta',**{'http-equiv':'refresh'}):continue
    cs=d.select('link',rel='canonical');assert len(cs)==1,(p,cs)
    u=cs[0]['href'];assert u.startswith('https://'+host+'/') and resolve(u)==p,(p,u)
    assert u not in canonical,(p,u);canonical[u]=p
for u,p in canonical.items():
    d=docs[p];lang=d.select('html')[0]['lang']
    for a in d.select('link',rel='alternate'):
        if 'hreflang' not in a:continue
        v=a['href'];assert v in canonical,(p,v)
        other=docs[canonical[v]]
        if a['hreflang']=='x-default':assert other.select('html')[0]['lang']=='en';continue
        assert a['hreflang']==other.select('html')[0]['lang'],(p,a)
        assert any(b.get('href')==u and b.get('hreflang')==lang for b in other.select('link',rel='alternate')),(u,v)
locations=set()
for p in root.rglob('sitemap.xml'):
    tree=ET.parse(p)
    for e in tree.iter():
        if e.tag.split('}')[-1]=='loc':
            u=e.text;assert u and u.startswith('https://'+host+'/') and resolve(u).is_file(),u;locations.add(u)
for u in canonical:assert u in locations,('missing from sitemap',u)
assert (root/'robots.txt').exists()
if mode=='production':
    for p in root.rglob('*'):
        if p.is_file():assert 'w02-fixture' not in str(p.relative_to(root)) and b'W02-TEST-ONLY' not in p.read_bytes(),p
else:
    assert not any('w02-fixture-draft' in str(p) for p in root.rglob('*'))
    for lang in ('','fa/'):
        p=root/lang/'library/mathematical-notes/w02-fixture-paired/index.html';assert p in docs,p
        pdf=docs[p].select('a',type='application/pdf');assert pdf and resolve(pdf[0]['href'],p).read_bytes().startswith(b'%PDF-'),p
        doc=docs[p]
        assert len(doc.select('math'))>=7,p
        assert doc.select('mfrac') and doc.select('msqrt') and doc.select('mtable'),p
        assert not doc.select('merror'),p
        text=p.read_text(encoding='utf-8')
        assert 'x^2=1' in text and r'\begin{aligned}' in text,p
        archive=docs[root/lang/'library/index.html']; records=json.loads(next(a['data-index'] for t,a in archive.tags if 'data-index' in a));assert len([r for r in records if 'w02-fixture-paired' in r['url']])==1;assert any('w02-fixture-fa' in r['url'] for r in records)
        search=docs[root/lang/'search/index.html']; records=json.loads(next(a['data-index'] for t,a in search.tags if 'data-index' in a))
        assert len([r for r in records if 'w02-fixture-paired' in r['url']])==1
        assert any('w02-fixture-fa' in r['url'] for r in records) and any('w02-fixture-research' in r['url'] for r in records)
        assert not any('w02-fixture-draft' in r['url'] for r in records)
    assert (root/'research/w02-fixture-research/index.html').is_file()
print(f'PASS: {mode}: canonical, reciprocal hreflang, sitemap destinations, fixture/PDF isolation checks')
