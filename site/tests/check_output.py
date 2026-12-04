"""Validate Hugo production output or explicitly identified preview."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import sys, json
root=Path(sys.argv[1] if len(sys.argv)>1 else 'public').resolve()
class HTML(HTMLParser):
 def __init__(self): super().__init__();self.tags=[];self.ids=set();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.tags.append((tag,a));
  if 'id' in a:self.ids.add(a['id'])
  for k in ['href','src']:
   if k in a:self.links.append(a[k])
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
errors=[]; docs={}
for p in root.rglob('*.html'):
 parser=HTML();parser.feed(p.read_text(encoding='utf-8'));docs[p]=parser
for lang in ['en','fa']:
 prefix=root if lang=='en' else root/'fa'
 for path in ['', 'research','library','cv','about','search']+['library/'+x for x in ['mathematical-notes','teaching-materials','translations','expository-articles','history-of-mathematics']]:
  p=prefix/path/'index.html'
  if p not in docs:errors.append(f'missing {p.relative_to(root)}');continue
  tags=docs[p].tags; html=next((a for t,a in tags if t=='html'),{}); 
  if html.get('lang')!=lang or html.get('dir')!=('rtl' if lang=='fa' else 'ltr'):errors.append(f'wrong lang/dir {p}')
  if len([1 for t,a in tags if t=='h1'])!=1:errors.append(f'wrong h1 count {p}')
  if not any(t=='link' and a.get('rel')=='canonical' for t,a in tags):errors.append(f'no canonical {p}')
  if not any(t=='link' and a.get('hreflang')==('fa' if lang=='en' else 'en') for t,a in tags):errors.append(f'no counterpart hreflang {p}')
for p,parser in docs.items():
 for link in parser.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  if not u.path:
   if u.fragment and unquote(u.fragment) not in parser.ids:errors.append(f'{p}: broken fragment {link}')
   continue
  path=unquote(u.path,encoding='utf-8',errors='strict')
  target=(root/path.lstrip('/') if path.startswith('/') else p.parent/path).resolve()
  if not target.is_relative_to(root):errors.append(f'{p.relative_to(root)}: target outside output {link}');continue
  if target.is_dir():target=target/'index.html'
  if not target.is_file():errors.append(f'{p.relative_to(root)}: missing target {link}')
 for t,a in parser.tags:
  if 'data-index' in a:
   try:
    records=json.loads(a['data-index']);cards={x['data-work'] for _,x in parser.tags if 'data-work' in x};assert {x['url'] for x in records}==cards
   except Exception as e:errors.append(f'{p}: broken archive index/card consistency {e}')
for file in ['404.html','robots.txt','sitemap.xml']:
 if not (root/file).is_file():errors.append(f'missing {file}')
if any('W01-TEST-ONLY' in p.read_text(encoding='utf-8') for p in docs):errors.append('test fixture leaked')
if errors:print('\n'.join(errors));sys.exit(1)
print(f'PASS: {len(docs)} HTML files; required routes, lang/dir, h1, hreflang, canonical, internal links, archive index and fixture exclusion')
