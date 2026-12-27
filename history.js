let book=/*LEDGER*/,view=0,records=[],syncNote=''
const versions={v4:'剔除首小时 · 20 万上限',v3:'含首小时 · 20 万上限',v2:'含首小时 · 10.02 万上限',v1:'早期 · 无小时门槛'}
const horizons=[1,6,24,48]
function statusOf(r){
 if(r.version!==book.version)return '旧版归档'
 return r.unknown?'待核实':!r.active?'已落榜':r.events.length>1?'重新入榜':'在榜'
}
const colored=x=>x==null?'—':'<span class="'+tone(x)+'">'+pct(x)+'</span>'
const shortDate=x=>date(x).replace(/^\d{4}\//,'').slice(0,-3)
const ready=(r,h)=>book.asof>=Math.ceil((r.first+h*3600)/900)*900
function horizon(r,h){
 let value=r.returns?.[h]
 return value!=null?colored(value):ready(r,h)?'缺数据':'待到期'
}
function latest(r){return r.points.at(-1)||[r.first,r.price]}
function chart(r){
 if(!r.price||!r.points.length)return '<p class="muted">等待入选后的收盘数据</p>'
 let pts=[[r.first,r.price],...r.points],vs=pts.map(p=>p[1]),hi=Math.max(...vs),lo=Math.min(...vs)
 let y=p=>95-85*(p-lo)/(hi-lo||1)
 let path=pts.map(([t,p])=>[(t-r.first)*320/(pts.at(-1)[0]-r.first),y(p)].join(',')).join(' ')
 return `<svg viewBox="0 0 320 110"><path d="M0 ${y(r.price)}H320" stroke="#76818f" stroke-dasharray="3 4"/><polyline points="${path}" fill="none" stroke="${vs.at(-1)>=r.price?'#41dbac':'#ff7689'}" stroke-width="2"/></svg><div class="flex"><small>入选 ${shortDate(r.first)}</small><small class="push">${shortDate(latest(r)[0])}</small></div>`
}
function recordDetail(r){
 let entries=[['首次入选价',price(r.price)],['入选市值',money(r.cap)],['入选单小时峰值（美元）',usdVol(r.vol)],['最近跟踪价',price(latest(r)[1])],['最高涨幅',colored(r.gain)],['最大回撤',colored(r.draw)],...horizons.map(h=>[h+'h 收益',horizon(r,h)])]
 show(r.symbol,`<i>${r.version.toUpperCase()} · ${statusOf(r)}</i><small>${versions[r.version]}<br>首次入选 ${date(r.first)} 北京时间</small>${chart(r)}<div class="detail">${entries.map(([k,v])=>'<div><small>'+k+'</small>'+v+'</div>').join('')}</div>
 <h3>入榜记录</h3>${r.events.map(([t,on],i)=>'<p class="muted">'+date(t)+'　'+(on?i?'重新入榜':'首次入榜':'落榜')+'</p>').join('')}
 ${sources(r)}<p class="muted">${r.a}</p><div class="flex"><a target="_blank" rel="noopener" href="https://bscscan.com/token/${r.a}">BscScan</a><a target="_blank" rel="noopener" href="https://dexscreener.com/bsc/${r.a}">K 线</a></div>`)
}
function historyView(){
 if(!view)return
 if(!book?.groups){$('results').innerHTML='<div class="empty">历史数据暂不可用</div>';return}
 $('historyTime').textContent='记录截至 '+date(book.asof)+' 北京时间 '+syncNote
 let v=$('cohort').value
 records=Object.entries(book.groups).filter(([k])=>v==='all'||v===k).flatMap(([version,g])=>Object.values(g.records).map(r=>({...r,version}))).filter(r=>/^0x[a-f0-9]{40}$/.test(r.a)&&(!$('strictOnly').checked||r.strict))
 if(view===2){review();return}
 let q=$('histQ').value.trim().toLowerCase(),st=$('histStatus').value
 records=records.filter(r=>(!st||statusOf(r)===st)&&(r.symbol.toLowerCase().includes(q)||r.a.includes(q))).sort((a,b)=>b.first-a.first)
 $('results').innerHTML='<p class="muted">'+records.length+' 条入选记录 · '+new Set(records.map(r=>r.a)).size+' 个合约 · 点击卡片查看详情</p><div class="historyGrid">'+records.map((r,n)=>`<button data-record="${n}" class="entry">
 <div class="flex"><strong>${esc(r.symbol)}</strong><small>…${r.a.slice(-6)}</small><i class="push">${statusOf(r)}</i></div>
 <small>${r.version.toUpperCase()} · ${shortDate(r.first)} 入选 · ${r.strict?'严格':'单链接'}</small>
 <div class="metrics">${[['入选价',price(r.price)],['入选市值',money(r.cap)],['小时峰值',usdVol(r.vol)],['最高涨幅',colored(r.gain)],['最大回撤',colored(r.draw)],['入榜次数',Math.ceil(r.events.length/2)]].map(([k,x])=>'<span><small>'+k+'</small>'+x+'</span>').join('')}</div>
 <div class="metrics periods">${horizons.map(h=>'<span><small>'+h+'h</small>'+horizon(r,h)+'</span>').join('')}</div></button>`).join('')+'</div>'+(!records.length?'<div class="empty">没有符合条件的历史记录</div>':'')
}
function review(){
 let h=+$('period').value, mature=records.filter(r=>ready(r,h)),sample=mature.filter(r=>r.returns?.[h]!=null)
 let returns=sample.map(r=>r.returns[h]).sort((a,b)=>a-b)
 let count=returns.length
 let full=sample.filter(r=>r.points.filter(p=>p[0]<=Math.ceil((r.first+h*3600)/900)*900).length>=h*4)
 let best=full.map(r=>Math.max(1,...r.points.filter(p=>p[0]<=Math.ceil((r.first+h*3600)/900)*900).map(p=>p[1]/r.price)))
 const metric=(name,k,n)=>`<div class="card"><small>${name}</small><b>${n?(100*k/n).toFixed(1)+'%':'—'}</b><small>${k} / ${n} 个合约</small></div>`
 const rate=(xs)=>xs.length?colored(xs.reduce((x,y)=>x+y,0)/xs.length):'—'
 $('results').innerHTML=`<p>${records.length} 个合约　·　${records.length-mature.length} 待到期　·　${mature.length-count} 缺期末价</p>
 <div class="cards">${[2,5,10].map(x=>metric(h+'h 内达 '+x+' 倍',best.filter(y=>y>=x).length,full.length)).join('')}${metric(h+'h 期末亏损',returns.filter(y=>y<0).length,count)}</div>
 <section class="summaryBox"><b>各时点表现</b><div class="reviewRow muted"><span>时点</span><span>有效 / 到期</span><span>平均</span><span>中位数</span></div>${horizons.map(k=>{
 let xs=records.map(r=>r.returns?.[k]).filter(x=>x!=null).sort((x,y)=>x-y),n=xs.length
 return '<div class="reviewRow"><b>'+k+'h</b><span>'+n+' / '+records.filter(r=>ready(r,k)).length+'</span><span>'+rate(xs)+'</span><span>'+rate(xs.slice(Math.floor((n-1)/2),Math.floor(n/2)+1))+'</span></div>'
 }).join('')}</section><p class="muted">倍数统计要求观察期内每根 15 分钟收盘价齐全；亏损率只要求期末价。分母为 0 时显示 —。</p>
 ${!records.length?'<div class="empty">这版策略尚无入选记录，可切换到旧版查看。</div>':''}`
}
function switchView(n){
 view=n
 $('market').hidden=n!==0;$('archive').hidden=n===0
 $('historyFilters').hidden=n!==1;$('period').hidden=n!==2
 $('cohort').options[0].disabled=n===2
 $('cohort').value=n===2?'v4':'all'
 document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('on',+b.dataset.view===n))
 historyView()
}
$('results').onclick=e=>{let el=e.target.closest('[data-record]');if(el)recordDetail(records[+el.dataset.record])}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>switchView(+b.dataset.view))
for(const id of ['cohort','histStatus','histQ','strictOnly','period'])$(id).oninput=historyView
$('currency').addEventListener('click',historyView)
