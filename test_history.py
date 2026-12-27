from history import ingest,calculate
s={}
a='0x'+'1'*40
def add(tm,vol):
    d=dict(timestamp=tm,excludeLaunchMinutes=60,query={},tokens=[dict(contractAddress=a,hourPeak=vol,marketCap='100',price='2',symbol='test')],rows=[dict(address=a,result='严格')])
    ingest(s,d)
add(1,250000)
add(1,250000)
add(2,None)
r=s['groups']['v4']['records'][a]
assert r['unknown'] and r['active']
add(3,10)
add(4,300000)
assert r['first']==1 and r['vol']==250000 and r['events']==[[1,True],[3,False],[4,True]]
bars=[[0,0,0,p,0,(t-900)*1000] for t,p in [(0,200),(900,10),(1800,5),(4500,3),(173700,1)]]
calculate(r,4500,bars)
assert r['returns']=={'1':50} and r['gain']==400 and r['draw']==-70
calculate(r,173700,bars)
assert r['returns']['48']==-50 and r['draw']==-70
print('History OK')
