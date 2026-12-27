"""Export only fields used by the read-only dashboard."""
from pathlib import Path
import json
keys='hourPeak hourPeakAt hourLast hourNow ath athTime athStep athFull narrative links chainId contractAddress symbol price marketCap liquidity volume24h count24h holders holdersTop10Percent kycHolders percentChange5m percentChange1h percentChange24h volume5m volume1h volume5mBuy volume5mSell'.split()
frames=[]
for f in ('previous.json','snapshot.json'):
    if not Path(f).exists():continue
    d=json.loads(Path(f).read_text())
    if f=='previous.json' and d.get('excludeLaunchMinutes')!=60:continue
    clean=[]
    for t in d['tokens']:
        row={k:t.get(k) for k in keys}
        if f=='snapshot.json':
            try:
                points=json.loads(t['chart24h'])['p']
                row['chart24h']=json.dumps({'p':{k:v for k,v in points.items() if v}})
            except (ValueError,TypeError,KeyError):pass
        clean.append(row)
    d['tokens']=clean
    frames.append(d)
Path('latest.json').write_text(json.dumps(frames,ensure_ascii=False,separators=(',',':')))
