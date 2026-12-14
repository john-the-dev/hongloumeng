from pathlib import Path
import statistics,sys,re
base=Path(sys.argv[1] if len(sys.argv)>1 else '.cache')/'text'
ts=[(base/f'正文{i:03}.txt').read_text() for i in range(1,81)]
ts.append(Path('正文/081.md').read_text().split('\n',1)[1])
counts=[len(re.findall('[一-龥]',s)) for s in ts]
table=['| 词 | 原著回中位 | 末十回中位 | 冻结稿 | 原著低于它的回数 |','|---|---:|---:|---:|---:|']
for word in '笑道 忙道 只见 因问 一面 这会子 打发 姑娘 说道 原来 谁知 了不得 奶奶 冷笑 只管 主意'.split():
    x=[s.count(word)*10000/n for s,n in zip(ts,counts)]
    table.append(f'| {word} | {statistics.median(x[:-1]):.1f} | {statistics.median(x[-11:-1]):.1f} | {x[-1]:.1f} | {sum(a<x[-1] for a in x[:-1])} |')
Path('研究/用语对照.md').write_text(f'''# 冻结稿与前八十回的逐回对照

各回分别按每万汉字计，再取中位数。原著抽取文本最长 {max(counts[:-1])} 字，稿件去标题 {counts[-1]} 字。这里用 U+4E00 至 U+9FA5 近似，不含标点。引语和叙述未分开，不能解释为作者身份检验。

'''+ '\n'.join(table)+'\n')
