from radar import *
d=json.loads(Path('examples/snapshot.json').read_text())
active=Q.copy()
Q.update(d["query"])
md,rows=report(d['tokens'],d['timestamp'])
Q.update(active)
assert md==Path('examples/report.md').read_text()
assert [r['symbol'] for r in rows[:7]]==list(REF)[2:]
assert sum(r['result']=='严格' for r in rows)==6
t=d['tokens'][0]
for key,limit in [('marketCap',200000/FX),('holders',3000),('holdersTop10Percent',50)]:
    assert classify(dict(t,**{key:limit}),d['timestamp'])['result']=='仅单链接'
    assert classify(dict(t,**{key:limit+1}),d['timestamp'])['result'].startswith('排除')
assert classify(dict(t,kycHolders='0'),d['timestamp'])['result'].startswith('排除')
print('OK')

from enrich import peak
unit=3600000
tok=dict(launchTime=unit,price='1')
bars=[[1,8,1,1,0,unit,1],[1,3,1,1,0,2*unit,1]]
assert peak(tok,bars,7200,unit)['ath']==8
assert peak(tok,bars,7200,unit)['athFull']
assert not peak(tok,bars[1:],7200,unit)['athFull']
assert not peak(tok,[],7200,unit)

from enrich import hour_volumes
h=hour_volumes(tok,[[0,0,0,0,250000,unit,0],[0,0,0,0,249999,unit*2,0],[0,0,0,0,999999,unit*3,0]],7200)
assert h['hourPeak']==249999 and h['hourLast'] is None and h['hourNow']==249999
def candle(i,amount):return [0,0,0,0,amount,i*unit,0]
seq=[candle(1,900000),candle(2,500000),candle(3,250000),candle(4,200000)]
assert hour_volumes(tok,seq,14400)['hourPeak']==500000
late=dict(launchTime=unit+1200000)
assert hour_volumes(late,seq[:2],10800)=={}
h=hour_volumes(late,seq,14400)
assert (h['hourPeak'],h['hourPeakAt'],h['hourLast'],h['hourNow'])==(250000,3*unit,250000,200000)
assert hour_volumes(tok,[],7200)=={}
for cny,ok in [(10019.99,False),(10020,True),(150000,True),(200000,True),(200000.01,False)]:
    assert (classify(dict(t,marketCap=cny/FX),d['timestamp'])['result']=='仅单链接')==ok
