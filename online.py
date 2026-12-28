from ledger_page import attach
from pathlib import Path
template=Path('dashboard.html').read_text()
data=Path('latest.json').read_text().replace('<','\\u003c')
js=Path('sync.js').read_text()
page=template.replace('/*DATA*/',data).replace(
    'id="stamp"></div>', 'id="stamp"></div><small id="live" role="status" class="gold">正在同步 GitHub</small><button id="refresh" style="margin-top:8px">刷新数据</button>'
).replace('a.forEach(parse);','a.forEach(parse);manual=true;paintSync();').replace(
    '快照不会自动变成实时行情','每 5 分钟检查数据，采集可能延迟'
).replace('</script>',js+'</script>')
Path('online.html').write_text(attach(page))
