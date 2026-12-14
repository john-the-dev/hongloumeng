from pathlib import Path
import csv,statistics,sys
def read(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
key=read(sys.argv[1]);answers=read(sys.argv[2])
assert len(key)==len(answers)==10
def index(t):return {(r['卷号'],r['题']):r for r in t}
truth=index(key);data=index(answers)
assert len(truth)==10 and data.keys()==truth.keys(),'卷号或题号不匹配'
for a in answers:
    assert a['判断原或续'] in ('原','续') and a['认出情节是或否'] in ('是','否')
    assert all(1<=int(a[k])<=5 for k in ('确信度1至5','文学性1至5'))
    assert a['判断依据'].strip()
for tag in ['全部','未认出']:
    for group in ['原','续']:
        v=[a for k,a in data.items() if truth[k]['来源']==group and (tag=='全部' or a['认出情节是或否']=='否')]
        if not v:print(tag,group,'无样本');continue
        print(tag,group,'猜对',sum(a['判断原或续']==group for a in v),'/',len(v),'文学性均值',round(statistics.mean(int(a['文学性1至5']) for a in v),2))
