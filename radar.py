"""Read-only BSC trending snapshots. Python 3.11+."""
import datetime as dt
import json, os, re, subprocess, time
from pathlib import Path

URL='https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/market/token/pulse/unified/rank/list/ai'
Q=json.loads(Path('strategy.json').read_text())
REF=json.loads(Path('reference.json').read_text())
FX=6.68

def fetch(query):
    rows={}
    for page in range(1,51):
        body=dict(query,page=page,size=100)
        raw=subprocess.check_output(['curl','-fsS','--max-time','25','--retry','2',
            '-A','binance-web3/3.0 (Skill)','-H','Content-Type: application/json',
            '-H','Accept-Encoding: identity','-d',json.dumps(body),URL])
        response=json.loads(raw)
        if response.get('code')!='000000':
            raise RuntimeError(response.get('message'))
        data=response['data']
        before=len(rows)
        for token in data['tokens']:
            addr=token['contractAddress'].lower()
            if not re.fullmatch('0x[a-f0-9]{40}',addr):
                raise ValueError(addr)
            rows[addr]=token
        if page*int(data['size'])>=int(data['total']):
            return list(rows.values())
        if len(rows)==before:
            raise RuntimeError('分页未前进')
    raise RuntimeError('分页超限')

def classify(t,now):
    age=(now-int(t['launchTime'])/1000)/60
    fields={'launchTime':age,'marketCap':t['marketCap'],'volume':t['volume24h'],
            'liquidity':t['liquidity'],'holders':t['holders'],
            'holdersTop10Percent':t['holdersTop10Percent'],'kycHolders':t['kycHolders']}
    reasons=[k for k,v in fields.items() if v is None or not
             Q.get(k+'Min',0)<=float(v)<=Q.get(k+'Max',float('inf'))]
    if t['chainId']!='56' or t['alphaInfo']:
        reasons.append('chain/Alpha')
    links={x['link'].strip().rstrip('/') for x in t['links'] or [] if x.get('link')}
    if not links:
        reasons.append('无链接')
    if not t.get('auditInfo'):
        reasons.append('无审计数据')
    return dict(symbol=t['symbol'],address=t['contractAddress'],age=int(age),
                cap=round(float(t['marketCap'])*FX),links=len(links),
                result='排除 '+','.join(reasons) if reasons else ('严格' if len(links)>1 else '仅单链接'))

def report(tokens,now):
    stamp=dt.datetime.fromtimestamp(now,dt.timezone(dt.timedelta(hours=8)))
    rows=sorted([classify(t,now) for t in tokens],key=lambda r:-r['cap'])
    valid=[r for r in rows if not r['result'].startswith('排除')]
    lines=[f'# BSC 热门 · 24h · {stamp:%F %T} 北京时间','',
           '截图仅含首屏，按名称比对。人民币按 6.68 折算。严格版按不同链接数 > 1 近似，含网站。','']
    for label,items in [('严格版',[r for r in valid if r['links']>1]),('币安至少一个链接版',valid)]:
        hits=[s for s in REF if any(r['symbol']==s for r in items)]
        lines.extend([f'**{label}** 共 {len(items)} 条，截图命中 {len(hits)}/{len(REF)}。未匹配 '+('、'.join(s for s in REF if s not in hits) or '无'),''])
    lines+=['|名称|截图市值 ¥|采集市值 ¥|币龄 min|链接|结果|合约|','|---|---:|---:|---:|---:|---|---|']
    for s,c in REF.items():
        if not any(r['symbol']==s for r in rows):
            reason='截图超上限' if c>Q['marketCapMax']*FX else '本轮未返回'
            lines.append(f'|{s}|{c}|—|—|—|{reason}|—|')
    for r in rows:
        name=re.sub(r'[^\w .+-]','_',r['symbol'])[:60]
        lines.append(f"|{name}|{REF.get(r['symbol'],'—')}|{r['cap']}|{r['age']}|{r['links']}|{r['result']}|[{r['address'][:8]}…](https://bscscan.com/token/{r['address']})|")
    return '\n'.join(lines)+'\n',rows

if __name__=='__main__':
    tokens=fetch(Q)
    now=time.time()
    md,rows=report(tokens,now)
    Path('report.md').write_text(md)
    Path('snapshot.json').write_text(json.dumps(dict(timestamp=now,query=Q,rows=rows,tokens=tokens),ensure_ascii=False))
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            f.write(md)
    print(md)
