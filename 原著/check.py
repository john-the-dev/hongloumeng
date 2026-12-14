"""Offline checks on the tracked artifacts, from the repository root."""
import csv, re, hashlib
from pathlib import Path
def table(p):
    with open(p,encoding='utf8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
v=table('原著/版本.tsv')
assert len(v)==160 and {(r['类'],int(r['回'])) for r in v}=={(k,i) for k in ('正文','评本') for i in range(1,81)}
t=table('研究/批语定位.tsv')
assert len(t)==4052 and sum(bool(r['检索词']) for r in t)==202
ids={(int(r['回']),int(r['序'])) for r in t}
for a,b in re.findall(r'(?<![\d.])(\d{1,2})\.(\d{1,3})',Path('研究/证据.md').read_text()):
    assert (int(a),int(b)) in ids,(a,b)
freq=table('研究/人名与用语.tsv')
assert len(freq)==80 and sum(int(r['汉字']) for r in freq)==494756
assert hashlib.sha256(Path('正文/081.md').read_bytes()).hexdigest()=='e1e2a738dd84e2c01f3b1d3881f6320c5282131c6d2887c423733a28b0f68b21'
assert list(map(int,re.findall(r'^\|(\d+)\|',Path('创作设计/结构推演.md').read_text(),re.M)))==list(range(81,121))
for p in Path('.').rglob('*.md'):
    if '.cache' in p.parts:continue
    for ref in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if not ref.startswith(('http:','https:','#')): assert (p.parent/ref).is_file(),(p,ref)
print('Verified source manifest, note IDs, counts, chapter digest, outline and internal links.')
