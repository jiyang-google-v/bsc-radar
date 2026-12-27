from radar import *
d=json.loads(Path('examples/snapshot.json').read_text())
md,rows=report(d['tokens'],d['timestamp'])
assert md==Path('examples/report.md').read_text()
assert [r['symbol'] for r in rows[:7]]==list(REF)[2:]
assert sum(r['result']=='严格' for r in rows)==6
t=d['tokens'][0]
for key,limit in [('marketCap',15000),('holders',3000),('holdersTop10Percent',50)]:
    assert classify(dict(t,**{key:limit}),d['timestamp'])['result']=='仅单链接'
    assert classify(dict(t,**{key:limit+1}),d['timestamp'])['result'].startswith('排除')
assert classify(dict(t,kycHolders='0'),d['timestamp'])['result'].startswith('排除')
print('OK')
