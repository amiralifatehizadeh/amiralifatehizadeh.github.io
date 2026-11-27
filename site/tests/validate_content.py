"""Validate public work metadata and local PDF files before Hugo build (stdlib only)."""
from pathlib import Path
import json, re, datetime, sys
ROOT=Path(__file__).resolve().parents[1]
LIB={'mathematical-notes','teaching-materials','translations','expository-articles','history-of-mathematics'}
RES={'research-paper','preprint','research-project','thesis','presentation'}
LEVEL={'introductory','undergraduate','graduate','research','general'}
STATUS={'published','preprint','working-paper','notes','in-progress','completed'}
LANG={'en','fa','mul','other','unknown'}
errors=[]; ids={}
def check(ok,p,msg):
 if not ok: errors.append(f'{p.relative_to(ROOT)}: {msg}')
for p in sorted((ROOT/'content').rglob('*.md')):
 try: d, end=json.JSONDecoder().raw_decode(p.read_text(encoding='utf-8').lstrip())
 except Exception as e: errors.append(f'{p.relative_to(ROOT)}: JSON front matter required ({e})'); continue
 check(isinstance(d,dict),p,'front matter must be object')
 if not isinstance(d,dict): continue
 check(isinstance(d.get('title'),str) and bool(d['title'].strip()),p,'title required')
 if p.name.startswith('_index.'): continue
 if d.get('draft') is True: continue
 check(d.get('draft') is False,p,'published entries must explicitly set draft:false')
 check(p.name in {'index.en.md','index.fa.md'},p,'use a leaf bundle index.en.md or index.fa.md')
 for k in ['id','title','description','abstract','version','translationKey']:
  check(isinstance(d.get(k),str) and bool(d[k].strip()),p,f'{k} must be nonempty text')
 for k in ['authors','subjects']:
  check(isinstance(d.get(k),list) and bool(d[k]) and all(isinstance(s,str) and s.strip() for s in d[k]),p,f'{k} must be nonempty list of text')
 for k in ['translators','references']:
  if k in d: check(isinstance(d[k],list) and all(isinstance(s,str) and s.strip() for s in d[k]),p,f'{k} must be list of text')
 if 'citation' in d: check(isinstance(d['citation'],str) and bool(d['citation'].strip()),p,'citation must be text')
 kind=d.get('work_type'); check(kind in LIB|RES,p,'unknown work_type')
 rel=p.relative_to(ROOT/'content').parts
 check((kind in LIB and len(rel)==4 and rel[:2]==('library',kind)) or (kind in RES and len(rel)==3 and rel[0]=='research'),p,'wrong collection/path')
 check(bool(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',str(d.get('id','')))),p,'invalid id')
 check(d.get('id')==p.parent.name,p,'id must equal bundle directory slug')
 check(d.get('translationKey')==d.get('id'),p,'translationKey must equal id')
 lang=p.name.split('.')[-2]; key=(d.get('id'),lang)
 check(key not in ids,p,'duplicate id in interface language'); ids[key]=p
 check(d.get('level') in LEVEL,p,'invalid level');check(d.get('work_language') in LANG,p,'invalid work_language');check(d.get('publication_status') in STATUS,p,'invalid publication_status')
 check(kind!='translations' or bool(d.get('translators')),p,'translations need translators')
 check('math' not in d or isinstance(d['math'],bool),p,'math must be boolean')
 if kind in RES and 'date' not in d:
  y=d.get('publication_year');check(type(y) is int and 1<=y<=datetime.date.today().year,p,'research without an exact date needs a real publication_year')
 else:
  try:
   dt=datetime.date.fromisoformat(d['date']);check(dt<=datetime.date.today(),p,'future date not allowed')
   if 'publication_year' in d:check(d['publication_year']==dt.year,p,'publication year/date mismatch')
  except Exception: check(False,p,'date must be ISO YYYY-MM-DD')
 if 'pdf' in d:
  pdf=d['pdf']; valid=isinstance(pdf,str) and bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*\.pdf',pdf));check(valid,p,'pdf must be local filename ending .pdf')
  if valid:
   f=p.parent/pdf;check(f.is_file() and f.open('rb').read(5)==b'%PDF-',p,'PDF missing or invalid header')
for (id,lang),p in ids.items():
 other=ids.get((id,'fa' if lang=='en' else 'en'))
 if other: check(p.parent==other.parent,p,'translations of same ID must share bundle')
if errors: print('\n'.join(errors));sys.exit(1)
print(f'PASS: metadata validation; {len(ids)} public work page(s)')
