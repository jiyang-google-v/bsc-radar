// Read-only feed sync. Never replace newer data with an older cached response.
const REPO='jiyang-google-v/bsc-radar', RAW='https://raw.githubusercontent.com/'+REPO+'/radar-data/';
let onlineFrames=frames.slice(), onlineBook=book, manual=false, syncing=false, lastAttempt=0, lastCheck=0, syncSource='', syncError=false;
const stale=()=>Math.max(0,Math.floor((Date.now()/1000-data.timestamp)/60));
function validBundle(b){
 try{return b&&Array.isArray(b.frames)&&b.frames.length>0&&b.frames.every(valid)&&b.history&&num(b.history.asof)&&b.history.groups&&b.history.asof===Math.max(...b.frames.map(f=>f.timestamp))&&Object.values(b.history.groups).every(g=>g.records&&typeof g.records==='object')}catch{return false}
}
async function fetchJSON(url,api=false){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000);
 try{
  const u=new URL(url,location.href);u.searchParams.set('t',String(Date.now()));
  const r=await fetch(u.href,{cache:'no-store',credentials:'omit',signal:controller.signal});
  if(!r.ok)throw Error('HTTP '+r.status);
  const json=await r.json();
  if(api&&json.encoding==='base64')return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(json.content.replace(/\s/g,'')),c=>c.charCodeAt(0))));
  return json;
 }finally{clearTimeout(timer)}
}
async function readBundle(url,api=false){
 const b=await fetchJSON(url,api);if(!validBundle(b))throw Error('Invalid radar bundle');return b;
}
async function readLegacy(){
 const [frames,history]=await Promise.all([fetchJSON(RAW+'latest.json'),fetchJSON(RAW+'history.json')]);
 const b={frames,history};if(!validBundle(b))throw Error('Mismatched data versions');return b;
}
function newest(results){
 return results.filter(x=>x.status==='fulfilled'&&validBundle(x.value.bundle)).map(x=>x.value).sort((a,b)=>b.bundle.history.asof-a.bundle.history.asof)[0];
}
function paintSync(){
 const age=stale(),status=manual?'本地导入 · 点击刷新恢复在线':syncing?'正在检查更新…':syncError?'同步失败 · 保留上次数据':age>=15?'采集延迟 · 数据未更新 '+age+' 分钟':syncSource?'已同步 · '+syncSource:'内置快照 · 等待在线同步';
 $('live').textContent=status+(lastCheck&&!manual?' · 最近检查 '+date(lastCheck/1000).split(' ').at(-1):'');
 $('live').className=age>=15||syncError?'down':'gold';
 syncNote=age>=15?'· 采集延迟 '+age+' 分钟':syncError?'· 同步失败':'';
 if(book&&Date.now()/1000-book.asof>=900)syncNote='· 历史数据已过期';
 historyView();
}
async function sync(force=false){
 if(force&&manual){manual=false;frames=onlineFrames;book=onlineBook;init();}
 if(manual||syncing)return;
 syncing=true;lastAttempt=Date.now();paintSync();
 try{
  const sources=[['GitHub 数据',readBundle(RAW+'radar.json')],['网页同域',readBundle('./radar.json')]];
  let best=newest(await Promise.allSettled(sources.map(async ([source,request])=>({source,bundle:await request}))));
  if(!best||Date.now()/1000-best.bundle.history.asof>=900){
   const fallback=[['GitHub 旧接口',readLegacy()],['GitHub API',readBundle('https://api.github.com/repos/'+REPO+'/contents/radar.json?ref=radar-data',true)]];
   const other=newest(await Promise.allSettled(fallback.map(async ([source,request])=>({source,bundle:await request}))));
   if(other&&(!best||other.bundle.history.asof>=best.bundle.history.asof))best=other;
  }
  if(manual)return;
  if(!best||best.bundle.history.asof<data.timestamp||best.bundle.history.asof<(book?.asof||0))throw Error('No current source');
  frames=best.bundle.frames;book=best.bundle.history;onlineFrames=frames.slice();onlineBook=book;init();syncSource=best.source;syncError=false;lastCheck=Date.now();
 }catch{syncError=true;lastCheck=Date.now()}
 finally{syncing=false;paintSync()}
}
$('refresh').onclick=()=>sync(true);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&Date.now()-lastAttempt>60000)sync()});
window.addEventListener('online',()=>sync());
setInterval(()=>sync(),300000);
setInterval(paintSync,30000);
sync();
