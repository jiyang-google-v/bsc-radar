"""Incremental, versioned first-entry ledger. All timestamps in seconds."""
import json,math,re,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from enrich import get,K,N

STEP=900
WINDOW=48*3600
def positive(x):
    try:return float(x)>0 and math.isfinite(float(x))
    except (TypeError,ValueError):return False

def ingest(state,d):
    now=d['timestamp']
    if now<=state.get('asof',0):return
    tokens={t['contractAddress'].lower():t for t in d['tokens']}
    version='v4' if d.get('excludeLaunchMinutes')==60 else 'v3' if d['query']['marketCapMax']>15000 else 'v2' if any('hourPeak' in t for t in tokens.values()) else 'v1'
    state.update(asof=now,version=version)
    group=state.setdefault('groups',{}).setdefault(version,dict(start=now,count=0,records={}))
    group.update(count=group['count']+1,end=now)
    records=group['records']
    seen=set()
    for row in d['rows']:
        a=row['address'].lower()
        if not re.fullmatch('0x[a-f0-9]{40}',a) or row['result'] not in ('严格','仅单链接'):continue
        t=tokens[a]
        if version!='v1':
            if t.get('hourPeak') is None:
                if a in records:records[a]['unknown']=True
                seen.add(a)
                continue
            if float(t['hourPeak'])<250000:continue
        seen.add(a)
        if a not in records:
            records[a]=dict(a=a,symbol=t['symbol'],first=now,price=float(t['price']) if positive(t['price']) else None,
                cap=t['marketCap'],vol=t.get('hourPeak'),strict=row['result']=='严格',events=[],points=[])
        r=records[a]
        if not r.get('active'):r['events'].append([now,True])
        r.update(active=True,unknown=False,last=now)
        for k in ('links','narrative'):
            if t.get(k):r[k]=t[k]
    for a,r in records.items():
        if a not in seen and r['active']:
            r.update(active=False,unknown=False)
            r['events'].append([now,False])

def calculate(r,now,bars):
    first=r['first']
    stop=(int(first)//STEP+1)*STEP+WINDOW
    prices=dict(r['points'])
    for b in bars:
        close=int(b[5])//1000+STEP
        if first<close<=min(stop,now) and positive(b[3]):
            prices[close]=float(b[3])
    r['points']=sorted(prices.items())
    r['returns']={}
    if not r['price'] or not prices:return
    base=top=r['price']
    dd=0
    for tm,p in r['points']:
        if tm>first+WINDOW:break
        top=max(p,top)
        dd=min(dd,p/top-1)
    r.update(gain=100*(top/base-1),draw=100*dd)
    for h in (1,6,24,48):
        target=math.ceil((first+h*3600)/STEP)*STEP
        if target in prices:r['returns'][str(h)]=100*(prices[target]/base-1)

def refresh(item,now):
    a,records=item
    need=[r for r in records if now-r['first']<WINDOW+86400 or not r.get('attempted')]
    if not need:return
    for key in ('links','narrative'):
        value=next((r[key] for r in records if r.get(key)),None)
        if not value and not all(r.get('metaTried') for r in records):
            try:
                if key=='links':
                    value=get('https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/dex/market/token/meta/info/ai',chainId='56',contractAddress=a)['links']
                else:
                    text=get(N,chainId='56',contractAddress=a)['text']
                    value=(text.get('cn') or text.get('en') or '')[:800]
            except Exception:pass
        for r in records:
            if value and not r.get(key):r[key]=value
    for r in records:r['metaTried']=True
    bars=[]
    try:
        until=min(now,math.ceil(max(r['first'] for r in need)/STEP)*STEP+WINDOW)
        bars=get(K,interval='15min',limit=500,platform='bsc',address=a,to=int(until*1000))
        if not isinstance(bars,list):raise ValueError()
        for r in need:
            calculate(r,now,bars)
            r['attempted']=True
    except Exception as e:print('History unavailable',a,type(e).__name__)

def git(*args):
    return subprocess.check_output(['git',*args])

def main():
    path=Path('history.json')
    state=json.loads(path.read_text()) if path.exists() else {}
    if not state:
        for rev in git('rev-list','--reverse',sys.argv[1]).decode().split():
            for frame in json.loads(git('show',rev+':latest.json')):ingest(state,frame)
    for frame in json.loads(Path('latest.json').read_text()):ingest(state,frame)
    byaddr={}
    for g in state['groups'].values():
        for a,r in g['records'].items():byaddr.setdefault(a,[]).append(r)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda item:refresh(item,state['asof']),byaddr.items()))
    print('History snapshots / unique entries',[(k,g['count'],len(g['records'])) for k,g in state['groups'].items()])
    path.write_text(json.dumps(state,ensure_ascii=False,separators=(',',':'),allow_nan=False))

if __name__=='__main__':main()
