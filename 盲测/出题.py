"""Produce anonymous matched samples and a separate local key. Never commit the key."""
import random,sys,re,hashlib,csv
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '.cache')
rng=random.SystemRandom()
def norm(s):
    return s.translate(str.maketrans('「」『』著裏','“”‘’着里')).replace('””','”').strip()
def blocks(s):
    # Whole paragraphs only. Glue adjacent short paragraphs, drop obvious joining formulas.
    a=[norm(x) for x in s.splitlines() if x.strip()]
    for j in range(len(a)):
        t=''
        for v in a[j:j+7]:
            t+=v
            if len(t)>320:break
            if len(t)<175 or not t.endswith(('。','！','？','”')):continue
            if t.count('“')!=t.count('”') or t.count('“')<2 or re.search(r'话说|且说|下回|上回|第.十.回|靳妈|靳奶奶|画帖|莲花儿|竹马|老人家这两只耳朵|^#|^>|奶奶想|绣桔|孙家|绣橘',t):continue
            if t.startswith('”') or '””' in t:continue
            yield j,t
            break
def metric(s):
    return (len(s),s.count('“'),sum(len(t) for t in re.findall('“([^”]+)”',s))/len(s))
def dist(a,b):
    return abs(a[0]-b[0])/45+abs(a[1]-b[1])/3+abs(a[2]-b[2])*4
candidate=Path(sys.argv[2] if len(sys.argv)>2 else '正文/081.md')
a=list(blocks(candidate.read_text()))
rng.shuffle(a); allold=[]
for i in range(1,81):
    for j,t in blocks((root/'text'/f'正文{i:03}.txt').read_text()):
        allold.append((metric(t),i,j,t))
rng.shuffle(allold);samples=[];used=set();seen=set()
for j,t in a:
    if any(abs(j-v)<6 for v in used):continue
    v=metric(t)
    m,i,k,other=min((x for x in allold if x[1] not in seen),key=lambda x:dist(x[0],v))
    if dist(m,v)>1.4:continue
    used.add(j);seen.add(i)
    samples.extend([('续',81,j,t),('原',i,k,other)])
    if len(used)==5:break
assert len(used)==5,'Not enough disjoint matches'
rng.shuffle(samples)
slug=hashlib.sha256(''.join(x[3] for x in samples).encode()).hexdigest()[:10]
dest=root/'blind'/slug;dest.mkdir(parents=True,exist_ok=False)
with (dest/'答案.tsv').open('w') as key,(dest/'答卷.tsv').open('w') as form,(dest/'试卷.md').open('w') as page:
    ans=csv.writer(key,delimiter='\t');reply=csv.writer(form,delimiter='\t')
    ans.writerow(['卷号','题','来源','回','起段','字符数'])
    reply.writerow(['卷号','题','判断原或续','确信度1至5','文学性1至5','认出情节是或否','判断依据'])
    page.write(f'# 无署名阅读 · {slug}\n\n每段先评文学性，再猜原或续，记下决定判断的字句。若认出了情节，请另作标记。\n')
    for q,(src,i,j,t) in enumerate(samples,1):
        ans.writerow([slug,q,src,i,j+1,len(t)]);reply.writerow([slug,q,'','','','',''])
        page.write(f'\n## {q:02}\n\n{t}\n')
print(dest)
