"""Add price history and public sources without changing the ranking filter."""
import json, math, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
K='https://dquery.sintral.io/u-kline/v1/k-line/candles'
N='https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/token/ai/narrative/query'
def get(url,**params):
    raw=subprocess.check_output(['curl','-fsS','--max-time','9','-A','binance-web3/3.0 (Skill)','-H','lang: zh-CN',url+'?'+urlencode(params)])
    return json.loads(raw)['data']

def peak(t,rows,now,step):
    start=int(t['launchTime'])//step
    end=int(now*1000)//step
    highs={int(r[5])//step:float(r[1]) for r in rows if start<=int(r[5])//step<=end and math.isfinite(float(r[1])) and float(r[1])>0}
    if not highs:return {}
    top=max(highs,key=highs.get)
    value=highs[top]
    if float(t['price'])>value:
        value=float(t['price'])
        top=end
    return dict(ath=value,athTime=top*step,athStep=step,athFull=len(highs)==end-start+1)

def hour_volumes(t,rows,now):
    step=3600000
    end=int(now*1000)//step
    # A whole candle qualifies only if it opens at least 60 minutes after launch.
    start=(int(t['launchTime'])+2*step-1)//step
    volumes={}
    for bar in rows:
        try:
            hour=int(bar[5])//step
            value=float(bar[4])
            if start<=hour<=end and math.isfinite(value) and value>=0:
                volumes[hour]=value
        except (TypeError,ValueError,IndexError):
            continue
    if not volumes:return {}
    top=max(volumes,key=volumes.get)
    return dict(hourPeak=volumes[top],hourPeakAt=top*step,
                hourLast=volumes.get(end-1),hourNow=volumes.get(end))

def enrich(t,now,old):
    a=t['contractAddress']
    for interval,step in [('1h',3600000),('1d',86400000)]:
        try:
            bars=get(K,interval=interval,limit=100,platform='bsc',address=a)
            if interval=='1h':t.update(hour_volumes(t,bars,now))
            p=peak(t,bars,now,step)
            if p.get('athFull') or p.get('ath',0)>t.get('ath',0):t.update(p)
            if t.get('athFull'):break
        except Exception as e:print('history',a,type(e).__name__)
    t['narrative']=old.get('narrative')
    if not t['narrative']:
        try:
            text=get(N,chainId='56',contractAddress=a)['text']
            t['narrative']=(text.get('cn') or text.get('en') or '')[:800]
        except Exception as e:print('summary',a,type(e).__name__)
    print(t['symbol'],t.get('ath'),t.get('athFull'),bool(t['narrative']),flush=True)

if __name__=='__main__':
    path=Path('snapshot.json')
    d=json.loads(path.read_text())
    d['excludeLaunchMinutes']=60
    prev=Path('previous.json')
    old={t['contractAddress']:t for t in json.loads(prev.read_text())['tokens']} if prev.exists() else {}
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda t:enrich(t,d['timestamp'],old.get(t['contractAddress'],{})),d['tokens']))
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(d,ensure_ascii=False))
    tmp.replace(path)
