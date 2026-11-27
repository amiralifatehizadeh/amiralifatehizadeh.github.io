"""Build synthetic works only in a temporary copy, never the actual site."""
from pathlib import Path
import tempfile, shutil, subprocess, json, sys, os
ROOT=Path(__file__).resolve().parents[1]
MARK='W02-TEST-ONLY'

def tiny_pdf():
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 72 72] /Resources << >> /Contents 4 0 R >>',b'<< /Length 0 >>\nstream\n\nendstream']
    out=b'%PDF-1.4\n'; offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(out));out+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
    xref=len(out);out+=b'xref\n0 5\n0000000000 65535 f \n'+b''.join(f'{n:010d} 00000 n \n'.encode() for n in offsets[1:]);return out+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()

def create(root,slug,kind,langs,draft=False):
    sub=Path('research') if kind=='preprint' else Path('library')/kind
    bundle=root/'content'/sub/slug;bundle.mkdir(parents=True)
    for lang in langs:
        d=dict(id=slug,title=f'{MARK} '+('گروه‌های آزمون' if lang=='fa' else 'Arithmetic topology'),description=MARK,abstract=MARK,authors=['Synthetic fixture'],subjects=['topology','نظریه اعداد'],work_type=kind,work_language='fa' if lang=='fa' else 'en',level='graduate',date='2024-01-01',version='0',publication_status='preprint' if kind=='preprint' else 'completed',translationKey=slug,draft=draft,math=True,pdf='fixture.pdf')
        if kind=='translations': d['translators']=['Synthetic fixture']
        body=r'Inline \(x^2=1\).'+'\n\n'+r'\[x+y=2\]'+'\n\n'+r'\[\begin{aligned}a&=b\\b&=c\end{aligned}\]'+'\n'
        if lang=='fa': body=body.replace('Inline ', 'فرمول درون‌خطی ')
        body+='\n'+r'\[\frac{1}{2}+\sqrt{2}\]'+'\n\n'+r'\[\sum_{n=1}^{N} n\]'+'\n\n'+r'\[\begin{pmatrix}1&2\\3&4\end{pmatrix}\]'+'\n\n'+r'\[\mathbb{Z}\subseteq\mathbb{Q}\]'+'\n'
        (bundle/f'index.{lang}.md').write_text(json.dumps(d,ensure_ascii=False)+'\n\n'+body,encoding='utf-8')
    (bundle/'fixture.pdf').write_bytes(tiny_pdf())

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='w02-fixtures-') as tmp:
        site=Path(tmp)/'site';shutil.copytree(ROOT,site,ignore=shutil.ignore_patterns('.git','public','resources','__pycache__','.hugo_build.lock','.venv'))
        create(site,'w02-fixture-paired','mathematical-notes',['en','fa'])
        create(site,'w02-fixture-fa','translations',['fa'])
        create(site,'w02-fixture-research','preprint',['en'])
        create(site,'w02-fixture-draft','teaching-materials',['en'],True)
        subprocess.run([sys.executable,'tests/validate_content.py'],cwd=site,check=True)
        subprocess.run(['hugo','--environment','production','--destination',str(site/'public'),'--cleanDestinationDir'],cwd=site,check=True)
        subprocess.run([sys.executable,'tests/check_output.py','public'],cwd=site,check=True)
        subprocess.run([sys.executable,'tests/release_checks.py','public','fixture'],cwd=site,check=True)

        if os.environ.get("W02_BROWSER")=="1":
            subprocess.run([sys.executable,"tests/browser_http.py","public","fixture"],cwd=site,check=True)
