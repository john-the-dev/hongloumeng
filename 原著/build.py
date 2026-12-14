"""Rebuild from local HTML or download pinned revisions. Run from repository root."""
from pathlib import Path
import argparse, hashlib, re, csv, statistics, collections, subprocess, time
from bs4 import BeautifulSoup
from opencc import OpenCC
P=Path
cc=OpenCC('t2s')
def write(path,fields,rows):
    with open(path,'w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,delimiter='\t',lineterminator='\n');out.writerow(fields.split());out.writerows(rows)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def num(n):
    d='零一二三四五六七八九'
    return (d[n] if n<10 else (d[n//10] if n>=20 else '')+'十'+(d[n%10] if n%10 else ''))
def title(b,n):return f'紅樓夢/第{n:03}回' if b=='正文' else '脂硯齋重評石頭記/第'+num(n)+'回'
def extract(page,b):
    m=BeautifulSoup(page,'html.parser').select_one('.mw-parser-output')
    for t in m.select('table,style,script,sup,.references,.noprint'):t.decompose()
    if b=='正文':
        a=[p.get_text().strip() for p in m.select('p')]
        return cc.convert('\n'.join(x for x in a if x and not re.search('下一回|上一回|公有领域|Public domain',x)))
    return '\n'.join(re.findall('【([^【】]+)】',m.get_text(strip=True).replace('\n','')))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--cache',default='.cache');ap.add_argument('--fetch',action='store_true')
    args=ap.parse_args()
    index=P('原著/版本.tsv')
    pins={(r['类'],int(r['回'])):r for r in csv.DictReader(index.open(),delimiter='\t')} if index.exists() else {}
    root=P(args.cache);out=root/'text';out.mkdir(exist_ok=True,parents=True)
    meta=[];names='宝玉 黛玉 宝钗 香菱 迎春 探春 惜春 元春 湘云 李纨 凤姐 平儿 袭人 晴雯 麝月 茜雪 红玉 小红 绣桔 司棋 赵姨娘 贾环 贾母 贾政 贾赦 贾琏 王夫人 邢夫人 鸳鸯 薛蟠 刘姥姥 贾芸 贾雨村 妙玉 金桂 宝蟾 紫鹃 岫烟 贾兰 贾珍 尤氏 巧姐 莲花儿 甄士隐 英莲'.split()
    devices='笑道 冷笑 忙道 因问 一面 只见 谁知 不想 原来 且说 话说 不提 说道 如何 不肯 罢了 只管 竟是 打发 使唤 主意 规矩 依我 了不得 这会子'.split()
    data=[];ping=[];labels=collections.Counter()
    for b,folder in [('正文','shu'),('评本','ping')]:
        for n in range(1,81):
            f=root/folder/f'{n:03}';pin=pins.get((b,n))
            if not f.exists() and args.fetch:
                f.parent.mkdir(exist_ok=True,parents=True)
                url=pin['链接'] if pin else 'https://zh.wikisource.org/wiki/'+title(b,n)
                time.sleep(1)
                subprocess.run(['curl','-fsSL','--retry','2','--max-time','45',url,'-o',str(f)],check=True)
            page=f.read_text();rev=re.search(r'"wgRevisionId":(\d+)',page)[1]
            assert title(b,n) in page and (not pin or rev==pin['版号']),(b,n,rev)
            s=extract(page,b)
            if pin and sha(s)!=pin['摘要']:raise ValueError(f'{b}{n} digest mismatch')
            (out/f'{b}{n:03}.txt').write_text(s)
            url='https://zh.wikisource.org/w/index.php?oldid='+rev
            meta.append([b,n,rev,len(s),sha(s),url])
            if b=='评本':
                for j,line in enumerate(s.splitlines(),1):
                    label=line.split('：',1)[0]
                    if len(label)>14 or '：' not in line:label='未分'
                    labels[label]+=1
                    keywords=re.findall('獄神廟|獄廟|射圃|情榜|懸崖|後卅|後三十|後數十|後半部|後文|迷失|佚稿|有始有終|供奉|奉養|巧姐|還淚|敗落|敗後|甄寶玉|伏線|伏脈|伏下|伏後|下部|後部|末回|結局|散場|收緣|麒麟|若蘭|淚盡|寒冬|白首|埋伏|照應|千里',line)
                    ping.append([n,j,label,len(line),','.join(dict.fromkeys(keywords)),sha(line)[:12]])
                continue
            han=len(re.findall('[一-龥]',s));assert han>3000
            data.append([n,han,len(s.splitlines()),*[s.count(x) for x in names+devices]])
    write(index,'类 回 版号 字符 摘要 链接',meta)
    write('研究/人名与用语.tsv','回 汉字 段 '+' '.join(names+devices),data)
    write('研究/批语定位.tsv','回 序 转录标识 字符 检索词 指纹',ping)
    print('批语候选',len(ping),'有检索词',sum(bool(r[4]) for r in ping),'空回',[m[1] for m in meta if m[3]==0])
    for group in [data,data[-10:]]:
        print(len(group),sum(r[1] for r in group),statistics.median(r[1] for r in group))
        print('每万字',[(d,round(sum(r[3+len(names)+i] for r in group)*10000/sum(r[1] for r in group),1)) for i,d in enumerate(devices)])
