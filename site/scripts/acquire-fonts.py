"""Developer-only: obtain official tagged assets and licenses; review manifest before committing.
Requires fonttools[woff], network. No runtime CDN. Never invoked by normal CI.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from urllib.parse import quote
from hashlib import sha256
import json, shutil
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[1]
SPECS=[('source-serif-4','Source Serif 4','adobe-fonts/source-serif','4.005R','WOFF2/VAR/SourceSerif4Variable-Roman.ttf.woff2','LICENSE.md'),('source-sans-3','Source Sans 3','adobe-fonts/source-sans','3.052R','WOFF2/VF/SourceSans3VF-Upright.ttf.woff2','LICENSE.md'),('vazirmatn','Vazirmatn','rastikerdar/vazirmatn','v33.003','fonts/webfonts/Vazirmatn[wght].woff2','OFL.txt')]
PINNED = {'Source Serif 4': ('940a76eda1388de39d38c8e7a79bf6ea058a387faee0a9f33c8d25c6ba05e1be', '75784a295293a8992f5a8d99210566e0064a012e6dab6731305e3787f15896c7'), 'Source Sans 3': ('5f16566f7a40d39b339ad26be151fa5a1ab1f0c2574c7a2e619765584a1acbd8', '89ad2c4f66dd29127527493e729c31e731f111cf10faf5774c3db9275ed0c22c'), 'Vazirmatn': ('4e3fa217d38fdafc1fea4414ceb58ca5e662cf0ab5fa735a8c8c20e8b42cad92', '17e355067c8284f47743a1ee3b1ef7ff684ff0601eda357f9353b10b3016ab31')}

def get(repo,tag,path):
    url='https://raw.githubusercontent.com/'+repo+'/'+tag+'/'+quote(path,safe='/')
    with urlopen(url,timeout=20) as r: data=r.read(8_000_001)
    assert 0<len(data)<=8_000_000,url
    return url,data
with TemporaryDirectory() as tmp:
    stage=Path(tmp); records=[]; css=[]
    for stem,family,repo,tag,path,licensepath in SPECS:
        url,data=get(repo,tag,path); lu,lic=get(repo,tag,licensepath)
        assert data[:4]==b'wOF2' and b'SIL OPEN FONT LICENSE' in lic.upper()
        assert (sha256(data).hexdigest(),sha256(lic).hexdigest()) == PINNED[family], ('font or license digest mismatch',family)
        font=stage/(stem+'.woff2');font.write_bytes(data);(stage/(stem+'-OFL.txt')).write_bytes(lic)
        with TTFont(font) as f:
            names={n.toUnicode() for n in f['name'].names if n.nameID in (1,16)}
            assert any(family.casefold() in n.casefold() for n in names) or (family == 'Source Sans 3' and 'SourceSans3VF' in names),names
            axis=next(a for a in f['fvar'].axes if a.axisTag=='wght');lo,hi=axis.minValue,axis.maxValue
            version=f['name'].getDebugName(5); assert version
        records.append(dict(family=family,tag=tag,version=version,font=font.name,license=stem+'-OFL.txt',source=url,license_source=lu,sha256=sha256(data).hexdigest(),license_sha256=sha256(lic).hexdigest(),weights=[lo,hi]))
        css.append(f"@font-face{{font-family:'{family}';src:url('../fonts/{font.name}') format('woff2');font-style:normal;font-weight:{lo:g} {hi:g};font-display:swap}}")
    (stage/'manifest.json').write_text(json.dumps(records,indent=2)+'\n')
    dest=ROOT/'static/fonts';dest.mkdir(exist_ok=True)
    for p in stage.iterdir(): shutil.copy2(p,dest/p.name)
    (ROOT/'static/css/fonts.css').write_text('\n'.join(css)+'\n')
print('Downloaded and recorded hashes; review official sources, licenses and rendering before approval.')
