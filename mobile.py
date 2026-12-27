import json,re
from pathlib import Path
from datetime import datetime,timezone,timedelta
frames=json.loads(Path('latest.json').read_text())
d=frames[-1]
def active(f):
    passed={t["contractAddress"].lower() for t in f["tokens"] if (t.get("hourPeak") or 0)>=250000}
    return {r['address'].lower():r for r in f['rows'] if r['address'].lower() in passed and r['result'] in ('严格','仅单链接')}
rows=active(d)
prior=active(frames[-2]) if len(frames)>1 else None
tokens={t['contractAddress'].lower():t for t in d['tokens']}
def pct(x):
    return '—' if x in (None,'') else f'{float(x):+.1f}%'
def amount(x):
    if x is None:return '—'
    v=float(x)*6.68
    return f'{v/10000:.2f}万' if abs(v)>=10000 else f'{v:,.0f}'
def net(t):
    if t.get('volume5mBuy') not in ('',None) and t.get('volume5mSell') not in ('',None):
        return float(t['volume5mBuy'])-float(t['volume5mSell'])
stamp=datetime.fromtimestamp(d['timestamp'],timezone(timedelta(hours=8)))
out=['# BSC Radar · 热门榜','[打开交互网页](https://jiyang-google-v.github.io/bsc-radar/) · 历史单小时成交额 ≥ 25 万美元（剔除与发币首 60 分钟重叠的小时线）','',f'**{stamp:%m月%d日 %H:%M:%S}** 北京时间 · 手动刷新查看新一轮','',
     f"入榜 **{len(rows)}**　严格 **{sum(r['links']>1 for r in rows.values())}**　新增 **{len(rows.keys()-prior.keys()) if prior is not None else '—'}**",'',
     '⭐ 严格版　🆕 较上轮新增　金额为人民币','',
     '|代币|市值|5分涨跌|5分净买入|','|:--|--:|--:|--:|']
details=[]
for a,r in sorted(rows.items(),key=lambda p:-p[1]['cap']):
    assert re.fullmatch('0x[a-f0-9]{40}',a)
    t=tokens[a]
    symbol=re.sub(r'[^\w .+-]','_',t['symbol'])[:24] or a[:8]
    tag=('⭐' if r['links']>1 else '')+('🆕' if prior is not None and a not in prior else '')
    out.append(f"|{tag}[{symbol}](https://dexscreener.com/bsc/{a})|{amount(t['marketCap'])}|{pct(t['percentChange5m'])}|{amount(net(t))}|")
    details.extend([f"<details><summary>{symbol} · 24h {pct(t['percentChange24h'])} · {r['age']//60}小时</summary>",'',
        f"流动性 **{amount(t['liquidity'])}** · 24h 成交 **{amount(t['volume24h'])}**",'',
        f"持币地址 **{int(t['holders'])}** · 前十持仓 **{float(t['holdersTop10Percent']):.1f}%** · 链接 **{r['links']}**",'',
        f"[核对合约 {a[:8]}…{a[-6:]}](https://bscscan.com/token/{a})",'','</details>',''])
out+=['','## 持仓与流动性','点击名称看 K 线，展开下方条目核对合约。','',*details,
      '严格版按至少两个不同链接近似，含网站。净买入为买卖成交额之差，美元按 6.68 折算。数据可能延迟，请核对时间。']
Path('mobile.md').write_text('\n'.join(out)+'\n')
