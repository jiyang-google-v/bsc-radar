from ledger_page import attach
from pathlib import Path
import json
template=Path('dashboard.html').read_text()
data=Path('latest.json').read_text().replace('<','\\u003c')
js="""
let manual=false
async function sync(){
 if(manual)return
 try{
 const res=await fetch('https://raw.githubusercontent.com/jiyang-google-v/bsc-radar/radar-data/latest.json?t='+Math.floor(Date.now()/300000),{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(18000)})
 if(!res.ok)throw Error()
 const next=await res.json()
 if(!next.length||!next.every(valid))throw Error()
 if(manual)return
 if(next.at(-1).timestamp>=data.timestamp){frames=next;init()}
 $('live').textContent=Date.now()/1000-data.timestamp>900?'数据超过 15 分钟未更新':'GitHub 已同步 · 每 5 分钟检查'
 }catch{if(!manual)$('live').textContent='同步失败，保留上次快照 · 5 分钟后重试'}
}
async function syncHistory(){
 try{
 const res=await fetch('https://raw.githubusercontent.com/jiyang-google-v/bsc-radar/radar-data/history.json?t='+Math.floor(Date.now()/300000),{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(18000)})
 if(!res.ok)throw Error()
 const incoming=await res.json()
 if(!incoming.groups||!num(incoming.asof))throw Error()
 if(!book||incoming.asof>=book.asof)book=incoming
 syncNote=Date.now()/1000-book.asof>900?'· 超过 15 分钟未更新':''
 }catch{syncNote='· 同步失败，保留上次记录'}
 historyView()
}
sync()
syncHistory()
setInterval(syncHistory,300000)
setInterval(sync,300000)
"""
page=template.replace('/*DATA*/',data).replace('id="stamp"></div>','id="stamp"></div><small id="live" class="gold">正在同步 GitHub</small>').replace('a.forEach(parse);','a.forEach(parse);manual=true;$(\'live\').textContent="本地导入 · 刷新恢复在线";').replace('快照不会自动变成实时行情','行情有延迟').replace('</script>',js+'</script>')
Path('online.html').write_text(attach(page))
