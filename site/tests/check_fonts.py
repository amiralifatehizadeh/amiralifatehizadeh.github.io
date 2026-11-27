from pathlib import Path
from hashlib import sha256
import json
root=Path(__file__).resolve().parents[1]; d=root/'static/fonts'
records=json.loads((d/'manifest.json').read_text())
assert len(records)==3 and {x['family'] for x in records}=={'Source Serif 4','Source Sans 3','Vazirmatn'}
assert (root/'static/css/fonts.css').is_file()
for r in records:
    for name,key in [('font','sha256'),('license','license_sha256')]:
        p=d/r[name];assert p.parent==d and sha256(p.read_bytes()).hexdigest()==r[key],p
    assert (d/r['font']).read_bytes()[:4]==b'wOF2'
    assert b'SIL OPEN FONT LICENSE' in (d/r['license']).read_bytes().upper()
print('PASS: local font and license hashes (not upstream authenticity certification)')
