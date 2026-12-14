"""Deterministic rolling-origin forecasts. No LLM calls. Python 3.10+."""
from pathlib import Path
import re,sys,statistics
from collections import Counter
base=Path(sys.argv[1] if len(sys.argv)>1 else '.cache')/'text'
def get(i):return (base/f'正文{i:03}.txt').read_text()
def han(t):return len(re.findall('[一-龥]',t))
def top(a):return sorted(a,key=lambda k:(-a[k],k))[:5]
def pairs(t):return Counter(re.findall(r'(?=([一-龥]{2}))',t))
def predict(past):
    # Induce names from reporting clauses in training material. No future roster.
    names=Counter(re.findall(r'([一-龥]{2})(?:(?:冷笑|忙笑|笑|忙|又|便|也|因|问|说道)?道)[：:]', '\n'.join(past)))
    names=[k for k,v in names.items() if v>=8 and not any(c in k for c in '了着著说忙笑问见因又也便都一人听只的这来回那他') ]
    def counts(text):return {k:text.count(k) for k in names}
    return names,top(counts(''.join(past))),top(counts(''.join(past[-3:]))),round(statistics.median([han(x) for x in past[-10:]])),pairs(past[-1][-250:])
def score(n,end):
    names,a,b,l,tail=predict([get(i) for i in range(1,n+1)])
    future=[get(i) for i in range(n+1,end+1)]
    text=''.join(future);c=top({k:text.count(k) for k in names})
    hits=lambda v:len(set(v)&set(c))
    shared=pairs(future[0][:250])&tail
    actual=round(statistics.mean(map(han,future)))
    return [str(n+1) if end==n+1 else f'{n+1}–{end}', '、'.join(a), '、'.join(b),'、'.join(c),hits(a),hits(b),l,actual,abs(l-actual),sum(shared.values())]
rows=[score(*r) for r in [(30,31),(45,46),(60,61),(70,72),(75,80)]]
def table(rows):return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)
control=[score(i,i+1) for i in range(15,80)]
ctrl=lambda j:statistics.mean(r[j] for r in control)
out=f"""# 五组按回截断的回测

在每个截点先运行 predict，再读目标文本。多回实验一次预测整段，中途不更新。两种办法都只从已读部分抽取在“某某笑道”等格式中重复出现的双字串，统计全段或最近三回出现次数，预测下一段前五。候选抽取有漏误，例如“人”字过滤会漏袭人，三字称谓常截掉首字。结果是字串命中数，不等于情节预测。并列按字序取前五。

| 目标 | 全史 | 近三回 | 实际前五（同词表） | 全史中 | 近三中 | 预测字数 | 实际均长 | 绝对误差 | 接缝重合 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
{table(rows)}

另把第16至80回逐回滚动一遍，65次中全史平均命中 {ctrl(4):.2f}/5，近三回 {ctrl(5):.2f}/5。以前十回汉字数中位数估下一回，平均绝对误差 {ctrl(8):.0f} 字。接缝重合为前回末250字符与下回首250字符共有的连续双汉字次数，重复取两侧较小计数；65次均值 {ctrl(9):.1f}。接得紧不代表主体沿用原班人马。

这是可复算的基线。实验设计者见过答案，算法未读取未来正文来拟合参数，未对模型记忆作任何隔离。五次文学试写另列，不能拿这些命中数给文学水平评分。
"""
Path('回测实验/结果.md').write_text(out)
print(out)
